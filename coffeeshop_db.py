import os
import psycopg2

def connect_db():
    conn = psycopg2.connect(
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT")
    )
    return conn


def create_orders_table():
    with connect_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id SERIAL PRIMARY KEY,
                user_id BIGINT NOT NULL,
                name VARCHAR(200) NOT NULL,
                address VARCHAR(200) NOT NULL,
                phone VARCHAR(20) NOT NULL,
                items TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """)


def save_order(user_id, name, address, phone, items):
    with connect_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
            INSERT INTO orders (user_id, name, address, phone, items)
            VALUES (%s, %s, %s, %s, %s)
            """, (user_id, name, address, phone, items))


def get_orders_by_user(user_id):
    with connect_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
            SELECT id, name, address, phone, items, created_at
            FROM orders
            WHERE user_id = %s
            ORDER BY created_at DESC
            """, (user_id,))
            return cursor.fetchall()


def create_feedback_table():
    with connect_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS feedbacks (
                id SERIAL PRIMARY KEY,
                user_id BIGINT NOT NULL,
                username VARCHAR(100),
                message TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """)


def save_feedback(user_id, username, message):
    with connect_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
            INSERT INTO feedbacks (user_id, username, message)
            VALUES (%s, %s, %s)
            """, (user_id, username, message))