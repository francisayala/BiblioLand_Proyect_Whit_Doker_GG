# services/events.py
"""
Sistema de eventos de dominio con patrón Observer
"""

class DomainEvents:
    """
    Singleton que gestiona publicación y suscripción de eventos
    Desacopla emisores de receptores (Observer pattern)
    """
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.observers = {}
        return cls._instance
    
    def subscribe(self, event: str, observer):
        """
        Registra un observer para un evento específico
        
        Args:
            event: Nombre del evento (ej: "BookCreated")
            observer: Objeto con método notify(event, data)
        """
        if event not in self.observers:
            self.observers[event] = []
        self.observers[event].append(observer)
        print(f"[Events] Observer registrado para '{event}'")
    
    def publish(self, event: str, data: dict):
        """
        Publica un evento a todos los observers suscritos
        
        Args:
            event: Nombre del evento
            data: Datos del evento (dict)
        """
        if event in self.observers:
            for observer in self.observers[event]:
                try:
                    observer.notify(event, data)
                except Exception as e:
                    print(f"[Events] Error notificando observer: {e}")
        else:
            print(f"[Events] Evento '{event}' sin observers")


class EmailNotifier:
    """
    Observer que envía notificaciones asíncronas via Celery
    """
    
    def notify(self, event: str, data: dict):
        """
        Encola tarea de email en Celery Worker
        No bloquea el request principal
        """
        # Import aquí para evitar circular dependency
        from workers.tasks import send_email_notification
        
        # Mapeo de eventos a configuración de email
        email_config = {
            "BookCreated": {
                "subject": "📚 Nuevo libro agregado",
                "body": f"Se agregó '{data.get('title', 'Sin título')}' al catálogo (ID: {data.get('book_id')})"
            },
            "BookBorrowed": {
                "subject": "📖 Libro prestado",
                "body": f"Libro ID {data.get('book_id')} prestado al usuario {data.get('user_id')}"
            },
            "BookReturned": {
                "subject": "✅ Libro devuelto",
                "body": f"Libro ID {data.get('book_id')} devuelto por usuario {data.get('user_id')}"
            }
        }
        
        if event in email_config:
            config = email_config[event]
            
            try:
                # Encolar tarea asíncrona (NO espera resultado)
                task_result = send_email_notification.delay(
                    to_email="admin@biblioland.com",
                    subject=config["subject"],
                    body=config["body"],
                    event_type=event
                )
                
                print(f"[Flask] → Tarea Celery encolada: {task_result.id} para evento '{event}'")
            except Exception as e:
                print(f"[Flask] ✗ Error encolando tarea: {e}")
                print(f"[Flask] → Verifica que Redis y Celery Worker estén corriendo")
        else:
            print(f"[Flask] Evento '{event}' sin configuración de email")


# Instancia singleton del sistema de eventos
events = DomainEvents()
