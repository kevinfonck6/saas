# saas — Backend

## Stack
- Django 6 + Django REST Framework 3.17
- PostgreSQL 16
- SimpleJWT para autenticación
- Python 3.12

## Arquitectura
- Multi-tenant con tenant_id en cada tabla
- El tenant se extrae del JWT en cada request via TenantMiddleware
- Soft delete en todos los modelos via deleted_at

## Apps
- tenants — Modelos base, Plan, Tenant, middleware, decoradores
- users — User personalizado, Role, auth endpoints
- inventario — Productos, Categorías
- clientes — Clientes

## Reglas críticas
- Todo modelo de negocio hereda de TenantBaseModel (no de BaseModel)
- Nunca usar models.Manager directamente — usar TenantManager
- Siempre decorar métodos de APIView con @require_tenant
- Nunca hardcodear tenant_id en queries — el manager lo filtra automáticamente
- Soft delete con .soft_delete() — nunca .delete()
- Siempre usar transaction.atomic() cuando se crean múltiples objetos relacionados

## Modelos base disponibles
- BaseModel — timestamps + soft delete (para modelos sin tenant)
- TenantBaseModel — BaseModel + tenant FK + TenantManager automático

## Decoradores disponibles (tenants/decorators.py)
- @require_tenant — verifica que el request tenga tenant activo
- @require_plan('normal', 'premium') — verifica nivel de plan
- @check_limit('app.Modelo', 'max_campo') — verifica límites del plan

## Endpoints existentes
- POST /api/auth/register/
- POST /api/auth/login/
- POST /api/auth/logout/
- POST /api/auth/refresh/
- GET  /api/auth/me/
- CRUD /api/inventario/productos/
- CRUD /api/inventario/categorias/
- CRUD /api/clientes/

## Convenciones
- Views como APIView — nunca ViewSet por ahora
- Serializers separados para list y detail cuando los campos difieren
- URLs en el archivo urls.py de cada app
- Registrar cada app en core/urls.py y en LOCAL_APPS de settings.py
- Migraciones siempre después de cambiar modelos

## Base de datos
- Nombre: saas_db
- Usuario: jarvis
- Variables de entorno en .env — nunca hardcodear credenciales

## Lo que NO hacer
- No usar ALLOWED_HOSTS = ['*'] en producción
- No crear views sin @require_tenant
- No hacer queries sin filtrar por tenant
- No usar JsonResponse — usar Response de DRF
- No usar (request, *args) en decoradores — usar (self, request, *args)