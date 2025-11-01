# Fichier: pdf_generator.py (v4.0 - Rjo3 l-l-Design l-Basit w l-Mdmon)
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from datetime import datetime

class PDFGenerator:
    def __init__(self, file_path, app_settings):
        self.c = canvas.Canvas(file_path, pagesize=A4)
        self.width, self.height = A4
        self.settings = app_settings 
        self.y_cursor = self.height - 2*cm
        
        self.styles = getSampleStyleSheet()
        self.style_normal = self.styles['Normal']
        self.style_bold = self.styles['Heading3']
        
        self.color_primary = colors.HexColor("#4E5D6C") 
        self.color_secondary = colors.HexColor("#375A7F") 
        self.color_text = colors.HexColor("#222222")
        self.color_light_text = colors.HexColor("#FFFFFF")

    def _draw_header(self, client_name):
        self.c.setFont('Helvetica-Bold', 16)
        self.c.drawString(2*cm, self.y_cursor, "RELEVÉ DE COMPTE CLIENT")
        self.c.setFont('Helvetica', 10)
        self.c.drawRightString(self.width - 2*cm, self.y_cursor, f"Date: {datetime.now().strftime('%Y-%m-%d')}")
        self.y_cursor -= 1.5*cm

        # Info dial l-Ma7al (mn l-config)
        self.c.setFont('Helvetica-Bold', 12)
        self.c.drawString(2*cm, self.y_cursor, self.settings.company_name)
        self.y_cursor -= 0.5*cm
        self.c.setFont('Helvetica', 10)
        self.c.drawString(2*cm, self.y_cursor, self.settings.company_address or "")
        self.y_cursor -= 0.5*cm
        self.c.drawString(2*cm, self.y_cursor, f"Tél: {self.settings.company_tel or ''}")
        self.y_cursor -= 1*cm

        # Info dial l-Client
        self.c.setFont('Helvetica-Bold', 12)
        self.c.drawString(self.width / 2, self.y_cursor, "Client:")
        self.c.setFont('Helvetica', 10)
        self.y_cursor -= 0.5*cm
        self.c.drawString(self.width / 2, self.y_cursor, client_name)
        
        self.y_cursor -= 1.5*cm
        self.c.line(2*cm, self.y_cursor, self.width - 2*cm, self.y_cursor)
        self.y_cursor -= 1*cm

    def _draw_table_transactions(self, data):
        self.c.setFont('Helvetica-Bold', 12)
        self.c.drawString(2*cm, self.y_cursor, "1. Détails des Commandes (Transactions)")
        self.y_cursor -= 1*cm

        headers = ['Date', 'Catégorie', 'Détails', 'Montant (DH)']
        table_data = [headers] + data
        
        # 🟢 ISLA7 (v4.0): Hna kan l-ghalat l-qdim (19cm), daba (17cm)
        col_widths = [3*cm, 3.5*cm, 7.5*cm, 3*cm] # Total 17cm
        t = Table(table_data, colWidths=col_widths)
        
        style = TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#444444")),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,0), 10),
            ('FONTNAME', (0,1), (-1,-1), 'Helvetica'),
            ('FONTSIZE', (0,1), (-1,-1), 9),
            ('ALIGN', (3,0), (3,-1), 'RIGHT'),
            ('BOX', (0,0), (-1,-1), 1, colors.black),
            ('INNERGRID', (0,0), (-1,-1), 0.25, colors.black),
            ('BOTTOMPADDING', (0,0), (-1,-1), 6),
            ('TOPPADDING', (0,0), (-1,-1), 6),
        ])
        t.setStyle(style)
        
        t.wrapOn(self.c, self.width, self.height)
        t.drawOn(self.c, 2*cm, self.y_cursor - t._height)
        self.y_cursor -= (t._height + 1*cm)

    def _draw_table_paiements(self, data):
        self.c.setFont('Helvetica-Bold', 12)
        self.c.drawString(2*cm, self.y_cursor, "2. Détails des Paiements (Avances & Paiements Libres)")
        self.y_cursor -= 1*cm

        headers = ['Date', 'Type/Notes', 'Montant (DH)']
        table_data = [headers] + data
        
        # 🟢 ISLA7 (v4.0): Hna kan l-ghalat l-qdim (19cm), daba (17cm)
        col_widths = [3*cm, 11*cm, 3*cm] # Total 17cm
        t = Table(table_data, colWidths=col_widths)
        
        style = TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#00698f")),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,0), 10),
            ('FONTNAME', (0,1), (-1,-1), 'Helvetica'),
            ('FONTSIZE', (0,1), (-1,-1), 9),
            ('ALIGN', (2,0), (2,-1), 'RIGHT'),
            ('BOX', (0,0), (-1,-1), 1, colors.black),
            ('INNERGRID', (0,0), (-1,-1), 0.25, colors.black),
            ('BOTTOMPADDING', (0,0), (-1,-1), 6),
            ('TOPPADDING', (0,0), (-1,-1), 6),
        ])
        t.setStyle(style)
        
        t.wrapOn(self.c, self.width, self.height)
        t.drawOn(self.c, 2*cm, self.y_cursor - t._height)
        self.y_cursor -= (t._height + 1.5*cm)

    def _draw_summary(self, total_cmd, total_paye, solde):
        table_x_start = self.width / 2
        data = [
            ['Total Commandes:', f"{total_cmd:,.2f} DH"],
            ['Total Payé:', f"{total_paye:,.2f} DH"],
            ['SOLDE FINAL:', f"{solde:,.2f} DH"],
        ]
        col_widths = [6*cm, 4*cm]
        t = Table(data, colWidths=col_widths)
        solde_color = colors.red if solde > 0 else colors.green
        style = TableStyle([
            ('FONTNAME', (0,0), (-1,-1), 'Helvetica'),
            ('FONTSIZE', (0,0), (-1,-1), 11),
            ('ALIGN', (0,0), (-1,-1), 'RIGHT'),
            ('FONTNAME', (0,2), (-1,2), 'Helvetica-Bold'),
            ('FONTSIZE', (0,2), (-1,2), 14),
            ('TEXTCOLOR', (0,2), (-1,2), solde_color),
            ('BACKGROUND', (0,2), (-1,2), colors.HexColor("#EEEEEE")),
            ('BOX', (0,0), (-1,-1), 1, colors.black),
            ('INNERGRID', (0,0), (-1,-1), 0.25, colors.black),
            ('BOTTOMPADDING', (0,0), (-1,-1), 8),
            ('TOPPADDING', (0,0), (-1,-1), 8),
        ])
        t.setStyle(style)
        t.wrapOn(self.c, self.width, self.height)
        t.drawOn(self.c, table_x_start, self.y_cursor - t._height)

    # 🟢 ISLA7 (v4.0): L-Function l-assliya
    def generate_statement(self, client_name, transactions_data, paiements_data, summary_data):
        self.c.setTitle(f"Relevé - {client_name}")
        
        self._draw_header(client_name)
        
        self._draw_table_transactions(transactions_data)
        self._draw_table_paiements(paiements_data)
        
        self._draw_summary(summary_data['total_cmd'], summary_data['total_paye'], summary_data['solde'])
        
        self.c.showPage()
        self.c.save()