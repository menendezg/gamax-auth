from rest_framework import serializers
from django.contrib.auth import get_user_model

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