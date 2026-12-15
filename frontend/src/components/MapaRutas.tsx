import { useEffect, useRef, useState } from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import { api, type Congestion, type Ruta, type Trazado, type Zona } from '../api';

const COLORES = ['#0f766e', '#b45309', '#7c3aed', '#be123c', '#1d4ed8', '#4d7c0f'];
export const COLOR_CONGESTION: Record<Congestion, string> = { VERDE: '#15803d', AMARILLO: '#ca8a04', ROJO: '#dc2626' };
export const ESTILO_ZONA: Record<Zona['tipo'], L.PathOptions> = {
  DISTRITO: { color: '#475569', weight: 1.5, dashArray: '6 4', fillOpacity: 0 },
  RESTRINGIDA: { color: '#c2410c', weight: 2, fillColor: '#fb923c', fillOpacity: 0.15 },
  RIESGO: { color: '#b91c1c', weight: 2, fillColor: '#ef4444', fillOpacity: 0.15 },
  SENSIBLE: { color: '#7c3aed', weight: 2, fillColor: '#a78bfa', fillOpacity: 0.12 },
  NO_PAVIMENTADA: { color: '#854d0e', weight: 2, dashArray: '2 4', fillColor: '#ca8a04', fillOpacity: 0.15 },
  NEBLINA: { color: '#64748b', weight: 1.5, fillColor: '#94a3b8', fillOpacity: 0.18 },
};
export const COLOR_ALTERNA = '#0369a1';
export const DEPOSITO: [number, number] = [-11.993, -77.0095];

const Muestra = ({ color }: { color: string }) => (
  <span aria-hidden="true" className="muestra" style={{ background: color }} />
);

/** Pide el trazado por calles de cada ruta; si falla (sin señal, OSRM caído) se dibuja en línea recta. */
function useTrazados(rutas: Ruta[]): Record<number, Trazado> {
  const [trazados, setTrazados] = useState<Record<number, Trazado>>({});
  useEffect(() => {
    let vigente = true;
    rutas.forEach((r) => {
      api<Trazado>(`/rutas/${r.id}/trazado`)
        .then((t) => {
          if (vigente && Array.isArray(t?.tramos) && t.tramos.length === r.paradas.length + 1) {
            setTrazados((prev) => ({ ...prev, [r.id]: t }));
          }
        })
        .catch(() => undefined);
    });
    return () => {
      vigente = false;
    };
  }, [rutas]);
  return trazados;
}

/** RF-04 · Depósito, rutas por calles con tramos coloreados por congestión, paradas numeradas, distritos, zonas
 *  y rutas alternas más seguras cuando un tramo pasaba por una zona de riesgo (RES-10). */
export function MapaRutas({ rutas, zonas = [] }: { rutas: Ruta[]; zonas?: Zona[] }) {
  const contenedor = useRef<HTMLDivElement>(null);
  const mapa = useRef<L.Map | null>(null);
  const capa = useRef<L.LayerGroup | null>(null);
  const capaZonas = useRef<L.LayerGroup | null>(null);
  const [sinMapaBase, setSinMapaBase] = useState(false);
  const trazados = useTrazados(rutas);

  useEffect(() => {
    if (!contenedor.current || mapa.current) return;
    mapa.current = L.map(contenedor.current).setView(DEPOSITO, 13);
    // Política de uso de OSM: los mosaicos deben pedirse con el Referer del sitio. Algunos proxys
    // (por ejemplo, GitHub Codespaces) envían "same-origin" y OSM bloquea las solicitudes sin Referer.
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
      maxZoom: 19,
      referrerPolicy: 'strict-origin-when-cross-origin',
    })
      .on('tileerror', () => setSinMapaBase(true))
      .addTo(mapa.current);
    capaZonas.current = L.layerGroup().addTo(mapa.current);
    capa.current = L.layerGroup().addTo(mapa.current);
    return () => {
      mapa.current?.remove();
      mapa.current = null;
    };
  }, []);

  useEffect(() => {
    const grupo = capaZonas.current;
    if (!grupo) return;
    grupo.clearLayers();
    zonas.forEach((z) => L.polygon(z.poligono, ESTILO_ZONA[z.tipo]).bindTooltip(z.nombre).addTo(grupo));
  }, [zonas]);

  useEffect(() => {
    const grupo = capa.current;
    if (!grupo || !mapa.current) return;
    grupo.clearLayers();
    L.circleMarker(DEPOSITO, { radius: 9, color: '#111827', fillOpacity: 1 })
      .bindTooltip('Depósito DistriRápido')
      .addTo(grupo);
    const limites = L.latLngBounds([DEPOSITO]);
    rutas.forEach((r, i) => {
      const color = COLORES[i % COLORES.length];
      // La ruta sale de su punto de partida (casa del conductor o última entrega) y vuelve al depósito
      const partida: [number, number] = r.partida_lat != null && r.partida_lng != null ? [r.partida_lat, r.partida_lng] : DEPOSITO;
      const puntos: [number, number][] = [partida, ...r.paradas.map((p) => [p.pedido.lat, p.pedido.lng] as [number, number]), DEPOSITO];
      const t = trazados[r.id];
      // Geometría de cada tramo: por calles si OSRM respondió, si no en línea recta
      const lineas = puntos.slice(1).map((b, k) => (t ? t.tramos[k].linea : [puntos[k], b]));
      // Borde con el color de la ruta y tramo interior con el color de su congestión
      L.polyline(lineas.flat(), { color, weight: 9, opacity: 0.35 }).bindTooltip(`${r.vehiculo.placa}`).addTo(grupo);
      lineas.forEach((linea, k) => {
        const tramo = t?.tramos[k];
        const parada = r.paradas[k];
        if (tramo?.estado === 'ALTERNA_SEGURA') {
          L.polyline(linea, { color: COLOR_ALTERNA, weight: 10, opacity: 0.9, dashArray: '2 10' })
            .bindTooltip(`Ruta alterna más segura: evita ${tramo.zonas.join(', ')}`)
            .addTo(grupo);
        }
        const congestion = parada ? COLOR_CONGESTION[parada.congestion] : '#334155';
        const aviso = tramo?.estado === 'CRUZA_RIESGO' ? ` · ⚠ pasa por zona de riesgo: ${tramo.zonas.join(', ')}` : '';
        const texto = parada
          ? `Tramo a la parada ${parada.orden}: ${(tramo?.km ?? parada.distancia_tramo_km).toFixed(2)} km · ${parada.tiempo_tramo_min} min · congestión ${parada.congestion.toLowerCase()}`
          : 'Regreso al depósito';
        L.polyline(linea, { color: congestion, weight: 4, opacity: 0.95, dashArray: parada ? undefined : '8 6' })
          .bindTooltip(texto + aviso)
          .addTo(grupo);
      });
      r.paradas.forEach((p) => {
        limites.extend([p.pedido.lat, p.pedido.lng]);
        L.marker([p.pedido.lat, p.pedido.lng], {
          icon: L.divIcon({ className: 'pin', html: `<span style="background:${color}">${p.orden}</span>` }),
          title: `Parada ${p.orden}: ${p.pedido.cliente_nombre}`,
        })
          .bindPopup(
            `<b>${p.pedido.cliente_nombre}</b><br>${p.pedido.codigo} · ${p.pedido.peso_kg} kg<br>` +
              `Llegada ${p.hora_llegada} (ventana ${p.pedido.ventana_inicio}-${p.pedido.ventana_fin})` +
              (p.fuera_ventana ? '<br><b>Llega fuera de la ventana</b>' : ''),
          )
          .addTo(grupo);
      });
    });
    if (rutas.length) mapa.current.fitBounds(limites, { padding: [30, 30] });
  }, [rutas, trazados]);

  const alertas = rutas.flatMap((r) =>
    (trazados[r.id]?.tramos ?? []).flatMap((tramo, k) =>
      tramo.estado === 'ALTERNA_SEGURA' || tramo.estado === 'CRUZA_RIESGO'
        ? [{ clave: `${r.id}-${k}`, placa: r.vehiculo.placa, destino: r.paradas[k] ? `la parada ${r.paradas[k].orden}` : 'el depósito', tramo }]
        : [],
    ),
  );

  return (
    <div>
      {sinMapaBase && <p className="aviso" role="status">No se pudo cargar el mapa base. Las rutas y paradas siguen disponibles.</p>}
      <div ref={contenedor} className="mapa" role="region" aria-label="Mapa de rutas" />
      <p className="leyenda" aria-label="Leyenda del mapa">
        Congestión del tramo: <Muestra color={COLOR_CONGESTION.VERDE} /> fluida{' '}
        <Muestra color={COLOR_CONGESTION.AMARILLO} /> moderada <Muestra color={COLOR_CONGESTION.ROJO} /> alta (hora punta)
        · Zonas: <Muestra color="#c2410c" /> acceso restringido <Muestra color="#b91c1c" /> riesgo{' '}
        <Muestra color="#7c3aed" /> sensible <Muestra color="#854d0e" /> vía sin pavimentar{' '}
        <Muestra color="#64748b" /> neblina <Muestra color="#475569" /> límite distrital · <Muestra color={COLOR_ALTERNA} /> ruta
        alterna más segura
      </p>
      {alertas.length > 0 && (
        <ul className="alertas-seguridad" aria-label="Rutas alternas más seguras">
          {alertas.map(({ clave, placa, destino, tramo }) => (
            <li key={clave}>
              {tramo.estado === 'ALTERNA_SEGURA'
                ? `🛡 ${placa}: hacia ${destino} se sugiere una ruta alterna más segura que evita ${tramo.zonas.join(', ')}.`
                : `⚠ ${placa}: hacia ${destino} no hay alterna; el tramo pasa por ${tramo.zonas.join(', ')}. Ve con cuidado.`}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
