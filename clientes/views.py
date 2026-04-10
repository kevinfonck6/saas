from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import Cliente
from .serializers import ClienteSerializer, ClienteListSerializer
from tenants.decorators import require_tenant


class ClienteListView(APIView):
    permission_classes = [IsAuthenticated]

    @require_tenant
    def get(self, request):
        clientes = Cliente.objects.for_tenant(request.tenant)

        busqueda = request.query_params.get('q')
        if busqueda:
            clientes = clientes.filter(nombre__icontains=busqueda)

        tipo = request.query_params.get('tipo')
        if tipo:
            clientes = clientes.filter(tipo=tipo)

        activo = request.query_params.get('activo')
        if activo is not None:
            clientes = clientes.filter(activo=activo.lower() == 'true')

        serializer = ClienteListSerializer(clientes, many=True)
        return Response({
            'count': clientes.count(),
            'results': serializer.data,
        })

    @require_tenant
    def post(self, request):
        limit = request.tenant.plan.max_users
        serializer = ClienteSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(tenant=request.tenant)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ClienteDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, pk, tenant):
        return get_object_or_404(
            Cliente, pk=pk, tenant=tenant, deleted_at__isnull=True
        )

    @require_tenant
    def get(self, request, pk):
        cliente = self.get_object(pk, request.tenant)
        serializer = ClienteSerializer(cliente)
        return Response(serializer.data)

    @require_tenant
    def put(self, request, pk):
        cliente = self.get_object(pk, request.tenant)
        serializer = ClienteSerializer(cliente, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @require_tenant
    def delete(self, request, pk):
        cliente = self.get_object(pk, request.tenant)
        cliente.soft_delete()
        return Response(status=status.HTTP_204_NO_CONTENT)