import os
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configure Google AI
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Use a more stable model identifier
MODEL_NAME = "gemini-1.5-flash-latest"
try:
    model = genai.GenerativeModel(MODEL_NAME)
except Exception as e:
    print(f"FAILED TO INITIALIZE MODEL: {e}")
    model = None

import random
from datetime import datetime, timedelta

# Mock Global State for Settings
system_settings = {
    "sensitivity": 75,
    "notifications": True,
    "theme": "light",
    "voice_alerts": True
}

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    if username == "admin" and password == "password":
        return jsonify({"success": True, "message": "Login successful"})
    return jsonify({"success": False, "message": "Invalid credentials"}), 401

@app.route('/api/status')
def get_status():
    return jsonify({
        "status": "Warning",
        "suspicious_activity": 2,
        "critical_alerts": 1,
        "uptime": "14d 6h 22m",
        "cpu_load": "12%"
    })

@app.route('/api/alerts')
def get_alerts():
    alerts = [
        {"id": 1, "message": "Unauthorized access detected at Gate 3", "level": "critical", "time": "10:45 AM", "category": "Intrusion", "status": "active"},
        {"id": 2, "message": "Suspicious movement in Lobby Camera 2", "level": "warning", "time": "11:02 AM", "category": "Motion", "status": "active"},
        {"id": 3, "message": "Fire alarm triggered in Kitchen", "level": "critical", "time": "11:15 AM", "category": "Fire", "status": "active"},
        {"id": 4, "message": "Server room temperature high", "level": "warning", "time": "11:30 AM", "category": "Environment", "status": "resolved"}
    ]
    return jsonify(alerts)

@app.route('/api/cameras')
def get_cameras():
    cameras = [
        {"id": 1, "name": "Main Entrance", "status": "active", "last_event": "2m ago"},
        {"id": 2, "name": "Lobby", "status": "active", "last_event": "Now"},
        {"id": 3, "name": "Server Room", "status": "inactive", "last_event": "1h ago"},
        {"id": 4, "name": "Parking Lot", "status": "active", "last_event": "5m ago"}
    ]
    return jsonify(cameras)

@app.route('/api/sensors')
def get_sensors():
    return jsonify([
        {"id": "S1", "name": "Entrance Motion", "status": "active", "value": "No Motion"},
        {"id": "S2", "name": "Lobby Door", "status": "active", "value": "Locked"},
        {"id": "S3", "name": "Kitchen Smoke", "status": "warning", "value": "High Temp"},
        {"id": "S4", "name": "Back Exit", "status": "inactive", "value": "Offline"}
    ])

@app.route('/api/analytics')
def get_analytics():
    return jsonify({
        "trends": [12, 19, 3, 5, 2, 3, 15],
        "categories": {"Intrusion": 40, "Motion": 30, "Fire": 10, "Other": 20}
    })

@app.route('/api/events')
def get_events():
    events = [
        "User 'admin' logged in",
        "Camera 1 PTZ initialized",
        "Syncing with remote backup...",
        "Sensor S3 threshold adjusted"
    ]
    return jsonify([{"time": datetime.now().strftime("%H:%M:%S"), "event": random.choice(events)} for _ in range(5)])

@app.route('/api/settings', methods=['GET', 'POST'])
def settings():
    global system_settings
    if request.method == 'POST':
        system_settings.update(request.json)
        return jsonify({"success": True})
    return jsonify(system_settings)

@app.route('/api/reports/list')
def list_reports():
    return jsonify([
        {"id": "R1", "date": "2026-03-16", "name": "Daily Incidence Summary", "type": "PDF"},
        {"id": "R2", "date": "2026-03-15", "name": "Weekly Audit Trail", "type": "CSV"}
    ])

@app.route('/analyze_threat', methods=['POST'])
def analyze_threat():
    global model
    if not model:
        # Try to re-initialize if it failed earlier
        try:
            model = genai.GenerativeModel(MODEL_NAME)
        except:
            return jsonify({"error": "AI Model not initialized. Please check API Key and model availability."}), 500

    data = request.json
    threat_description = data.get('description', 'No description provided.')
    prompt = f"Analyze the following security threat in a hospitality venue and provide a concise risk assessment and recommended action: {threat_description}"
    try:
        response = model.generate_content(prompt)
        return jsonify({"analysis": response.text})
    except Exception as e:
        error_msg = str(e)
        if "404" in error_msg or "not found" in error_msg.lower():
            return jsonify({"error": f"Model '{MODEL_NAME}' not found. Please verify availability in your region or update the model ID in app.py."}), 404
        return jsonify({"error": f"AI Analysis failed: {error_msg}"}), 500

if __name__ == '__main__':
    app.run(debug=True)
