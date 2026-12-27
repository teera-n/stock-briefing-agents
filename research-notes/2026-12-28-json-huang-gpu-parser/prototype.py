def json_huang_simulation(payloads, batch_size=4):
    results = []
    for i in range(0, len(payloads), batch_size):
        batch = payloads[i:i+batch_size]
        batch_res = []
        for item in batch:
            is_regular = item.count('{') == item.count('}') and item.count('[') == item.count(']')
            divergence_score = 0.1 if is_regular else 0.8
            throughput = 100.0 if is_regular else 35.5
            batch_res.append({
                "payload": item,
                "regular": is_regular,
                "divergence_score": divergence_score,
                "throughput_gbps": throughput
            })
        results.append(batch_res)
    return results

def evaluate_json_pipeline(payloads):
    simulations = json_huang_simulation(payloads)
    total_payloads = sum([len(b) for b in simulations])
    avg_throughput = sum([item["throughput_gbps"] for b in simulations for item in b]) / total_payloads if total_payloads > 0 else 0.0
    return {
        "total_processed": total_payloads,
        "average_throughput_gbps": avg_throughput,
        "status": "optimal"
    }
