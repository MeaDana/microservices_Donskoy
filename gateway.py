from flask import Flask, jsonify, request
import requests
import os

app = Flask(__name__)

USER_SERVICE_URL = os.getenv('USER_SERVICE_URL', 'http://user-service:5000')
PRODUCT_SERVICE_URL = os.getenv('PRODUCT_SERVICE_URL', 'http://product-service:5001')
ORDER_SERVICE_URL = os.getenv('ORDER_SERVICE_URL', 'http://order-service:5002')

@app.route('/users', methods=['GET', 'POST'])
def users_proxy():
    if request.method == 'GET':
        response = requests.get(f'{USER_SERVICE_URL}/users')
    else:
        response = requests.post(f'{USER_SERVICE_URL}/users', json=request.get_json())
    return jsonify(response.json()), response.status_code

@app.route('/users/<user_id>', methods=['GET'])
def user_proxy(user_id):
    response = requests.get(f'{USER_SERVICE_URL}/users/{user_id}')
    return jsonify(response.json()), response.status_code

@app.route('/products', methods=['GET', 'POST'])
def products_proxy():
    if request.method == 'GET':
        response = requests.get(f'{PRODUCT_SERVICE_URL}/products')
    else:
        response = requests.post(f'{PRODUCT_SERVICE_URL}/products', json=request.get_json())
    return jsonify(response.json()), response.status_code

@app.route('/products/<product_id>', methods=['GET'])
def product_proxy(product_id):
    response = requests.get(f'{PRODUCT_SERVICE_URL}/products/{product_id}')
    return jsonify(response.json()), response.status_code

@app.route('/orders', methods=['GET', 'POST'])
def orders_proxy():
    if request.method == 'GET':
        response = requests.get(f'{ORDER_SERVICE_URL}/orders')
    else:
        response = requests.post(f'{ORDER_SERVICE_URL}/orders', json=request.get_json())
    return jsonify(response.json()), response.status_code

@app.route('/health', methods=['GET'])
def health_check():
    services = {
        'user-service': USER_SERVICE_URL,
        'product-service': PRODUCT_SERVICE_URL,
        'order-service': ORDER_SERVICE_URL
    }
    
    status = {}
    for service, url in services.items():
        try:
            response = requests.get(f'{url}/health', timeout=5)
            status[service] = 'healthy' if response.status_code == 200 else 'unhealthy'
        except:
            status[service] = 'unreachable'
    
    return jsonify({
        'status': 'healthy',
        'services': status
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)
