import unittest
from unittest.mock import Mock, patch

from flask import Flask

from backend.services import action_service


class SaveActionRouteTestCase(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config.update(
            TESTING=True,
            SECRET_KEY="test-secret-key",
        )
        self.app.register_blueprint(action_service.action_bp)
        self.client = self.app.test_client()

    def login(self, user_id=42):
        with self.client.session_transaction() as session:
            session["user_id"] = user_id

    def test_save_action_requires_login(self):
        response = self.client.post(
            "/api/save_action",
            json={
                "category_id": "7",
                "start_time": "2026-08-02T09:00:00",
                "end_time": "2026-08-02T10:00:00",
                "duration_seconds": "3600",
            },
        )

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.get_json(), {
            "success": False,
            "message": "login required",
        })

    def test_save_action_calls_update_steps_for_logged_in_user(self):
        self.login(user_id=42)

        call_order = []

        def make_step(name):
            def step(*args):
                call_order.append((name, args))
            return Mock(side_effect=step)

        save_time_logs = make_step("save_time_logs")
        status_cir = make_step("status_cir")
        check_category_achievement = make_step("check_category_achievement")
        check_user_job = make_step("check_user_job")

        with (
            patch.object(action_service, "save_time_logs", save_time_logs),
            patch.object(action_service, "status_cir", status_cir),
            patch.object(action_service, "check_category_achievement", check_category_achievement),
            patch.object(action_service, "check_user_job", check_user_job),
            patch.object(action_service, "get_user_categories", return_value=[
                {
                    "category_id": "7",
                    "category_name": "reading",
                },
            ]) as get_user_categories,
            patch.object(action_service, "get_today_logs", return_value=[
                {
                    "category_id": "7",
                    "category_name": "reading",
                    "start_time": "09:00:00",
                    "end_time": "10:00:00",
                    "duration_seconds": 3600,
                },
            ]) as get_today_logs,
            patch.object(action_service, "get_user_statuses", return_value=[
                {
                    "status_id": "1",
                    "status_name": "HP",
                    "status_value": 100,
                    "status_type": "front",
                },
            ]) as get_user_statuses,
            patch.object(action_service, "get_user_achievements", return_value=[
                {
                    "achievement_name": "reading achievement",
                    "title_name": "reader",
                },
            ]) as get_user_achievements,
            patch.object(action_service, "get_user_jobs", return_value=[
                {
                    "job_id": "2",
                    "job_name": "wanderer",
                },
            ]) as get_user_jobs,
            patch.object(action_service, "get_user_by_id", return_value={
                "id": 42,
                "user_name": "hero",
                "current_job_id": "2",
                "current_job_name": "wanderer",
                "user_level": 2.25,
            }) as get_user_by_id,
        ):
            response = self.client.post(
                "/api/save_action",
                json={
                    "category_id": "7",
                    "start_time": "2026-08-02T09:00:00",
                    "end_time": "2026-08-02T10:00:00",
                    "duration_seconds": "3600",
                },
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {
            "success": True,
            "user": {
                "id": 42,
                "name": "hero",
                "current_job_id": "2",
                "current_job_name": "wanderer",
                "level": 2,
            },
            "exp": {
                "current": 25,
                "next": 100,
                "percent": 25.0,
            },
            "job": [
                {
                    "id": "2",
                    "name": "wanderer",
                },
            ],
            "user_statuses": [
                {
                    "id": "1",
                    "name": "HP",
                    "value": 100,
                    "type": "front",
                },
            ],
            "user_achievements": [
                {
                    "achievement_name": "reading achievement",
                    "title_name": "reader",
                },
            ],
            "user_categories": [
                {
                    "id": "7",
                    "name": "reading",
                },
            ],
            "today_logs": [
                {
                    "category_id": "7",
                    "category_name": "reading",
                    "start_time": "09:00:00",
                    "end_time": "10:00:00",
                    "duration_seconds": 3600,
                },
            ],
            "is_admin": False,
        })

        save_time_logs.assert_called_once_with(
            42,
            "7",
            "2026-08-02T09:00:00",
            "2026-08-02T10:00:00",
            3600,
        )
        status_cir.assert_called_once_with("7", 3600, 42)
        check_category_achievement.assert_called_once_with(42)
        check_user_job.assert_called_once_with(42)
        self.assertEqual(call_order, [
            (
                "save_time_logs",
                (
                    42,
                    "7",
                    "2026-08-02T09:00:00",
                    "2026-08-02T10:00:00",
                    3600,
                ),
            ),
            ("status_cir", ("7", 3600, 42)),
            ("check_category_achievement", (42,)),
            ("check_user_job", (42,)),
        ])
        for query_mock in (
            get_user_categories,
            get_today_logs,
            get_user_statuses,
            get_user_achievements,
            get_user_jobs,
            get_user_by_id,
        ):
            query_mock.assert_called_once_with(42)


if __name__ == "__main__":
    unittest.main()
