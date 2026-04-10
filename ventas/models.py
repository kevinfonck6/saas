from django.db import models
from tenants.models import TenantBaseModel
from clientes.models import Cliente
from inventario.models import Producto


class Venta(TenantBaseModel):
    BORRADOR = 'borrador'
    COMPLETADA = 'completada'
    ANULADA = 'anulada'

    ESTADO_CHOICES = [
        (BORRADOR, 'Borrador'),
        (COMPLETADA, 'Completada'),
        (ANULADA, 'Anulada'),
    ]

    numero = models.CharField(max_length=20, blank=True)
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.PROTECT,
        related_name='ventas',
        null=True,
        blank=True,
    )
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default=BORRADOR)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    descuento = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    notas = models.TextField(blank=True)

    def __str__(self):
        return f'{self.numero} - {self.total}'

    def calcular_totales(self):
        subtotal = sum(item.subtotal for item in self.items.all())
        self.subtotal = subtotal
        self.total = subtotal - self.descuento
        self.save()

    def completar(self):
        if self.estado != self.BORRADOR:
            raise ValueError('Solo se pueden completar ventas en borrador.')
        for item in self.items.all():
            producto = item.producto
            producto.stock -= item.cantidad
            producto.save()
        self.estado = self.COMPLETADA
        self.save()

    def anular(self):
        if self.estado == self.ANULADA:
            raise ValueError('La venta ya está anulada.')
        if self.estado == self.COMPLETADA:
            for item in self.items.all():
                producto = item.producto
                producto.stock += item.cantidad
                producto.save()
        self.estado = self.ANULADA
        self.save()

    class Meta:
        db_table = 'ventas'
        ordering = ['-created_at']


class VentaItem(models.Model):
    venta = models.ForeignKey(
        Venta,
        on_delete=models.CASCADE,
        related_name='items',
    )
    producto = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT,
        related_name='venta_items',
    )
    cantidad = models.IntegerField(default=1)
    precio_unitario = models.DecimalField(max_digits=12, decimal_places=2)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)

    def save(self, *args, **kwargs):
        self.subtotal = self.cantidad * self.precio_unitario
        super().save(*args, **kwargs)

    class Meta:
        db_table = 'venta_items'