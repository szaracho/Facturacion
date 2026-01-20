from django.shortcuts import render, get_object_or_404,redirect
from django.db.models import Count,Q
from .models import TipoDocumento, Documento
from django.db import models
from django.contrib.auth import login, logout
from django.contrib import messages
from .models import Usuario, BaseDeDatos, TipoDocumento, Documento
from .forms import LoginForm, SeleccionBaseForm
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from datetime import datetime

@login_required
def dashboard(request):
    base_id = request.session.get('base_de_datos_id')
    if not base_id:
        return redirect('dashboard:seleccionar_base')
    
    base_actual = get_object_or_404(BaseDeDatos, id=base_id)
    
    # Filtrar por base de datos seleccionada
    tipos = TipoDocumento.objects.annotate(
        total=Count('documentos', filter=Q(documentos__base_de_datos=base_actual)),
        pendientes=Count('documentos', filter=Q(documentos__estado='pendiente', documentos__base_de_datos=base_actual)),
        en_revision=Count('documentos', filter=Q(documentos__estado='en_revision', documentos__base_de_datos=base_actual)),
        aprobados=Count('documentos', filter=Q(documentos__estado='aprobado', documentos__base_de_datos=base_actual)),
        rechazados=Count('documentos', filter=Q(documentos__estado='rechazado', documentos__base_de_datos=base_actual)),
    )
    
    colores = {
        'FE': {'bg': 'bg-blue-500', 'hover': 'hover:bg-blue-600'},
        'NCR': {'bg': 'bg-emerald-500', 'hover': 'hover:bg-emerald-600'},
        'AI': {'bg': 'bg-amber-500', 'hover': 'hover:bg-amber-600'},
        'DC': {'bg': 'bg-red-500', 'hover': 'hover:bg-red-600'},
    }
    
    for tipo in tipos:
        tipo.colores = colores.get(tipo.codigo, {'bg': 'bg-gray-500', 'hover': 'hover:bg-gray-600'})
    
    context = {
        'tipos': tipos,
        'base_actual': base_actual,
    }
    return render(request, 'dashboard/index.html', context)

@login_required
def document_detail(request, tipo_codigo):
    base_id = request.session.get('base_de_datos_id')
    if not base_id:
        return redirect('dashboard:seleccionar_base')
    
    base_actual = get_object_or_404(BaseDeDatos, id=base_id)
    tipo = get_object_or_404(TipoDocumento, codigo=tipo_codigo)
    
    # Filtrar documentos por tipo Y base de datos
    documentos = Documento.objects.filter(tipo=tipo, base_de_datos=base_actual)
    
    estado_filter = request.GET.get('estado')
    if estado_filter:
        documentos = documentos.filter(estado=estado_filter)
    
    status_counts = {
        'pendiente': Documento.objects.filter(tipo=tipo, base_de_datos=base_actual, estado='pendiente').count(),
        'en_revision': Documento.objects.filter(tipo=tipo, base_de_datos=base_actual, estado='en_revision').count(),
        'aprobado': Documento.objects.filter(tipo=tipo, base_de_datos=base_actual, estado='aprobado').count(),
        'rechazado': Documento.objects.filter(tipo=tipo, base_de_datos=base_actual, estado='rechazado').count(),
    }
    
    return render(request, 'dashboard/document_detail.html', {
        'tipo': tipo,
        'documentos': documentos,
        'status_counts': status_counts,
        'estado_actual': estado_filter,
        'base_actual': base_actual,
    })

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:seleccionar_base')
    
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Bienvenido, {user.get_full_name() or user.username}')
            return redirect('dashboard:seleccionar_base')
        else:
            messages.error(request, 'Usuario o contraseña incorrectos')
    else:
        form = LoginForm()
    
    return render(request, 'dashboard/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, 'Sesión cerrada correctamente')
    return redirect('dashboard:login')

@login_required
def seleccionar_base(request):
    bases_disponibles = request.user.get_bases_activas()
    
    # Si solo tiene acceso a una base, redirigir directamente
    if bases_disponibles.count() == 1:
        base = bases_disponibles.first()
        request.session['base_de_datos_id'] = base.id
        request.session['base_de_datos_nombre'] = base.nombre
        request.user.ultima_base_seleccionada = base
        request.user.save(update_fields=['ultima_base_seleccionada'])
        return redirect('dashboard:index')
    
    if request.method == 'POST':
        form = SeleccionBaseForm(request.user, request.POST)
        if form.is_valid():
            base = form.cleaned_data['base_de_datos']
            request.session['base_de_datos_id'] = base.id
            request.session['base_de_datos_nombre'] = base.nombre
            request.user.ultima_base_seleccionada = base
            request.user.save(update_fields=['ultima_base_seleccionada'])
            messages.success(request, f'Conectado a: {base.nombre}')
            return redirect('dashboard:index')
    else:
        form = SeleccionBaseForm(request.user)
    
    return render(request, 'dashboard/seleccionar_base.html', {
        'form': form,
        'bases': bases_disponibles,
    })

@login_required
def dashboard(request):
    # Verificar que hay una base de datos seleccionada
    base_id = request.session.get('base_de_datos_id')
    if not base_id:
        return redirect('dashboard:seleccionar_base')
    
    base_actual = get_object_or_404(BaseDeDatos, id=base_id)
    
    tipos = TipoDocumento.objects.annotate(
        total=Count('documentos'),
        pendientes=Count('documentos', filter=Q(documentos__estado='pendiente')),
        en_revision=Count('documentos', filter=Q(documentos__estado='en_revision')),
        aprobados=Count('documentos', filter=Q(documentos__estado='aprobado')),
        rechazados=Count('documentos', filter=Q(documentos__estado='rechazado')),
    )
    
    colores = {
        'FE': {'bg': 'bg-blue-600', 'hover': 'hover:bg-blue-700'},
        'NCR': {'bg': 'bg-emerald-500', 'hover': 'hover:bg-emerald-600'},
        'AI': {'bg': 'bg-amber-500', 'hover': 'hover:bg-amber-600'},
        'DC': {'bg': 'bg-red-500', 'hover': 'hover:bg-red-600'},
    }
    
    for tipo in tipos:
        tipo.colores = colores.get(tipo.codigo, {'bg': 'bg-gray-500', 'hover': 'hover:bg-gray-600'})
    
    context = {
        'tipos': tipos,
        'base_actual': base_actual,
    }
    return render(request, 'dashboard/index.html', context)

@login_required
def cambiar_base(request):
    """Permite cambiar de base de datos sin cerrar sesión"""
    if 'base_de_datos_id' in request.session:
        del request.session['base_de_datos_id']
    if 'base_de_datos_nombre' in request.session:
        del request.session['base_de_datos_nombre']
    return redirect('dashboard:seleccionar_base')

@login_required
def exportar_pdf(request, tipo_codigo):
    """Exportar documentos a PDF"""
    base_id = request.session.get('base_de_datos_id')
    if not base_id:
        return redirect('dashboard:seleccionar_base')
    
    base_actual = get_object_or_404(BaseDeDatos, id=base_id)
    tipo = get_object_or_404(TipoDocumento, codigo=tipo_codigo)
    
    # Filtrar por base de datos
    documentos = Documento.objects.filter(tipo=tipo, base_de_datos=base_actual)
    
    estado_filter = request.GET.get('estado')
    if estado_filter:
        documentos = documentos.filter(estado=estado_filter)
    
    # Crear respuesta HTTP con PDF
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{tipo.codigo}_documentos_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf"'
    
    # Crear documento PDF
    doc = SimpleDocTemplate(
        response,
        pagesize=landscape(letter),
        rightMargin=30,
        leftMargin=30,
        topMargin=30,
        bottomMargin=30
    )
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Estilo personalizado para título
    titulo_style = ParagraphStyle(
        'TituloPersonalizado',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#1e293b'),
        spaceAfter=20,
        alignment=TA_CENTER
    )
    
    # Estilo para subtítulo
    subtitulo_style = ParagraphStyle(
        'SubtituloPersonalizado',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#64748b'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    # Título
    elements.append(Paragraph(f"Reporte de {tipo.nombre}", titulo_style))
    elements.append(Paragraph(
        f"Generado el {datetime.now().strftime('%d/%m/%Y a las %H:%M')} | Total: {documentos.count()} documentos",
        subtitulo_style
    ))
    
    # Datos de la tabla
    data = [['Codigo', 'Titulo', 'Estado', 'Asignado a', 'Fecha Creacion']]
    
    estado_labels = {
        'pendiente': 'Pendiente',
        'en_revision': 'En Revision',
        'aprobado': 'Aprobado',
        'rechazado': 'Rechazado'
    }
    
    for doc_item in documentos:
        asignado = doc_item.asignado_a.get_full_name() if doc_item.asignado_a else '-'
        if not asignado or asignado == '':
            asignado = doc_item.asignado_a.username if doc_item.asignado_a else '-'
        
        data.append([
            doc_item.codigo,
            doc_item.titulo[:40] + '...' if len(doc_item.titulo) > 40 else doc_item.titulo,
            estado_labels.get(doc_item.estado, doc_item.estado),
            asignado,
            doc_item.fecha_creacion.strftime('%d/%m/%Y')
        ])
    
    # Crear tabla
    tabla = Table(data, colWidths=[1.2*inch, 3*inch, 1.2*inch, 1.5*inch, 1.2*inch])
    
    # Estilo de la tabla
    tabla.setStyle(TableStyle([
        # Encabezado
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e293b')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('TOPPADDING', (0, 0), (-1, 0), 12),
        
        # Cuerpo
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.HexColor('#334155')),
        ('ALIGN', (0, 1), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
        ('TOPPADDING', (0, 1), (-1, -1), 8),
        
        # Bordes
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
        
        # Filas alternadas
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
    ]))
    
    elements.append(tabla)
    
    # Construir PDF
    doc.build(elements)
    
    return response

#Para descargar un solo documento en PDF
@login_required
def exportar_documento_pdf(request, documento_id):
    """Exportar un solo documento a PDF"""
    documento = get_object_or_404(Documento, id=documento_id)
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{documento.codigo}.pdf"'
    
    doc = SimpleDocTemplate(
        response,
        pagesize=letter,
        rightMargin=50,
        leftMargin=50,
        topMargin=50,
        bottomMargin=50
    )
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Estilos
    titulo_style = ParagraphStyle(
        'Titulo',
        parent=styles['Heading1'],
        fontSize=20,
        textColor=colors.HexColor('#1e293b'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    label_style = ParagraphStyle(
        'Label',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#64748b'),
        spaceAfter=5,
    )
    
    valor_style = ParagraphStyle(
        'Valor',
        parent=styles['Normal'],
        fontSize=12,
        textColor=colors.HexColor('#1e293b'),
        spaceAfter=20,
    )
    
    # Contenido
    elements.append(Paragraph(f"Documento {documento.codigo}", titulo_style))
    elements.append(Spacer(1, 20))
    
    # Datos del documento
    campos = [
        ('Codigo', documento.codigo),
        ('Titulo', documento.titulo),
        ('Tipo de Documento', documento.tipo.nombre),
        ('Estado', dict(Documento.ESTADOS).get(documento.estado, documento.estado)),
        ('Asignado a', documento.asignado_a.get_full_name() if documento.asignado_a else 'Sin asignar'),
        ('Fecha de Creacion', documento.fecha_creacion.strftime('%d/%m/%Y %H:%M')),
        ('Ultima Actualizacion', documento.fecha_actualizacion.strftime('%d/%m/%Y %H:%M')),
    ]
    
    for label, valor in campos:
        elements.append(Paragraph(label, label_style))
        elements.append(Paragraph(str(valor), valor_style))
    
    doc.build(elements)
    return response