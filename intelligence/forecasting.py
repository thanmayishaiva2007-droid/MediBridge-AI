from datetime import date

def forecast_stock(quantity, daily_use):
    daily_use = max(float(daily_use), 0.01)
    days_left = float(quantity) / daily_use
    if days_left <= 3:
        risk = "Critical"
    elif days_left <= 7:
        risk = "High"
    elif days_left <= 14:
        risk = "Moderate"
    else:
        risk = "Stable"
    return {
        "days_left": round(days_left, 1),
        "estimated_stockout": (date.today()).fromordinal(date.today().toordinal() + int(days_left)).isoformat(),
        "risk": risk
    }

def demand_projection(daily_use, days=30, growth=0.0):
    return round(float(daily_use) * int(days) * (1 + float(growth)), 1)
