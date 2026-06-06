import numpy as np

class DriverAI:
    @staticmethod
    def get_driver_profile(history_records):
        if not history_records or len(history_records) < 2:
            return {"mean": 15.0, "std": 10.0, "status": "learning"}
        
        scores = [r.risk_score for r in history_records if r.risk_score > 0]
        return {
            "mean": np.mean(scores),
            "std": np.std(scores) + 1.0, 
            "status": "established"
        }

    @staticmethod
    def calculate_z_score(current_score, profile):
        # This is the math that makes it 'Agentic' instead of 'If-Else'
        return (current_score - profile['mean']) / profile['std']