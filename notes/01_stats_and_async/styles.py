"""
Styles and Flowable component generators for the Week 1 Probability Textbook PDF.
Optimized for 504pt printable width (Letter size with 54pt margins).
"""

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable, Preformatted
)

# --- Color Palette ---
COLOR_PRIMARY = colors.HexColor("#1E3A8A")     # Dark Navy
COLOR_SECONDARY = colors.HexColor("#2563EB")   # Royal Blue
COLOR_ACCENT = colors.HexColor("#0D9488")      # Deep Teal
COLOR_DARK = colors.HexColor("#1E293B")        # Slate 800
COLOR_TEXT = colors.HexColor("#334155")        # Slate 700
COLOR_MUTED = colors.HexColor("#64748B")       # Slate 500
COLOR_LIGHT_BG = colors.HexColor("#F8FAFC")    # Slate 50
COLOR_BORDER = colors.HexColor("#E2E8F0")      # Slate 200
COLOR_WARN_BG = colors.HexColor("#FFFBEB")     # Amber 50
COLOR_WARN_BORDER = colors.HexColor("#D97706") # Amber 600
COLOR_INFO_BG = colors.HexColor("#EFF6FF")     # Blue 50
COLOR_INFO_BORDER = colors.HexColor("#3B82F6") # Blue 500
COLOR_TEAL_BG = colors.HexColor("#F0FDFA")     # Teal 50
COLOR_TEAL_BORDER = colors.HexColor("#0D9488") # Teal 600
COLOR_CODE_BG = colors.HexColor("#F1F5F9")     # Slate 100

def get_textbook_styles():
    base_styles = getSampleStyleSheet()
    
    styles = {
        'DocTitle': ParagraphStyle(
            'DocTitle',
            parent=base_styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=26,
            leading=32,
            textColor=COLOR_PRIMARY,
            alignment=0, # Left-aligned
            spaceAfter=8
        ),
        'DocSubtitle': ParagraphStyle(
            'DocSubtitle',
            parent=base_styles['Normal'],
            fontName='Helvetica',
            fontSize=12,
            leading=16,
            textColor=COLOR_MUTED,
            spaceAfter=15
        ),
        'ChapterHeader': ParagraphStyle(
            'ChapterHeader',
            parent=base_styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=18,
            leading=22,
            textColor=COLOR_PRIMARY,
            spaceBefore=14,
            spaceAfter=8,
            keepWithNext=True
        ),
        'SectionHeader': ParagraphStyle(
            'SectionHeader',
            parent=base_styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=13,
            leading=17,
            textColor=COLOR_DARK,
            spaceBefore=12,
            spaceAfter=5,
            keepWithNext=True
        ),
        'SubsectionHeader': ParagraphStyle(
            'SubsectionHeader',
            parent=base_styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=10.5,
            leading=14,
            textColor=COLOR_SECONDARY,
            spaceBefore=8,
            spaceAfter=4,
            keepWithNext=True
        ),
        'Body': ParagraphStyle(
            'Body',
            parent=base_styles['Normal'],
            fontName='Helvetica',
            fontSize=9.5,
            leading=13.5,
            textColor=COLOR_TEXT,
            spaceAfter=6
        ),
        'BodyBold': ParagraphStyle(
            'BodyBold',
            parent=base_styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=9.5,
            leading=13.5,
            textColor=COLOR_DARK,
            spaceAfter=6
        ),
        'Bullet': ParagraphStyle(
            'Bullet',
            parent=base_styles['Normal'],
            fontName='Helvetica',
            fontSize=9.5,
            leading=13.5,
            textColor=COLOR_TEXT,
            leftIndent=15,
            firstLineIndent=-10,
            spaceAfter=4
        ),
        'MathDisplay': ParagraphStyle(
            'MathDisplay',
            parent=base_styles['Normal'],
            fontName='Courier-BoldOblique',
            fontSize=9.5,
            leading=13.5,
            textColor=COLOR_PRIMARY,
            alignment=1, # Center
            spaceBefore=4,
            spaceAfter=4
        ),
        'CodeText': ParagraphStyle(
            'CodeText',
            parent=base_styles['Normal'],
            fontName='Courier',
            fontSize=7.8,
            leading=10.2,
            textColor=COLOR_DARK
        ),
        'CalloutTitle': ParagraphStyle(
            'CalloutTitle',
            parent=base_styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=9.5,
            leading=12.5,
            textColor=COLOR_DARK,
            spaceAfter=3
        ),
        'CalloutBody': ParagraphStyle(
            'CalloutBody',
            parent=base_styles['Normal'],
            fontName='Helvetica',
            fontSize=8.8,
            leading=12.2,
            textColor=COLOR_TEXT
        ),
        'TableHeader': ParagraphStyle(
            'TableHeader',
            parent=base_styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=8.5,
            leading=11,
            textColor=colors.white,
            alignment=0
        ),
        'TableCell': ParagraphStyle(
            'TableCell',
            parent=base_styles['Normal'],
            fontName='Helvetica',
            fontSize=8.5,
            leading=11.5,
            textColor=COLOR_TEXT
        ),
        'TableCellBold': ParagraphStyle(
            'TableCellBold',
            parent=base_styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=8.5,
            leading=11.5,
            textColor=COLOR_DARK
        )
    }
    return styles

STYLES = get_textbook_styles()

def create_callout(text, title=None, kind="info", width=504):
    """
    Creates a styled callout box with a colored left accent border.
    kind: 'info' (blue), 'theorem' (teal), 'warning' (amber), 'proof' (slate)
    """
    if kind == "theorem":
        bg_col = COLOR_TEAL_BG
        border_col = COLOR_TEAL_BORDER
        badge_text = f"<b>THEOREM & FORMAL DEFINITION: {title}</b>" if title else "<b>FORMAL DEFINITION</b>"
    elif kind == "warning":
        bg_col = COLOR_WARN_BG
        border_col = COLOR_WARN_BORDER
        badge_text = f"<b>CRITICAL PITFALL & FALLACY: {title}</b>" if title else "<b>CRITICAL WARNING</b>"
    elif kind == "proof":
        bg_col = COLOR_LIGHT_BG
        border_col = COLOR_MUTED
        badge_text = f"<b>MATHEMATICAL PROOF: {title}</b>" if title else "<b>RIGOROUS PROOF</b>"
    else: # info
        bg_col = COLOR_INFO_BG
        border_col = COLOR_INFO_BORDER
        badge_text = f"<b>EXECUTIVE TAKEAWAY: {title}</b>" if title else "<b>KEY INSIGHT</b>"

    header_para = Paragraph(badge_text, STYLES['CalloutTitle'])
    body_para = Paragraph(text, STYLES['CalloutBody'])
    content = [header_para, Spacer(1, 2), body_para]
    
    t = Table([[content]], colWidths=[width])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), bg_col),
        ('BOX', (0,0), (-1,-1), 0.5, COLOR_BORDER),
        ('LINELEFT', (0,0), (0,-1), 3.5, border_col),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
    ]))
    return t

def create_math_box(formula_text, equation_num=None, width=504):
    """
    Creates a centered formula box with optional equation numbering.
    """
    if equation_num:
        content = [
            [
                Paragraph("", STYLES['Body']),
                Paragraph(f"<b>{formula_text}</b>", STYLES['MathDisplay']),
                Paragraph(f"<i>({equation_num})</i>", STYLES['CalloutBody'])
            ]
        ]
        col_w = [40, width - 100, 60]
    else:
        content = [[Paragraph(f"<b>{formula_text}</b>", STYLES['MathDisplay'])]]
        col_w = [width]

    t = Table(content, colWidths=col_w)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), COLOR_LIGHT_BG),
        ('BOX', (0,0), (-1,-1), 0.5, COLOR_BORDER),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    return t

def create_code_block(code_text, width=504):
    """
    Creates a formatted code snippet block.
    """
    pre = Preformatted(code_text.strip(), STYLES['CodeText'])
    t = Table([[pre]], colWidths=[width])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), COLOR_CODE_BG),
        ('BOX', (0,0), (-1,-1), 0.75, COLOR_BORDER),
        ('LINELEFT', (0,0), (0,-1), 2.5, COLOR_SECONDARY),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    return t

def create_styled_table(header_row, data_rows, col_widths=None, width=504):
    """
    Creates a clean textbook data table with primary navy header and zebra striping.
    """
    if not col_widths:
        ncols = len(header_row)
        col_widths = [width / ncols] * ncols

    formatted_header = [Paragraph(f"<b>{h}</b>", STYLES['TableHeader']) for h in header_row]
    formatted_data = []
    for row in data_rows:
        formatted_row = []
        for cell in row:
            if isinstance(cell, str):
                formatted_row.append(Paragraph(cell, STYLES['TableCell']))
            else:
                formatted_row.append(cell)
        formatted_data.append(formatted_row)

    table_data = [formatted_header] + formatted_data
    t = Table(table_data, colWidths=col_widths)
    
    style_cmds = [
        ('BACKGROUND', (0,0), (-1,0), COLOR_PRIMARY),
        ('BOX', (0,0), (-1,-1), 0.5, COLOR_BORDER),
        ('GRID', (0,0), (-1,-1), 0.5, COLOR_BORDER),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]
    for r in range(1, len(table_data)):
        if r % 2 == 0:
            style_cmds.append(('BACKGROUND', (0, r), (-1, r), COLOR_LIGHT_BG))
    t.setStyle(TableStyle(style_cmds))
    return t
