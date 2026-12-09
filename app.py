from flask import Flask, render_template, jsonify, request, redirect, url_for, flash
from database import get_db, init_db
from seed_data import seed
from intelligence.forecasting import forecast_stock, demand_projection
from intelligence.expiry_engine import expiry_status
from intelligence.redistribution import build_transfer_proposals
from intelligence.procurement import reorder_recommendation
from intelligence.decision_engine import generate_decisions
from config import SECRET_KEY

app = Flask(__name__)
app.secret_key = SECRET_KEY

def inventory_records():
    with get_db() as db:
        rows = db.execute("""
            SELECT i.*, f.name AS facility, f.city, m.name AS medicine, m.category
            FROM inventory i
            JOIN facilities f ON f.id=i.facility_id
            JOIN medicines m ON m.id=i.medicine_id
            ORDER BY m.name, f.name
        """).fetchall()
    records = []
    for row in rows:
        item = dict(row)
        item.update(forecast_stock(item["quantity"], item["daily_use"]))
        records.append(item)
    return records

def build_context():
    records = inventory_records()
    expiries, procurement = [], []
    for item in records:
        exp = expiry_status(item["expiry_date"], item["quantity"], item["daily_use"])
        expiries.append({**item, **exp})
        proc = reorder_recommendation(item["quantity"], item["daily_use"])
        procurement.append({**item, **proc})
    transfers = build_transfer_proposals(records)
    stockouts = [r for r in records if r["risk"] != "Stable"]
    decisions = generate_decisions(stockouts, expiries, transfers, procurement)
    return records, expiries, procurement, transfers, decisions

@app.route("/")
def dashboard():
    records, expiries, procurement, transfers, decisions = build_context()
    with get_db() as db:
        hospitals = db.execute("SELECT COUNT(*) FROM facilities").fetchone()[0]
    critical = sum(1 for r in records if r["risk"] == "Critical")
    total_units = sum(r["quantity"] for r in records)
    risk_count = sum(1 for r in records if r["risk"] in ("Critical", "High"))
    expiry_count = sum(1 for r in expiries if r["status"] in ("Urgent", "Watch"))
    return render_template("dashboard.html", active="dashboard", records=records,
        hospitals=hospitals, total_units=total_units, critical=critical,
        risk_count=risk_count, expiry_count=expiry_count, transfers=transfers[:4],
        decisions=decisions[:5])

@app.route("/inventory")
def inventory():
    records, *_ = build_context()
    query = request.args.get("q", "").strip().lower()
    facility = request.args.get("facility", "")
    if query:
        records = [r for r in records if query in r["medicine"].lower() or query in r["facility"].lower()]
    if facility:
        records = [r for r in records if r["facility"] == facility]
    with get_db() as db:
        facilities = [r["name"] for r in db.execute("SELECT name FROM facilities ORDER BY name")]
    return render_template("inventory.html", active="inventory", records=records, facilities=facilities, query=query, selected=facility)

@app.route("/predictions")
def predictions():
    records, *_ = build_context()
    growth = float(request.args.get("growth", 0)) / 100
    days = int(request.args.get("days", 30))
    projections = [{**r, "projected_demand": demand_projection(r["daily_use"], days, growth)} for r in records]
    return render_template("predictions.html", active="predictions", records=projections, growth=int(growth*100), days=days)

@app.route("/expiry")
def expiry():
    _, expiries, *_ = build_context()
    return render_template("expiry.html", active="expiry", records=expiries)

@app.route("/redistribution")
def redistribution():
    *_, transfers, _decisions = build_context()
    return render_template("redistribution.html", active="redistribution", transfers=transfers)

@app.route("/approve-transfer/<int:index>", methods=["POST"])
def approve_transfer(index):
    *_, transfers, _decisions = build_context()
    if index < 0 or index >= len(transfers):
        flash("That proposal is no longer available.", "error")
        return redirect(url_for("redistribution"))
    item = transfers[index]
    with get_db() as db:
        db.execute("""INSERT INTO transfers(medicine,source,destination,quantity,reason,status)
                      VALUES(?,?,?,?,?,'Pending approval')""",
                   (item["medicine"], item["source"], item["destination"], item["quantity"], item["reason"]))
    flash("Transfer proposal saved for authorized review.", "success")
    return redirect(url_for("redistribution"))

@app.route("/procurement")
def procurement():
    _, _, records, *_ = build_context()
    return render_template("procurement.html", active="procurement", records=records)

@app.route("/decisions")
def decisions_page():
    *_, decisions = build_context()
    return render_template("decision_center.html", active="decisions", decisions=decisions)

@app.route("/api/simulate", methods=["POST"])
def simulate():
    payload = request.get_json(silent=True) or {}
    growth = max(-50, min(300, float(payload.get("growth", 40)))) / 100
    days = max(1, min(90, int(payload.get("days", 30))))
    records = inventory_records()
    output = []
    for row in records:
        projected = demand_projection(row["daily_use"], days, growth)
        days_left = row["quantity"] / max(row["daily_use"] * (1 + growth), 0.01)
        output.append({
            "facility": row["facility"], "medicine": row["medicine"],
            "projected_demand": projected, "days_left": round(days_left, 1),
            "risk": "Critical" if days_left <= 3 else "High" if days_left <= 7 else "Moderate" if days_left <= 14 else "Stable"
        })
    return jsonify({"growth": growth*100, "days": days, "results": output})

@app.route("/health")
def health():
    return jsonify({"status": "ok", "application": "MediBridge AI"})

if __name__ == "__main__":
    seed()
    app.run(debug=True)
