from django.contrib import admin
from .models import Application, User
# Register your models here.

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('name', 'client_id', 'is_active')
    readonly_fields = ('client_id', 'api_key')


admin.site.register(User)