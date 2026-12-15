# Levanta EcoLogística Lima en local para la demostración y abre lo necesario en el navegador.
# Uso (PowerShell, en la carpeta del proyecto):  .\iniciar-demo.ps1
# Opciones: -SinReiniciar (conserva los datos actuales) · -SinNavegador · -SoloNavegador (solo abre las pestañas)
# Requisitos: Docker Desktop abierto, backend\.venv creado (pip install -r requirements-dev.txt) y frontend\node_modules (npm ci).
param([switch]$SinReiniciar, [switch]$SinNavegador, [switch]$SoloNavegador)

$ErrorActionPreference = 'Stop'
$raiz = $PSScriptRoot
if (-not $SoloNavegador) {
$python = Join-Path $raiz 'backend\.venv\Scripts\python.exe'
if (-not (Test-Path $python)) { throw 'Falta backend\.venv: ejecuta "python -m venv .venv" y "pip install -r requirements-dev.txt" en backend.' }
if (-not (Test-Path (Join-Path $raiz 'frontend\node_modules'))) { throw 'Falta frontend\node_modules: ejecuta "npm ci" en frontend.' }
if (-not (Test-Path (Join-Path $raiz '.env'))) { throw 'Falta .env: copia .env.example a .env y cambia @db:5432 por @localhost:5432.' }

Write-Host '1/4 Base de datos PostgreSQL (Docker)...'
docker compose -f (Join-Path $raiz 'docker-compose.yml') up -d db | Out-Null
for ($i = 0; $i -lt 30; $i++) {
  docker compose -f (Join-Path $raiz 'docker-compose.yml') exec -T db pg_isready -U eco -d ecologistica *> $null
  if ($LASTEXITCODE -eq 0) { break }
  Start-Sleep -Seconds 1
}

Write-Host '2/4 Datos de demostración de Lima...'
$env:PYTHONIOENCODING = 'utf-8'
Push-Location (Join-Path $raiz 'backend')
if ($SinReiniciar) { & $python -m app.seed } else { & $python -m app.seed --reiniciar }
Pop-Location

Write-Host '3/4 API (puerto 8000) y aplicación web (puerto 5173) en ventanas aparte...'
Start-Process powershell -ArgumentList '-NoExit', '-Command', "Set-Location '$raiz\backend'; `$host.UI.RawUI.WindowTitle = 'EcoLogistica API'; & '$python' -m uvicorn app.main:app --port 8000 --env-file '$raiz\.env'"
Start-Process powershell -ArgumentList '-NoExit', '-Command', "Set-Location '$raiz\frontend'; `$host.UI.RawUI.WindowTitle = 'EcoLogistica Web'; npm run dev"

foreach ($url in 'http://localhost:8000/api/health', 'http://localhost:5173') {
  for ($i = 0; $i -lt 60; $i++) {
    try { Invoke-WebRequest $url -UseBasicParsing -TimeoutSec 2 | Out-Null; break } catch { Start-Sleep -Seconds 1 }
  }
}

}

if (-not $SinNavegador) {
  Write-Host '4/4 Abriendo el navegador...'
  $chrome = @("$env:ProgramFiles\Google\Chrome\Application\chrome.exe", "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe") |
    Where-Object { Test-Path $_ } | Select-Object -First 1
  $repo = 'https://github.com/FernandoR0/ecologistica-lima'
  $blob = "$repo/blob/main"
  $req = "$blob/doc/01%20Analisis%20de%20requerimientos"
  $dis = "$blob/doc/02%20Diseno%20de%20la%20solucion"
  $prototipo = Join-Path $raiz 'doc\02 Diseno de la solucion\prototipos\prototipo-interactivo.html'
  # Pestañas en el orden de la rúbrica (ver GUION-EXPOSICION.md)
  $pestanas = @(
    $repo,                                                              # 1  Problema y resultados (README)
    "$req/02%20Requerimientos%20funcionales.md",                        # 2  Criterio 1: requisitos con criterios de aceptación
    "$req/04%20Restricciones.md",                                       # 3  Criterio 1: restricciones de Lima
    "$req/06%20Analisis%20de%20factibilidad.md",                        # 4  Criterio 1: presupuesto y ROI del GNV
    "$dis/01%20Arquitectura.md",                                        # 5  Criterio 2: arquitectura
    "$dis/02%20Diagramas%20UML.md",                                     # 6  Criterio 2: UML
    "$dis/03%20Base%20de%20datos.md",                                   # 7  Criterio 2: base de datos georreferenciada
    "file:///$(($prototipo -replace '\\','/') -replace ' ','%20')",   # 8  Criterio 2: prototipo interactivo
    "$blob/backend/app/optimization/vrptw.py#L16-L31",                  # 9  Criterio 3: función objetivo
    'http://localhost:5173/login',                                      # 10 Criterios 3 y 4: la aplicación
    'http://localhost:8000/docs',                                       # 11 Criterios 5 y 6: Swagger
    "$blob/doc/05%20Pruebas/04%20Resultados%20de%20rendimiento.md",     # 12 Criterio 5: rendimiento
    "$req/05%20Estandares%20y%20normas.md",                             # 13 Criterio 5: estándares
    "$repo/tree/main/doc"                                               # 14 Criterio 6: carpeta /doc
  )
  Start-Process $chrome -ArgumentList (@('--new-window') + $pestanas)
  # Ventana del conductor: incógnito (otra sesión) y tamaño de celular
  Start-Process $chrome -ArgumentList '--incognito', '--new-window', '--window-size=430,900', 'http://localhost:5173/login'
}
Write-Host 'Listo. Planificador: planificador@ecologistica.pe / Plan123* · Conductor: conductor@ecologistica.pe / Cond123* · Admin: admin@ecologistica.pe / Admin123*'
