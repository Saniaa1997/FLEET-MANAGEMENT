import os
import datetime
import numpy as np
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

# Import Intelligence Services
from services.risk_engine import RiskEngine
from services.trip_tracker import TripTracker
from services.report_generator import ReportGenerator
from services.ai_engine import DriverAI
from services.insurance_ml import InsuranceAI
from agents.fleet_agent import OvershiftAgent

# --- INITIALIZATION ---
app = Flask(__name__, 
            template_folder='../frontend/templates', 
            static_folder='../frontend/static')

# Configuration
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(BASE_DIR, 'database', 'db.sqlite3')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'hackathon-super-secret-key' 

db = SQLAlchemy(app)
tracker = TripTracker()
ins_ai = InsuranceAI()
agent = OvershiftAgent()

# --- DATABASE MODELS ---
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False)

class TripRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    driver_name = db.Column(db.String(80))
    start_time = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    simulated_hours = db.Column(db.Float, default=0.0)
    harsh_events = db.Column(db.Integer, default=0)
    risk_score = db.Column(db.Float, default=0.0)
    verdict = db.Column(db.String(200))
    commentary = db.Column(db.Text) 
    status = db.Column(db.String(20), default='active')

with app.app_context():
    db.create_all()

# --- CUSTOM FILTERS ---
@app.template_filter('datetimeformat')
def datetimeformat(value, format='%Y-%m-%d %H:%M'):
    if value == 'now':
        return datetime.datetime.now().strftime(format)
    return value

# --- AUTHENTICATION ---
@app.route('/')
def home(): 
    return render_template('login.html')

@app.route('/signup')
def signup_page():
    return render_template('signup.html')

@app.route('/api/signup', methods=['POST'])
def signup_api():
    data = request.json
    if User.query.filter_by(username=data['username']).first():
        return jsonify({"error": "User already exists"}), 400
    new_user = User(username=data['username'], password=data['password'], role=data['role'])
    db.session.add(new_user)
    db.session.commit()
    return jsonify({"status": "Account Created"})

@app.route('/api/login', methods=['POST'])
def login_api():
    data = request.json
    user = User.query.filter_by(username=data['username'], password=data['password']).first()
    if user:
        session['username'] = user.username 
        session['role'] = user.role
        return jsonify({"status": "success", "role": user.role})
    return jsonify({"error": "Invalid username or password"}), 401

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

# --- DASHBOARDS ---
@app.route('/driver_dashboard')
def driver_dashboard():
    if 'username' not in session or session['role'] != 'driver':
        return redirect(url_for('home'))
    return render_template('driver_dashboard.html', username=session['username'])

@app.route('/admin_dashboard')
def admin_dashboard():
    if 'username' not in session:
        return redirect(url_for('home'))
        
    all_trips = TripRecord.query.order_by(TripRecord.id.desc()).all()
    total_drivers = User.query.filter_by(role='driver').count()
    high_risk_count = TripRecord.query.filter(TripRecord.risk_score > 75).count()

    # LOGIC: Check role and return the specific template
    if session['role'] == 'insurance':
        return render_template('insurance_portal.html', 
                               trips=all_trips, 
                               high_risk=high_risk_count)
    
    # Otherwise, return the standard Fleet Manager view
    return render_template('admin_dashboard.html', 
                           trips=all_trips, 
                           total=total_drivers, 
                           high_risk=high_risk_count)
@app.route('/insurance_report')
def insurance_report():
    # STRICT: Redirect Fleet Managers (admin) away from this forensic data
    if 'username' not in session or session['role'] != 'insurance':
        return "Access Denied: Forensic reports are for Insurance Partners only.", 403
        
    trip_id = request.args.get('trip_id')
    trip = TripRecord.query.get(trip_id)
    
    history = TripRecord.query.filter(TripRecord.driver_name == trip.driver_name, TripRecord.id != trip.id).all()
    forensic_analysis = ReportGenerator.generate_report(trip, history)
    
    report_data = {
        "driver_name": trip.driver_name,
        "trip_id": trip.id,
        "verdict": trip.verdict,
        "risk_score": trip.risk_score,
        "sim_hours": trip.simulated_hours,
        "events": trip.harsh_events,
        "commentary": forensic_analysis['commentary'],
        "deviation": forensic_analysis['deviation_index'],
        "time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    }
    return render_template('insurance_report.html', data=report_data)
# --- THE AGENTIC TELEMETRY API ---
@app.route('/api/get_live_risk')
def get_live_risk():
    username = session.get('username')
    active_trip = TripRecord.query.filter_by(driver_name=username, status="active").first()
    
    if not active_trip:
        return jsonify({"current_risk": 0, "agent_decision": "IDLE", "agent_log": "No active session."})

    # 1. Calculate Risk (Rule-Based)
    hours = tracker.get_simulated_hours()
    current_risk = RiskEngine.calculate_current_risk(hours, active_trip.harsh_events)
    
    # 2. Get Driver History for the Agent
    history = TripRecord.query.filter_by(driver_name=username).all()
    
    # 3. Agentic Intervention (Statistical Anomaly Detection)
    decision = agent.orchestrate(current_risk, history, hours)
    
    if decision['intervention']:
        active_trip.commentary = decision['log'] # Agent persists its reason for intervention
        db.session.commit()

    return jsonify({
        "current_risk": current_risk, 
        "hours": round(hours, 2),
        "agent_decision": decision['action'],
        "agent_log": decision['log']
    })

# --- TRIP CONTROLS ---
@app.route('/api/start_trip', methods=['POST'])
def start_trip():
    driver = session.get('username', 'Anonymous') 
    tracker.start()
    # Logic reverted: removed baseline_at_start
    new_trip = TripRecord(driver_name=driver, status="active", harsh_events=0)
    db.session.add(new_trip)
    db.session.commit()
    return jsonify({"status": "Trip Started"})
@app.route('/addon_features')
def addon_features():
    # Security check: Only allow Admins or Insurance partners
    if 'username' not in session or session['role'] not in ['admin', 'insurance']:
        return redirect(url_for('home'))
    
    return render_template('addon_features.html')
@app.route('/api/log_event', methods=['POST'])
def log_event():
    username = session.get('username')
    active_trip = TripRecord.query.filter_by(driver_name=username, status="active").first()
    if active_trip:
        active_trip.harsh_events += 1
        db.session.commit()
        return jsonify({"events": active_trip.harsh_events})
    return jsonify({"error": "No active trip"}), 400

@app.route('/api/stop_trip', methods=['POST'])
def stop_trip():
    username = session.get('username')
    active_trip = TripRecord.query.filter_by(driver_name=username, status="active").first()
    if active_trip:
        active_trip.status = "completed"
        active_trip.simulated_hours = round(tracker.get_simulated_hours(), 2)
        active_trip.risk_score = RiskEngine.calculate_current_risk(active_trip.simulated_hours, active_trip.harsh_events)
        db.session.commit()
        return jsonify({"status": "Trip Completed"})
    return jsonify({"error": "No active trip"}), 400
@app.route('/forensic_intelligence')
def forensic_intelligence():
    if 'username' not in session or session['role'] != 'insurance':
        return redirect(url_for('home'))
        
    trip_id = request.args.get('trip_id')
    trip = TripRecord.query.get(trip_id)
    
    # We pass the same data, but the HTML template will render the "Tech" sections
    history = TripRecord.query.filter(TripRecord.driver_name == trip.driver_name, TripRecord.id != trip.id).all()
    forensic_analysis = ReportGenerator.generate_report(trip, history)
    
    report_data = {
        "driver_name": trip.driver_name,
        "trip_id": trip.id,
        "deviation": forensic_analysis['deviation_index'],
        "commentary": forensic_analysis['commentary'],
        "risk_score": trip.risk_score
    }
    return render_template('forensic_intelligence.html', data=report_data)
@app.route('/api/accident', methods=['POST'])
def trigger_accident():
    username = session.get('username')
    active_trip = TripRecord.query.filter_by(driver_name=username, status="active").first()
    
    if not active_trip: 
        return jsonify({"error": "No active trip"}), 400
    
    sim_hours = tracker.get_simulated_hours()
    current_risk = RiskEngine.calculate_current_risk(sim_hours, active_trip.harsh_events)
    
    # ML Verdict
    verdict, confidence = ins_ai.analyze_accident_context(sim_hours, active_trip.harsh_events, 50)
    
    active_trip.status = "crashed"
    active_trip.risk_score = current_risk
    active_trip.simulated_hours = round(sim_hours, 2)
    active_trip.verdict = f"{verdict} (Confidence: {confidence}%)"
    db.session.commit()
    
    return jsonify({"status": "Emergency metadata transmitted"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)