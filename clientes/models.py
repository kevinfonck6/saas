from django.db import models
from tenants.models import TenantBaseModel


class Cliente(TenantBaseModel):
    TIPO_PERSONA = 'persona'
    TIPO_EMPRESA = 'empresa'

    TIPO_CHOICES = [
        (TIPO_PERSONA, 'Persona natural'),
        (TIPO_EMPRESA, 'Empresa'),
    ]

    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, default=TIPO_PERSONA)
    nombre = models.CharField(max_length=255)
    identificacion = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)
    telefono = models.CharField(max_length=20, blank=True)
    direccion = models.TextField(blank=True)
    notas = models.TextField(blank=True)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre

    class Meta:
        db_table = 'clientes'
        ordering = ['nombre']