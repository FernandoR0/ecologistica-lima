// Toma la captura del prototipo "Rutas y mapa" desde la app local (backend en :8000, frontend en :5173).
// Uso (desde frontend/): node e2e/support/captura-mapa.mjs
// Requiere haber cargado el seed y generado un plan en la pantalla Rutas.
import { resolve } from 'node:path';
import { chromium } from '@playwright/test';

const BASE = process.env.APP_URL ?? 'http://localhost:5173';
const destino = resolve('..', 'doc', '02 Diseno de la solucion', 'prototipos', '04-rutas-mapa.png');

const navegador = await chromium.launch();
const pagina = await navegador.newPage({ viewport: { width: 1366, height: 900 } });
await pagina.goto(`${BASE}/login`);
await pagina.getByLabel('Correo').fill('planificador@ecologistica.pe');
await pagina.getByLabel('Contraseña').fill('Plan123*');
await pagina.getByRole('button', { name: 'Ingresar' }).click();
await pagina.waitForURL(`${BASE}/`);
await pagina.goto(`${BASE}/rutas`);
// Espera el trazado por calles (o el aviso de alternas) y que carguen los mosaicos del mapa
await pagina.getByRole('region', { name: 'Mapa de rutas' }).waitFor();
await pagina.getByRole('list', { name: 'Rutas alternas más seguras' }).waitFor({ timeout: 30_000 }).catch(() => undefined);
await pagina.waitForLoadState('networkidle');
await pagina.waitForTimeout(1500);
await pagina.screenshot({ path: destino, fullPage: true });
await navegador.close();
console.log(`Captura guardada en ${destino}`);
