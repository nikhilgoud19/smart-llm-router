import time

from app.router import route_query
from app.systems import system_1_response, system_2_response
from app.logger import log_request


def handle_query(query):
    start_time = time.time()

    routing_result = route_query(query)

    if routing_result["confidence_label"] == "low":
        final_route = "system_2"
    else:
        final_route = routing_result["route"]

    if final_route == "system_1":
        model_result = system_1_response(query)
        estimated_cost = 0.001
    else:
        model_result = system_2_response(query)
        estimated_cost = 0.01

    end_time = time.time()
    latency = end_time - start_time

    result= {
        "query": query,
        "original_route": routing_result["route"],
        "final_route": final_route,
        "reason": routing_result["reason"],
        "confidence": routing_result["confidence"],
        "confidence_label": routing_result["confidence_label"],
        "simple_score": routing_result["simple_score"],
        "complex_score": routing_result["complex_score"],
        "keyword_score": routing_result["keyword_score"],
        "keyword_hits": routing_result["keyword_hits"],
        "latency_seconds": round(latency, 4),
        "estimated_cost_usd": estimated_cost,
        "model_path": model_result["model_path"],
        "response": model_result["response"]
    }

    log_request({
        "query": result["query"],
        "original_route": result["original_route"],
        "final_route": result["final_route"],
        "reason": result["reason"],
        "confidence": result["confidence"],
        "confidence_label": result["confidence_label"],
        "latency_seconds": result["latency_seconds"],
        "estimated_cost_usd": result["estimated_cost_usd"],
        "model_path": result["model_path"],
        "response_preview": result["response"][:200]
    })

    return result