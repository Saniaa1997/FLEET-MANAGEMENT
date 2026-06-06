from sklearn.ensemble import RandomForestClassifier
import numpy as np

class InsuranceAI: # <--- Ensure this name matches perfectly
    def __init__(self):
        # Training data: [Hours, Events, Speed] -> 0: External, 1: Fatigue, 2: Aggression
        self.X_train = np.array([
            [1, 0, 30], [2, 1, 40],   # Case 0
            [9, 2, 50], [11, 1, 60],  # Case 1
            [1, 15, 90], [2, 20, 110] # Case 2
        ])
        self.y_train = np.array([0, 0, 1, 1, 2, 2])
        self.model = RandomForestClassifier(n_estimators=10)
        self.model.fit(self.X_train, self.y_train)

    def analyze_accident_context(self, hours, events, speed):
        # Convert inputs to float/int to avoid errors
        prediction = self.model.predict([[float(hours), int(events), float(speed)]])[0]
        confidence = np.max(self.model.predict_proba([[float(hours), int(events), float(speed)]]))
        
        verdicts = {
            0: "External Factor (Insurance Pays)",
            1: "Driver Fatigue (Negligence Found)",
            2: "Reckless Behavior (Claim Denied)"
        }
        return verdicts[prediction], round(float(confidence) * 100, 2)