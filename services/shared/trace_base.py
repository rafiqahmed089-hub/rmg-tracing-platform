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
