from django.core.management.base import BaseCommand
from users.models import Role


class Command(BaseCommand):
    help = 'Crea los roles iniciales del sistema'

    def handle(self, *args, **kwargs):
        roles = [
            {'name': Role.ADMIN, 'description': 'Administrador de la empresa'},
            {'name': Role.USER, 'description': 'Usuario estándar'},
        ]

        for data in roles:
            role, created = Role.objects.get_or_create(
                name=data['name'],
                defaults=data
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Rol "{role.name}" creado'))
            else:
                self.stdout.write(f'Rol "{role.name}" ya existe')

        self.stdout.write(self.style.SUCCESS('Roles listos.'))