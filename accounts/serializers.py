from django.contrib.auth import get_user_model
from rest_framework import serializers

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    def validate_password(self, value):
        if len(value) < 8:
            raise serializers.ValidationError('password must be at least 8 characters long')
        if len(value) > 128:
            raise serializers.ValidationError('password must be at most 128 characters long')
        if not any(ch.islower() for ch in value):
            raise serializers.ValidationError('password must contain at least one lowercase letter')
        if not any(ch.isupper() for ch in value):
            raise serializers.ValidationError('password must contain at least one uppercase letter')
        if not any(not ch.isalnum() for ch in value):
            raise serializers.ValidationError('password must contain at least one special character')
        return value

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password')
        read_only_fields = ('id',)

    def create(self, validated_data):
        return User.objects.create_user(
            username=validated_data.get('username'),
            email=validated_data.get('email', ''),
            password=validated_data.get('password'),
        )
