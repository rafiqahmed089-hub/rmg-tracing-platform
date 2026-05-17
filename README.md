# Navigate to your project
cd ~/rmg-tracing-platform

# Create comprehensive .gitignore
cat > .gitignore << 'EOF'
# Docker volumes and data
volumes/
elasticsearch-data/
redis-data/
rabbitmq-data/
*.log

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/
.venv
*.egg-info/
dist/
build/

# IDE files
.vscode/
.idea/
*.swp
*.swo
*~
.DS_Store
Thumbs.db

# Sensitive files
.env
*.key
*.pem
*.crt
*.p12
secrets/
credentials/

# Temporary files
*.tmp
*.bak
*.backup
*.old

# Logs
logs/
*.log
npm-debug.log*

# OS files
.directory
*.orig

# Docker
docker-compose.override.yml

# Swap file
/swapfile

# VirtualBox shared folders
sf_*/
EOF

# Create professional README.md
cat > README.md << 'EOF'
# 🚀 RMG Microservice Transaction Tracing Platform

[![Docker](https://img.shields.io/badge/Docker-20.10+-blue.svg)](https://docker.com)
[![Python](https://img.shields.io/badge/Python-3.11-green.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-teal.svg)](https://fastapi.tiangolo.com)
[![ElasticSearch](https://img.shields.io/badge/ElasticSearch-8.11-red.svg)](https://elastic.co)
[![Redis](https://img.shields.io/badge/Redis-7.2-red.svg)](https://redis.io)
[![RabbitMQ](https://img.shields.io/badge/RabbitMQ-3.12-orange.svg)](https://rabbitmq.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 📊 Overview

A **production-grade distributed tracing platform** for RMG (Ready-Made Garments) enterprise microservices with **real-time code-level visibility**. This platform enables complete transaction tracking across 5+ microservices, reducing debugging time from 30 minutes to under 5 minutes.

## ✨ Key Features

### 🔍 Distributed Tracing
- **Single trace_id** propagates across all microservices
- Complete transaction journey visualization
- Real-time WebSocket monitoring

### 💻 Code-Level Observability
- **Line-by-line execution** capture
- Exact error line identification
- Variable state inspection at each step

### 📊 Message Tracking
- RabbitMQ queue hop tracking
- Message publishing/consuming timing
- Dead letter queue monitoring

### 🎯 Real-Time Monitoring
- Live WebSocket dashboard
- Service health status
- Performance metrics

### 📈 Historical Analysis
- ElasticSearch storage with 30-day retention
- Kibana dashboards for log analysis
- Trace export functionality

## 🏗️ Architecture
┌─────────────────────────────────────────────────────────────┐
│ Client Request │
└─────────────────────┬───────────────────────────────────────┘
▼
┌─────────────────────────────────────────────────────────────┐
│ API Gateway (Port 8000) │
│ - Request routing │
│ - Trace ID generation │
│ - Swagger documentation │
└─────────────────────┬───────────────────────────────────────┘
▼
┌─────────────────────────────────────────────────────────────┐
│ Order Service (Port 8001) │
│ - Order creation & validation │
│ - Redis state storage │
└─────────────────────┬───────────────────────────────────────┘
▼
┌─────────────────────────────────────────────────────────────┐
│ RabbitMQ (Port 5672, 15672) │
│ - order_created_queue │
│ - inventory_reserved_queue │
│ - payment_completed_queue │
└─────────────────────┬───────────────────────────────────────┘
▼
┌─────────────────────────────────────────────────────────────┐
│ Inventory Service (Port 8002) │
│ - Stock verification │
│ - Inventory reservation │
└─────────────────────┬───────────────────────────────────────┘
▼
┌─────────────────────────────────────────────────────────────┐
│ Payment Service (Port 8003) │
│ - Payment processing │
│ - Fraud detection │
└─────────────────────┬───────────────────────────────────────┘
▼
┌─────────────────────────────────────────────────────────────┐
│ Shipping Service (Port 8004) │
│ - Shipment creation │
│ - Tracking number generation │
└─────────────────────────────────────────────────────────────┘

Supporting Services
┌──────────────┬──────────────┬──────────────┬──────────────┐
│ Elasticsearch│ Redis │ Kibana │ Trace Viewer │
│ Port 9200 │ Port 6379 │ Port 5601 │ Port 8080 │
│ Trace Storage│ Real-time │ Visualization│ Web Dashboard│
│ │ State │ │ │
└──────────────┴──────────────┴──────────────┴──────────────┘

