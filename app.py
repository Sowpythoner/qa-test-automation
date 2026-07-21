"""
app.py
API Flask minimaliste de gestion de tâches — c'est le "système sous test" (SUT)
de ce projet. L'objectif du dépôt n'est pas cette API en elle-même mais la
suite de tests automatisés qui la valide (voir tests/test_api.py).
"""

from flask import Flask, jsonify, request

app = Flask(__name__)

# Stockage en mémoire, volontairement simple : ce projet démontre une démarche
# de test, pas une architecture de production.
tasks = {}
_next_id = 1


def reset_state():
    """Utilisé par la suite de tests pour repartir d'un état propre entre les tests."""
    global tasks, _next_id
    tasks = {}
    _next_id = 1


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.get("/tasks")
def list_tasks():
    status_filter = request.args.get("status")
    result = list(tasks.values())
    if status_filter:
        result = [t for t in result if t["status"] == status_filter]
    return jsonify({"tasks": result})


@app.get("/tasks/<int:task_id>")
def get_task(task_id):
    task = tasks.get(task_id)
    if not task:
        return jsonify({"error": "Tâche introuvable."}), 404
    return jsonify({"task": task})


@app.post("/tasks")
def create_task():
    global _next_id
    data = request.get_json(silent=True) or {}
    title = data.get("title", "").strip() if isinstance(data.get("title"), str) else ""

    if not title:
        return jsonify({"error": "Le champ 'title' est requis et ne peut pas être vide."}), 400

    status = data.get("status", "todo")
    if status not in ("todo", "in_progress", "done"):
        return jsonify({"error": "Statut invalide."}), 400

    task = {"id": _next_id, "title": title, "status": status}
    tasks[_next_id] = task
    _next_id += 1

    return jsonify({"task": task}), 201


@app.patch("/tasks/<int:task_id>")
def update_task(task_id):
    task = tasks.get(task_id)
    if not task:
        return jsonify({"error": "Tâche introuvable."}), 404

    data = request.get_json(silent=True) or {}

    if "status" in data:
        if data["status"] not in ("todo", "in_progress", "done"):
            return jsonify({"error": "Statut invalide."}), 400
        task["status"] = data["status"]

    if "title" in data:
        new_title = data["title"].strip() if isinstance(data["title"], str) else ""
        if not new_title:
            return jsonify({"error": "Le titre ne peut pas être vide."}), 400
        task["title"] = new_title

    return jsonify({"task": task})


@app.delete("/tasks/<int:task_id>")
def delete_task(task_id):
    if task_id not in tasks:
        return jsonify({"error": "Tâche introuvable."}), 404
    del tasks[task_id]
    return "", 204


if __name__ == "__main__":
    app.run(port=6000, debug=True)
