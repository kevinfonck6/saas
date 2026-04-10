from django.db import models
from django.utils import timezone


class SoftDeleteManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(deleted_at__isnull=True)


class TenantQuerySet(models.QuerySet):
    def for_tenant(self, tenant):
        return self.filter(tenant=tenant)


class TenantManager(models.Manager):
    def get_queryset(self):
        return TenantQuerySet(self.model, using=self._db).filter(
            deleted_at__isnull=True
        )

    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)


class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    objects = SoftDeleteManager()
    all_objects = models.Manager()

    def soft_delete(self):
        self.deleted_at = timezone.now()
        self.save()

    def restore(self):
        self.deleted_at = None
        self.save()

    @property
    def is_deleted(self):
        return self.deleted_at is not None

    class Meta:
        abstract = True


class TenantBaseModel(BaseModel):
    tenant = models.ForeignKey(
        'tenants.Tenant',
        on_delete=models.CASCADE,
        related_name='%(class)s_set',
    )

    objects = TenantManager()
    all_objects = models.Manager()

    class Meta:
        abstract = True


class Plan(BaseModel):
    TRIAL = 'trial'
    NORMAL = 'normal'
    PREMIUM = 'premium'

    PLAN_CHOICES = [
        (TRIAL, 'Trial'),
        (NORMAL, 'Normal'),
        (PREMIUM, 'Premium'),
    ]

    name = models.CharField(max_length=50, choices=PLAN_CHOICES, unique=True)
    max_users = models.IntegerField(default=1)
    max_products = models.IntegerField(default=100)
    max_sales_per_month = models.IntegerField(default=10)
    can_export = models.BooleanField(default=False)
    can_access_reports = models.BooleanField(default=False)
    can_access_api = models.BooleanField(default=False)
    duration_days = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return self.name

    class Meta:
        db_table = 'plans'


class Tenant(BaseModel):
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=100, unique=True)
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, related_name='tenants')
    is_active = models.BooleanField(default=True)
    plan_started_at = models.DateTimeField(null=True, blank=True)
    plan_expires_at = models.DateTimeField(null=True, blank=True)
    business_type = models.CharField(max_length=50, default='general')
    active_modules = models.JSONField(default=list)

    def __str__(self):
        return self.name

    @property
    def is_plan_active(self):
        if self.plan_expires_at is None:
            return True
        return self.plan_expires_at >= timezone.now()

    class Meta:
        db_table = 'tenants'