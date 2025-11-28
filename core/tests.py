from django.test import TestCase
from .models import Application
import uuid
from django.db.utils import IntegrityError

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
        self.url = '/api/debug/'
        self.valid_id = str(self.app.client_id)
        self.headers = {
            'HTTP_X_CLIENT_ID': self.valid_id,
            'HTTP_ORIGIN': 'http://testserver',
        }

    def test_debug_view_success(self):
        """Test the debug view with a valid client_id"""
        response = self.client.get(self.url, **self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['app_name'], self.app.name)
        self.assertEqual(response.json()['app_id'], self.valid_id)

    def test_debug_view_not_found(self):
        """Test the debug view with a non-existent client_id"""
        invalid_id = str(uuid.uuid4())
        headers = self.headers.copy()
        headers['HTTP_X_CLIENT_ID'] = invalid_id
        response = self.client.get(self.url, **headers)
        self.assertEqual(response.status_code, 403)

    def test_debug_view_missing_client_id(self):
        """Test the debug view without providing a client_id"""
        headers = self.headers.copy()
        del headers['HTTP_X_CLIENT_ID']
        response = self.client.get(self.url, **headers)
        self.assertEqual(response.status_code, 401)

    def test_debug_view_missing_origin(self):
        """Test the debug view without providing an Origin header"""
        headers = self.headers.copy()
        del headers['HTTP_ORIGIN']
        response = self.client.get(self.url, **headers)
        self.assertEqual(response.status_code, 401)
