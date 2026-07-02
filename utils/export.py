import json
import io
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def generate_pdf_report(data: dict) -> bytes:
    """Generates a professional placement readiness report in PDF format."""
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
    
    # Premium styling palettes
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=22,
        textColor=colors.HexColor('#0f172a'),  # Dark Slate
        spaceAfter=15
    )
    h2_style = ParagraphStyle(
        'SectionHeader',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#1d4ed8'),  # Blue 700
        spaceBefore=12,
        spaceAfter=8
    )
    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#334155'),  # Slate 700
        leading=14
    )
    
    elements = []
    
    # Document title
    elements.append(Paragraph("AI Placement & Interview Copilot - Readiness Report", title_style))
    elements.append(Paragraph(f"Report Generated: {pd.Timestamp.now().strftime('%B %d, %Y - %H:%M:%S')}", body_style))
    elements.append(Spacer(1, 15))
    
    # Profile Card
    elements.append(Paragraph("1. Candidate Placement Profile", h2_style))
    profile = data.get("profile") or {}
    profile_data = [
        [Paragraph("<b>Candidate Name:</b>", body_style), Paragraph(str(profile.get("name", "N/A")), body_style)],
        [Paragraph("<b>Email Address:</b>", body_style), Paragraph(str(profile.get("email", "N/A")), body_style)],
        [Paragraph("<b>Target Role:</b>", body_style), Paragraph(str(profile.get("target_role", "N/A")), body_style)],
        [Paragraph("<b>Target Company:</b>", body_style), Paragraph(str(profile.get("target_company", "N/A")), body_style)]
    ]
    t_profile = Table(profile_data, colWidths=[130, 370])
    t_profile.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f8fafc')),
        ('PADDING', (0,0), (-1,-1), 6),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
    ]))
    elements.append(t_profile)
    elements.append(Spacer(1, 15))
    
    # Metrics Dashboard
    elements.append(Paragraph("2. Readiness Scores Overview", h2_style))
    
    resume_score = data.get('resume', {}).get('overall_quality_score', 'N/A')
    ats_score = data.get('ats', {}).get('overall_score', 'N/A')
    github_score = data.get('github', {}).get('overall_score', 'N/A')
    linkedin_score = data.get('linkedin', {}).get('recruiter_visibility_score', 'N/A')
    leetcode_level = data.get('leetcode', {}).get('recommended_difficulty', 'N/A')
    interview_score = data.get('interview', {}).get('overall_score', 'N/A')
    
    scores_data = [
        ["Evaluation Domain", "Result / Assessment Metric"],
        ["Resume Quality Index", f"{resume_score} / 100"],
        ["Job-Description ATS Match", f"{ats_score} / 100"],
        ["GitHub Portfolio Audit", f"{github_score} / 100" if github_score != 'N/A' else "Not Analyzed"],
        ["LinkedIn Profile Strength", f"{linkedin_score} / 100" if linkedin_score != 'N/A' else "Not Analyzed"],
        ["LeetCode Recommended Level", str(leetcode_level)],
        ["Latest Interview Performance", f"{interview_score} / 100" if interview_score != 'N/A' else "No Interviews Conducted"],
    ]
    
    t_scores = Table(scores_data, colWidths=[250, 250])
    t_scores.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (1,0), colors.HexColor('#1e293b')),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('PADDING', (0,0), (-1,-1), 6),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f1f5f9')]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
    ]))
    # Force text styles for cells
    for col in range(2):
        t_scores.setStyle(TableStyle([('TEXTCOLOR', (col, 0), (col, 0), colors.white)]))
        
    elements.append(t_scores)
    elements.append(Spacer(1, 15))
    
    # Priority Recommendations
    elements.append(Paragraph("3. AI Copilot Recommendations", h2_style))
    recs = []
    
    missing_sections = data.get("resume", {}).get("missing_sections", [])
    if missing_sections:
        recs.append(f"Resume Gap: Section(s) missing: {', '.join(missing_sections)}.")
        
    ats_tips = data.get("ats", {}).get("recommendations", [])
    if ats_tips:
        recs.append(f"ATS Strategy: {ats_tips[0]}")
        
    github_tips = data.get("github", {}).get("improvements", [])
    if github_tips:
        recs.append(f"GitHub Enhancement: {github_tips[0]}")
        
    linkedin_tips = data.get("linkedin", {}).get("visibility_tips", [])
    if linkedin_tips:
        recs.append(f"LinkedIn Optimization: {linkedin_tips[0]}")
        
    if not recs:
        recs.append("All metrics look optimal! Continue practicing mock coding sessions and mock interviews.")
        
    for rec in recs[:5]:
        elements.append(Paragraph(f"• {rec}", body_style))
        elements.append(Spacer(1, 4))
        
    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()

def generate_excel_report(data: dict) -> bytes:
    """Generates an Excel workbook with sheets for Profile, Resume, and Coding Metrics."""
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        # Profile data
        profile = data.get("profile") or {}
        df_profile = pd.DataFrame([profile])
        df_profile.to_excel(writer, sheet_name="Profile Details", index=False)
        
        # Resume metrics
        resume = data.get("resume") or {}
        resume_flat = {
            "Resume Score": resume.get("overall_quality_score", "N/A"),
            "Grammar Faults": len(resume.get("grammar_issues", [])),
            "Missing Segments": ", ".join(resume.get("missing_sections", [])),
            "Identified Keywords": ", ".join(resume.get("optimized_keywords", []))
        }
        df_resume = pd.DataFrame([resume_flat])
        df_resume.to_excel(writer, sheet_name="Resume Audit", index=False)
        
        # Coding & Leetcode
        leetcode = data.get("leetcode") or {}
        solved = leetcode.get("questions_solved") or {}
        df_coding = pd.DataFrame([{
            "Assessed Target Level": leetcode.get("recommended_difficulty", "N/A"),
            "Easy Questions Solved": solved.get("Easy", 0),
            "Medium Questions Solved": solved.get("Medium", 0),
            "Hard Questions Solved": solved.get("Hard", 0),
        }])
        df_coding.to_excel(writer, sheet_name="LeetCode Profile", index=False)
        
    buffer.seek(0)
    return buffer.getvalue()

def generate_markdown_report(data: dict) -> str:
    """Generates clean Markdown summarizing candidate metrics."""
    profile = data.get("profile") or {}
    resume = data.get("resume") or {}
    ats = data.get("ats") or {}
    github = data.get("github") or {}
    leetcode = data.get("leetcode") or {}
    interview = data.get("interview") or {}
    
    md = f"""# AI Placement Readiness Report
    
## Candidate Details
- **Name:** {profile.get('name', 'N/A')}
- **Email:** {profile.get('email', 'N/A')}
- **Target Role:** {profile.get('target_role', 'N/A')}
- **Target Company:** {profile.get('target_company', 'N/A')}

## Placement Metrics Summary
| Assessment Domain | Score / Status |
|---|---|
| Resume Quality Score | {resume.get('overall_quality_score', 'N/A')} / 100 |
| ATS Score | {ats.get('overall_score', 'N/A')} / 100 |
| GitHub Repository Score | {github.get('overall_score', 'N/A')} / 100 |
| LeetCode Difficulty target | {leetcode.get('recommended_difficulty', 'N/A')} |
| Latest Interview Score | {interview.get('overall_score', 'N/A')} / 100 |

## AI Recommendations

### Resume Enhancements
- **Missing Sections:** {", ".join(resume.get('missing_sections', [])) if resume.get('missing_sections') else 'None'}
- **Suggested Skills:** {", ".join(resume.get('suggested_skills', [])) if resume.get('suggested_skills') else 'None'}

### ATS Optimization
{chr(10).join([f"- {r}" for r in ats.get('recommendations', [])]) if ats.get('recommendations') else '- No recommendations.'}

### GitHub Improvement Tasks
{chr(10).join([f"- {r}" for r in github.get('improvements', [])]) if github.get('improvements') else '- No recommendations.'}
"""
    return md.strip()

def generate_json_report(data: dict) -> str:
    """Serializes placement report data into formatted JSON."""
    return json.dumps(data, indent=4)
