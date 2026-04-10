from rest_framework import serializers
from .models import Cliente


class ClienteSerializer(serializers.ModelSerializer):
    tipo_display = serializers.CharField(source='get_tipo_display', read_only=True)

    class Meta:
        model = Cliente
        fields = [
            'id', 'tipo', 'tipo_display', 'nombre', 'identificacion',
            'email', 'telefono', 'direccion', 'notas', 'activo',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ClienteListSerializer(serializers.ModelSerializer):
    tipo_display = serializers.CharField(source='get_tipo_display', read_only=True)

    class Meta:
        model = Cliente
        fields = [
            'id', 'tipo', 'tipo_display', 'nombre',
            'identificacion', 'email', 'telefono', 'activo',
        ]