from django.db import models
from tenants.models import TenantBaseModel


class Categoria(TenantBaseModel):
    nombre = models.CharField(max_length=100)
    descripcion = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return self.nombre

    class Meta:
        db_table = 'categorias'
        ordering = ['nombre']


class Producto(TenantBaseModel):
    nombre = models.CharField(max_length=255)
    descripcion = models.TextField(blank=True)
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='productos'
    )
    precio = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    stock = models.IntegerField(default=0)
    stock_minimo = models.IntegerField(default=0)
    codigo = models.CharField(max_length=100, blank=True)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre

    @property
    def stock_bajo(self):
        return self.stock <= self.stock_minimo

    class Meta:
        db_table = 'productos'
        ordering = ['nombre']