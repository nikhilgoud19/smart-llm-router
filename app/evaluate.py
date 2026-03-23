import pandas as pd
from app.orchestrator import handle_query


def run_evaluation(csv_path="data/eval_queries.csv"):
    df = pd.read_csv(csv_path)

    results = []

    for _, row in df.iterrows():
        query = row["query"]
        expected_route = row["expected_route"]

        output = handle_query(query)

        predicted_route = output["final_route"]
        correct = predicted_route == expected_route

        results.append({
            "query": query,
            "expected_route": expected_route,
            "predicted_route": predicted_route,
            "correct": correct,
            "confidence": output["confidence"],
            "confidence_label": output["confidence_label"],
            "latency_seconds": output["latency_seconds"],
            "estimated_cost_usd": output["estimated_cost_usd"],
            "reason": output["reason"]
        })
    results_df = pd.DataFrame(results)
    return results_df


def summarize_results(results_df):
    accuracy = results_df["correct"].mean()
    avg_confidence = results_df["confidence"].mean()
    avg_latency = results_df["latency_seconds"].mean()
    avg_cost = results_df["estimated_cost_usd"].mean()

    system_1_rate = (results_df["predicted_route"] == "system_1").mean()
    system_2_rate = (results_df["predicted_route"] == "system_2").mean()

    print("===== Evaluation Summary =====")
    print(f"Accuracy: {accuracy:.2%}")
    print(f"Average Confidence: {avg_confidence:.4f}")
    print(f"Average Latency: {avg_latency:.4f} seconds")
    print(f"Average Estimated Cost: ${avg_cost:.4f}")
    print(f"Predicted system_1 rate: {system_1_rate:.2%}")
    print(f"Predicted system_2 rate: {system_2_rate:.2%}")

    return {
        "accuracy": accuracy,
        "avg_confidence": avg_confidence,
        "avg_latency": avg_latency,
        "avg_cost": avg_cost,
        "system_1_rate": system_1_rate,
        "system_2_rate": system_2_rate
    }


def show_failures(results_df):
    failures = results_df[results_df["correct"] == False]

    if failures.empty:
        print("No failures found.")
    else:
        print("===== Routing Failures =====")
        print(failures[[
            "query",
            "expected_route",
            "predicted_route",
            "confidence",
            "confidence_label",
            "reason"
        ]].to_string(index=False))