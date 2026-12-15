# Levanta EcoLogística Lima en local para la demostración y abre lo necesario en el navegador.
# Uso (PowerShell, en la carpeta del proyecto):  .\iniciar-demo.ps1
# Opciones: -SinReiniciar (conserva los datos actuales) · -SinNavegador
# Requisitos: Docker Desktop abierto, backend\.venv creado (pip install -r requirements-dev.txt) y frontend\node_modules (npm ci).
param([switch]$SinReiniciar, [switch]$SinNavegador)

$ErrorActionPreference = 'Stop'
$raiz = $PSScriptRoot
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

if (-not $SinNavegador) {
  Write-Host '4/4 Abriendo el navegador...'
  $chrome = @("$env:ProgramFiles\Google\Chrome\Application\chrome.exe", "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe") |
    Where-Object { Test-Path $_ } | Select-Object -First 1
  $repo = 'https://github.com/FernandoR0/ecologistica-lima'
  $prototipo = Join-Path $raiz 'doc\02 Diseno de la solucion\prototipos\prototipo-interactivo.html'
  # Ventana del planificador: app, Swagger, repositorio, consigna en /doc y prototipo
  Start-Process $chrome -ArgumentList '--new-window', 'http://localhost:5173/login', 'http://localhost:8000/docs', $repo, "$repo/tree/main/doc", "file:///$(($prototipo -replace '\\','/') -replace ' ','%20')"
  # Ventana del conductor: incógnito (otra sesión) y tamaño de celular
  Start-Process $chrome -ArgumentList '--incognito', '--new-window', '--window-size=430,900', 'http://localhost:5173/login'
}
Write-Host 'Listo. Planificador: planificador@ecologistica.pe / Plan123* · Conductor: conductor@ecologistica.pe / Cond123* · Admin: admin@ecologistica.pe / Admin123*'
