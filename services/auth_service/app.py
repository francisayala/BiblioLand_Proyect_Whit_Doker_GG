# services/auth_service/app.py
"""
Microservicio de autenticación aislado
Escala independientemente según carga de logins
"""
from flask import Flask, request, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import jwt
from datetime import datetime, timedelta

app = Flask(__name__)
app.config["SECRET_KEY"] = "auth-secret-key"
limiter = Limiter(app, key_func=get_remote_address)

@app.route('/auth/login', methods=['POST'])
@limiter.limit("10 per minute")
def login():
    """Login con JWT en lugar de sesiones"""
    username = request.json.get('username')
    password = request.json.get('password')
    
    # Validar credenciales (simplificado)
    user = validate_user(username, password)
    if not user:
        return jsonify({"error": "Invalid credentials"}), 401
    
    # Generar JWT (stateless, escala mejor que sessions)
    token = jwt.encode({
        'user_id': user.id,
        'role': user.role,
        'exp': datetime.utcnow() + timedelta(hours=1)
    }, app.config["SECRET_KEY"], algorithm='HS256')
    
    return jsonify({"token": token, "user": user.to_dict()}), 200

@app.route('/auth/verify', methods=['POST'])
def verify_token():
    """Gateway llama esto para verificar tokens"""
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    try:
        payload = jwt.decode(token, app.config["SECRET_KEY"], algorithms=['HS256'])
        return jsonify(payload), 200
    except jwt.ExpiredSignatureError:
        return jsonify({"error": "Token expired"}), 401
    except jwt.InvalidTokenError:
        return jsonify({"error": "Invalid token"}), 401

if __name__ == '__main__':
    app.run(port=5001)  # Puerto dedicado
