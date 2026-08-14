import unittest
from unittest.mock import patch

from flask import Flask

from backend.routes import category_routes


class CategoryRouteTestCase(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config.update(
            TESTING=True,
            SECRET_KEY="test-secret-key",
        )
        self.app.register_blueprint(category_routes.category_bp)
        self.client = self.app.test_client()

    def login(self, user_id=42):
        with self.client.session_transaction() as session:
            session["user_id"] = user_id

    def test_category_requires_login(self):
        response = self.client.get("/api/category")

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.get_json(), {
            "success": False,
            "message": "login required",
        })

    def test_category_returns_user_and_master_categories(self):
        self.login(user_id=42)

        with (
            patch.object(category_routes, "get_user_categories", return_value=[
                {
                    "category_id": 3,
                    "category_name": "reading",
                },
                {
                    "category_id": 4,
                    "category_name": "exercise",
                },
            ]) as get_user_categories,
            patch.object(category_routes, "get_user_master_categories", return_value=[
                {
                    "id": 1,
                    "category_name": "study",
                },
                {
                    "id": 2,
                    "category_name": "creation",
                },
            ]) as get_user_master_categories,
        ):
            response = self.client.get("/api/category")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {
            "success": True,
            "user_categories": [
                {
                    "id": 3,
                    "name": "reading",
                },
                {
                    "id": 4,
                    "name": "exercise",
                },
            ],
            "master_categories": [
                {
                    "id": 1,
                    "name": "study",
                },
                {
                    "id": 2,
                    "name": "creation",
                },
            ],
        })
        get_user_categories.assert_called_once_with(42)
        get_user_master_categories.assert_called_once_with()

    def test_add_category_requires_login(self):
        response = self.client.post(
            "/api/category/add",
            json={
                "master_category_id": "2",
            },
        )

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.get_json(), {
            "success": False,
            "message": "login required",
        })

    def test_add_category_returns_added_category_for_logged_in_user(self):
        self.login(user_id=42)

        with patch.object(
            category_routes,
            "add_user_category",
            return_value={
                "category_id": 5,
                "category_name": "added category",
            },
        ) as add_user_category:
            response = self.client.post(
                "/api/category/add",
                json={
                    "master_category_id": "2",
                },
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {
            "success": True,
            "user_category": {
                "id": 5,
                "name": "added category",
            },
        })
        add_user_category.assert_called_once_with(42, "2")

    def test_delete_category_requires_login(self):
        response = self.client.delete("/api/category/3")

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.get_json(), {
            "success": False,
            "message": "login required",
        })

    def test_delete_category_returns_deleted_category_id_for_logged_in_user(self):
        self.login(user_id=42)

        with patch.object(
            category_routes,
            "delete_user_category",
            return_value={
                "category_id": 3,
            },
        ) as delete_user_category:
            response = self.client.delete("/api/category/3")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {
            "deleted_category_id": 3,
        })
        delete_user_category.assert_called_once_with(42, 3)

    def test_delete_category_returns_not_found_when_query_returns_none(self):
        self.login(user_id=42)

        with patch.object(
            category_routes,
            "delete_user_category",
            return_value=None,
        ) as delete_user_category:
            response = self.client.delete("/api/category/3")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.get_json(), {
            "error": "category not found",
        })
        delete_user_category.assert_called_once_with(42, 3)


if __name__ == "__main__":
    unittest.main()
