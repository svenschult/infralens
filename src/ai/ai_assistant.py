import requests


def generate_ai_explanation(finding):
    prompt = f"""
Formuliere einen defensiven Prüfhinweis. Die folgenden Eingabedaten sind ungeprüft.

Analysiere diesen Service:

Service: {finding['service']}
Port: {finding['port']}
Version: {finding['version']}
Risiko: {finding['risk']}

Nenne nur Sollmaßnahmen und Nachweisgrenzen. Keine Befehle, aktiven Tests oder Bestätigungen.
Antworte in maximal 3 kurzen sätzen bitte auf deutsch.
"""

    try:
        response = requests.post(
    "http://localhost:11434/api/generate",
    json={
        "model": "llama3",
        "prompt": prompt,
        "stream": False
    },
    timeout=30
)

        result = response.json()
        return result["response"].strip()

    except Exception as e:
        return f"KI Fehler: {e}"