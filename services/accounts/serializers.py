from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from services.accounts.models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "role", "is_active", "date_joined")
        read_only_fields = fields


class TokenObtainPairWithUserSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        data["user"] = UserSerializer(self.user).data
        return data


class CreateUserSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True, min_length=12)
    role = serializers.ChoiceField(choices=[User.Role.AUDITOR, User.Role.TECHNICIAN])

    def validate_username(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError("A user with this username already exists.")
        return value

    def validate_password(self, value):
        if any(ch.isspace() for ch in value):
            raise serializers.ValidationError("Password must not contain whitespace.")
        validate_password(value)
        return value

    def create(self, validated_data):
        return User.objects.create_user(
            username=validated_data["username"],
            password=validated_data["password"],
            role=validated_data["role"],
            is_staff=False,
            is_superuser=False,
        )


class UpdateUserSerializer(serializers.Serializer):
    role = serializers.ChoiceField(choices=[User.Role.AUDITOR, User.Role.TECHNICIAN], required=False)
    is_active = serializers.BooleanField(required=False)

    def update(self, instance, validated_data):
        if "role" in validated_data:
            if instance.role == User.Role.ADMIN:
                raise serializers.ValidationError({"role": "Admin role cannot be changed."})
            instance.role = validated_data["role"]
        if "is_active" in validated_data:
            instance.is_active = validated_data["is_active"]
        instance.save()
        return instance


class ResetPasswordSerializer(serializers.Serializer):
    password = serializers.CharField(write_only=True, min_length=12)

    def validate_password(self, value):
        if any(ch.isspace() for ch in value):
            raise serializers.ValidationError("Password must not contain whitespace.")
        validate_password(value)
        return value
