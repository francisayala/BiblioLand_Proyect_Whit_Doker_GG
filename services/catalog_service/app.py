# services/catalog_service/app.py
"""
Microservicio de catálogo de libros
Usa Redis para cache de lecturas frecuentes (CQRS)
"""
from flask import Flask, request, jsonify
from flask_caching import Cache
import psycopg2
from psycopg2.pool import SimpleConnectionPool

app = Flask(__name__)
app.config["CACHE_TYPE"] = "redis"
app.config["CACHE_REDIS_URL"] = "redis://localhost:6379/0"
cache = Cache(app)

# PostgreSQL con connection pooling
db_pool = SimpleConnectionPool(
    minconn=1, maxconn=20,
    host="localhost", database="biblioland", 
    user="bibliouser", password="password"
)

@app.route('/books/', methods=['GET'])
@cache.cached(timeout=60, query_string=True)  # Cache de 60s
def list_books():
    """
    Lectura optimizada con cache (CQRS - Read Model)
    """
    conn = db_pool.getconn()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, title, author, available, borrower_id
            FROM books
            ORDER BY title
        """)
        books = cursor.fetchall()
        return jsonify([{
            'id': b[0], 'title': b[1], 'author': b[2],
            'available': b[3], 'borrower_id': b[4]
        } for b in books]), 200
    finally:
        db_pool.putconn(conn)

@app.route('/books/add', methods=['POST'])
def add_book():
    """
    Escritura directa a PostgreSQL (CQRS - Write Model)
    Invalida cache y publica evento
    """
    data = request.json
    conn = db_pool.getconn()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO books (title, author, available) VALUES (%s, %s, TRUE) RETURNING id",
            (data['title'], data['author'])
        )
        book_id = cursor.fetchone()[0]
        conn.commit()
        
        # Invalidar cache
        cache.delete_memoized(list_books)
        
        # Publicar evento asíncrono
        publish_event('BookCreated', {'book_id': book_id, 'title': data['title']})
        
        return jsonify({'id': book_id}), 201
    finally:
        db_pool.putconn(conn)

def publish_event(event_name, data):
    """Publica evento a RabbitMQ para procesamiento asíncrono"""
    import pika
    connection = pika.BlockingConnection(pika.ConnectionParameters('localhost'))
    channel = connection.channel()
    channel.exchange_declare(exchange='biblioland_events', exchange_type='fanout')
    
    import json
    message = json.dumps({'event': event_name, 'data': data})
    channel.basic_publish(exchange='biblioland_events', routing_key='', body=message)
    connection.close()

if __name__ == '__main__':
    app.run(port=5002)
