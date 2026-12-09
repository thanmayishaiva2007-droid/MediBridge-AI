def generate_decisions(stockouts, expiries, transfers, procurement):
    decisions = []
    for item in stockouts:
        if item["risk"] in ("Critical", "High"):
            decisions.append({
                "level": "critical" if item["risk"] == "Critical" else "warning",
                "title": f'{item["medicine"]} shortage risk at {item["facility"]}',
                "detail": f'Estimated stockout in {item["days_left"]} days. Review nearby stock and initiate an approved transfer or urgent procurement.',
                "action": "Review shortage"
            })
    for item in expiries:
        if item["status"] in ("Urgent", "Watch") and item["potential_waste"] > 0:
            decisions.append({
                "level": "warning",
                "title": f'{item["medicine"]} batch nearing expiry',
                "detail": f'{item["facility"]} has {item["quantity"]} units in batch {item["batch"]}; estimated potential waste is {item["potential_waste"]} units.',
                "action": "Review batch"
            })
    for item in transfers:
        decisions.append({
            "level": "success",
            "title": f'Transfer proposal: {item["medicine"]}',
            "detail": f'{item["quantity"]} units from {item["source"]} to {item["destination"]}. {item["reason"]}',
            "action": "Review proposal"
        })
    for item in procurement:
        if item["suggested_quantity"] > 0:
            decisions.append({
                "level": "info",
                "title": f'Procurement planning: {item["medicine"]} at {item["facility"]}',
                "detail": f'Consider purchasing {item["suggested_quantity"]} units based on demand, lead time and safety stock.',
                "action": "Review purchase"
            })
    return decisions
