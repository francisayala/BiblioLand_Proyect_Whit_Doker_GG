# start_worker.ps1
Write-Host "=== Arrancando Celery Worker ===" -ForegroundColor Cyan

# Activa venv
& .\venvbiblioland\Scripts\Activate.ps1

Write-Host "`nIniciando worker (presiona Ctrl+C para detener)...`n" -ForegroundColor Yellow

# CORRECCIÓN: Arrancar con workers.celery_app y importar tasks explícitamente
celery -A workers.celery_app.celery_app worker `
    --loglevel=info `
    --pool=solo `
    -I workers.tasks

# Explicación:
# -A workers.celery_app.celery_app → Apunta a la instancia correcta de Celery
# -I workers.tasks → Importa explícitamente el módulo de tareas
