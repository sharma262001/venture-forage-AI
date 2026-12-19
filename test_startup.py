
import json
from agents.manager import analyze_startup

startup_idea = {
    "startup_name": "EduTech AI",
    "problem": "Students struggle to find personalized learning resources.",
    "target_customer": "College students in India",
    "value_proposition": "AI-powered personalized learning platform",
    "business_model": "Monthly subscription",

    "market_size_usd": 500000000,
    "competitors": ["Coursera", "Udemy"],

    "cash_on_hand_usd": 100000,
    "burn_rate_usd": 10000,
    "total_funding_usd": 150000,
    "annual_revenue_usd": 60000,
    "customer_acquisition_cost_usd": 20,
    "customer_lifetime_value_usd": 100,

    "acquisition_channel": "Instagram and Google Ads",
    "technology_stack": "Python, React, PostgreSQL",
    "funding_stage": "Pre-seed",
    "technical_risks": "Data privacy and AI recommendation quality"
}

result = analyze_startup(startup_idea)

print("\n========== VENTURE FORAGE AI ==========")
print(json.dumps(result, indent=4))
print("\n========== ANALYSIS COMPLETED ==========")
