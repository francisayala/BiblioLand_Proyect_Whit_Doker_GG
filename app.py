# app.py
import os, secrets
from flask import Flask, render_template
from database import db

# Importa extensiones de seguridad
from security.extensions import login_manager, csrf, limiter, bcrypt  # NUEVO

# Inyección (Ports + Adapters + Policies)
from services.adapters.sqlalchemy_repos import SA_BookRepo, SA_UserRepo, SA_LoanRepo
from services.policies.loan_policy import BookAvailabilityPolicy, OneActiveLoanPerUserPolicy
from services.facade import LibraryFacade

# Observer
from services.events import events, EmailNotifier

def create_app():
    app = Flask(__name__, instance_relative_config=True)
    os.makedirs(app.instance_path, exist_ok=True)

    # Config
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(app.instance_path, "biblio.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)  # Aumentado a 32 bytes
    
    # NUEVO: Configuración de seguridad
    app.config["SESSION_COOKIE_SECURE"] = False  # True en producción con HTTPS
    app.config["SESSION_COOKIE_HTTPONLY"] = True  # Previene acceso desde JavaScript
    app.config["SESSION_COOKIE_SAMESITE"] = 'Lax'  # Protección CSRF adicional
    app.config["PERMANENT_SESSION_LIFETIME"] = 1800  # 30 minutos de sesión
    app.config["WTF_CSRF_TIME_LIMIT"] = None  # Sin expiración de tokens CSRF (ajustar según necesidad)

    # Inicializa extensiones
    db.init_app(app)
    login_manager.init_app(app)  
    csrf.init_app(app)  
    limiter.init_app(app)  
    bcrypt.init_app(app)  

    # Construcción de dependencias (DIP + OCP)
    books = SA_BookRepo()
    users = SA_UserRepo()
    loans = SA_LoanRepo()
    policies = [BookAvailabilityPolicy(loans), OneActiveLoanPerUserPolicy(loans)]
    facade = LibraryFacade(books, users, loans, policies)
    app.config["FACADE"] = facade

    # Suscripción de observers (una sola vez)
    events.subscribe("BookCreated", EmailNotifier())
    events.subscribe("BookBorrowed", EmailNotifier())
    events.subscribe("BookReturned", EmailNotifier())

    # Tablas - CRÍTICO: Importar modelos EN ORDEN antes de create_all()
    with app.app_context():
        # PASO 1: Importar User primero (tabla padre, sin FK a otras tablas)
        from models.user import User
        
        # PASO 2: Importar Book (tiene FK a users)
        from models.book import Book
        
        # PASO 3: Importar Loan (tiene FK a books y users)
        from models.loan import Loan
        
        # PASO 4: Importar AdminUser (independiente)
        from models.admin_user import AdminUser
        
        # AHORA SÍ: Crear todas las tablas con las FK resueltas
        db.create_all()
        
        # Crear admin por defecto si no existe
        if not AdminUser.query.filter_by(username='admin').first():
            admin = AdminUser(username='admin', email='admin@biblioland.local', role='admin')
            admin.set_password('Admin123!')
            db.session.add(admin)
            db.session.commit()
            print("✓ Usuario admin creado: admin / Admin123!")
    # Rutas
    @app.route("/")
    def index():
        return render_template("index.html")

    # Blueprints
    from routes.auth_routes import auth_bp  # NUEVO
    from routes.book_routes import book_bp
    from routes.user_routes import user_bp
    
    app.register_blueprint(auth_bp, url_prefix="/auth")  # NUEVO
    app.register_blueprint(book_bp, url_prefix="/books")
    app.register_blueprint(user_bp, url_prefix="/users")

    return app

app = create_app()

from workers.celery_app import celery_app

def init_celery(app, celery):
    """
    Integra Celery con contexto de Flask
    Permite que tareas accedan a app.config y db
    """
    celery.conf.update(app.config)
    
    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)
    
    celery.Task = ContextTask
    return celery

# Inicializa Celery
celery = init_celery(app, celery_app)

print("[Flask] ✓ Celery integrado con Flask context")
