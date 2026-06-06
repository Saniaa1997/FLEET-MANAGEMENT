from flask import Blueprint, jsonify, request
from services.risk_engine import RiskEngine
from services.trip_tracker import TripTracker

driver_bp = Blueprint('driver', __name__)
tracker = TripTracker()

@driver_bp.route('/api/start_trip', methods=['POST'])
def start():
    start_time = tracker.start()
    return jsonify({"status": "Trip Started", "time": start_time})

@driver_bp.route('/api/accident', methods=['POST'])
def accident():
    sim_hours = tracker.get_simulated_hours()
    # Logic to fetch harsh events would go here (or from global state)
    events = request.json.get('events', 0) 
    
    score = RiskEngine.calculate_current_risk(sim_hours, events)
    verdict = RiskEngine.get_insurance_verdict(score)
    
    return jsonify({
        "verdict": verdict,
        "risk_score": score,
        "sim_hours": round(sim_hours, 2)
    })