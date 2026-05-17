cat > app.py << 'EOF'
from fastapi import FastAPI
import os
import redis
import pika
import json
import threading

app = FastAPI(title="Inventory Service")

redis_client = redis.Redis(host=os.getenv('REDIS_HOST', 'redis'), decode_responses=True)

inventory_data = {'PROD-001': 100, 'PROD-002': 50, 'PROD-003': 25, 'PROD-004': 10, 'PROD-005': 0}
for pid, qty in inventory_data.items():
    redis_client.set(f"inventory:{pid}", qty)

def publish_to_rabbitmq(queue, message):
    try:
        credentials = pika.PlainCredentials('rmg_user', 'rmg_password')
        connection = pika.BlockingConnection(
            pika.ConnectionParameters(host=os.getenv('RABBITMQ_HOST', 'rabbitmq'), credentials=credentials)
        )
        channel = connection.channel()
        channel.queue_declare(queue=queue, durable=True)
        channel.basic_publish(exchange='', routing_key=queue, body=json.dumps(message))
        connection.close()
        return True
    except Exception as e:
        print(f"RabbitMQ error: {e}")
        return False

def process_order(msg):
    product_id = msg['product_id']
    quantity = msg['quantity']
    current = redis_client.get(f"inventory:{product_id}")
    
    if not current or int(current) < quantity:
        print(f"Insufficient inventory for {product_id}")
        return False
    
    new_qty = int(current) - quantity
    redis_client.set(f"inventory:{product_id}", new_qty)
    
    publish_to_rabbitmq('inventory_reserved_queue', {
        'order_id': msg['order_id'],
        'product_id': product_id,
        'quantity': quantity,
        'customer_id': msg['customer_id'],
        'amount': msg['amount'],
        'trace_id': msg['trace_id']
    })
    return True

def consume():
    credentials = pika.PlainCredentials('rmg_user', 'rmg_password')
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=os.getenv('RABBITMQ_HOST', 'rabbitmq'), credentials=credentials)
    )
    channel = connection.channel()
    channel.queue_declare(queue='order_created_queue', durable=True)
    
    def callback(ch, method, properties, body):
        process_order(json.loads(body))
        ch.basic_ack(delivery_tag=method.delivery_tag)
    
    channel.basic_consume(queue='order_created_queue', on_message_callback=callback)
    channel.start_consuming()

if __name__ == "__main__":
    import uvicorn
    threading.Thread(target=consume, daemon=True).start()
    uvicorn.run(app, host="0.0.0.0", port=8002)
EOF

echo "✅ Inventory Service updated"
