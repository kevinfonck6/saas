from rest_framework import serializers   
from .models import Venta, VentaItem                                                                                                                                                          3: from inventario.models import Producto                
from clientes.serializers import ClienteListSerializer
from clientes.models import Cliente



class VentaItemSerializer(serializers.ModelSerializer):
    producto_nombre = serializers.CharField(source='producto.nombre', read_only=True)

    class Meta:
        model = VentaItem
        fields = [
            'id', 'venta', 'producto', 'producto_nombre',
            'cantidad', 'precio_unitario', 'subtotal',
        ]
        read_only_fields = ['id', 'subtotal']


class VentaItemCreateSerializer(serializers.Serializer):
    producto = serializers.PrimaryKeyRelatedField(queryset=Producto.objects.tenant_aware())
    cantidad = serializers.IntegerField(min_value=1)


class VentaSerializer(serializers.ModelSerializer):
    items = VentaItemSerializer(many=True, read_only=True)
    cliente_nombre = serializers.CharField(source='cliente.nombre', read_only=True)
    estado_display = serializers.CharField(source='get_estado_display', read_only=True)

    class Meta:
        model = Venta
        fields = [
            'id', 'numero', 'cliente', 'cliente_nombre',
            'estado', 'estado_display', 'subtotal', 'descuento',
            'total', 'notas', 'items', 'created_at',
        ]
        read_only_fields = ['id', 'numero', 'subtotal', 'total', 'created_at']


class VentaListSerializer(serializers.ModelSerializer):
    cliente_nombre = serializers.CharField(source='cliente.nombre', read_only=True)
    estado_display = serializers.CharField(source='get_estado_display', read_only=True)
    total_items = serializers.SerializerMethodField()

    class Meta:
        model = Venta
        fields = [
            'id', 'numero', 'cliente_nombre', 'estado',
            'estado_display', 'total', 'total_items', 'created_at',
        ]

    def get_total_items(self, obj):
        return obj.items.count()


class VentaCreateSerializer(serializers.Serializer):
    cliente = serializers.PrimaryKeyRelatedField(
        queryset=Cliente.objects.tenant_aware(),
        required=False,
        allow_null=True
    )
    descuento = serializers.DecimalField(max_digits=12, decimal_places=2, default=0)
    notas = serializers.CharField(required=False, allow_blank=True)
    items = VentaItemCreateSerializer(many=True)

    def validate_items(self, items):
        if not items:
            raise serializers.ValidationError("Debe incluir al menos un producto.")
        for item in items:
            producto = item['producto']

            if not producto.activo:
                raise serializers.ValidationError(
                    f'El producto "{producto.nombre}" no está activo.'
                )

            if item['cantidad'] > producto.stock:
                raise serializers.ValidationError(
                    f'Stock insuficiente para "{producto.nombre}".'
                )

        return items