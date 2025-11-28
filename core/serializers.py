from rest_framework import serializers
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.exceptions import AuthenticationFailed

User = get_user_model()

FIELDS = ('username', 'email', 'password', 'country_id', 'first_name', 'last_name')

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = FIELDS

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            password=validated_data['password'],
            email=validated_data.get('email'),
            country_id=validated_data.get('country_id', '')
        )
        return user

class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):

        # trigger the standard django check for auth
        data = super().validate(attrs)

        user = self.user
        request = self.context.get('request')
        current_app = request.current_app if request else None
        self.check_if_user_belongs_to_app(user, current_app)


        # this can be decoded by FE
        data['user_id'] = user.id
        data['user_name'] = user.username
        data['app_name'] = current_app.name
        return data


    def check_if_user_belongs_to_app(self, user, current_app):
        if not current_app.users.filter(id=user.id).exists():
            raise AuthenticationFailed(
                'User does not belong to the application.', code='user_not_in_app'
            )