Here is a **perfect, clean, professional README** for your churn-prediction CrewAI + Gemini + Flask + Render project.
Just copy–paste it directly into **README.md** in your GitHub repo.

---

#  AI-Powered User Churn Prediction System

### CrewAI Agents • Gemini LLM • Flask API • Render Deployment

This project is a **production-ready churn prediction system** that uses **CrewAI agents**, **Google Gemini LLM**, and a **Flask API** to automatically determine whether a user is at risk of churn and send **intelligent email alerts** to management.
It is fully modular and deployed on **Render Cloud** using **Gunicorn**.

---

##  Features

* 🔍 **AI-based churn prediction** using Google Gemini LLM
* 🤖 **CrewAI multi-agent pipeline** (prediction agent + notification agent)
* 📧 **Automated email alert system**

  * Sends “⚠️ Likely to Churn” alerts
  * Sends “✅ User Stable” reassurance emails
*  **Flask web API** for triggering predictions
*  **Deployed on Render** using Gunicorn (`Procfile`)
*  **Clean modular architecture** (predictor, mailer, agents, config)

---

##  Tech Stack

**Backend:** Python, Flask
**AI/ML:** CrewAI, Google Gemini (GenerativeAI), JSON-based inference
**Deployment:** Render Cloud, Gunicorn
**Other:** SMTP Email Automation, Environment Variables (.env)

---

##  Project Structure

```
churn/
│── config/
│   ├── settings.py
│── tools/
│   ├── predictor.py
│   ├── mailer.py
│── templates/
│   ├── index.html
│── crew.py
│── main.py
│── web.py
│── requirements.txt
│── Procfile
│── .env (not uploaded)
```

---

##  How It Works

### 1. User Behavior Data is given to the system:

```json
{
  "UserID": "C145",
  "LoginFrequency": 1,
  "EngagementScore": 4,
  "SupportTickets": 3,
  "PaymentDelay": 5,
  "MonthlySpend": 120,
  "PlanType": "basic",
  "AccountAgeDays": 60
}
```

### 2. CrewAI Agent → sends data to Gemini

Gemini returns:

```json
{
  "decision": "Likely to churn",
  "reason": "Low engagement + support tickets + delays"
}
```

### 3. Notification agent sends email:

*  If “Likely to churn” → alert manager
*  If “Not likely to churn” → stable user notification

---

##  Live Deployment

You can run the API using:

```
https://<your-render-url>/
```

---

##  Run Locally

### Install dependencies

```
pip install -r requirements.txt
```

### Start the server

```
python web.py
```

---

##  Environment Variables

Create a `.env` file:

```
GEMINI_API_KEY=your_api_key_here
EMAIL_APP_PASSWORD=your_email_app_password
```

---

## Author

**Aditya Yadav**
AI/ML • Flask • CrewAI • Automation Engineer
GitHub: [https://github.com/adityayadav19](https://github.com/adityayadav19)

---
