import streamlit as st
import os
from database.database import get_default_user, save_resume, get_latest_resume, get_all_resumes, log_analytics_event
from utils.parser import parse_uploaded_file
from utils.helpers import inject_custom_css, get_logger
from utils.charts import create_gauge_chart, create_trend_chart
from agents.resume_agent import ResumeAgent
from rag.vector_store import VectorDB
from utils.resume_exporter import convert_markdown_to_pdf, convert_markdown_to_docx

st.set_page_config(page_title="Resume Analyzer - Placement Copilot", page_icon="📄", layout="wide")
from utils.auth import check_auth
check_auth()
inject_custom_css()
logger = get_logger("ResumePage")

user = get_default_user()
if not user:
    st.error("No defaults found. Set up candidate profile on landing page first.")
    st.stop()

st.markdown('<h1 class="gradient-header">📄 Resume Analyzer & Optimizer</h1>', unsafe_allow_html=True)
st.write("Upload your resume in PDF, Word, or plain text format to run detailed diagnostics, calculate ATS compatibility, highlight missing elements, and download structured rewrites.")

# Settings & Inputs
with st.expander("🎯 Target Job Description & Settings", expanded=True):
    job_description = st.text_area(
        "Target Job Description (Optional)", 
        height=150, 
        placeholder="Paste your target job description here to check alignment, highlight missing skills, and generate a customized cover letter."
    )

# File Uploader
uploaded_file = st.file_uploader("Upload Resume File", type=["pdf", "docx", "txt"])

if uploaded_file is not None:
    file_bytes = uploaded_file.read()
    file_name = uploaded_file.name
    
    with st.spinner("Extracting text and running Resume Agent diagnostics..."):
        try:
            # 1. Parse text from uploaded file
            extracted_text = parse_uploaded_file(file_name, file_bytes)
            
            # 2. Analyze using ResumeAgent (pass optional Job Description)
            agent = ResumeAgent(api_key=st.session_state.get("api_key_gemini", ""))
            analysis = agent.analyze(extracted_text, job_description)
            
            # 3. Save to DB with filename
            save_resume(user["id"], extracted_text, analysis, analysis.get("ats_friendly_resume_markdown", ""), file_name=file_name)
            
            # 4. Segment into vector chunks and save into FAISS index
            chunks = [extracted_text[i:i+600] for i in range(0, len(extracted_text), 450)]
            vdb = VectorDB(api_key=st.session_state.get("api_key_gemini", ""))
            metadatas = [{"user_id": user["id"], "type": "resume_chunk", "chunk_index": idx} for idx, _ in enumerate(chunks)]
            vdb.add_texts(chunks, metadatas=metadatas)
            
            log_analytics_event(user["id"], "upload_resume", {"file_name": file_name, "score": analysis.get("ats_score", 0)})
            st.success("Resume parsed, scored, and saved to history successfully!")
            st.rerun()
        except Exception as e:
            logger.error(f"Error parsing resume: {e}")
            st.error(f"Failed to process resume file: {str(e)}")

# Get all resumes from DB to render report card and handle version selection
resumes = get_all_resumes(user["id"])

if resumes:
    st.write("---")
    st.subheader("📚 Resume Version History & Analysis")
    
    # Version history selector
    options = [f"{r['version_label']} - {r['file_name']} (Uploaded {r['created_at'][:16]})" for r in resumes]
    selected_idx = st.selectbox("Select Resume Version to View", range(len(resumes)), format_func=lambda x: options[x])
    
    selected_record = resumes[selected_idx]
    analysis = selected_record["parsed_json"]
    markdown_resume = selected_record["improved_markdown"] or analysis.get("ats_friendly_resume_markdown", "")
    
    # Score Trend Chart (if multiple resumes)
    if len(resumes) > 1:
        with st.expander("📈 View Score History Trend", expanded=False):
            resumes_chrono = sorted(resumes, key=lambda x: x["created_at"])
            dates = [r["created_at"][:16] for r in resumes_chrono]
            ats_scores = [r["parsed_json"].get("ats_score", 75) for r in resumes_chrono]
            fig_trend = create_trend_chart(dates, ats_scores, "ATS Score Trend")
            st.plotly_chart(fig_trend, use_container_width=True)
            
    # Display Gauges
    st.markdown('<div class="premium-card">', unsafe_allow_html=True)
    g_col1, g_col2, g_col3, g_col4 = st.columns(4)
    with g_col1:
        fig1 = create_gauge_chart(analysis.get("ats_score", 0), "ATS Score", "#3b82f6")
        st.plotly_chart(fig1, use_container_width=True)
    with g_col2:
        fig2 = create_gauge_chart(analysis.get("skills_score", 0), "Skills Match Score", "#8b5cf6")
        st.plotly_chart(fig2, use_container_width=True)
    with g_col3:
        fig3 = create_gauge_chart(analysis.get("resume_quality_score", 0), "Resume Quality Index", "#10b981")
        st.plotly_chart(fig3, use_container_width=True)
    with g_col4:
        fig4 = create_gauge_chart(analysis.get("readability_score", 0), "Readability Score", "#f59e0b")
        st.plotly_chart(fig4, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Section Detection indicator
    st.markdown('<div class="premium-card">', unsafe_allow_html=True)
    st.write("**Detected Resume Sections:**")
    sections_data = analysis.get("detected_sections", {})
    cols = st.columns(8)
    sections_list = [
        ("Personal Information", "👤 Personal Info"),
        ("Summary", "📝 Summary"),
        ("Skills", "💡 Skills"),
        ("Education", "🎓 Education"),
        ("Experience", "💼 Experience"),
        ("Projects", "🚀 Projects"),
        ("Certifications", "📜 Certifications"),
        ("Achievements", "🏆 Achievements")
    ]
    for idx, (key, label) in enumerate(sections_list):
        status = sections_data.get(key, "missing")
        with cols[idx]:
            if status.lower() == "present":
                st.markdown(f'<span style="background-color:#d1fae5;color:#065f46;padding:4px 8px;border-radius:12px;font-size:12px;font-weight:bold;display:block;text-align:center;">{label}</span>', unsafe_allow_html=True)
            else:
                st.markdown(f'<span style="background-color:#fee2e2;color:#991b1b;padding:4px 8px;border-radius:12px;font-size:12px;font-weight:bold;display:block;text-align:center;">{label}</span>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Tabs layout
    tab_diagnostic, tab_optimization, tab_recommendations, tab_ats, tab_interview, tab_resume = st.tabs([
        "⚡ Diagnostic Report",
        "🚀 Content Optimizations",
        "📚 Recommendations",
        "💼 ATS & Cover Letter",
        "❓ Interview Prep",
        "📝 Reconstructed Resume"
    ])
    
    with tab_diagnostic:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.subheader("🔍 Grammar & Content Audit Guidelines")
        
        col_g, col_l = st.columns(2)
        with col_g:
            st.write("📌 **Grammar / Readability Issues:**")
            issues = analysis.get("grammar_issues", [])
            if issues:
                for issue in issues:
                    st.write(f"- {issue}")
            else:
                st.success("✅ No major grammar issues detected.")
                
        with col_l:
            st.write("📌 **Professional Language Improvements:**")
            suggestions = analysis.get("professional_language_suggestions", [])
            if suggestions:
                for sugg in suggestions:
                    st.write(f"- {sugg}")
            else:
                st.info("✅ Professional style is solid.")
        
        # Missing sections detailed callout
        missing = analysis.get("missing_sections", [])
        if missing:
            st.write("---")
            st.warning(f"⚠️ **Gaps Detected:** Your resume is missing the following core sections: {', '.join([f'`{m}`' for m in missing])}. We recommend adding these to increase recruiter callback rates.")
        st.markdown('</div>', unsafe_allow_html=True)
        
    with tab_optimization:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.subheader("🚀 Bullet Point Optimization Suggestions")
        st.write("Refactor weak action items using professional metric-driven patterns:")
        
        bullets = analysis.get("bullet_point_improvements", [])
        if bullets:
            for idx, item in enumerate(bullets):
                st.markdown(f"**Bullet Suggestion {idx+1}:**")
                c_orig, c_imp = st.columns(2)
                c_orig.info(f"❌ **Original:** {item.get('original', '')}")
                c_imp.success(f"✅ **Optimized Rewrite:** {item.get('improved', '')}")
        else:
            st.info("No bullet optimizations suggestions generated yet.")
            
        st.write("---")
        st.subheader("✍️ Weak Lines Rewriting")
        weak_lines = analysis.get("weak_lines_rewritten", [])
        if weak_lines:
            for idx, item in enumerate(weak_lines):
                st.markdown(f"**Line Rewrite {idx+1}:**")
                c_orig, c_imp = st.columns(2)
                c_orig.warning(f"❌ **Weak Line:** {item.get('original', '')}")
                c_imp.success(f"✅ **Strong Rewrite:** {item.get('improved', '')}")
        else:
            st.info("No weak line rewrites logged.")
        st.markdown('</div>', unsafe_allow_html=True)
        
    with tab_recommendations:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.subheader("📚 Career Development Recommendations")
        
        col_rec_tech, col_rec_soft = st.columns(2)
        with col_rec_tech:
            st.write("🛠️ **Recommended Technical Skills to Add:**")
            tech_skills = analysis.get("recommended_technical_skills", [])
            if tech_skills:
                st.markdown(" ".join([f'<span style="background-color:#eff6ff;color:#1e40af;padding:4px 8px;border-radius:4px;font-size:12px;margin:2px;display:inline-block;">{s}</span>' for s in tech_skills]), unsafe_allow_html=True)
            else:
                st.write("All target tech skills look good!")
                
        with col_rec_soft:
            st.write("🤝 **Recommended Soft Skills to Target:**")
            soft_skills = analysis.get("recommended_soft_skills", [])
            if soft_skills:
                st.markdown(" ".join([f'<span style="background-color:#f5f3ff;color:#5b21b6;padding:4px 8px;border-radius:4px;font-size:12px;margin:2px;display:inline-block;">{s}</span>' for s in soft_skills]), unsafe_allow_html=True)
            else:
                st.write("No major soft skill recommendations.")
                
        st.write("---")
        
        col_proj, col_cert = st.columns(2)
        with col_proj:
            st.write("📂 **Recommended Practice Projects:**")
            projs = analysis.get("recommended_projects", [])
            if projs:
                for p in projs:
                    st.write(f"- {p}")
            else:
                st.write("No project recommendations.")
                
        with col_cert:
            st.write("📜 **Recommended Professional Certifications:**")
            certs = analysis.get("recommended_certifications", [])
            if certs:
                for c in certs:
                    st.write(f"- {c}")
            else:
                st.write("No certification recommendations.")
        st.markdown('</div>', unsafe_allow_html=True)
        
    with tab_ats:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.subheader("💼 ATS Alignment & Cover Letter")
        
        col_miss_s, col_miss_k = st.columns(2)
        with col_miss_s:
            st.write("❌ **Missing Skills (relative to job desc):**")
            miss_skills = analysis.get("missing_skills", [])
            if miss_skills:
                st.markdown(" ".join([f'<span style="background-color:#fff1f2;color:#9f1239;padding:4px 8px;border-radius:4px;font-size:12px;margin:2px;display:inline-block;">{s}</span>' for s in miss_skills]), unsafe_allow_html=True)
            else:
                st.success("✅ No missing skills found relative to the role description!")
                
        with col_miss_k:
            st.write("❌ **Missing Keywords (relative to job desc):**")
            miss_keywords = analysis.get("missing_keywords", [])
            if miss_keywords:
                st.markdown(" ".join([f'<span style="background-color:#fff1f2;color:#9f1239;padding:4px 8px;border-radius:4px;font-size:12px;margin:2px;display:inline-block;">{k}</span>' for k in miss_keywords]), unsafe_allow_html=True)
            else:
                st.success("✅ No missing keywords detected.")
                
        st.write("---")
        st.subheader("✉️ Custom Cover Letter")
        cover_letter = analysis.get("cover_letter", "")
        if cover_letter:
            st.text_area("Generated Cover Letter", value=cover_letter, height=300, key="cover_letter_ta")
            st.download_button(
                "📥 Download Cover Letter",
                data=cover_letter,
                file_name="cover_letter.txt",
                mime="text/plain"
            )
        else:
            st.info("Cover letter was not generated. Try adding a Job Description and re-uploading.")
        st.markdown('</div>', unsafe_allow_html=True)
        
    with tab_interview:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.subheader("❓ Custom Resume Interview Questions")
        st.write("Practice answering these tailor-made questions matching your achievements:")
        
        questions = analysis.get("interview_questions", [])
        if questions:
            for idx, q in enumerate(questions):
                with st.expander(f"Question {idx+1}: {q}"):
                    st.write("💡 *Recruiter Perspective:* This question tests your direct ownership and technical depth regarding this project/experience. Focus on the STAR methodology (Situation, Task, Action, Result) and concrete metrics.")
        else:
            st.info("No custom interview questions logged.")
        st.markdown('</div>', unsafe_allow_html=True)
        
    with tab_resume:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.subheader("📝 Reconstructed ATS-Friendly Resume")
        
        template_suggestion = analysis.get("suggested_template", "Standard layout")
        st.info(f"💡 **Recommended Layout Style:** {template_suggestion}")
        
        st.code(markdown_resume, language="markdown")
        
        st.write("---")
        st.write("📥 **Export & Download Resume:**")
        
        col_down1, col_down2, col_down3 = st.columns(3)
        with col_down1:
            try:
                pdf_data = convert_markdown_to_pdf(markdown_resume)
                st.download_button(
                    "📄 Download as PDF",
                    data=pdf_data,
                    file_name="optimized_resume.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
            except Exception as e:
                st.error(f"PDF creation error: {e}")
                
        with col_down2:
            try:
                docx_data = convert_markdown_to_docx(markdown_resume)
                st.download_button(
                    "📝 Download as Word (DOCX)",
                    data=docx_data,
                    file_name="optimized_resume.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True
                )
            except Exception as e:
                st.error(f"DOCX creation error: {e}")
                
        with col_down3:
            st.download_button(
                "⬇️ Download as Markdown (MD)",
                data=markdown_resume,
                file_name="optimized_resume.md",
                mime="text/markdown",
                use_container_width=True
            )
        st.markdown('</div>', unsafe_allow_html=True)
else:
    st.info("No resumes scanned yet. Please upload your resume above to start.")
