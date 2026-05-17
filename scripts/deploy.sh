#!/bin/bash

set -e

echo "🚀 Deploying RMG Tracing Platform"
cd ~/rmg-tracing-platform

# Create docker-compose.yml if not exists
if [ ! -f docker-compose.yml ]; then
    echo "Creating docker-compose.yml..."
    cat > docker-compose.yml << 'DCOMPOSE'
version: '3.8'

networks:
  rmg-network:
    driver: bridge

services:
  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:8.11.0
    container_name: rmg-elasticsearch
    environment:
      - discovery.type=single-node
      - xpack.security.enabled=false
      - "ES_JAVA_OPTS=-Xms256m -Xmx512m"
    ports:
      - "9200:9200"
    volumes:
      - elasticsearch-data:/usr/share/elasticsearch/data
    networks:
      - rmg-network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:9200"]
      interval: 30s
      timeout: 10s
      retries: 5

  kibana:
    image: docker.elastic.co/kibana/kibana:8.11.0
    container_name: rmg-kibana
    environment:
      - ELASTICSEARCH_HOSTS=http://elasticsearch:9200
    ports:
      - "5601:5601"
    networks:
      - rmg-network
    depends_on:
      elasticsearch:
        condition: service_healthy

  redis:
    image: redis:7.2-alpine
    container_name: rmg-redis
    command: redis-server --appendonly yes
    ports:
      - "6379:6379"
    volumes:
      - redis-data:/data
    networks:
      - rmg-network
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  rabbitmq:
    image: rabbitmq:3.12-management-alpine
    container_name: rmg-rabbitmq
    environment:
      - RABBITMQ_DEFAULT_USER=rmg_user
      - RABBITMQ_DEFAULT_PASS=rmg_password
    ports:
      - "5672:5672"
      - "15672:15672"
    volumes:
      - rabbitmq-data:/var/lib/rabbitmq
    networks:
      - rmg-network
    healthcheck:
      test: ["CMD", "rabbitmq-diagnostics", "ping"]
      interval: 30s
      timeout: 10s
      retries: 5

  api-gateway:
    build: ./services/api-gateway
    container_name: rmg-api-gateway
    environment:
      - REDIS_HOST=redis
      - ES_HOST=elasticsearch
      - RABBITMQ_HOST=rabbitmq
      - SERVICE_NAME=api-gateway
      - PORT=8000
    ports:
      - "8000:8000"
    networks:
      - rmg-network
    depends_on:
      - redis
      - rabbitmq
      - elasticsearch
    volumes:
      - ./services/shared:/shared

  order-service:
    build: ./services/order-service
    container_name: rmg-order-service
    environment:
      - REDIS_HOST=redis
      - ES_HOST=elasticsearch
      - RABBITMQ_HOST=rabbitmq
      - SERVICE_NAME=order-service
      - PORT=8001
    ports:
      - "8001:8001"
    networks:
      - rmg-network
    depends_on:
      - redis
      - rabbitmq
      - elasticsearch
    volumes:
      - ./services/shared:/shared

  inventory-service:
    build: ./services/inventory-service
    container_name: rmg-inventory-service
    environment:
      - REDIS_HOST=redis
      - ES_HOST=elasticsearch
      - RABBITMQ_HOST=rabbitmq
      - SERVICE_NAME=inventory-service
      - PORT=8002
    ports:
      - "8002:8002"
    networks:
      - rmg-network
    depends_on:
      - redis
      - rabbitmq
      - elasticsearch
    volumes:
      - ./services/shared:/shared

  payment-service:
    build: ./services/payment-service
    container_name: rmg-payment-service
    environment:
      - REDIS_HOST=redis
      - ES_HOST=elasticsearch
      - RABBITMQ_HOST=rabbitmq
      - SERVICE_NAME=payment-service
      - PORT=8003
    ports:
      - "8003:8003"
    networks:
      - rmg-network
    depends_on:
      - redis
      - rabbitmq
      - elasticsearch
    volumes:
      - ./services/shared:/shared

  shipping-service:
    build: ./services/shipping-service
    container_name: rmg-shipping-service
    environment:
      - REDIS_HOST=redis
      - ES_HOST=elasticsearch
      - RABBITMQ_HOST=rabbitmq
      - SERVICE_NAME=shipping-service
      - PORT=8004
    ports:
      - "8004:8004"
    networks:
      - rmg-network
    depends_on:
      - redis
      - rabbitmq
      - elasticsearch
    volumes:
      - ./services/shared:/shared

  trace-viewer:
    build: ./services/trace-viewer
    container_name: rmg-trace-viewer
    environment:
      - REDIS_HOST=redis
      - ES_HOST=elasticsearch
      - RABBITMQ_HOST=rabbitmq
      - SERVICE_NAME=trace-viewer
      - PORT=8080
    ports:
      - "8080:8080"
    networks:
      - rmg-network
    depends_on:
      - redis
      - elasticsearch
    volumes:
      - ./services/trace-viewer/static:/app/static
      - ./services/shared:/shared

volumes:
  elasticsearch-data:
  redis-data:
  rabbitmq-data:
DCOMPOSE
fi

# Stop existing containers
echo "Stopping existing containers..."
docker-compose down -v 2>/dev/null || true

# Build and start
echo "Building services (this may take 5-10 minutes)..."
docker-compose build --no-cache

echo "Starting services..."
docker-compose up -d

# Wait for services
echo "Waiting for services to be ready (60 seconds)..."
sleep 60

# Show status
echo ""
echo "Service Status:"
docker-compose ps

VM_IP=$(hostname -I | awk '{print $1}')

echo ""
echo "✅ Deployment complete!"
echo "=========================================="
echo "📊 Access Points:"
echo "   - API Gateway: http://$VM_IP:8000"
echo "   - Trace Viewer: http://$VM_IP:8080"
echo "   - Kibana: http://$VM_IP:5601"
echo "   - RabbitMQ: http://$VM_IP:15672 (user: rmg_user, pass: rmg_password)"
echo ""
echo "🔍 Test with: ./scripts/test.sh"
echo "📝 View logs: docker-compose logs -f"
echo "=========================================="
