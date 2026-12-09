from datetime import date

def expiry_status(expiry_date, quantity, daily_use):
    expiry = date.fromisoformat(expiry_date)
    days_to_expiry = (expiry - date.today()).days
    expected_use = max(float(daily_use), 0) * max(days_to_expiry, 0)
    potential_waste = max(0, int(quantity - expected_use))
    if days_to_expiry < 0:
        status = "Expired"
    elif days_to_expiry <= 30:
        status = "Urgent"
    elif days_to_expiry <= 90:
        status = "Watch"
    else:
        status = "Safe"
    return {
        "days_to_expiry": days_to_expiry,
        "status": status,
        "potential_waste": potential_waste
    }
