from django.http import JsonResponse
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from .serializers import UserRegistrationSerializer
from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import MyTokenObtainPairSerializer

def debug_check(request):
    return JsonResponse({
        "message": "Connection successful!",
        "app_name": request.current_app.name,
        "app_id": str(request.current_app.client_id)
    })


class RegisterUserView(APIView):
    """
    API endpoint for user registration.
    """

    def post(self, request, *args, **kwargs):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()

            # 2. Link this user to the App making the request
            # 'request.current_app' comes from our Middleware
            request.current_app.users.add(user)

            return Response({
                "message": "User registered successfully.",
                "user": {
                    "username": user.username,
                    "id": user.id
                },
                "linked_app": request.current_app.name,
                "username": user.username
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class MyTokenObtainPairView(TokenObtainPairView):
    serializer_class = MyTokenObtainPairSerializer