/** RES-03, RES-10, RES-11 y RES-12 · El ADMIN dibuja en el mapa las zonas que el motor de rutas debe considerar. */
import { useCallback, useEffect, useRef, useState, type FormEvent } from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import { api, del, post, type Zona } from '../api';
import { DEPOSITO, ESTILO_ZONA } from './MapaRutas';

export const TIPOS_ZONA: Record<Zona['tipo'], string> = {
  RESTRINGIDA: 'Acceso restringido (diésel de más de 15 años no entra)',
  RIESGO: 'Zona de riesgo (robos o accidentes): se evita si hay alternativa',
  SENSIBLE: 'Zona sensible (colegio, hospital, parque): se evita por ruido',
  NO_PAVIMENTADA: 'Vía sin pavimentar: solo vehículos de hasta 1 000 kg',
  NEBLINA: 'Neblina en invierno (jun-set, 6:00-8:00): se evita',
  DISTRITO: 'Límite distrital (solo referencia)',
};

export function ZonasMapa({ soloLectura }: { soloLectura: boolean }) {
  const contenedor = useRef<HTMLDivElement>(null);
  const mapa = useRef<L.Map | null>(null);
  const capaZonas = useRef<L.LayerGroup | null>(null);
  const capaDibujo = useRef<L.LayerGroup | null>(null);
  const [zonas, setZonas] = useState<Zona[]>([]);
  const [puntos, setPuntos] = useState<[number, number][]>([]);
  const [form, setForm] = useState({ nombre: '', tipo: 'NO_PAVIMENTADA' as Zona['tipo'] });
  const [mensaje, setMensaje] = useState('');
  const [error, setError] = useState('');

  const cargar = useCallback(() => {
    api<Zona[]>('/zonas').then(setZonas).catch((e) => setError((e as Error).message));
  }, []);
  useEffect(cargar, [cargar]);

  useEffect(() => {
    if (!contenedor.current || mapa.current) return;
    mapa.current = L.map(contenedor.current).setView(DEPOSITO, 12);
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
      maxZoom: 19,
      referrerPolicy: 'strict-origin-when-cross-origin',
    }).addTo(mapa.current);
    capaZonas.current = L.layerGroup().addTo(mapa.current);
    capaDibujo.current = L.layerGroup().addTo(mapa.current);
    if (!soloLectura) {
      mapa.current.on('click', (e: L.LeafletMouseEvent) =>
        setPuntos((p) => [...p, [Number(e.latlng.lat.toFixed(5)), Number(e.latlng.lng.toFixed(5))]]));
    }
    return () => {
      mapa.current?.remove();
      mapa.current = null;
    };
  }, [soloLectura]);

  useEffect(() => {
    const grupo = capaZonas.current;
    if (!grupo) return;
    grupo.clearLayers();
    zonas.forEach((z) => L.polygon(z.poligono, ESTILO_ZONA[z.tipo]).bindTooltip(z.nombre).addTo(grupo));
  }, [zonas]);

  useEffect(() => {
    const grupo = capaDibujo.current;
    if (!grupo) return;
    grupo.clearLayers();
    puntos.forEach((p) => L.circleMarker(p, { radius: 5, color: '#0f172a' }).addTo(grupo));
    if (puntos.length >= 2) L.polygon(puntos, { ...ESTILO_ZONA[form.tipo], dashArray: '4 4' }).addTo(grupo);
  }, [puntos, form.tipo]);

  const guardar = async (e: FormEvent) => {
    e.preventDefault();
    if (puntos.length < 3) {
      setError('Marca al menos 3 puntos en el mapa para formar la zona.');
      return;
    }
    try {
      await post('/zonas', { ...form, poligono: puntos, activa: true });
      setMensaje(`Zona "${form.nombre}" guardada. Se aplica en la próxima planificación.`);
      setError('');
      setPuntos([]);
      setForm({ ...form, nombre: '' });
      cargar();
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const eliminar = async (z: Zona) => {
    if (!window.confirm(`¿Eliminar la zona "${z.nombre}"?`)) return;
    try {
      await del(`/zonas/${z.id}`);
      cargar();
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const editables = zonas.filter((z) => z.tipo !== 'DISTRITO');
  return (
    <div className="tarjeta">
      <h2>Zonas del mapa</h2>
      <p className="muted">
        {soloLectura
          ? 'Zonas que el motor de rutas tiene en cuenta.'
          : 'Toca el mapa para marcar las esquinas de la zona, elige el tipo y guárdala. Sirve para registrar calles de tierra, zonas de neblina, colegios u hospitales y lugares con robos que reportan los conductores o la PNP.'}
      </p>
      <div ref={contenedor} className="mapa mapa-zonas" role="region" aria-label="Mapa para dibujar zonas" />
      {!soloLectura && (
        <form className="form-grid" onSubmit={guardar} aria-label="Nueva zona">
          <label>Nombre<input required minLength={3} maxLength={100} value={form.nombre}
            onChange={(e) => setForm({ ...form, nombre: e.target.value })} /></label>
          <label>Tipo
            <select value={form.tipo} onChange={(e) => setForm({ ...form, tipo: e.target.value as Zona['tipo'] })}>
              {Object.entries(TIPOS_ZONA).filter(([t]) => t !== 'DISTRITO').map(([t, texto]) => (
                <option key={t} value={t}>{texto}</option>
              ))}
            </select>
          </label>
          <p className="muted" aria-live="polite">Puntos marcados: {puntos.length}</p>
          <div className="acciones">
            <button type="button" className="secundario" disabled={!puntos.length}
              onClick={() => setPuntos((p) => p.slice(0, -1))}>Deshacer punto</button>
            <button type="submit">Guardar zona</button>
          </div>
        </form>
      )}
      {mensaje && <p role="status">{mensaje}</p>}
      {error && <p className="error" role="alert">{error}</p>}
      <div className="tabla-scroll">
        <table>
          <thead><tr><th>Zona</th><th>Tipo</th>{!soloLectura && <th>Acción</th>}</tr></thead>
          <tbody>
            {editables.map((z) => (
              <tr key={z.id}>
                <td>{z.nombre}</td><td>{TIPOS_ZONA[z.tipo]}</td>
                {!soloLectura && <td><button className="secundario" onClick={() => eliminar(z)}>Eliminar</button></td>}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
