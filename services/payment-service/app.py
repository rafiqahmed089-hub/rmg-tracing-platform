cat > app.py << 'EOF'
from fastapi import FastAPI
import os
import redis
import pika
import json
import threading
import time
import random

app = FastAPI(title="Payment Service")

redis_client = redis.Redis(host=os.getenv('REDIS_HOST', 'redis'), decode_responses=True)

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

def process_payment(msg):
    payment_id = f"PAY-{int(time.time())}-{random.randint(1000, 9999)}"
    time.sleep(0.5)
    
    redis_client.set(f"payment:{payment_id}", 'completed')
    
    publish_to_rabbitmq('payment_completed_queue', {
        'order_id': msg['order_id'],
        'product_id': msg['product_id'],
        'quantity': msg['quantity'],
        'customer_id': msg['customer_id'],
        'payment_id': payment_id,
        'trace_id': msg['trace_id']
    })
    return True

def consume():
    credentials = pika.PlainCredentials('rmg_user', 'rmg_password')
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=os.getenv('RABBITMQ_HOST', 'rabbitmq'), credentials=credentials)
    )
    channel = connection.channel()
    channel.queue_declare(queue='inventory_reserved_queue', durable=True)
    
    def callback(ch, method, properties, body):
        process_payment(json.loads(body))
        ch.basic_ack(delivery_tag=method.delivery_tag)
    
    channel.basic_consume(queue='inventory_reserved_queue', on_message_callback=callback)
    channel.start_consuming()

if __name__ == "__main__":
    import uvicorn
    threading.Thread(target=consume, daemon=True).start()
    uvicorn.run(app, host="0.0.0.0", port=8003)
EOF

echo "✅ Payment Service updated"
