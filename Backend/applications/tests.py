from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Application
from .views import _is_safe_url


class UnsafeUrlTests(TestCase):
    def test_rejects_private_ipv4_address(self):
        self.assertFalse(_is_safe_url('http://127.0.0.1/admin'))

    def test_rejects_private_ipv6_address(self):
        self.assertFalse(_is_safe_url('http://[::1]/admin'))

    def test_rejects_non_http_scheme(self):
        self.assertFalse(_is_safe_url('file:///etc/passwd'))

    @patch('applications.views.socket.getaddrinfo')
    def test_rejects_when_any_resolved_address_is_private(self, mock_getaddrinfo):
        mock_getaddrinfo.return_value = [
            (2, 1, 6, '', ('93.184.216.34', 0)),
            (10, 1, 6, '', ('10.0.0.5', 0)),
        ]
        self.assertFalse(_is_safe_url('https://example.com/jobs/123'))


class ApplicationIsolationTests(TestCase):
    def setUp(self):
        self.user_one = User.objects.create_user(username='one', password='StrongPass123!')
        self.user_two = User.objects.create_user(username='two', password='StrongPass123!')
        self.app_one = Application.objects.create(
            user=self.user_one,
            title='Backend Engineer',
            company='One Inc',
            location='Remote',
            status='Applied',
            application_date='2026-11-28',
        )
        Application.objects.create(
            user=self.user_two,
            title='Frontend Engineer',
            company='Two Inc',
            location='Remote',
            status='Interview',
            application_date='2026-11-28',
        )
        self.client = APIClient()

    def test_user_only_receives_their_own_applications(self):
        self.client.force_authenticate(user=self.user_one)
        response = self.client.get('/api/applications/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['id'], self.app_one.id)

    def test_user_cannot_read_another_users_application_detail(self):
        other_application = Application.objects.filter(user=self.user_two).first()
        self.client.force_authenticate(user=self.user_one)
        response = self.client.get(f'/api/applications/{other_application.id}/')

        self.assertEqual(response.status_code, 404)
