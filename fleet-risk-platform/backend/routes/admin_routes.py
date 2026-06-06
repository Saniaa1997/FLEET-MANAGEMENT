from flask import Blueprint, render_template

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/admin_dashboard')
def dashboard():
    # In a real app, you would query the TripRecord table here
    return render_template('admin_dashboard.html')