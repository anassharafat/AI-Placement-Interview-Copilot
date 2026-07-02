import io
import json
import docx
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def generate_interview_pdf(itype: str, overall_score: int, report: dict, history: list) -> bytes:
    """Generates a premium ReportLab PDF containing interview transcripts and detailed AI feedback."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=20,
        textColor=colors.HexColor('#0f172a'),  # Dark Slate
        spaceAfter=15
    )
    
    h2_style = ParagraphStyle(
        'SecHeader',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=colors.HexColor('#2563eb'),  # Blue 600
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['Normal'],
        fontSize=9.5,
        textColor=colors.HexColor('#334155'),  # Slate 700
        leading=13.5
    )
    
    bullet_style = ParagraphStyle(
        'BulletCustom',
        parent=body_style,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=4
    )
    
    elements = []
    
    # Header
    elements.append(Paragraph(f"AI Mock Interview Report - {itype}", title_style))
    elements.append(Paragraph(f"Overall Interview Performance Score: <b>{overall_score} / 100</b>", body_style))
    elements.append(Spacer(1, 10))
    
    # Scores Grid Table
    elements.append(Paragraph("1. Assessment Breakdown", h2_style))
    score_data = [
        ["Evaluation Category", "Score Rating"],
        ["Technical Accuracy", f"{report.get('technical_score', 0)} / 100"],
        ["Communication Style", f"{report.get('communication_score', 0)} / 100"],
        ["Problem Solving Ability", f"{report.get('problem_solving_score', 0)} / 100"],
        ["Confidence Index", f"{report.get('confidence_score', 0)} / 100"],
    ]
    t = Table(score_data, colWidths=[250, 250])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1e293b')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('PADDING', (0,0), (-1,-1), 6),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f8fafc')]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 12))
    
    # Highs and Lows
    elements.append(Paragraph("2. Performance Diagnostics", h2_style))
    elements.append(Paragraph("<b>Candidate Strengths:</b>", body_style))
    for s in report.get("strong_points", []):
        elements.append(Paragraph(f"• {s}", bullet_style))
    elements.append(Spacer(1, 5))
    
    elements.append(Paragraph("<b>Areas for Improvement:</b>", body_style))
    for w in report.get("weak_points", []):
        elements.append(Paragraph(f"• {w}", bullet_style))
    elements.append(Spacer(1, 12))
    
    # Detailed Q&A suggestions
    elements.append(Paragraph("3. Transcripts & Suggested Revisions", h2_style))
    qa_list = report.get("suggested_answers", [])
    for idx, qa in enumerate(qa_list):
        elements.append(Paragraph(f"<b>Question {idx+1}:</b> {qa.get('question')}", body_style))
        elements.append(Paragraph(f"<i>Your Answer:</i> {qa.get('your_answer')}", body_style))
        elements.append(Paragraph(f"<b>AI Recommendation:</b> {qa.get('ideal_answer')}", bullet_style))
        elements.append(Spacer(1, 6))
        
    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()

def generate_interview_docx(itype: str, overall_score: int, report: dict, history: list) -> bytes:
    """Generates a professional DOCX file summarizing the mock interview transcripts and scores."""
    doc = docx.Document()
    
    # Adjust margins
    for s in doc.sections:
        s.top_margin = Inches(0.75)
        s.bottom_margin = Inches(0.75)
        s.left_margin = Inches(0.75)
        s.right_margin = Inches(0.75)
        
    style = doc.styles['Normal']
    style.font.name = 'Calibri'
    style.font.size = Pt(10.5)
    
    # Title
    p_title = doc.add_paragraph()
    run = p_title.add_run(f"AI Mock Interview Performance Report - {itype}")
    run.font.size = Pt(18)
    run.bold = True
    run.font.color.rgb = docx.shared.RGBColor(15, 23, 42)
    
    # Summary Info
    p_sum = doc.add_paragraph()
    p_sum.add_run(f"Overall Mock Score: ").bold = True
    p_sum.add_run(f"{overall_score} / 100\n")
    p_sum.add_run(f"Date Evaluated: {docx.shared.datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}")
    
    # Score details
    doc.add_heading("1. Assessment Breakdown", level=2)
    table = doc.add_table(rows=1, cols=2)
    table.style = 'Light Shading Accent 1'
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Evaluation Category'
    hdr_cells[1].text = 'Score Rating'
    
    categories = [
        ("Technical Accuracy", f"{report.get('technical_score', 0)} / 100"),
        ("Communication Style", f"{report.get('communication_score', 0)} / 100"),
        ("Problem Solving Ability", f"{report.get('problem_solving_score', 0)} / 100"),
        ("Confidence Index", f"{report.get('confidence_score', 0)} / 100"),
    ]
    
    for cat, val in categories:
        row_cells = table.add_row().cells
        row_cells[0].text = cat
        row_cells[1].text = val
        
    # Feedback
    doc.add_heading("2. Recruiter Summary Feedback", level=2)
    doc.add_paragraph().add_run("Strengths:").bold = True
    for s in report.get("strong_points", []):
        doc.add_paragraph(s, style='List Bullet')
        
    doc.add_paragraph().add_run("Areas to Improve:").bold = True
    for w in report.get("weak_points", []):
        doc.add_paragraph(w, style='List Bullet')
        
    # Suggested answers
    doc.add_heading("3. Interview Q&A Transcript Review", level=2)
    for idx, qa in enumerate(report.get("suggested_answers", [])):
        p_q = doc.add_paragraph()
        p_q.add_run(f"Q{idx+1}: {qa.get('question')}").bold = True
        
        p_a = doc.add_paragraph()
        p_a.add_run("Your Answer: ").italic = True
        p_a.add_run(qa.get('your_answer'))
        
        p_i = doc.add_paragraph()
        p_i.add_run("Suggested Rewrite: ").bold = True
        p_i.add_run(qa.get('ideal_answer'))
        
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()

def generate_interview_markdown(itype: str, overall_score: int, report: dict, history: list) -> str:
    """Serializes the mock interview results into a markdown template."""
    md = f"""# AI Mock Interview Performance Report - {itype}
    
## Assessment Overview
- **Overall Score:** {overall_score} / 100
- **Technical Score:** {report.get('technical_score', 0)} / 100
- **Communication Score:** {report.get('communication_score', 0)} / 100
- **Problem Solving Score:** {report.get('problem_solving_score', 0)} / 100
- **Confidence Score:** {report.get('confidence_score', 0)} / 100

## Recruiter Insights

### Strong Points
{chr(10).join([f'- {s}' for s in report.get('strong_points', [])]) if report.get('strong_points') else '- No major points logged.'}

### Weak Points
{chr(10).join([f'- {w}' for w in report.get('weak_points', [])]) if report.get('weak_points') else '- No major weaknesses logged.'}

## Transcripts & Revisions
"""
    for idx, qa in enumerate(report.get("suggested_answers", [])):
        md += f"""
### Question {idx+1}: {qa.get('question')}
- **Your Answer:** {qa.get('your_answer')}
- **AI Suggested STAR structure:** {qa.get('ideal_answer')}
"""
    return md.strip()
