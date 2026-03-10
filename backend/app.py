from flask import Flask, jsonify, send_from_directory
from flask import render_template
import csv
import os

print("App file loaded")
app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
csv_path = os.path.join(BASE_DIR, "outputs", "violations.csv")
snapshot_dir = os.path.join(BASE_DIR, "outputs", "snapshots")

@app.route("/")
def dashboard():
    return render_template("dashboard.html")

@app.route("/violations")
def get_violations():
    violations = []

    if os.path.exists(csv_path):
        with open(csv_path, newline='') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                violations.append(row)

    return jsonify(violations)


@app.route("/snapshot/<filename>")
def get_snapshot(filename):
    return send_from_directory(snapshot_dir, filename)

@app.route("/violation/<filename>")
def violation_details(filename):

    violation_data = None

    if os.path.exists(csv_path):
        with open(csv_path, newline='') as csvfile:
            reader = csv.DictReader(csvfile)

            for row in reader:
                if row["Image"] == filename:
                    violation_data = row
                    break

    return render_template("violation.html", violation=violation_data)

if __name__ == "__main__":
    print("Starting Flask server...")
    app.run(debug=True, port=5000)