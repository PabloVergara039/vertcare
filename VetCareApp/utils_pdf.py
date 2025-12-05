"""
Utilidades para generar PDFs de boletas y facturas con código QR
"""
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.pdfgen import canvas
from io import BytesIO
import qrcode
from datetime import datetime


class GeneradorPDF:
    """
    Clase para generar PDFs de boletas y facturas
    """
    
    # Datos de la veterinaria
    NOMBRE_LOCAL = "VetCare - Clínica Veterinaria"
    RUT_LOCAL = "76.123.456-7"
    DIRECCION_LOCAL = "Av. Principal #123, Colbún, Maule"
    TELEFONO_LOCAL = "+56 9 1234 5678"
    EMAIL_LOCAL = "contacto@vetcare.cl"
    
    def __init__(self, venta, detalles):
        """
        Inicializa el generador con los datos de la venta
        
        Args:
            venta: Objeto Venta
            detalles: QuerySet de DetalleVenta
        """
        self.venta = venta
        self.detalles = detalles
        self.buffer = BytesIO()
    
    def generar_qr(self, datos_pago):
        """
        Genera un código QR con los datos de pago
        
        Args:
            datos_pago: String con los datos del pago
        
        Returns:
            BytesIO con la imagen del QR
        """
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(datos_pago)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        img_buffer = BytesIO()
        img.save(img_buffer, format='PNG')
        img_buffer.seek(0)
        
        return img_buffer
    
    def generar_pdf(self):
        """
        Genera el PDF completo de la boleta o factura
        
        Returns:
            BytesIO con el PDF generado
        """
        # Crear el documento PDF
        doc = SimpleDocTemplate(
            self.buffer,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18,
        )
        
        # Contenedor para los elementos del PDF
        elements = []
        
        # Estilos
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2C3E50'),
            spaceAfter=30,
            alignment=1  # Centrado
        )
        
        # Tipo de documento
        tipo_doc = "BOLETA" if self.venta.tipo_documento == 'boleta' else "FACTURA"
        elements.append(Paragraph(tipo_doc, title_style))
        elements.append(Spacer(1, 12))
        
        # Información de la veterinaria
        data_local = [
            [Paragraph('<b>' + self.NOMBRE_LOCAL + '</b>', styles['Normal'])],
            [f'RUT: {self.RUT_LOCAL}'],
            [f'Dirección: {self.DIRECCION_LOCAL}'],
            [f'Teléfono: {self.TELEFONO_LOCAL}'],
            [f'Email: {self.EMAIL_LOCAL}'],
        ]
        
        tabla_local = Table(data_local, colWidths=[5*inch])
        tabla_local.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(tabla_local)
        elements.append(Spacer(1, 20))
        
        # Información del documento
        data_doc = [
            ['N° Documento:', self.venta.numero_documento],
            ['Fecha:', self.venta.fecha.strftime('%d/%m/%Y %H:%M')],
            ['Método de Pago:', self.venta.get_metodo_pago_display()],
        ]
        
        tabla_doc = Table(data_doc, colWidths=[2*inch, 3*inch])
        tabla_doc.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ]))
        elements.append(tabla_doc)
        elements.append(Spacer(1, 20))
        
        # Información del cliente
        cliente = self.venta.cliente
        if cliente:
            data_cliente = [
                ['DATOS DEL CLIENTE'],
                ['Nombre:', cliente.get_full_name()],
                ['RUT:', cliente.rut],
                ['Email:', cliente.email],
                ['Teléfono:', cliente.telefono or 'No especificado'],
            ]
            
            tabla_cliente = Table(data_cliente, colWidths=[2*inch, 3*inch])
            tabla_cliente.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('SPAN', (0, 0), (1, 0)),
                ('ALIGN', (0, 0), (1, 0), 'CENTER'),
                ('BACKGROUND', (0, 0), (1, 0), colors.HexColor('#3498DB')),
                ('TEXTCOLOR', (0, 0), (1, 0), colors.whitesmoke),
                ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ]))
            elements.append(tabla_cliente)
            elements.append(Spacer(1, 20))
        
        # Detalle de productos/servicios
        data_detalle = [['Descripción', 'Cantidad', 'P. Unitario', 'Subtotal']]
        
        for detalle in self.detalles:
            data_detalle.append([
                detalle.descripcion,
                str(detalle.cantidad),
                f'${detalle.precio_unitario:,.0f}',
                f'${detalle.subtotal:,.0f}'
            ])
        
        tabla_detalle = Table(data_detalle, colWidths=[3*inch, 0.8*inch, 1*inch, 1*inch])
        tabla_detalle.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498DB')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('ALIGN', (0, 1), (0, -1), 'LEFT'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ]))
        elements.append(tabla_detalle)
        elements.append(Spacer(1, 20))
        
        # Totales
        data_totales = [
            ['Subtotal:', f'${self.venta.subtotal:,.0f}'],
            ['Descuento:', f'${self.venta.descuento:,.0f}'],
            ['IVA (19%):', f'${self.venta.iva:,.0f}'],
            ['TOTAL:', f'${self.venta.total:,.0f}'],
        ]
        
        tabla_totales = Table(data_totales, colWidths=[3.8*inch, 1.2*inch])
        tabla_totales.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, -1), (-1, -1), 12),
            ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#27AE60')),
            ('TEXTCOLOR', (0, -1), (-1, -1), colors.whitesmoke),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ]))
        elements.append(tabla_totales)
        elements.append(Spacer(1, 30))
        
        # Generar código QR con datos de pago
        datos_qr = f"VETCARE|{self.venta.numero_documento}|{self.venta.total}|{self.venta.fecha.strftime('%d%m%Y')}"
        qr_buffer = self.generar_qr(datos_qr)
        
        # Agregar QR al PDF
        qr_imagen = Image(qr_buffer, width=1.5*inch, height=1.5*inch)
        
        data_qr = [
            ['Escanea para pagar:'],
            [qr_imagen],
        ]
        
        tabla_qr = Table(data_qr, colWidths=[5*inch])
        tabla_qr.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
        ]))
        elements.append(tabla_qr)
        elements.append(Spacer(1, 20))
        
        # Mensaje de agradecimiento
        mensaje = Paragraph(
            '<para align=center><i>¡Gracias por confiar en VetCare!<br/>Su mascota es nuestra prioridad.</i></para>',
            styles['Normal']
        )
        elements.append(mensaje)
        
        # Construir el PDF
        doc.build(elements)
        
        # Retornar el buffer al inicio
        self.buffer.seek(0)
        
        return self.buffer
    
    def guardar_pdf(self, nombre_archivo):
        """
        Guarda el PDF en un archivo
        
        Args:
            nombre_archivo: Nombre del archivo a guardar
        """
        pdf = self.generar_pdf()
        
        with open(nombre_archivo, 'wb') as f:
            f.write(pdf.read())
        
        return nombre_archivo
