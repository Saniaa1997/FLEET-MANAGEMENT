import math

class RiskEngine:
    @staticmethod
    def calculate_current_risk(sim_hours, harsh_events):
        # 1. Fatigue Growth (Exponential)
        fatigue_score = math.pow(sim_hours, 1.8) 
        
        # 2. Pattern Analysis (High penalty for sudden brake/accel)
        # Each event now adds a massive 15% to the risk probability
        pattern_score = harsh_events * 15 
        
        total = fatigue_score + pattern_score
        return min(round(total, 2), 100.0)

    @staticmethod
    def get_insurance_verdict(score):
        if score >= 90: return "CRITICAL: Gross Negligence"
        if score >= 60: return "HIGH RISK: Fatigue Pattern Confirmed"
        if score >= 30: return "CAUTION: Unstable Driving"
        return "SAFE: Standard Incident"