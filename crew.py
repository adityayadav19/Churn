from crewai import Agent, Task, Crew
from tools.predictor import ChurnPredictor
from tools.mailer import MailerTool

class ChurnCrew:
    def __init__(self):
        self.predictor = ChurnPredictor()
        self.mailer = MailerTool()

        # Agent 1 → Churn analysis
        self.analysis_agent = Agent(
            role="Churn Prediction Analyst",
            goal="Determine churn risk from user behavioral data.",
            backstory="Expert in ML-based user retention analysis.",
            llm=None  # We'll bypass default LLM (we use Gemini manually)
        )

        # Agent 2 → Notification routing
        self.notification_agent = Agent(
            role="Notification Agent",
            goal="Send correct mail based on churn result.",
            backstory="Handles decision routing.",
            llm=None
        )

    def run(self, user_data):
        # === Task 1: Predict churn ===
        prediction = self.predictor.predict(user_data)

        print("\n🔍 Prediction Output:")
        print(prediction)

        # === Interpret JSON response ===
        decision = "Likely to churn" if "Likely" in prediction else "Not likely to churn"

        # === Task 2: Email logic ===
        if decision == "Likely to churn":
            subject = f"⚠️ User at Risk of Churn"
            body = f"User data:\n{user_data}\n\nPrediction:\n{prediction}"
        else:
            subject = f"✅ User Stable"
            body = f"User data:\n{user_data}\n\nPrediction:\n{prediction}"

        # Send mail
        return self.mailer.send_mail(subject, body)
