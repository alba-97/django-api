from django.contrib.auth import get_user_model
from django.db import IntegrityError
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
        try:
            return User.objects.create_user(
                username=validated_data.get('username'),
                email=validated_data.get('email', ''),
                password=validated_data.get('password'),
            )
        except IntegrityError:
            errors = {}
            email = validated_data.get('email')
            username = validated_data.get('username')

            if email and User.objects.filter(email__iexact=email).exists():
                errors['email'] = ['A user with that email already exists.']
            if username and User.objects.filter(username__iexact=username).exists():
                errors['username'] = ['A user with that username already exists.']

            raise serializers.ValidationError(errors or {'detail': 'Unable to register user.'})
