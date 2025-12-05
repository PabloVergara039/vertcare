"""
Sistema de generación de PDFs para boletas y facturas con código QR
"""
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from reportlab.pdfgen import canvas
import qrcode
from io import BytesIO
from django.core.mail import EmailMessage
from django.conf import settings
from datetime import datetime
import os


def generar_codigo_qr(data):
    """
    Genera un código QR y lo retorna como imagen
    """
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convertir a BytesIO para usarlo en ReportLab
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    
    return buffer


def generar_numero_documento(tipo):
    """
    Genera un número único de documento
    """
    from VetCareApp.models import Venta
    fecha = datetime.now()
    prefijo = "BOL" if tipo == "boleta" else "FAC"
    
    # Contar documentos del día
    count = Venta.objects.filter(
        fecha__date=fecha.date(),
        tipo_documento=tipo
    ).count() + 1
    
    numero = f"{prefijo}-{fecha.strftime('%Y%m%d')}-{count:04d}"
    return numero


def generar_pdf_boleta_factura(venta):
    """
    Genera un PDF de boleta o factura con código QR
    """
    from VetCareApp.models import DetalleVenta
    
    # Crear buffer para el PDF
    buffer = BytesIO()
    
    # Configurar el documento
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []
    
    # Estilos
    styles = getSampleStyleSheet()
    style_title = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#667eea'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    style_header = ParagraphStyle(
        'CustomHeader',
        parent=styles['Normal'],
        fontSize=12,
        textColor=colors.black,
        spaceAfter=12,
        alignment=TA_LEFT
    )
    
    style_right = ParagraphStyle(
        'RightAlign',
        parent=styles['Normal'],
        fontSize=10,
        alignment=TA_RIGHT
    )
    
    # ===== ENCABEZADO =====
    elements.append(Paragraph("🐾 VETCARE", style_title))
    elements.append(Paragraph("Sistema de Gestión Veterinaria", styles['Normal']))
    elements.append(Paragraph("Av. Principal #123, Santiago, Chile", styles['Normal']))
    elements.append(Paragraph("Teléfono: +56 9 1234 5678", styles['Normal']))
    elements.append(Paragraph("Email: contacto@vetcare.cl", styles['Normal']))
    elements.append(Spacer(1, 0.3*inch))
    
    # ===== TIPO DE DOCUMENTO =====
    tipo_doc = venta.get_tipo_documento_display().upper()
    elements.append(Paragraph(f"<b>{tipo_doc}</b>", style_title))
    elements.append(Paragraph(f"N° {venta.numero_documento}", styles['Heading2']))
    elements.append(Spacer(1, 0.2*inch))
    
    # ===== INFORMACIÓN DE LA VENTA =====
    info_data = [
        ['Fecha:', venta.fecha.strftime('%d/%m/%Y')],
        ['Hora:', venta.fecha.strftime('%H:%M:%S')],
        ['Cliente:', venta.cliente.get_full_name()],
        ['RUT Cliente:', venta.cliente.rut],
        ['Email:', venta.cliente.email],
        ['Método de Pago:', venta.get_metodo_pago_display()],
    ]
    
    info_table = Table(info_data, colWidths=[2*inch, 4*inch])
    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    
    elements.append(info_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # ===== DETALLE DE PRODUCTOS =====
    elements.append(Paragraph("<b>DETALLE DE LA COMPRA</b>", styles['Heading3']))
    elements.append(Spacer(1, 0.1*inch))
    
    # Encabezados de la tabla
    detalle_data = [['Producto', 'Cantidad', 'Precio Unit.', 'Subtotal']]
    
    # Obtener detalles
    detalles = DetalleVenta.objects.filter(venta=venta)
    for detalle in detalles:
        detalle_data.append([
            detalle.descripcion,
            str(detalle.cantidad),
            f"${detalle.precio_unitario:,.0f}",
            f"${detalle.subtotal:,.0f}"
        ])
    
    detalle_table = Table(detalle_data, colWidths=[3*inch, 1*inch, 1.5*inch, 1.5*inch])
    detalle_table.setStyle(TableStyle([
        # Encabezado
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        
        # Contenido
        ('ALIGN', (1, 1), (1, -1), 'CENTER'),
        ('ALIGN', (2, 1), (-1, -1), 'RIGHT'),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9f9f9')]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
        ('TOPPADDING', (0, 1), (-1, -1), 8),
    ]))
    
    elements.append(detalle_table)
    elements.append(Spacer(1, 0.2*inch))
    
    # ===== TOTALES =====
    totales_data = [
        ['Subtotal:', f"${venta.subtotal:,.0f}"],
        ['Descuento:', f"${venta.descuento:,.0f}"],
        ['IVA (19%):', f"${venta.iva:,.0f}"],
        ['TOTAL:', f"${venta.total:,.0f}"],
    ]
    
    totales_table = Table(totales_data, colWidths=[5*inch, 2*inch])
    totales_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, -2), 'Helvetica'),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -2), 11),
        ('FONTSIZE', (0, -1), (-1, -1), 14),
        ('TEXTCOLOR', (0, -1), (-1, -1), colors.HexColor('#667eea')),
        ('LINEABOVE', (0, -1), (-1, -1), 2, colors.HexColor('#667eea')),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
    ]))
    
    elements.append(totales_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # ===== CÓDIGO QR =====
    # Datos para el QR (simulación de link de pago)
    qr_data = f"https://vetcare.cl/pago/verificar/{venta.numero_documento}"
    qr_buffer = generar_codigo_qr(qr_data)
    
    # Guardar temporalmente el QR
    qr_path = f"/tmp/qr_{venta.numero_documento}.png"
    with open(qr_path, 'wb') as f:
        f.write(qr_buffer.read())
    
    # Agregar QR al PDF
    elements.append(Paragraph("<b>Código QR de Verificación</b>", styles['Heading4']))
    elements.append(Paragraph("Escanea para verificar el pago", styles['Normal']))
    elements.append(Spacer(1, 0.1*inch))
    
    qr_image = Image(qr_path, width=2*inch, height=2*inch)
    elements.append(qr_image)
    
    # ===== NOTA AL PIE =====
    elements.append(Spacer(1, 0.3*inch))
    elements.append(Paragraph("Gracias por su compra", style_right))
    elements.append(Paragraph("🐾 Cuidando de tus mascotas con amor", styles['Normal']))
    
    # Construir PDF
    doc.build(elements)
    
    # Limpiar archivo temporal de QR
    if os.path.exists(qr_path):
        os.remove(qr_path)
    
    buffer.seek(0)
    return buffer


def enviar_pdf_por_email(venta, pdf_buffer):
    """
    Envía el PDF de la boleta/factura por email al cliente
    """
    tipo_doc = venta.get_tipo_documento_display()
    
    subject = f'{tipo_doc} N° {venta.numero_documento} - VetCare'
    
    message = f"""
    Estimado/a {venta.cliente.get_full_name()},
    
    Adjuntamos su {tipo_doc.lower()} de compra en VetCare.
    
    Detalles de la compra:
    - Número de documento: {venta.numero_documento}
    - Fecha: {venta.fecha.strftime('%d/%m/%Y %H:%M')}
    - Total: ${venta.total:,.0f}
    - Método de pago: {venta.get_metodo_pago_display()}
    
    Puede escanear el código QR incluido en el documento para verificar el pago.
    
    ¡Gracias por su compra!
    
    Atentamente,
    Equipo VetCare
    🐾 Cuidando de tus mascotas con amor
    """
    
    email = EmailMessage(
        subject=subject,
        body=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[venta.cliente.email],
    )
    
    # Adjuntar PDF
    pdf_buffer.seek(0)
    email.attach(
        f'{tipo_doc}_{venta.numero_documento}.pdf',
        pdf_buffer.read(),
        'application/pdf'
    )
    
    # Enviar
    email.send()
    
    return True
