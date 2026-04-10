from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import Categoria, Producto
from .serializers import (
    CategoriaSerializer,
    ProductoSerializer,
    ProductoListSerializer,
)
from tenants.decorators import require_tenant, check_limit


class CategoriaListView(APIView):
    permission_classes = [IsAuthenticated]

    @require_tenant
    def get(self, request):
        categorias = Categoria.objects.for_tenant(request.tenant)
        serializer = CategoriaSerializer(categorias, many=True)
        return Response(serializer.data)

    @require_tenant
    def post(self, request):
        serializer = CategoriaSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(tenant=request.tenant)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CategoriaDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, pk, tenant):
        return get_object_or_404(Categoria, pk=pk, tenant=tenant, deleted_at__isnull=True)

    @require_tenant
    def get(self, request, pk):
        categoria = self.get_object(pk, request.tenant)
        serializer = CategoriaSerializer(categoria)
        return Response(serializer.data)

    @require_tenant
    def put(self, request, pk):
        categoria = self.get_object(pk, request.tenant)
        serializer = CategoriaSerializer(categoria, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @require_tenant
    def delete(self, request, pk):
        categoria = self.get_object(pk, request.tenant)
        categoria.soft_delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProductoListView(APIView):
    permission_classes = [IsAuthenticated]

    @require_tenant
    def get(self, request):
        productos = Producto.objects.for_tenant(request.tenant)

        categoria_id = request.query_params.get('categoria')
        if categoria_id:
            productos = productos.filter(categoria_id=categoria_id)

        activo = request.query_params.get('activo')
        if activo is not None:
            productos = productos.filter(activo=activo.lower() == 'true')

        busqueda = request.query_params.get('q')
        if busqueda:
            productos = productos.filter(nombre__icontains=busqueda)

        serializer = ProductoListSerializer(productos, many=True)
        return Response({
            'count': productos.count(),
            'results': serializer.data,
        })

    @require_tenant
    def post(self, request):
        limit = request.tenant.plan.max_products
        if limit != -1:
            current = Producto.objects.for_tenant(request.tenant).count()
            if current >= limit:
                return Response(
                    {
                        'error': f'Límite de productos alcanzado para tu plan ({limit}).',
                        'limit': limit,
                        'current': current,
                        'upgrade_required': True,
                    },
                    status=status.HTTP_403_FORBIDDEN
                )

        serializer = ProductoSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(tenant=request.tenant)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ProductoDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, pk, tenant):
        return get_object_or_404(Producto, pk=pk, tenant=tenant, deleted_at__isnull=True)

    @require_tenant
    def get(self, request, pk):
        producto = self.get_object(pk, request.tenant)
        serializer = ProductoSerializer(producto)
        return Response(serializer.data)

    @require_tenant
    def put(self, request, pk):
        producto = self.get_object(pk, request.tenant)
        serializer = ProductoSerializer(producto, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @require_tenant
    def delete(self, request, pk):
        producto = self.get_object(pk, request.tenant)
        producto.soft_delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
