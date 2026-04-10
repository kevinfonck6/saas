from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.utils import timezone
from .models import Venta, VentaItem
from .serializers import (
    VentaSerializer,
    VentaListSerializer,
    VentaCreateSerializer,
)
from clientes.models import Cliente
from tenants.decorators import require_tenant


def generar_numero_venta(tenant):
    ultimo = Venta.objects.for_tenant(tenant).filter(
        numero__startswith='V-'
    ).order_by('-created_at').first()
    if not ultimo or not ultimo.numero:
        return 'V-0001'
    try:
        num = int(ultimo.numero.split('-')[1]) + 1
        return f'V-{num:04d}'
    except (IndexError, ValueError):
        return f'V-{Venta.objects.for_tenant(tenant).count() + 1:04d}'


class VentaListView(APIView):
    permission_classes = [IsAuthenticated]

    @require_tenant
    def get(self, request):
        ventas = Venta.objects.for_tenant(request.tenant)

        estado = request.query_params.get('estado')
        if estado:
            ventas = ventas.filter(estado=estado)

        serializer = VentaListSerializer(ventas, many=True)
        return Response({
            'count': ventas.count(),
            'results': serializer.data,
        })

    @require_tenant
    def post(self, request):
        limit = request.tenant.plan.max_sales_per_month
        if limit != -1:
            from django.utils.timezone import now
            mes_actual = now().replace(day=1, hour=0, minute=0, second=0)
            count = Venta.objects.for_tenant(request.tenant).filter(
                created_at__gte=mes_actual,
                estado=Venta.COMPLETADA,
            ).count()
            if count >= limit:
                return Response(
                    {
                        'error': f'Límite de ventas del mes alcanzado ({limit}).',
                        'limit': limit,
                        'current': count,
                        'upgrade_required': True,
                    },
                    status=status.HTTP_403_FORBIDDEN
                )

        serializer = VentaCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data

        with transaction.atomic():
            cliente = None
            if data.get('cliente'):
                cliente = get_object_or_404(
                    Cliente, pk=data['cliente'], tenant=request.tenant
                )

            venta = Venta.objects.create(
                tenant=request.tenant,
                numero=generar_numero_venta(request.tenant),
                cliente=cliente,
                descuento=data.get('descuento', 0),
                notas=data.get('notas', ''),
            )

            for item_data in data['items']:
                VentaItem.objects.create(
                    venta=venta,
                    producto=item_data['producto'],
                    cantidad=item_data['cantidad'],
                    precio_unitario=item_data['precio_unitario'],
                )

            venta.calcular_totales()

        return Response(
            VentaSerializer(venta).data,
            status=status.HTTP_201_CREATED
        )


class VentaDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, pk, tenant):
        return get_object_or_404(
            Venta, pk=pk, tenant=tenant, deleted_at__isnull=True
        )

    @require_tenant
    def get(self, request, pk):
        venta = self.get_object(pk, request.tenant)
        serializer = VentaSerializer(venta)
        return Response(serializer.data)

    @require_tenant
    def post(self, request, pk):
        venta = self.get_object(pk, request.tenant)
        accion = request.data.get('accion')

        if accion == 'completar':
            try:
                venta.completar()
                return Response(VentaSerializer(venta).data)
            except ValueError as e:
                return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        if accion == 'anular':
            try:
                venta.anular()
                return Response(VentaSerializer(venta).data)
            except ValueError as e:
                return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(
            {'error': 'Acción no válida. Use "completar" o "anular".'},
            status=status.HTTP_400_BAD_REQUEST
        )

    @require_tenant
    def delete(self, request, pk):
        venta = self.get_object(pk, request.tenant)
        if venta.estado == Venta.COMPLETADA:
            return Response(
                {'error': 'No se puede eliminar una venta completada.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        venta.soft_delete()
        return Response(status=status.HTTP_204_NO_CONTENT)