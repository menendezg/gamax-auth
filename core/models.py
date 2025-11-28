import uuid
import secrets
from django.db import models
from django.contrib.auth.models import AbstractUser

class Application(models.Model):
    name = models.CharField(max_length=255)

    # The public ID the front end sends in headers
    client_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)

    # Internal usage or server-to-server authentication
    api_key = models.CharField(max_length=255, default=secrets.token_urlsafe, editable=False)

    # comma-separated list of allowed domain
    allowed_origins = models.TextField(help_text="e.g. http://localhost:3000, https://myapp.com")
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class User(AbstractUser):
    # Extended user model can be customized further if needed
    country_id = models.CharField(max_length=20, blank=True, null=True)
    apps = models.ManyToManyField(Application, related_name='users', blank=True)

    class Meta:
        db_table = 'auth_user'
