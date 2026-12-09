from intelligence.forecasting import forecast_stock

def build_transfer_proposals(records):
    """Explainable demo matching with a 7-day donor safety-stock buffer."""
    proposals = []
    grouped = {}
    for row in records:
        grouped.setdefault(row["medicine"], []).append(row)

    for medicine, rows in grouped.items():
        donors, recipients = [], []
        for row in rows:
            forecast = forecast_stock(row["quantity"], row["daily_use"])
            safety = int(round(row["daily_use"] * 7))
            transferable = max(0, int(row["quantity"]) - safety)
            if transferable > 0 and forecast["days_left"] > 7:
                donors.append({**row, "transferable": transferable})
            if forecast["days_left"] <= 7:
                target_stock = int(round(row["daily_use"] * 14))
                need = max(0, target_stock - int(row["quantity"]))
                if need:
                    recipients.append({**row, "need": need, "days_left": forecast["days_left"]})

        donors.sort(key=lambda item: item["transferable"], reverse=True)
        recipients.sort(key=lambda item: item["days_left"])
        for recipient in recipients:
            remaining = recipient["need"]
            for donor in donors:
                if remaining <= 0:
                    break
                if donor["facility"] == recipient["facility"]:
                    continue
                quantity = min(remaining, donor["transferable"])
                if quantity <= 0:
                    continue
                proposals.append({
                    "medicine": medicine,
                    "source": donor["facility"],
                    "destination": recipient["facility"],
                    "quantity": quantity,
                    "reason": (
                        f'{recipient["facility"]} has approximately {recipient["days_left"]:.1f} '
                        f'days of stock. {donor["facility"]} can share this quantity while '
                        f'retaining its 7-day safety buffer.'
                    )
                })
                donor["transferable"] -= quantity
                remaining -= quantity
    return proposals
