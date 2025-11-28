from django.test import TestCase
from .models import Application
import uuid
from django.db.utils import IntegrityError
from django.contrib.auth import get_user_model
from django.urls import reverse

# Create your tests here.


class ApplicationModelTest(TestCase):
    def setUp(self):
        self.app = Application.objects.create(
            name="Test App",
            allowed_origins="http://localhost:8000/",
        )

    def test_application_creation(self):
        """Test that an application is created with correct attributes"""
        self.assertEqual(self.app.name, "Test App")
        self.assertEqual(self.app.allowed_origins, "http://localhost:8000/")
        self.assertIsNotNone(self.app.client_id)
        self.assertIsNotNone(self.app.api_key)

    def test_application_string_representation(self):
        """Test the string representation of Application"""
        self.assertEqual(str(self.app), "Test App")

    def test_multiple_applications(self):
        """Test creating multiple applications"""
        app2 = Application.objects.create(
            name="Test App 2",
            allowed_origins="http://localhost:9000/",
        )
        self.assertEqual(Application.objects.count(), 2)
        self.assertNotEqual(self.app.client_id, app2.client_id)

    def test_application_update(self):
        """Test updating an application"""
        self.app.name = "Updated App"
        self.app.save()
        updated_app = Application.objects.get(id=self.app.id)
        self.assertEqual(updated_app.name, "Updated App")

    def test_application_deletion(self):
        """Test deleting an application"""
        app_id = self.app.id
        self.app.delete()
        with self.assertRaises(Application.DoesNotExist):
            Application.objects.get(id=app_id)

    def test_client_id_uniqueness(self):
        """Test that client_id must be unique"""
        with self.assertRaises(IntegrityError):
            Application.objects.create(
                name="Another App",
                client_id=self.app.client_id,
                allowed_origins="http://localhost:3000/",
            )


class ApplicationAPITest(TestCase):
    def setUp(self):
        self.app = Application.objects.create(
            name="Test App",
            allowed_origins="http://localhost:8000,http://testserver",
        )
        self.url = "/api/debug/"
        self.valid_id = str(self.app.client_id)
        self.headers = {
            "HTTP_X_CLIENT_ID": self.valid_id,
            "HTTP_ORIGIN": "http://testserver",
        }

    def test_debug_view_success(self):
        """Test the debug view with a valid client_id"""
        response = self.client.get(self.url, **self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["app_name"], self.app.name)
        self.assertEqual(response.json()["app_id"], self.valid_id)

    def test_debug_view_not_found(self):
        """Test the debug view with a non-existent client_id"""
        invalid_id = str(uuid.uuid4())
        headers = self.headers.copy()
        headers["HTTP_X_CLIENT_ID"] = invalid_id
        response = self.client.get(self.url, **headers)
        self.assertEqual(response.status_code, 403)

    def test_debug_view_missing_client_id(self):
        """Test the debug view without providing a client_id"""
        headers = self.headers.copy()
        del headers["HTTP_X_CLIENT_ID"]
        response = self.client.get(self.url, **headers)
        self.assertEqual(response.status_code, 401)

    def test_debug_view_missing_origin(self):
        """Test the debug view without providing an Origin header"""
        headers = self.headers.copy()
        del headers["HTTP_ORIGIN"]
        response = self.client.get(self.url, **headers)
        self.assertEqual(response.status_code, 401)


class LoginJWTAPITest(TestCase):
    def setUp(self):
        """Set up a test user and application for auth tests."""
        User = get_user_model()
        self.username = "testuser"
        self.password = "strong-test-password"
        self.user = User.objects.create_user(
            username=self.username, password=self.password
        )

        self.app = Application.objects.create(
            name="Test App for JWT",
            allowed_origins="http://testserver",
            is_active=True,
        )
        # Link the user to the app
        self.app.users.add(self.user)

        self.headers = {
            "HTTP_X_CLIENT_ID": str(self.app.client_id),
            "HTTP_ORIGIN": "http://testserver",
        }
        # Assuming you are using djangorestframework-simplejwt default URLs
        self.token_obtain_url = reverse("token_obtain_pair")
        self.token_refresh_url = reverse("token_refresh")

    def test_login_success_and_get_jwt(self):
        """Test successful login and JWT token retrieval."""
        data = {
            "username": self.username,
            "password": self.password,
        }
        response = self.client.post(self.token_obtain_url, data, **self.headers)
        self.assertEqual(response.status_code, 200, f"Login failed: {response.json()}")
        response_json = response.json()
        self.assertIn(
            "access", response_json, f"Missing 'access' in response: {response_json}"
        )
        self.assertIn(
            "refresh", response_json, f"Missing 'refresh' in response: {response_json}"
        )

    def test_login_wrong_password(self):
        """Test login attempt with an incorrect password."""
        data = {
            "username": self.username,
            "password": "wrong-password",
        }
        response = self.client.post(self.token_obtain_url, data, **self.headers)
        self.assertEqual(response.status_code, 401)
        self.assertNotIn("access", response.json())

    def test_login_nonexistent_user(self):
        """Test login attempt with a username that does not exist."""
        data = {
            "username": "nonexistentuser",
            "password": "any-password",
        }
        response = self.client.post(self.token_obtain_url, data, **self.headers)
        self.assertEqual(response.status_code, 401)

    def test_jwt_refresh(self):
        """Test that a refresh token can be used to obtain a new access token."""
        # First, get a refresh token
        login_data = {"username": self.username, "password": self.password}
        login_response = self.client.post(
            self.token_obtain_url, login_data, **self.headers
        )
        refresh_token = login_response.json()["refresh"]

        # Now, use the refresh token to get a new access token
        refresh_data = {"refresh": refresh_token}
        refresh_response = self.client.post(
            self.token_refresh_url, refresh_data, **self.headers
        )
        self.assertEqual(refresh_response.status_code, 200)
        response_json = refresh_response.json()
        self.assertIn("access", response_json)
        # With ROTATE_REFRESH_TOKENS enabled, a new refresh token is also returned
        self.assertIn("refresh", response_json)

    def test_access_protected_view_with_jwt(self):
        """Test accessing a protected view using a valid JWT."""
        # Get token
        login_data = {"username": self.username, "password": self.password}
        login_response = self.client.post(
            self.token_obtain_url, login_data, **self.headers
        )
        # Debug: check what the response actually contains
        if login_response.status_code != 200:
            self.fail(
                f"Login failed with status {login_response.status_code}: {login_response.json()}"
            )

        response_data = login_response.json()
        self.assertIn(
            "access",
            response_data,
            f"Response does not contain 'access' token. Response: {response_data}",
        )
        access_token = response_data["access"]

        # Access protected view
        auth_headers = self.headers.copy()
        auth_headers["HTTP_AUTHORIZATION"] = f"Bearer {access_token}"
        # Using the debug URL as a stand-in for a protected view
        response = self.client.get("/api/debug/", **auth_headers)
        self.assertEqual(response.status_code, 200)
