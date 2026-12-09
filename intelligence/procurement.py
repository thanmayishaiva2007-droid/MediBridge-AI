def reorder_recommendation(quantity, daily_use, lead_time=7, safety_days=7, review_days=14):
    daily_use = max(float(daily_use), 0)
    reorder_point = daily_use * (int(lead_time) + int(safety_days))
    target_stock = daily_use * (int(lead_time) + int(safety_days) + int(review_days))
    suggested = max(0, round(target_stock - int(quantity)))
    return {
        "reorder_point": round(reorder_point),
        "suggested_quantity": int(suggested),
        "status": "Reorder now" if quantity <= reorder_point else "Sufficient"
    }
