from crew import ChurnCrew


user_data = {
    "UserID": "C145",
    "LoginFrequency": 1,
    "EngagementScore": 4,
    "SupportTickets": 3,
    "PaymentDelay": 5,
    "MonthlySpend": 120,
    "PlanType": "basic",
    "AccountAgeDays": 60
}

crew = ChurnCrew()
result = crew.run(user_data)

print("\n📧 Result:", result)
