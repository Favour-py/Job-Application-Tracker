from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken


@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
class AuthenticationTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='tester',
            email='tester@example.com',
            password='StrongPass123!',
        )

    def test_registration_creates_a_user(self):
        response = self.client.post('/api/register/', {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'StrongPass123!',
            'password2': 'StrongPass123!',
        }, format='json')

        self.assertEqual(response.status_code, 201)
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_login_sets_refresh_cookie_and_returns_access_token(self):
        response = self.client.post('/api/login/', {
            'username': 'tester',
            'password': 'StrongPass123!',
        }, format='json')

        self.assertEqual(response.status_code, 200)
        self.assertIn('access', response.data)
        self.assertIn('refresh_token', response.cookies)

    def test_refresh_rotates_the_refresh_cookie(self):
        login_response = self.client.post('/api/login/', {
            'username': 'tester',
            'password': 'StrongPass123!',
        }, format='json')
        self.assertIn('refresh_token', login_response.cookies)

        refresh_response = self.client.post('/api/refresh/', {}, format='json')

        self.assertEqual(refresh_response.status_code, 200)
        self.assertIn('access', refresh_response.data)
        self.assertIn('refresh_token', refresh_response.cookies)

    def test_password_reset_request_does_not_disclose_account_existence(self):
        response = self.client.post('/api/password-reset/', {
            'email': 'missing@example.com',
        }, format='json')

        self.assertEqual(response.status_code, 200)
        self.assertIn('If an account', response.data['message'])

    def test_logout_blacklists_refresh_token(self):
        refresh = RefreshToken.for_user(self.user)
        self.client.cookies['refresh_token'] = str(refresh)

        response = self.client.post('/api/logout/', {}, format='json')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.cookies['refresh_token'].value, '')

# Create your tests here.
