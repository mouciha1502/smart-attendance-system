from flask import Flask, request, jsonify,render_template
from datetime import datetime, date
import math


app = Flask(__name__)
COLLEGE_LAT = 11.012345
COLLEGE_LON = 76.987654
RADIUS = 200

attendance = {
    "date": date.today(),
    "in_time": None,
    "out_time": None
    
}
def calculate_distance(lat1, lon1, lat2, lon2):
    R = 6371000
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = math.sin(dphi/2)**2 + \
        math.cos(phi1) * math.cos(phi2) * math.sin(dlambda/2)**2

    return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))


@app.route("/")
def index():
    return render_template("index.html")
def home():
    return "Attendance Server Running"

@app.route("/mark_in", methods=["GET", "POST"])

def mark_in():
    if attendance["in_time"] is not None:
        return jsonify({"status": "Already IN"})

    attendance["in_time"] = datetime.now()
    return jsonify({
        "status": "IN marked",
        "time": attendance["in_time"].strftime("%I:%M %p")
    })

@app.route("/mark_out", methods=["GET", "POST"])

def mark_out():
    if attendance["in_time"] is None:
        return jsonify({"status": "Please mark IN first"})

    if attendance["out_time"] is not None:
        return jsonify({"status": "Already OUT"})

    attendance["out_time"] = datetime.now()

    duration = attendance["out_time"] - attendance["in_time"]
    hours = duration.seconds // 3600
    minutes = (duration.seconds % 3600) // 60

    return jsonify({
        "status": "OUT marked",
        "time": attendance["out_time"].strftime("%I:%M %p"),
        "worked": f"{hours}h {minutes}m"
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
