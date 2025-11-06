TERMINAL 1 (Opcional - puedes cerrarla después)
┌─────────────────────────────────────┐
│ .\start_redis.ps1 │
│ ✓ Redis corriendo en localhost:6379│
└─────────────────────────────────────┘

TERMINAL 2 (MANTENER ABIERTA)
┌─────────────────────────────────────┐
│ .\venvbiblioland\Scripts\Activate │
│ .\start_worker.ps1 │
│ celery@FrancisMSI ready. │
│ [logs de tareas procesadas...] │
└─────────────────────────────────────┘

TERMINAL 3 (MANTENER ABIERTA)
┌─────────────────────────────────────┐
│ .\venvbiblioland\Scripts\Activate │
│ .\start_flask.ps1 │
│ Running on http://127.0.0.1:5000 │
│ [logs de requests HTTP...] │
└─────────────────────────────────────┘

NAVEGADOR
┌─────────────────────────────────────┐
│ http://localhost:5000/auth/login │
│ [Interfaz de BiblioLand] │
└─────────────────────────────────────┘

#O en una sola terminal:

# En UNA sola terminal

docker start biblioland-redis

# Arranca worker en background

Start-Job -ScriptBlock {
Set-Location "C:\Users\Franc\Desktop\Materias_pirisdacha\Materia Profe que no responde\BiblioLand_Project"
& .\venvbiblioland\Scripts\Activate.ps1
celery -A app.celery worker --loglevel=info --pool=solo
}

# Arranca Flask (bloquea la terminal)

.\venvbiblioland\Scripts\Activate.ps1
.\start_flask.ps1
