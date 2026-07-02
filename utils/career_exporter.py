import io
import json
import docx
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
import openpyxl

def generate_career_pdf(role: str, company: str, roadmap: dict) -> bytes:
    """Generates a premium ReportLab PDF containing career assessments, learning roadmaps, and salary predictions."""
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
        textColor=colors.HexColor('#059669'),  # Emerald 600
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
    
    # Title
    elements.append(Paragraph(f"AI Career Intelligence & Placement Report", title_style))
    elements.append(Paragraph(f"Target Career Goal: <b>{role}</b> at <b>{company}</b>", body_style))
    elements.append(Spacer(1, 10))
    
    # Scores
    elements.append(Paragraph("1. Career Readiness Assessment", h2_style))
    assessment = roadmap.get("assessment", {})
    score_data = [
        ["Readiness Index Category", "Score Rating"],
        ["Overall Career Score", f"{assessment.get('overall_career_score', 0)} / 100"],
        ["Industry Readiness Score", f"{assessment.get('industry_readiness_score', 0)} / 100"],
        ["Placement Readiness Score", f"{assessment.get('placement_readiness_score', 0)} / 100"],
    ]
    t = Table(score_data, colWidths=[250, 250])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0f172a')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('PADDING', (0,0), (-1,-1), 6),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f8fafc')]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 10))
    
    # Salary Projection
    salary = roadmap.get("salary_prediction", {})
    elements.append(Paragraph(f"Projected Market Value: <b>{salary.get('salary_range', 'N/A')}</b>", body_style))
    elements.append(Spacer(1, 12))
    
    # Phases
    elements.append(Paragraph("2. Tailored Milestone Learning Roadmap", h2_style))
    for phase in roadmap.get("phases", []):
        elements.append(Paragraph(f"<b>{phase.get('phase_name')} ({phase.get('duration')}):</b>", body_style))
        elements.append(Paragraph(f"• Topics to Master: {', '.join(phase.get('topics', []))}", bullet_style))
        elements.append(Paragraph(f"• Target Resources: {', '.join(phase.get('resources', []))}", bullet_style))
        elements.append(Spacer(1, 5))
        
    # Recommendations
    elements.append(Spacer(1, 8))
    elements.append(Paragraph("3. AI Study & Learning Resources Plan", h2_style))
    recs = roadmap.get("skill_gap_analysis", {})
    elements.append(Paragraph("<b>Missing Skills Identified:</b> " + ", ".join(recs.get("missing_skills", [])), body_style))
    elements.append(Spacer(1, 5))
    
    elements.append(Paragraph("<b>Recommended Technical Courses:</b>", body_style))
    for course in recs.get("recommended_courses", [])[:3]:
        elements.append(Paragraph(f"• {course}", bullet_style))
        
    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()

def generate_career_excel(role: str, company: str, roadmap: dict) -> bytes:
    """Generates an Excel workbook summarizing the career assessment metrics and learning tracks."""
    buffer = io.BytesIO()
    wb = openpyxl.Workbook()
    
    # Sheet 1: Assessment
    ws1 = wb.active
    ws1.title = "Assessment Scores"
    ws1.append(["Career Readiness Metric", "Score Rating"])
    assessment = roadmap.get("assessment", {})
    ws1.append(["Overall Career Score", assessment.get("overall_career_score", 0)])
    ws1.append(["Industry Readiness Score", assessment.get("industry_readiness_score", 0)])
    ws1.append(["Placement Readiness Score", assessment.get("placement_readiness_score", 0)])
    
    salary = roadmap.get("salary_prediction", {})
    ws1.append([])
    ws1.append(["Projected Salary Range", salary.get("salary_range", "N/A")])
    ws1.append(["Role Premium Factor", salary.get("role_premium", "N/A")])
    
    # Sheet 2: Roadmap
    ws2 = wb.create_sheet(title="Milestone Phases")
    ws2.append(["Phase Title", "Timeline", "Target Skills", "Resources"])
    for phase in roadmap.get("phases", []):
        ws2.append([
            phase.get("phase_name"),
            phase.get("duration"),
            ", ".join(phase.get("topics", [])),
            ", ".join(phase.get("resources", []))
        ])
        
    # Sheet 3: Job Openings
    ws3 = wb.create_sheet(title="Job Recommendations")
    ws3.append(["Job Title", "Company", "Type", "Match %", "Required Skills", "Missing Skills"])
    for job in roadmap.get("job_recommendations", []):
        ws3.append([
            job.get("title"),
            job.get("company"),
            job.get("type"),
            job.get("match_percentage"),
            ", ".join(job.get("skills_required", [])),
            ", ".join(job.get("missing_skills", []))
        ])
        
    wb.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()

def generate_career_markdown(role: str, company: str, roadmap: dict) -> str:
    """Serializes the career assessment report into clean Markdown format."""
    assessment = roadmap.get("assessment", {})
    salary = roadmap.get("salary_prediction", {})
    recs = roadmap.get("skill_gap_analysis", {})
    mentor = roadmap.get("ai_mentor", {})
    
    md = f"""# AI Career Intelligence Report
- **Target Role:** {role}
- **Target Employer:** {company}
- **Generated On:** {docx.shared.datetime.datetime.now().strftime('%Y-%m-%d')}

## 1. Candidate Assessment
| Readiness Domain | Score / 100 |
|---|---|
| Overall Career Score | {assessment.get('overall_career_score', 0)} |
| Industry Readiness Score | {assessment.get('industry_readiness_score', 0)} |
| Placement Readiness Score | {assessment.get('placement_readiness_score', 0)} |

- **Salary Projections:** {salary.get('salary_range', 'N/A')}
- **Location Premium:** {salary.get('location_impact', 'N/A')}

## 2. Milestone Learning Roadmap
"""
    for phase in roadmap.get("phases", []):
        md += f"""
### Phase: {phase.get('phase_name')} ({phase.get('duration')})
- **Topics to master:** {", ".join(phase.get('topics', []))}
- **Recommended study materials:** {", ".join(phase.get('resources', []))}
"""
        
    md += f"""
## 3. Skill Gap Analysis
- **Missing Skills:** {", ".join(recs.get('missing_skills', []))}
- **Target Certifications:** {", ".join(recs.get('recommended_certifications', []))}
- **Suggested Projects:** {", ".join(recs.get('recommended_projects', []))}

## 4. AI Career Mentor Advice
- **Career Strategy:** {mentor.get('career_advice')}
- **Interview Guidelines:** {mentor.get('interview_advice')}
- **Resume Improvements:** {mentor.get('resume_advice')}
"""
    return md.strip()
