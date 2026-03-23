from fastapi import FastAPI
from pydantic import BaseModel

from app.orchestrator import handle_query

app=FastAPI(title="Smart LLM Router")

class QueryRequest(BaseModel):
    query: str

@app.get("/")
def home():
    return{
        "status":"ok",
        "message": "Smart LLM Router API is running"
    }

@app.post("/route")
def route_query_api(request: QueryRequest):
    result=handle_query(request.query)
    return result