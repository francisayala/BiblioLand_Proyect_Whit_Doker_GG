# start_flask.ps1
Write-Host "=== Arrancando Flask App ===" -ForegroundColor Cyan

# Activa venv
& .\venvbiblioland\Scripts\Activate.ps1

Write-Host "
Arrancando BiblioLand en http://localhost:5000
" -ForegroundColor Green

# Arranca Flask
python -m flask --app app:create_app run --debug --port 5000
