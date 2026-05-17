cat > app.py << 'EOF'
from fastapi import FastAPI, Request
from pydantic import BaseModel
import os
import time
import random
import uuid
import redis
import pika
import json

app = FastAPI(title="Order Service")

redis_client = redis.Redis(host=os.getenv('REDIS_HOST', 'redis'), decode_responses=True)

class OrderCreate(BaseModel):
    product_id: str
    quantity: int
    customer_id: str
    amount: float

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

@app.post("/orders")
async def create_order(order: OrderCreate, request: Request):
    trace_id = request.headers.get('X-Trace-ID', f"trace_{uuid.uuid4().hex[:16]}")
    order_id = f"ORD-{int(time.time())}-{random.randint(1000, 9999)}"
    
    if order.quantity <= 0:
        raise HTTPException(400, "Invalid quantity")
    
    order_data = {
        'order_id': order_id,
        'product_id': order.product_id,
        'quantity': order.quantity,
        'customer_id': order.customer_id,
        'amount': order.amount,
        'status': 'created',
        'trace_id': trace_id
    }
    
    redis_client.hset(f"order:{order_id}", mapping=order_data)
    
    publish_to_rabbitmq('order_created_queue', {
        'order_id': order_id,
        'product_id': order.product_id,
        'quantity': order.quantity,
        'customer_id': order.customer_id,
        'amount': order.amount,
        'trace_id': trace_id
    })
    
    return {'order_id': order_id, 'status': 'created'}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
EOF

echo "✅ Order Service updated"
