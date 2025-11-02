# Fichier: pdf_analysis_report.py (v5.0 - Refactor b Platypus)
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT # 🟢 ISLA7: Jbna hwayej jdad
from datetime import datetime
import io
import base64
from itertools import groupby

class AnalysisPDFGenerator:
    def __init__(self, file_path, app_settings=None):
        """
        🟢 ISLA7 (v5.0): Khedam b Platypus.
        - file_path momkin ikon HttpResponse awla 'filename.pdf'.
        - Ma bqach 'self.c' (canvas) wla 'self.y_cursor'.
        - Zdna 'self.story' (hiyya list d l-element li ghaytbna f PDF).
        """
        self.file_path = file_path
        self.width, self.height = A4
        self.settings = app_settings or {}
        
        # L-lista li ghaytjme3 fiha l-PDF
        self.story = []

        # Styles (b7al l-qdam + zda chi 7wayej)
        self.styles = getSampleStyleSheet()
        self.style_normal = self.styles['Normal']
        self.style_normal.fontSize = 10
        self.style_bold = self.styles.get('Heading3', self.styles['Heading2'])
        self.style_bold.fontSize = 11

        # 🟢 ISLA7: Styles jdad mzyanin l Platypus
        self.style_title = ParagraphStyle(
            name='Title',
            parent=self.styles['Heading1'],
            fontSize=18,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#4E5D6C"),
            spaceAfter=0.5*cm
        )
        self.style_subtitle = ParagraphStyle(
            name='Subtitle',
            parent=self.style_normal,
            fontSize=11,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#222222"),
            spaceAfter=1*cm
        )
        self.style_section_title = ParagraphStyle(
            name='SectionTitle',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor("#222222"),
            spaceAfter=0.5*cm
        )
        self.style_client_name = ParagraphStyle(
            name='ClientName',
            parent=self.styles['Heading3'],
            fontSize=12,
            textColor=colors.HexColor("#375A7F"), # color_secondary
            spaceAfter=0.2*cm
        )
        self.style_client_info = ParagraphStyle(
            name='ClientInfo',
            parent=self.style_normal,
            fontSize=10,
            spaceAfter=0.3*cm
        )
        
        # Alwan
        self.color_primary = colors.HexColor("#4E5D6C")
        self.color_secondary = colors.HexColor("#375A7F")
        self.color_text = colors.HexColor("#222222")
        self.color_light_text = colors.HexColor("#FFFFFF")
        self.color_grid = colors.HexColor("#EEEEEE")

    def _footer(self, canvas, doc):
        """
        🟢 ISLA7 (v5.0): Had l-function hiya l-footer.
        Kay3eyet liha Platypus f kol page bohdo.
        """
        canvas.saveState()
        canvas.setFont('Helvetica', 9)
        canvas.setFillColor(colors.grey)
        
        # doc.page kay3tina raqem l-page
        page_str = f"Page {doc.page}"
        
        # Kan7esbo l-wst d l-page (b margin)
        canvas.drawCentredString(doc.leftMargin + doc.width / 2, 1*cm, page_str)
        canvas.restoreState()

    def _build_title(self, start_date, end_date):
        """
        🟢 ISLA7 (v5.0): Katbni l-3onwan o katzido l 'self.story'
        """
        self.story.append(Paragraph("Rapport d'Analyse (Bilan)", self.style_title))
        self.story.append(Paragraph(f"Période du {start_date} au {end_date}", self.style_subtitle))
        # Ma bqach y_cursor -= ...

    def _build_summary(self, summary_data):
        """
        🟢 ISLA7 (v5.0): Katbni l-Résumé.
        """
        self.story.append(Paragraph("1. Résumé du Bilan", self.style_section_title))

        data = [
            ['Total Dakhil:', f"{summary_data.get('total_dakhil', 0):,.2f} DH"],
            ['Total Masarif:', f"{summary_data.get('total_masarif', 0):,.2f} DH"],
            ['Bilan Final (Cash):', f"{summary_data.get('bilan_final', 0):,.2f} DH"],
            ['Profit Net (Bénéfice):', f"{summary_data.get('profit_net', 0):,.2f} DH"],
        ]
        
        # L-Code d l-Table bqa nefsso (howa déja Platypus)
        t = Table(data, colWidths=[6*cm, 11*cm])
        style = TableStyle([
            ('FONTNAME', (0,0), (-1,-1), 'Helvetica'),
            ('FONTSIZE', (0,0), (-1,-1), 11),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('TEXTCOLOR', (1,0), (1,0), colors.green),
            ('TEXTCOLOR', (1,1), (1,1), colors.red),
            ('TEXTCOLOR', (1,2), (1,2), colors.blue if summary_data.get('bilan_final', 0) > 0 else colors.red),
            ('TEXTCOLOR', (1,3), (1,3), colors.darkblue),
            ('FONTNAME', (0,2), (1,3), 'Helvetica-Bold'),
            ('FONTSIZE', (0,2), (1,3), 12),
            ('BOX', (0,0), (-1,-1), 1, self.color_primary),
            ('INNERGRID', (0,0), (-1,-1), 0.25, self.color_primary),
            ('BOTTOMPADDING', (0,0), (-1,-1), 8),
            ('TOPPADDING', (0,0), (-1,-1), 8),
        ])
        t.setStyle(style)
        
        self.story.append(t)
        self.story.append(Spacer(1, 1*cm)) # Zid espace mor l-table

    def _build_graphs(self, chart_expenses_b64, chart_entrances_b64):
        """
        🟢 ISLA7 (v5.0): Kaybni l-Graphs.
        Kansta3mlo Table bla 7dod bash n7tohom 7da ba3dhom.
        """
        self.story.append(Paragraph("2. Graphs d'Analyse", self.style_section_title))

        img_exp = None
        img_ent = None
        graph_width = (self.width - 6*cm) / 2 # 6cm = 2*margin + 2*padding
        graph_height = graph_width * 0.75

        if chart_expenses_b64:
            try:
                img_exp_data = io.BytesIO(base64.b64decode(chart_expenses_b64))
                # Kansta3mlo 'Image' flowable (mach 'ImageReader')
                img_exp = Image(img_exp_data, width=graph_width, height=graph_height)
            except Exception as e:
                print(f"Error decoding expense chart: {e}")

        if chart_entrances_b64:
            try:
                img_ent_data = io.BytesIO(base64.b64decode(chart_entrances_b64))
                img_ent = Image(img_ent_data, width=graph_width, height=graph_height)
            except Exception as e:
                print(f"Error decoding entrance chart: {e}")

        # Ila ma lqach tswira, kaydir blasa khawya (Spacer)
        if not img_exp: 
            img_exp = Spacer(graph_width, graph_height)
        if not img_ent: 
            img_ent = Spacer(graph_width, graph_height)

        # 🟢 L-7el bash n7tohom 7da ba3dhom: Table
        graph_table = Table(
            [[img_exp, img_ent]], 
            colWidths=[graph_width + 0.5*cm, graph_width + 0.5*cm],
            style=[('VALIGN', (0,0), (-1,-1), 'TOP')] # Bach ibdaw mn l-foq
        )
        
        self.story.append(graph_table)
        self.story.append(Spacer(1, 1*cm))

    def _build_details_table(self, title, headers, data, col_widths, color_hex=None):
        """
        🟢 ISLA7 (v5.0): Function jdida katbni l-jadawil b 2.
        """
        if color_hex is None:
            color_hex = self.color_primary
        if isinstance(color_hex, str):
            color_hex = colors.HexColor(color_hex)

        if title:
            self.story.append(Paragraph(title, self.style_section_title))

        table_data = [headers] + data
        
        # 🟢 ISLA7: 'repeatRows=1' mohima, kat3awed l-header ila l-page tqesmat
        t = Table(table_data, colWidths=col_widths, repeatRows=1) 
        
        style = TableStyle([
            ('BACKGROUND', (0,0), (-1,0), color_hex),
            ('TEXTCOLOR', (0,0), (-1,0), self.color_light_text),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,0), 10),
            ('FONTNAME', (0,1), (-1,-1), 'Helvetica'),
            ('FONTSIZE', (0,1), (-1,-1), 9),
            ('BACKGROUND', (0,1), (-1,-1), self.color_grid), # Zado lon l grid
            ('ALIGN', (-1,0), (-1,-1), 'RIGHT'), # Montant 3la limn
            ('ALIGN', (0,0), (-2,-1), 'LEFT'), # Kolchi 3la lisr
            ('LINEBELOW', (0,0), (-1,0), 1, color_hex),
            ('BOX', (0,0), (-1,-1), 1, color_hex),
            ('INNERGRID', (0,1), (-1,-1), 0.25, colors.grey), # Grid dakhili
            ('BOTTOMPADDING', (0,0), (-1,-1), 6),
            ('TOPPADDING', (0,0), (-1,-1), 6),
        ])
        t.setStyle(style)
        
        self.story.append(t)
        self.story.append(Spacer(1, 1*cm))

    def _build_client_details(self, transactions_list):
        """
        🟢 ISLA7 (v5.0): Kaybni l-block d l-clients
        Ma bqach l-mochkil d 'if self.y_cursor < ...'
        """
        self.story.append(Paragraph("5. Détails des Transactions par Client (f l-période)", self.style_section_title))
        
        if not transactions_list:
            self.story.append(Paragraph("Pas de transactions clients trouvées f had l-période.", self.style_normal))
            self.story.append(Spacer(1, 1*cm))
            return

        # Kan-groupiw b nefs l-tariqa
        for client, transactions in groupby(transactions_list, key=lambda tx: tx.client):
            
            # 🟢 ISLA7: Kansta3mlo Paragraphs l smia d l-client
            self.story.append(Paragraph(f"Client: {client.name} (ID: {client.id})", self.style_client_name))
            self.story.append(Paragraph(f"Tél: {client.tel or 'N/A'} | Adresse: {client.address or 'N/A'}", self.style_client_info))

            tx_headers = ['Date', 'Détails', 'Montant', 'Avance', 'P. Bois', 'P. Chant', 'Liv.', 'Acc.', 'Profit']
            tx_data = []
            for t in list(transactions): # 🟢 ISLA7: Khass ndiro list() 7it groupby iterator
                tx_data.append([
                    t.date, t.details or "", f"{t.amount:,.2f}", f"{t.avance:,.2f}",
                    f"{t.prix_bois:,.2f}", f"{t.prix_chant:,.2f}", 
                    f"{t.frais_livraison:,.2f}", f"{t.accessoires:,.2f}",
                    f"{t.profit:,.2f}"
                ])
            
            # 🟢 ISLA7: L-3rd total howa 17cm (21cm - 2*margin)
            tx_col_widths = [1.8*cm, 3.7*cm, 2*cm, 2*cm, 1.5*cm, 1.5*cm, 1.5*cm, 1.5*cm, 1.5*cm] 
            
            # Kanbniw l-Table
            t = Table([tx_headers] + tx_data, colWidths=tx_col_widths, repeatRows=1)
            style = TableStyle([
                ('BACKGROUND', (0,0), (-1,0), self.color_primary),
                ('TEXTCOLOR', (0,0), (-1,0), self.color_light_text),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('FONTSIZE', (0,0), (-1,0), 9), # Sgherna l-font chwia
                ('FONTNAME', (0,1), (-1,-1), 'Helvetica'),
                ('FONTSIZE', (0,1), (-1,-1), 8), # Sgherna l-font chwia
                ('BACKGROUND', (0,1), (-1,-1), self.color_grid),
                ('ALIGN', (2,0), (-1,-1), 'RIGHT'), # Men l-montant l l-kher
                ('BOX', (0,0), (-1,-1), 1, self.color_primary),
                ('INNERGRID', (0,0), (-1,-1), 0.25, colors.grey),
                ('BOTTOMPADDING', (0,0), (-1,-1), 5),
                ('TOPPADDING', (0,0), (-1,-1), 5),
            ])
            t.setStyle(style)
            
            self.story.append(t)
            self.story.append(Spacer(1, 0.7*cm)) # Espace bin kol client

    def generate_report(self,
                        start_date,
                        end_date,
                        summary,
                        chart_expenses,
                        chart_entrances,
                        expenses_list,
                        entrances_list,
                        all_transactions 
                        ):
        
        """
        🟢 ISLA7 (v5.0): Hada howa l-Moteur jdid.
        1. Kaybda SimpleDocTemplate.
        2. Kay3eyet l l-functions _build_... bash i3emro 'self.story'.
        3. Kaybni l-PDF f l-kher b 'doc.build()'.
        """
        
# ... f l-function generate_report:

        # 1. Kanbdaw l-document (f nefs l-file_path li ja mn view)
        doc = SimpleDocTemplate(self.file_path, pagesize=A4,
                                leftMargin=2*cm, rightMargin=2*cm,
                                topMargin=2*cm, bottomMargin=2*cm,
                                title=f"Rapport d'Analyse {start_date} à {end_date}") # 🟢 ZEDNAH HNA
        
        # ⛔️ O 7YED DAK L-STR d "doc.setTitle(...)"

        # 2. Kanbniw l-Story (l-7kaya d l-PDF)
        self._build_title(start_date, end_date)
        self._build_summary(summary)
        self._build_graphs(chart_expenses, chart_entrances)

        # --- Dépenses ---
        exp_headers = ['Catégorie', 'Total (DH)']
        exp_data = []
        for item in expenses_list or []:
            # L-Code dyalek l-qdim kan mzyan
            if isinstance(item, dict):
                cat = item.get('category', '')
                tot = item.get('total', 0)
            else:
                cat = getattr(item, 'category', '')
                tot = getattr(item, 'total', 0)
            exp_data.append([cat, f"{tot:,.2f}"])
        
        # Kansta3mlo l-function l-jdida dyalna
        self._build_details_table("3. Détails des Dépenses", exp_headers, exp_data, [14*cm, 3*cm], self.color_primary)

        # --- Entrées ---
        ent_headers = ['Date', 'Source', 'Montant (DH)']
        ent_data = []
        for e in entrances_list or []:
            if isinstance(e, dict):
                date = e.get('date', '')
                source = e.get('source', '')
                amount = e.get('amount', 0)
            else:
                date = getattr(e, 'date', '')
                source = getattr(e, 'get_source_display', lambda: getattr(e, 'source', 'N/A'))()
                amount = getattr(e, 'amount', 0)
            ent_data.append([date, source, f"{amount:,.2f}"])
        
        self._build_details_table("4. Détails des Entrées", ent_headers, ent_data, [3*cm, 11*cm, 3*cm], self.color_secondary)

        # --- Détails Clients ---
        self._build_client_details(all_transactions)
        
        # 3. Kanbniw l-PDF (o kanzido l-footer)
        try:
            doc.build(self.story, onFirstPage=self._footer, onLaterPages=self._footer)
        except Exception as e:
            print(f"Erreur f l-build d Platypus: {e}")
            # Momkin t-raise l-exception ila bghiti l-view tchedha
            raise e

        # ⛔️ MA BQACH: c.showPage() o c.save()