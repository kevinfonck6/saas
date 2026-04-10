from django.http import JsonResponse
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework_simplejwt.exceptions import TokenError
from django.utils import timezone
from .models import Tenant


class TenantMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.tenant = None

        auth_header = request.headers.get('Authorization', '')

        if auth_header.startswith('Bearer '):
            token_str = auth_header.split(' ')[1]
            try:
                token = AccessToken(token_str)
                tenant_id = token.get('tenant_id')

                if tenant_id:
                    try:
                        tenant = Tenant.objects.select_related('plan').get(
                            id=tenant_id,
                            is_active=True,
                            deleted_at__isnull=True,
                        )

                        if not tenant.is_plan_active:
                            return JsonResponse(
                                {
                                    'error': 'Tu plan ha expirado.',
                                    'code': 'plan_expired',
                                    'upgrade_required': True,
                                },
                                status=403
                            )

                        request.tenant = tenant

                    except Tenant.DoesNotExist:
                        return JsonResponse(
                            {'error': 'Empresa no encontrada o inactiva.'},
                            status=403
                        )
            except TokenError:
                pass

        return self.get_response(request)