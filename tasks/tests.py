from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Task


class TaskAccessTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="alice", password="StrongPass123")
        self.other_user = User.objects.create_user(username="bob", password="StrongPass123")
        self.task = Task.objects.create(user=self.user, title="Alice task")
        self.other_task = Task.objects.create(user=self.other_user, title="Bob task")

    def test_dashboard_shows_only_current_users_tasks(self):
        self.client.login(username="alice", password="StrongPass123")

        response = self.client.get(reverse("dashboard"))

        self.assertContains(response, "Alice task")
        self.assertNotContains(response, "Bob task")

    def test_user_cannot_edit_another_users_task(self):
        self.client.login(username="alice", password="StrongPass123")

        response = self.client.post(
            reverse("task_edit", args=[self.other_task.pk]),
            {"title": "Changed", "description": "", "is_completed": "on"},
        )

        self.assertEqual(response.status_code, 404)
        self.other_task.refresh_from_db()
        self.assertEqual(self.other_task.title, "Bob task")

    def test_user_can_toggle_own_task(self):
        self.client.login(username="alice", password="StrongPass123")

        response = self.client.post(reverse("task_toggle", args=[self.task.pk]))

        self.assertRedirects(response, reverse("dashboard"))
        self.task.refresh_from_db()
        self.assertTrue(self.task.is_completed)
