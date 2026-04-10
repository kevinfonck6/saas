from functools import wraps
from rest_framework.response import Response
from rest_framework import status


def require_tenant(func):
    @wraps(func)
    def wrapper(self, request, *args, **kwargs):
        tenant = getattr(request, 'tenant', None)
        if not tenant:
            return Response(
                {'error': 'Acceso no autorizado.'},
                status=status.HTTP_403_FORBIDDEN
            )
        if not tenant.is_plan_active:
            return Response(
                {'error': 'Tu plan ha expirado.'},
                status=status.HTTP_403_FORBIDDEN
            )
        return func(self, request, *args, **kwargs)
    return wrapper


def require_plan(*plans):
    def decorator(func):
        @wraps(func)
        def wrapper(self, request, *args, **kwargs):
            tenant = getattr(request, 'tenant', None)
            if not tenant:
                return Response(
                    {'error': 'Empresa no encontrada.'},
                    status=status.HTTP_403_FORBIDDEN
                )
            if not tenant.is_plan_active:
                return Response(
                    {'error': 'Tu plan ha expirado.'},
                    status=status.HTTP_403_FORBIDDEN
                )
            if tenant.plan.name not in plans:
                return Response(
                    {'error': f'Esta función requiere plan {" o ".join(plans)}.'},
                    status=status.HTTP_403_FORBIDDEN
                )
            return func(self, request, *args, **kwargs)
        return wrapper
    return decorator


def check_limit(resource, plan_attr):
    def decorator(func):
        @wraps(func)
        def wrapper(self, request, *args, **kwargs):
            tenant = getattr(request, 'tenant', None)
            if not tenant:
                return Response(
                    {'error': 'Empresa no encontrada.'},
                    status=status.HTTP_403_FORBIDDEN
                )
            limit = getattr(tenant.plan, plan_attr, None)
            if limit is None or limit == -1:
                return func(self, request, *args, **kwargs)
            current_count = getattr(request, f'_{resource}_count', None)
            if current_count is None:
                from django.apps import apps
                try:
                    Model = apps.get_model(resource)
                    current_count = Model.objects.for_tenant(tenant).count()
                except Exception:
                    return func(self, request, *args, **kwargs)
            if current_count >= limit:
                return Response(
                    {
                        'error': f'Límite de {resource} alcanzado para tu plan.',
                        'limit': limit,
                        'current': current_count,
                        'upgrade_required': True,
                    },
                    status=status.HTTP_403_FORBIDDEN
                )
            return func(self, request, *args, **kwargs)
        return wrapper
    return decorator