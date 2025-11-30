from flask import Flask, render_template, request, jsonify
import json

from tools.predictor import ChurnPredictor
from tools.mailer import MailerTool

app = Flask(__name__)
app.secret_key = "replace-this-with-random"

predictor = ChurnPredictor()
mailer = MailerTool()

DEFAULTS = {
    "UserID": "C145",
    "LoginFrequency": "1",
    "EngagementScore": "4",
    "SupportTickets": "3",
    "PaymentDelay": "5",
    "MonthlySpend": "120",
    "PlanType": "basic",
    "AccountAgeDays": "60",
    "manager_email": ""
}

def _build_user_data(payload):
    return {
        "UserID": payload.get("UserID"),
        "LoginFrequency": int(payload.get("LoginFrequency") or 0),
        "EngagementScore": int(payload.get("EngagementScore") or 0),
        "SupportTickets": int(payload.get("SupportTickets") or 0),
        "PaymentDelay": int(payload.get("PaymentDelay") or 0),
        "MonthlySpend": float(payload.get("MonthlySpend") or 0),
        "PlanType": payload.get("PlanType"),
        "AccountAgeDays": int(payload.get("AccountAgeDays") or 0)
    }

def _decision_and_mail(user_data, manager_override=None):
    raw = predictor.predict(user_data)
    try:
        parsed = json.loads(raw) if isinstance(raw, str) else raw
    except Exception:
        parsed = {"decision": str(raw)}

    decision_text = parsed.get("decision") if isinstance(parsed, dict) else str(parsed)
    if isinstance(decision_text, str) and "Likely" in decision_text:
        subject = f"[Churn Alert] {user_data.get('UserID')}"
        body = f"User {user_data.get('UserID')} is predicted to be CHURNING.\n\n{json.dumps(user_data, indent=2)}\n\nReason: {parsed.get('reason','')}"
    else:
        subject = f"[Safe] {user_data.get('UserID')}"
        body = f"User {user_data.get('UserID')} is predicted SAFE.\n\n{json.dumps(user_data, indent=2)}\n\nNote: {parsed.get('reason','')}"
    try:
        mail_status = mailer.send_mail(subject, body, to_email=manager_override)
    except Exception as e:
        mail_status = f"Failed to send mail: {e}"
    return parsed, mail_status

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", form=DEFAULTS.copy())

@app.route("/api/predict", methods=["POST"])
def api_predict():
    payload = request.get_json() or {}
    user_payload = _build_user_data(payload)
    manager = payload.get("manager_email") or None
    try:
        parsed, mail_status = _decision_and_mail(user_payload, manager_override=manager)
        return jsonify({"result": parsed, "mail_status": mail_status})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)