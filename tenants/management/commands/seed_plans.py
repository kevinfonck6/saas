from django.core.management.base import BaseCommand
from tenants.models import Plan


class Command(BaseCommand):
    help = 'Crea los planes iniciales del sistema'

    def handle(self, *args, **kwargs):
        planes = [
            {
                'name': Plan.TRIAL,
                'max_users': 1,
                'max_products': 50,
                'max_sales_per_month': 10,
                'can_export': False,
                'can_access_reports': False,
                'can_access_api': False,
                'duration_days': 30,
            },
            {
                'name': Plan.NORMAL,
                'max_users': 5,
                'max_products': 500,
                'max_sales_per_month': 200,
                'can_export': True,
                'can_access_reports': True,
                'can_access_api': False,
                'duration_days': None,
            },
            {
                'name': Plan.PREMIUM,
                'max_users': -1,
                'max_products': -1,
                'max_sales_per_month': -1,
                'can_export': True,
                'can_access_reports': True,
                'can_access_api': True,
                'duration_days': None,
            },
        ]

        for data in planes:
            plan, created = Plan.objects.get_or_create(
                name=data['name'],
                defaults=data
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Plan "{plan.name}" creado'))
            else:
                self.stdout.write(f'Plan "{plan.name}" ya existe')

        self.stdout.write(self.style.SUCCESS('Planes listos.'))