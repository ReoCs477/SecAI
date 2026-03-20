import requests
import json

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.2"

def analyze_results(scan_results):
    findings = "\n".join([
        f"- {r['name']}: {r['detail']} (Status: {r['status']})"
        for r in scan_results
    ])

    prompt = f"""You are a friendly computer security assistant helping a non-technical user.

Here are the results of a security scan of their Windows computer:

{findings}

Please do the following:
1. Give an overall security score out of 10
2. Explain each WARNING in plain, simple English (no jargon)
3. Give one clear action they can take to fix each warning
4. End with one encouraging sentence

Keep your tone friendly and non-alarming. Format your response clearly."""

    response = requests.post(OLLAMA_URL, json={
        "model": MODEL,
        "prompt": prompt,
        "stream": False
    })

    return response.json()["response"]

def ask_question(question, scan_context):
    prompt = f"""You are a friendly computer security assistant.

The user's computer scan showed:
{scan_context}

The user is asking: {question}

Answer in simple, plain English. Be concise and helpful."""

    response = requests.post(OLLAMA_URL, json={
        "model": MODEL,
        "prompt": prompt,
        "stream": False
    })

    return response.json()["response"]