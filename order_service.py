from flask import Flask, jsonify, request
import mysql.connector
import requests
import os
import uuid

app = Flask(__name__)

db_config = {
    'host': os.getenv('DB_HOST', 'mysql'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', 'rootpassword'),
    'database': os.getenv('DB_NAME', 'ecommerce_microservices')
}

USER_SERVICE_URL = os.getenv('USER_SERVICE_URL', 'http://user-service:5000')
PRODUCT_SERVICE_URL = os.getenv('PRODUCT_SERVICE_URL', 'http://product-service:5001')

def get_db_connection():
    return mysql.connector.connect(**db_config)

@app.route('/orders', methods=['GET'])
def get_orders():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM orders')
    orders = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(orders)

@app.route('/orders', methods=['POST'])
def create_order():
    data = request.get_json()
    order_id = str(uuid.uuid4())
    
    # Проверка существования пользователя
    user_response = requests.get(f'{USER_SERVICE_URL}/users/{data["user_id"]}')
    if user_response.status_code != 200:
        return jsonify({'error': 'User not found'}), 400
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Создание заказа
        cursor.execute(
            'INSERT INTO orders (order_id, user_id, total_amount, shipping_address, payment_method) VALUES (%s, %s, %s, %s, %s)',
            (order_id, data['user_id'], data['total_amount'], data['shipping_address'], data['payment_method'])
        )
        
        # Добавление позиций заказа
        for item in data['items']:
            item_id = str(uuid.uuid4())
            cursor.execute(
                'INSERT INTO order_items (order_item_id, order_id, product_id, quantity, unit_price, subtotal) VALUES (%s, %s, %s, %s, %s, %s)',
                (item_id, order_id, item['product_id'], item['quantity'], item['unit_price'], item['subtotal'])
            )
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({'message': 'Order created successfully', 'order_id': order_id}), 201
        
    except Exception as e:
        conn.rollback()
        cursor.close()
        conn.close()
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'service': 'order-service'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002, debug=True)
