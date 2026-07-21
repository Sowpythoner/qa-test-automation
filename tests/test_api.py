"""
tests/test_api.py
Suite de tests automatisés pour l'API ToDo (app.py), organisée selon une
démarche QA classique : cas nominaux, cas d'erreur, cas limites.

Utilise unittest (bibliothèque standard) + le client de test intégré à
Flask : aucune dépendance externe, aucun serveur à démarrer.
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import app, reset_state  # noqa: E402


class BaseTestCase(unittest.TestCase):
    def setUp(self):
        reset_state()
        self.client = app.test_client()


# ---------------------------------------------------------------------------
# TC-01 à TC-05 : cas nominaux (happy path)
# ---------------------------------------------------------------------------
class TestNominalCases(BaseTestCase):

    def test_tc01_health_check(self):
        res = self.client.get("/health")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json()["status"], "ok")

    def test_tc02_create_task_returns_201_and_task(self):
        res = self.client.post("/tasks", json={"title": "Écrire les tests"})
        self.assertEqual(res.status_code, 201)
        task = res.get_json()["task"]
        self.assertEqual(task["title"], "Écrire les tests")
        self.assertEqual(task["status"], "todo")
        self.assertIn("id", task)

    def test_tc03_list_tasks_returns_created_task(self):
        self.client.post("/tasks", json={"title": "Tâche A"})
        res = self.client.get("/tasks")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.get_json()["tasks"]), 1)

    def test_tc04_update_task_status(self):
        create = self.client.post("/tasks", json={"title": "À terminer"})
        task_id = create.get_json()["task"]["id"]

        res = self.client.patch(f"/tasks/{task_id}", json={"status": "done"})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json()["task"]["status"], "done")

    def test_tc05_delete_task(self):
        create = self.client.post("/tasks", json={"title": "À supprimer"})
        task_id = create.get_json()["task"]["id"]

        res = self.client.delete(f"/tasks/{task_id}")
        self.assertEqual(res.status_code, 204)

        get_res = self.client.get(f"/tasks/{task_id}")
        self.assertEqual(get_res.status_code, 404)


# ---------------------------------------------------------------------------
# TC-06 à TC-12 : cas d'erreur / validation
# ---------------------------------------------------------------------------
class TestErrorCases(BaseTestCase):

    def test_tc06_create_task_without_title_returns_400(self):
        res = self.client.post("/tasks", json={})
        self.assertEqual(res.status_code, 400)
        self.assertIn("error", res.get_json())

    def test_tc07_create_task_with_empty_title_returns_400(self):
        res = self.client.post("/tasks", json={"title": "   "})
        self.assertEqual(res.status_code, 400)

    def test_tc08_create_task_with_invalid_status_returns_400(self):
        res = self.client.post("/tasks", json={"title": "X", "status": "en_pause"})
        self.assertEqual(res.status_code, 400)

    def test_tc09_get_nonexistent_task_returns_404(self):
        res = self.client.get("/tasks/9999")
        self.assertEqual(res.status_code, 404)

    def test_tc10_update_nonexistent_task_returns_404(self):
        res = self.client.patch("/tasks/9999", json={"status": "done"})
        self.assertEqual(res.status_code, 404)

    def test_tc11_delete_nonexistent_task_returns_404(self):
        res = self.client.delete("/tasks/9999")
        self.assertEqual(res.status_code, 404)

    def test_tc12_update_with_invalid_status_returns_400(self):
        create = self.client.post("/tasks", json={"title": "X"})
        task_id = create.get_json()["task"]["id"]
        res = self.client.patch(f"/tasks/{task_id}", json={"status": "invalide"})
        self.assertEqual(res.status_code, 400)


# ---------------------------------------------------------------------------
# TC-13 à TC-17 : cas limites / edge cases
# ---------------------------------------------------------------------------
class TestEdgeCases(BaseTestCase):

    def test_tc13_create_task_with_no_json_body(self):
        res = self.client.post("/tasks")  # aucun body envoyé
        self.assertEqual(res.status_code, 400)

    def test_tc14_title_with_only_whitespace_and_tabs(self):
        res = self.client.post("/tasks", json={"title": "\t   \n"})
        self.assertEqual(res.status_code, 400)

    def test_tc15_very_long_title_is_accepted(self):
        long_title = "A" * 500
        res = self.client.post("/tasks", json={"title": long_title})
        self.assertEqual(res.status_code, 201)
        self.assertEqual(len(res.get_json()["task"]["title"]), 500)

    def test_tc16_filter_tasks_by_status(self):
        self.client.post("/tasks", json={"title": "Tâche 1", "status": "todo"})
        self.client.post("/tasks", json={"title": "Tâche 2", "status": "done"})

        res = self.client.get("/tasks?status=done")
        tasks = res.get_json()["tasks"]
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]["title"], "Tâche 2")

    def test_tc17_update_title_to_empty_string_is_rejected(self):
        create = self.client.post("/tasks", json={"title": "Titre initial"})
        task_id = create.get_json()["task"]["id"]

        res = self.client.patch(f"/tasks/{task_id}", json={"title": ""})
        self.assertEqual(res.status_code, 400)


if __name__ == "__main__":
    unittest.main()
