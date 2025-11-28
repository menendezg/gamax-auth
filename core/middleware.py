from django.http import JsonResponse
from .models import Application

class AppSecurityMiddleware:
    """
    Middleware to enforce application-level security based on client_id and api_key.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # skip if is coming from admin
        if request.path.startswith('/admin/'):
            return self.get_response(request)

        client_id = request.headers.get('X-Client-ID')
        origin  = request.headers.get('Origin')


        if not client_id or not origin:
            return JsonResponse({'error': 'Ops missing headers...'}, status=401)

        try:
            app = Application.objects.get(client_id=client_id, is_active=True)
            request.current_app = app
        except Application.DoesNotExist:
            return JsonResponse({'error': 'Invalid client ID or API key.'}, status=403)

        return self.get_response(request)