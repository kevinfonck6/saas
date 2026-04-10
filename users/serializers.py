from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, Role
from tenants.models import Tenant, Plan


class RegisterSerializer(serializers.Serializer):
    company_name = serializers.CharField(max_length=255)
    email = serializers.EmailField()
    password = serializers.CharField(min_length=8, write_only=True)
    first_name = serializers.CharField(max_length=100)
    last_name = serializers.CharField(max_length=100)

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError('Este email ya está registrado.')
        return value

    def validate_company_name(self, value):
        from django.utils.text import slugify
        slug = slugify(value)
        if Tenant.objects.filter(slug=slug).exists():
            raise serializers.ValidationError('Ya existe una empresa con ese nombre.')
        return value

    def create(self, validated_data):
        from django.utils.text import slugify
        from django.utils import timezone
        from django.db import transaction
        from datetime import timedelta

        plan = Plan.objects.filter(name=Plan.TRIAL).first()
        if not plan:
            raise serializers.ValidationError(
                'El sistema no está configurado correctamente. Contacta al administrador.'
            )

        slug = slugify(validated_data['company_name'])

        with transaction.atomic():
            tenant = Tenant.objects.create(
                name=validated_data['company_name'],
                slug=slug,
                plan=plan,
                plan_started_at=timezone.now(),
                plan_expires_at=timezone.now() + timedelta(days=30),
            )

            role = Role.objects.get(name=Role.ADMIN)

            user = User.objects.create_user(
                email=validated_data['email'],
                password=validated_data['password'],
                first_name=validated_data['first_name'],
                last_name=validated_data['last_name'],
                tenant=tenant,
                role=role,
            )

        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(username=data['email'], password=data['password'])
        if not user:
            raise serializers.ValidationError('Credenciales incorrectas.')
        if not user.is_active:
            raise serializers.ValidationError('Usuario inactivo.')
        if user.tenant and not user.tenant.is_active:
            raise serializers.ValidationError('Empresa inactiva.')
        data['user'] = user
        return data


class UserProfileSerializer(serializers.ModelSerializer):
    role = serializers.StringRelatedField()
    tenant_name = serializers.CharField(source='tenant.name', read_only=True)
    tenant_slug = serializers.CharField(source='tenant.slug', read_only=True)
    plan = serializers.CharField(source='tenant.plan.name', read_only=True)
    plan_expires_at = serializers.DateTimeField(source='tenant.plan_expires_at', read_only=True)
    business_type = serializers.CharField(source='tenant.business_type', read_only=True)

    class Meta:
        model = User
        fields = [
            'id', 'email', 'first_name', 'last_name', 'full_name',
            'role', 'tenant_name', 'tenant_slug', 'plan',
            'plan_expires_at', 'business_type',
        ]