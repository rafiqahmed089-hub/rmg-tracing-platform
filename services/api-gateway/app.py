cat > app.py << 'EOF'
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx
import os
import uuid

app = FastAPI(title="RMG API Gateway")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class OrderRequest(BaseModel):
    product_id: str
    quantity: int
    customer_id: str
    amount: float

ORDER_SERVICE_URL = os.getenv('ORDER_SERVICE_URL', 'http://order-service:8001')

@app.get("/")
async def root():
    return {"service": "api-gateway", "status": "running"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/api/v1/orders")
async def create_order(order: OrderRequest):
    trace_id = f"trace_{uuid.uuid4().hex[:16]}"
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{ORDER_SERVICE_URL}/orders",
            json=order.dict(),
            headers={"X-Trace-ID": trace_id}
        )
        order_data = response.json()
    
    return {
        'trace_id': trace_id,
        'order_id': order_data['order_id'],
        'status': 'pending'
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
EOF

echo "✅ API Gateway updated"
