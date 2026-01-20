from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    #dashboard
    path('', views.dashboard, name='index'),
    path('documentos/<str:tipo_codigo>/', views.document_detail, name='document_detail'),

    #Auth
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('seleccionar-base/', views.seleccionar_base, name='seleccionar_base'),
    path('cambiar-base/', views.cambiar_base, name='cambiar_base'),
    path('documentos/<str:tipo_codigo>/exportar-pdf/', views.exportar_pdf, name='exportar_pdf'),
    path('documento/<int:documento_id>/exportar-pdf/', views.exportar_documento_pdf, name='exportar_documento_pdf'),
]