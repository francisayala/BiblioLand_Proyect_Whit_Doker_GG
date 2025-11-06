# workers/tasks.py
"""
Tareas asíncronas de BiblioLand
"""
from workers.celery_app import celery_app
import time
from datetime import datetime

@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def send_email_notification(self, to_email, subject, body, event_type='general'):
    """
    Envía notificación por email de forma asíncrona
    Con retry automático en caso de fallo
    """
    try:
        print(f"\n{'='*60}")
        print(f"[Celery Worker] Procesando email...")
        print(f"  ├─ Destinatario: {to_email}")
        print(f"  ├─ Asunto: {subject}")
        print(f"  ├─ Evento: {event_type}")
        print(f"  └─ Hora: {datetime.now().strftime('%H:%M:%S')}")
        
        # Simula latencia de red (2 segundos)
        time.sleep(2)
        
        # TODO: En producción, reemplazar con SendGrid/AWS SES
        # SMTP real (descomentado cuando tengas credenciales):
        """
        import smtplib
        from email.mime.text import MIMEText
        
        msg = MIMEText(body)
        msg['Subject'] = subject
        msg['From'] = 'noreply@biblioland.com'
        msg['To'] = to_email
        
        with smtplib.SMTP('smtp.gmail.com', 587) as server:
            server.starttls()
            server.login('tu_email@gmail.com', 'tu_app_password')
            server.send_message(msg)
        """
        
        print(f"[Celery Worker] ✓ Email enviado exitosamente")
        print(f"{'='*60}\n")
        
        return {
            "status": "sent",
            "to": to_email,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as exc:
        print(f"[Celery Worker] ✗ Error: {exc}")
        # Retry con backoff exponencial
        retry_in = 60 * (self.request.retries + 1) ** 2
        print(f"[Celery Worker] → Reintentando en {retry_in}s...")
        raise self.retry(exc=exc, countdown=retry_in)


@celery_app.task
def generate_loan_report(start_date, end_date):
    """
    Genera reporte pesado de préstamos en background
    No bloquea requests HTTP
    """
    print(f"\n[Celery Worker] Generando reporte: {start_date} - {end_date}")
    
    # Simula consulta pesada a BD (5 segundos)
    time.sleep(5)
    
    # TODO: En producción, hacer query real a PostgreSQL
    """
    from database import db
    from models.loan import Loan
    from sqlalchemy import func
    
    result = db.session.query(
        func.date(Loan.borrowed_at).label('date'),
        func.count(Loan.id).label('count')
    ).filter(
        Loan.borrowed_at >= start_date,
        Loan.borrowed_at <= end_date
    ).group_by(
        func.date(Loan.borrowed_at)
    ).all()
    
    report_data = {
        'total_loans': len(result),
        'daily_breakdown': [{'date': str(r.date), 'count': r.count} for r in result],
        'period': f'{start_date} to {end_date}'
    }
    """
    
    # Datos simulados para demostración
    report_data = {
        'total_loans': 42,
        'active_loans': 7,
        'returned_loans': 35,
        'period': f'{start_date} to {end_date}',
        'generated_at': datetime.now().isoformat()
    }
    
    print(f"[Celery Worker] ✓ Reporte generado: {report_data}\n")
    return report_data


@celery_app.task
def cleanup_expired_sessions():
    """
    Tarea de mantenimiento programada
    Se ejecuta diariamente a las 3 AM (configurado en Celery Beat)
    """
    print(f"\n[Celery Worker] Limpiando sesiones expiradas...")
    time.sleep(2)
    
    # TODO: Implementar lógica real
    """
    from database import db
    from datetime import datetime, timedelta
    
    expired_threshold = datetime.utcnow() - timedelta(days=7)
    
    # Eliminar sesiones antiguas
    deleted = db.session.execute(
        'DELETE FROM sessions WHERE last_activity < :threshold',
        {'threshold': expired_threshold}
    )
    db.session.commit()
    deleted_count = deleted.rowcount
    """
    
    deleted_count = 15  # Simulado
    
    print(f"[Celery Worker] ✓ {deleted_count} sesiones eliminadas\n")
    return deleted_count
