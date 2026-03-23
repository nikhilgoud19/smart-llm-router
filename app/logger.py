import json
import os
from datetime import datetime

LOG_DIR="logs"
LOG_FILE = os.path.join(LOG_DIR,"router_logs.jsonl")

def ensure_log_dir():
    os.makedirs(LOG_DIR,exist_ok=True)

def log_request(record:dict):
    ensure_log_dir()

    if "timestamp" not in record:
        record["timestamp"]=datetime.utcnow().isoformat()

    with open(LOG_FILE,"a",encoding="utf-8") as f:
        f.write(json.dumps(record,ensure_ascii=False)+"\n")
