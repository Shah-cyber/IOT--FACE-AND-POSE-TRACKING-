from flask import Flask, request, jsonify, render_template, send_from_directory
# from flask_cors import CORS # Removed to fix dependency error
import subprocess
import os
import sys
import signal
import json
from datetime import datetime

# Import Firebase storage module
try:
    from firebase_storage import load_history, save_history, init_firebase
    FIREBASE_STORAGE_AVAILABLE = True
except ImportError:
    FIREBASE_STORAGE_AVAILABLE = False
    print("⚠️ firebase_storage.py not found. Using basic JSON storage.")
    # Fallback functions
    HISTORY_FILE = "history.json"
    def load_history():
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []
    def save_history(entry):
        history = load_history()
        history.insert(0, entry)
        with open(HISTORY_FILE, 'w') as f:
            json.dump(history, f, indent=2)

app = Flask(__name__)

# Enable CORS manually
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

# Global variable to track the running process
current_process = None
TARGET_PYTHON_FILE = "05_posture_validator_ai.py"

# Initialize Firebase if available
if FIREBASE_STORAGE_AVAILABLE:
    init_firebase()

@app.route('/history', methods=['GET'])
def get_history():
    return jsonify(load_history()), 200

import threading
import time

# Global variables for duplicate prevention
last_logged_workout = {}  # Stores the last workout details
last_log_time = 0  # Timestamp of last log
log_lock = threading.Lock()  # Thread lock for concurrent requests

@app.route('/log_session', methods=['POST'])
def log_session():
    global last_logged_workout, last_log_time
    
    data = request.json or {}
    entry = {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "exercise": data.get("exercise", "Unknown"),
        "sets": data.get("sets", 0),
        "reps_per_set": data.get("reps", 0),
        "total_reps": data.get("total_reps", 0),
        "avg_hr": data.get("avg_hr", 0),
        "avg_spo2": data.get("avg_spo2", 0)
    }
    
    # Use thread lock to prevent race conditions
    with log_lock:
        current_time = time.time()
        
        # Create a unique signature for this workout
        workout_signature = {
            "exercise": entry["exercise"],
            "sets": entry["sets"],
            "reps_per_set": entry["reps_per_set"],
            "total_reps": entry["total_reps"]
        }
        
        # Check if this is a duplicate request
        # (same workout within 10 seconds)
        time_since_last = current_time - last_log_time
        is_duplicate = (
            workout_signature == last_logged_workout and
            time_since_last < 10
        )
        
        if is_duplicate:
            print(f"⚠️ Duplicate blocked! Same workout within {time_since_last:.1f}s")
            print(f"   Exercise: {entry['exercise']}, Sets: {entry['sets']}, Reps: {entry['total_reps']}")
            return jsonify({"status": "duplicate_blocked"}), 200
        
        # Save the workout
        save_history(entry)
        
        # Update the cache
        last_logged_workout = workout_signature
        last_log_time = current_time
        
        print(f"✅ Workout logged: {entry['exercise']} - {entry['sets']}x{entry['reps_per_set']} = {entry['total_reps']} total reps")
        
    return jsonify({"status": "saved"}), 200


@app.route('/start_session', methods=['POST'])
def start_session():
    global current_process
    
    data = request.json or {}
    exercise = data.get('exercise', 'bicep_curl')
    reps = str(data.get('reps', 10))
    sets = str(data.get('sets', 1))
    
    # Stop existing process if running
    if current_process and current_process.poll() is None:
        try:
            current_process.terminate()
            current_process.wait(timeout=2)
        except:
            current_process.kill()
    
    try:
        # Build command: python 05_posture_validator_ai.py --exercise X --reps Y --sets Z
        cmd = [
            "venv_312\\Scripts\\python.exe", 
            TARGET_PYTHON_FILE,
            "--exercise", exercise,
            "--reps", reps,
            "--sets", sets
        ]
        
        # Determine Python path - fallback to system python if venv not found
        if not os.path.exists(cmd[0]):
             cmd[0] = sys.executable

        print(f"Starting: {' '.join(cmd)}")
        current_process = subprocess.Popen(cmd)
        
        return jsonify({"status": "success", "message": "Session started"}), 200
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/stop_session', methods=['POST'])
def stop_session():
    global current_process
    if current_process and current_process.poll() is None:
        current_process.terminate()
        return jsonify({"status": "success", "message": "Session stopped"}), 200
    return jsonify({"status": "success", "message": "No active session"}), 200

@app.route('/')
def index():
    return jsonify({"status": "ready", "message": "Python Controller Online"}), 200

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory('static', filename)

@app.route('/api/firebase_config', methods=['GET'])
def get_firebase_config():
    """Return Firebase config for web client (public keys only)."""
    try:
        # Real Firebase web config from Firebase Console
        web_config = {
            "apiKey": "AIzaSyAnCJPBCCo0JwEcZWJIQURKvwWgq8HrK5E",
            "authDomain": "ai-poseture-validator.firebaseapp.com",
            "projectId": "ai-poseture-validator",
            "storageBucket": "ai-poseture-validator.firebasestorage.app",
            "messagingSenderId": "33238641684",
            "appId": "1:33238641684:web:f78d99a6a675ba131ecb01",
            "measurementId": "G-H1ZYJ7RWY2"
        }
        return jsonify(web_config), 200
    except Exception as e:
        print(f"Error loading Firebase config: {e}")
        return jsonify({"error": "Firebase config not available"}), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Return aggregated statistics."""
    history = load_history()
    
    total_workouts = len(history)
    total_reps = sum(h.get('total_reps', 0) for h in history)
    avg_hr_values = [h.get('avg_hr', 0) for h in history if h.get('avg_hr', 0) > 0]
    avg_hr = round(sum(avg_hr_values) / len(avg_hr_values)) if avg_hr_values else 0
    
    stats = {
        "total_workouts": total_workouts,
        "total_reps": total_reps,
        "avg_hr": avg_hr,
        "latest_exercise": history[0].get('exercise', 'Unknown') if history else 'None'
    }
    return jsonify(stats), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
