from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings


class BaseDeDatos(models.Model):
    """Representa una base de datos/empresa de facturación"""
    nombre = models.CharField(max_length=100)
    codigo = models.CharField(max_length=20, unique=True)
    descripcion = models.TextField(blank=True)
    host = models.CharField(max_length=255, help_text="Host de la base de datos")
    puerto = models.IntegerField(default=5432)
    nombre_db = models.CharField(max_length=100, help_text="Nombre de la base de datos")
    usuario_db = models.CharField(max_length=100)
    password_db = models.CharField(max_length=255)
    activa = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"

    class Meta:
        verbose_name = "Base de Datos"
        verbose_name_plural = "Bases de Datos"


class Usuario(AbstractUser):
    """Usuario personalizado con acceso a múltiples bases de datos"""
    ROLES = [
        ('admin', 'Administrador'),
        ('supervisor', 'Supervisor'),
        ('operador', 'Operador'),
        ('consulta', 'Solo Consulta'),
    ]

    rol = models.CharField(max_length=20, choices=ROLES, default='consulta')
    telefono = models.CharField(max_length=20, blank=True)
    bases_de_datos = models.ManyToManyField(
        BaseDeDatos, 
        through='AccesoBaseDeDatos',
        related_name='usuarios',
        blank=True
    )
    foto = models.CharField(max_length=255, blank=True)
    ultima_base_seleccionada = models.ForeignKey(
        BaseDeDatos, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='ultima_seleccion_usuarios'
    )

    class Meta:
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"

    def get_bases_activas(self):
        return self.bases_de_datos.filter(activa=True, accesobasededatos__activo=True)


class AccesoBaseDeDatos(models.Model):
    """Relación entre usuario y base de datos con permisos específicos"""
    PERMISOS = [
        ('lectura', 'Solo Lectura'),
        ('escritura', 'Lectura y Escritura'),
        ('admin', 'Administrador'),
    ]

    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    base_de_datos = models.ForeignKey(BaseDeDatos, on_delete=models.CASCADE)
    permiso = models.CharField(max_length=20, choices=PERMISOS, default='lectura')
    activo = models.BooleanField(default=True)
    fecha_asignacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Acceso a Base de Datos"
        verbose_name_plural = "Accesos a Bases de Datos"
        unique_together = ['usuario', 'base_de_datos']

    def __str__(self):
        return f"{self.usuario.username} -> {self.base_de_datos.codigo} ({self.permiso})"


class TipoDocumento(models.Model):
    codigo = models.CharField(max_length=10, unique=True)
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True)
    icono = models.CharField(max_length=50, default='file-text')

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = "Tipo de Documento"
        verbose_name_plural = "Tipos de Documentos"


class Documento(models.Model):
    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('en_revision', 'En Revision'),
        ('aprobado', 'Aprobado'),
        ('rechazado', 'Rechazado'),
    ]

    codigo = models.CharField(max_length=50)
    titulo = models.CharField(max_length=200)
    tipo = models.ForeignKey(TipoDocumento, on_delete=models.CASCADE, related_name='documentos')
    estado = models.CharField(max_length=20, choices=ESTADOS, default='pendiente')
    asignado_a = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True
    )
    base_de_datos = models.ForeignKey(
        BaseDeDatos,
        on_delete=models.CASCADE,
        related_name='documentos',
        null=True,
        blank=True
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.codigo} - {self.titulo}"

    class Meta:
        ordering = ['-fecha_creacion']
        verbose_name = "Documento"
        verbose_name_plural = "Documentos"