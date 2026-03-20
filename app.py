from flask import Flask, render_template, jsonify, request
from scanner import run_all_checks
from ai import analyze_results, ask_question
import json

app = Flask(__name__)
last_scan = []

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/scan", methods=["POST"])
def scan():
    global last_scan
    last_scan = run_all_checks()
    analysis = analyze_results(last_scan)
    return jsonify({"results": last_scan, "analysis": analysis})

@app.route("/ask", methods=["POST"])
def ask():
    question = request.json.get("question", "")
    context = "\n".join([f"{r['name']}: {r['detail']}" for r in last_scan])
    answer = ask_question(question, context)
    return jsonify({"answer": answer})

if __name__ == "__main__":
    app.run(debug=True)