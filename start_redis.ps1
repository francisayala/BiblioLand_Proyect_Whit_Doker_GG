# start_redis.ps1
Write-Host "=== Arrancando Redis en Docker ===" -ForegroundColor Cyan

# Verifica si el contenedor ya existe
$container = docker ps -a --filter "name=biblioland-redis" --format "{{.Names}}"

if ($container -eq "biblioland-redis") {
    Write-Host "Contenedor Redis ya existe, arrancando..." -ForegroundColor Yellow
    docker start biblioland-redis
} else {
    Write-Host "Creando nuevo contenedor Redis..." -ForegroundColor Green
    docker run -d `
      --name biblioland-redis `
      -p 6379:6379 `
      redis:7-alpine
}

# Espera 2 segundos
Start-Sleep -Seconds 2

# Verifica estado
docker ps --filter "name=biblioland-redis"

Write-Host "
âœ“ Redis corriendo en localhost:6379" -ForegroundColor Green
