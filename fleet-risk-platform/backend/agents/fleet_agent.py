from services.ai_engine import DriverAI

from services.ai_engine import DriverAI

class OvershiftAgent:
    def orchestrate(self, current_risk, driver_history, hours):
        profile = DriverAI.get_driver_profile(driver_history)
        z_score = DriverAI.calculate_z_score(current_risk, profile)
        
        # The Agent 'Reasons' based on the Z-Score (Anomaly)
        if z_score > 2.5:
            return {
                "intervention": True,
                "action": "AUTONOMOUS_WARNING",
                "log": f"Agent detected extreme behavior shift ({round(z_score, 1)}σ). Suggesting immediate rest stop."
            }
        
        if hours > 10:
            return {
                "intervention": True,
                "action": "SHIFT_TERMINATED",
                "log": "Agentic override: Driver has exceeded safe operating hours for this session."
            }

        return {"intervention": False, "action": "MONITORING", "log": "System Nominal"}