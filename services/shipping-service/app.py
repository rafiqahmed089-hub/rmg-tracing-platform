cat > app.py << 'EOF'
from fastapi import FastAPI
import os
import redis
import pika
import json
import threading
import random

app = FastAPI(title="Shipping Service")

redis_client = redis.Redis(host=os.getenv('REDIS_HOST', 'redis'), decode_responses=True)

def process_shipment(msg):
    shipment_id = f"SHIP-{random.randint(10000, 99999)}"
    carrier = random.choice(['FedEx', 'UPS', 'DHL'])
    tracking = f"TRK{random.randint(100000000, 999999999)}"
    
    redis_client.hset(f"shipment:{shipment_id}", mapping={
        'shipment_id': shipment_id,
        'order_id': msg['order_id'],
        'carrier': carrier,
        'tracking_number': tracking
    })
    
    redis_client.hset(f"order:{msg['order_id']}", 'status', 'shipped')
    print(f"✅ Order {msg['order_id']} completed! Trace: {msg['trace_id']}")
    return True

def consume():
    credentials = pika.PlainCredentials('rmg_user', 'rmg_password')
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=os.getenv('RABBITMQ_HOST', 'rabbitmq'), credentials=credentials)
    )
    channel = connection.channel()
    channel.queue_declare(queue='payment_completed_queue', durable=True)
    
    def callback(ch, method, properties, body):
        process_shipment(json.loads(body))
        ch.basic_ack(delivery_tag=method.delivery_tag)
    
    channel.basic_consume(queue='payment_completed_queue', on_message_callback=callback)
    channel.start_consuming()

if __name__ == "__main__":
    import uvicorn
    threading.Thread(target=consume, daemon=True).start()
    uvicorn.run(app, host="0.0.0.0", port=8004)
EOF

echo "✅ Shipping Service updated"
