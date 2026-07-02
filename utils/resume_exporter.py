import io
import docx
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def convert_markdown_to_pdf(markdown_text: str) -> bytes:
    """Converts a standard markdown resume structure into a clean, professional PDF."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=45,
        leftMargin=45,
        topMargin=45,
        bottomMargin=45
    )
    
    styles = getSampleStyleSheet()
    
    # Custom premium styles for resume elements
    title_style = ParagraphStyle(
        'ResumeTitle',
        parent=styles['Heading1'],
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#0f172a'),  # Dark Slate
        spaceAfter=6,
        alignment=0  # Left aligned
    )
    
    h2_style = ParagraphStyle(
        'ResumeH2',
        parent=styles['Heading2'],
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#1e40af'),  # Deep Navy Blue
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    )
    
    h3_style = ParagraphStyle(
        'ResumeH3',
        parent=styles['Heading3'],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#334155'),  # Slate 700
        spaceBefore=6,
        spaceAfter=2,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'ResumeBody',
        parent=styles['Normal'],
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor('#334155'),  # Slate 700
        spaceAfter=4
    )
    
    bullet_style = ParagraphStyle(
        'ResumeBullet',
        parent=body_style,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=3
    )
    
    elements = []
    
    lines = markdown_text.split('\n')
    for line in lines:
        cleaned = line.strip()
        if not cleaned:
            continue
            
        # Parse titles and headers
        if cleaned.startswith('# '):
            text = cleaned[2:]
            # Replace markdown bold inside title
            text = text.replace('**', '')
            elements.append(Paragraph(text, title_style))
        elif cleaned.startswith('## '):
            text = cleaned[3:]
            text = text.replace('**', '')
            # Add a visual divider spacer before a major section if it's not the first one
            if len(elements) > 1:
                elements.append(Spacer(1, 4))
            elements.append(Paragraph(text.upper(), h2_style))
        elif cleaned.startswith('### '):
            text = cleaned[4:]
            text = text.replace('**', '')
            elements.append(Paragraph(text, h3_style))
        elif cleaned.startswith('- ') or cleaned.startswith('* '):
            text = cleaned[2:]
            # Replace markdown **bold** with HTML tags <b>bold</b> for ReportLab Paragraph
            parts = text.split('**')
            formatted_text = ""
            for idx, part in enumerate(parts):
                if idx % 2 == 1:
                    formatted_text += f"<b>{part}</b>"
                else:
                    formatted_text += part
            elements.append(Paragraph(f"• {formatted_text}", bullet_style))
        else:
            # Replace markdown bold inside normal paragraph
            parts = cleaned.split('**')
            formatted_text = ""
            for idx, part in enumerate(parts):
                if idx % 2 == 1:
                    formatted_text += f"<b>{part}</b>"
                else:
                    formatted_text += part
            elements.append(Paragraph(formatted_text, body_style))
            
    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()

def convert_markdown_to_docx(markdown_text: str) -> bytes:
    """Converts a standard markdown resume structure into a formatted Word Document (DOCX)."""
    doc = docx.Document()
    
    # Adjust margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)
        
    # Styles config
    style_normal = doc.styles['Normal']
    font = style_normal.font
    font.name = 'Arial'
    font.size = Pt(10)
    
    lines = markdown_text.split('\n')
    for line in lines:
        cleaned = line.strip()
        if not cleaned:
            continue
            
        if cleaned.startswith('# '):
            text = cleaned[2:].replace('**', '')
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(8)
            run = p.add_run(text)
            run.font.name = 'Arial'
            run.font.size = Pt(18)
            run.bold = True
            run.font.color.rgb = docx.shared.RGBColor(15, 23, 42) # Slate 900
            
        elif cleaned.startswith('## '):
            text = cleaned[3:].upper().replace('**', '')
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            run = p.add_run(text)
            run.font.name = 'Arial'
            run.font.size = Pt(12)
            run.bold = True
            run.font.color.rgb = docx.shared.RGBColor(30, 64, 175) # Navy Blue
            
        elif cleaned.startswith('### '):
            text = cleaned[4:].replace('**', '')
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.keep_with_next = True
            run = p.add_run(text)
            run.font.name = 'Arial'
            run.font.size = Pt(10.5)
            run.bold = True
            run.font.color.rgb = docx.shared.RGBColor(51, 65, 85) # Slate 700
            
        elif cleaned.startswith('- ') or cleaned.startswith('* '):
            text = cleaned[2:]
            p = doc.add_paragraph(style='List Bullet')
            p.paragraph_format.space_after = Pt(3)
            
            # Format bold elements
            parts = text.split('**')
            for idx, part in enumerate(parts):
                run = p.add_run(part)
                run.font.name = 'Arial'
                run.font.size = Pt(10)
                if idx % 2 == 1:
                    run.bold = True
                    
        else:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(4)
            
            # Format bold elements
            parts = cleaned.split('**')
            for idx, part in enumerate(parts):
                run = p.add_run(part)
                run.font.name = 'Arial'
                run.font.size = Pt(10)
                if idx % 2 == 1:
                    run.bold = True
                    
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()
