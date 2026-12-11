from rest_framework.test import APITestCase

from apps.accounts.models import User
from .models import Notification


class NotificationApiTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user('notification-owner@example.com', 'password123', roles=['RESIDENT'])
        self.other = User.objects.create_user('notification-other@example.com', 'password123', roles=['RESIDENT'])
        self.notification = Notification.objects.create(recipient=self.owner, title='Request submitted', message='Submitted')

    def test_customer_can_list_and_mark_only_own_notification_as_read(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.get('/api/v1/notifications/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['results'][0]['id'], self.notification.pk)
        response = self.client.post(f'/api/v1/notifications/{self.notification.pk}/read/')
        self.assertEqual(response.status_code, 200, response.data)
        self.notification.refresh_from_db()
        self.assertIsNotNone(self.notification.read_at)

    def test_customer_cannot_access_or_mark_another_users_notification(self):
        self.client.force_authenticate(user=self.other)
        self.assertEqual(self.client.get(f'/api/v1/notifications/{self.notification.pk}/').status_code, 404)
        self.assertEqual(self.client.post(f'/api/v1/notifications/{self.notification.pk}/read/').status_code, 404)

    def test_notification_read_action_is_idempotent(self):
        self.client.force_authenticate(user=self.owner)
        first = self.client.post(f'/api/v1/notifications/{self.notification.pk}/read/')
        second = self.client.post(f'/api/v1/notifications/{self.notification.pk}/read/')
        self.assertEqual(first.status_code, 200)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(first.data['read_at'], second.data['read_at'])
