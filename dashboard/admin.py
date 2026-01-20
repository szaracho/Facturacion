from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario, BaseDeDatos, AccesoBaseDeDatos, TipoDocumento, Documento


class AccesoBaseDeDatosInline(admin.TabularInline):
    model = AccesoBaseDeDatos
    extra = 1


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    list_display = ['username', 'email', 'rol', 'is_active']
    list_filter = ['rol', 'is_active']
    inlines = [AccesoBaseDeDatosInline]
    fieldsets = UserAdmin.fieldsets + (
        ('Informacion Adicional', {'fields': ('rol', 'telefono')}),
    )


@admin.register(BaseDeDatos)
class BaseDeDatosAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'activa', 'fecha_creacion']
    list_filter = ['activa']
    search_fields = ['codigo', 'nombre']


@admin.register(AccesoBaseDeDatos)
class AccesoBaseDeDatosAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'base_de_datos', 'permiso', 'activo']
    list_filter = ['permiso', 'activo', 'base_de_datos']


@admin.register(TipoDocumento)
class TipoDocumentoAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre']
    search_fields = ['codigo', 'nombre']


@admin.register(Documento)
class DocumentoAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'titulo', 'tipo', 'estado', 'base_de_datos', 'fecha_creacion']
    list_filter = ['tipo', 'estado', 'base_de_datos']
    search_fields = ['codigo', 'titulo']