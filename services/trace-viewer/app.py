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
