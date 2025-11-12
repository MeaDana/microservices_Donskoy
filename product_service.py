from flask import Flask, jsonify, request
import mysql.connector
import os
import uuid

app = Flask(__name__)

db_config = {
    'host': os.getenv('DB_HOST', 'mysql'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', 'rootpassword'),
    'database': os.getenv('DB_NAME', 'ecommerce_microservices')
}

def get_db_connection():
    return mysql.connector.connect(**db_config)

@app.route('/products', methods=['GET'])
def get_products():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM products')
    products = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(products)

@app.route('/products/<product_id>', methods=['GET'])
def get_product(product_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM products WHERE product_id = %s', (product_id,))
    product = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if product:
        return jsonify(product)
    else:
        return jsonify({'error': 'Product not found'}), 404

@app.route('/products', methods=['POST'])
def create_product():
    data = request.get_json()
    product_id = str(uuid.uuid4())
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        'INSERT INTO products (product_id, name, description, price, stock_quantity, category) VALUES (%s, %s, %s, %s, %s, %s)',
        (product_id, data['name'], data['description'], data['price'], data['stock_quantity'], data['category'])
    )
    conn.commit()
    cursor.close()
    conn.close()
    
    return jsonify({'message': 'Product created successfully', 'product_id': product_id}), 201

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'service': 'product-service'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
