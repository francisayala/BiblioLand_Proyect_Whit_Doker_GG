# workers/celery_app.py
"""
Configuración de Celery para BiblioLand
Broker: Redis en Docker (puerto 6379)
"""
from celery import Celery

def create_celery_app():
    """Factory de Celery app"""
    celery = Celery(
        'biblioland_workers',
        broker='redis://localhost:6379/0',      # Redis DB 0 para mensajes
        backend='redis://localhost:6379/1'      # Redis DB 1 para resultados
    )
    
    # Configuración optimizada
    celery.conf.update(
        task_serializer='json',
        accept_content=['json'],
        result_serializer='json',
        timezone='America/La_Paz',              # Cambia según tu zona
        enable_utc=True,
        task_track_started=True,
        task_time_limit=300,                    # Timeout: 5 minutos
        task_soft_time_limit=240,
        worker_prefetch_multiplier=4,
        worker_max_tasks_per_child=1000,
        result_expires=3600,                    # Resultados expiran en 1 hora
    )
    
    return celery

# Instancia global
celery_app = create_celery_app()
