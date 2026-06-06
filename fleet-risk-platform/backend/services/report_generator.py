from services.ai_engine import DriverAI

from services.ai_engine import DriverAI

class ReportGenerator:
    @staticmethod
    def generate_report(current_trip, history):
        """
        Agentic Forensic Logic: 
        Compares the crash data to the driver's unique historical baseline.
        """
        profile = DriverAI.get_driver_profile(history)
        z_score = DriverAI.calculate_z_score(current_trip.risk_score, profile)
        
        # Determine if this behavior is 'Normal' for THIS specific driver
        if z_score > 2.0:
            analysis = (f"CRITICAL ANOMALY: This incident is highly irregular. "
                        f"The driver's risk was {round(z_score, 1)} standard deviations "
                        f"above their personal normal. Suggests sudden fatigue or distraction.")
        elif z_score < -1.0:
             analysis = ("INCONSISTENCY: The recorded risk was lower than the driver's "
                         "usual baseline. External mechanical failure should be investigated.")
        else:
            analysis = ("BEHAVIORAL CONSISTENCY: The driver was operating within their "
                        "normal risk parameters. This incident likely involves external road factors.")

        return {
            "commentary": analysis,
            "deviation_index": f"{round(z_score, 2)} σ (Sigma)",
            "baseline": f"{round(profile['mean'], 2)}%"
        }