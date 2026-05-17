#!/bin/bash

echo "🔧 Setting up RMG Tracing Platform"
echo "Current directory: $(pwd)"

cd ~/rmg-tracing-platform

# Create requirements.txt for each service
for service in api-gateway order-service inventory-service payment-service shipping-service trace-viewer; do
    echo "Creating requirements for $service..."
    
    # Create service directory if not exists
    mkdir -p services/$service
    
    cat > services/$service/requirements.txt << 'REQ'
fastapi==0.104.1
uvicorn[standard]==0.24.0
httpx==0.25.1
redis==5.0.1
pika==1.3.2
elasticsearch==8.11.0
pydantic==2.5.0
python-multipart==0.0.6
REQ
    
    # Create Dockerfile
    cat > services/$service/Dockerfile << 'DF'
FROM python:3.11-slim
WORKDIR /app
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["python", "app.py"]
DF
    
    # Create minimal app.py if it doesn't exist
    if [ ! -f services/$service/app.py ]; then
        cat > services/$service/app.py << 'APP'
from fastapi import FastAPI
import os

app = FastAPI()

@app.get("/")
async def root():
    return {"service": os.getenv('SERVICE_NAME', 'unknown'), "status": "running"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv('PORT', 8000)))
APP
    fi
done

# Create shared directory
mkdir -p services/shared

# Create trace_base.py
cat > services/shared/trace_base.py << 'TRACE'
import redis
import pika
from elasticsearch import Elasticsearch
import json
import time
import uuid
from datetime import datetime

class TraceBase:
    def __init__(self, service_name, config):
        self.service_name = service_name
        self.redis = redis.Redis(
            host=config.get('REDIS_HOST', 'localhost'),
            decode_responses=True
        )
        self.es = Elasticsearch([f"http://{config.get('ES_HOST', 'localhost')}:9200"])
        
    def generate_trace_id(self):
        return f"trace_{uuid.uuid4().hex[:16]}"
    
    def get_timestamp(self):
        return datetime.utcnow().isoformat()
    
    def _log_event(self, data):
        try:
            self.es.index(index='transaction_traces', body=data)
        except Exception as e:
            print(f"Log error: {e}")
TRACE

echo "✅ Setup complete!"
echo ""
echo "Services created:"
ls -la services/
echo ""
echo "Now run: ./scripts/deploy.sh"
