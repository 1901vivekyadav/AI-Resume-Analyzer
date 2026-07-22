import streamlit as st
from google import genai
import pdfplumber
import os
import re
from dotenv import load_dotenv
load_dotenv()
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
import io
from streamlit_extras.metric_cards import style_metric_cards

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)

with st.sidebar:
    st.markdown("""
# AI Resume Analyzer

### Optimize your resume for ATS using Google's Gemini AI

Upload your resume, compare it with a Job Description and receive an AI-powered report.

---
""")

    st.markdown("---")

    st.write("### Features")

    st.write("✅ ATS Score")
    st.write("✅ Skill Matching")
    st.write("✅ Missing Skills")
    st.write("✅ Resume Summary")
    st.write("✅ Improvement Tips")

    st.markdown("---")

    st.caption("Powered by Gemini AI")

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

def generate_pdf(text):
    buffer = io.BytesIO()

    doc = SimpleDocTemplate(buffer)

    styles = getSampleStyleSheet()

    story = []

    story.append(Paragraph("<b>AI Resume Analysis Report</b>",styles["Heading1"]))
    story.append(Paragraph("<br/><br/>", styles["BodyText"]))


    for line in text.split("\n"):
        if line.strip() !="":
            story.append(Paragraph(line, styles["BodyText"]))

    doc.build(story)
    buffer.seek(0)
    return buffer

left, right = st.columns([1,1])

with left:
    uploaded_file = st.file_uploader(
        "📄 Upload Resume",
        type=["pdf"]
    )

with right:
    job_description = st.text_area(
        "💼 Job Description (Optional)",
        height=250
    )

resume_text = ""

if uploaded_file is not None:
    with pdfplumber.open(uploaded_file) as pdf:
        for page in pdf.pages:
            text = page.extract_text()

            if text:
                resume_text += text

    if job_description.strip() != "":                
                

        prompt = f"""
    You are an expert ATS Resume Analyzer.

    Analyze the resume based on the given Job Description.

    Return your answer in Markdown.

    Include:

    # ATS Match Score (out of 100)

    # Resume Summary

    # Matching Skills

    # Missing Skills

    # Strengths

    # Weaknesses

    # Suggestions to Improve

    Resume:

    {resume_text}

    

Job Description:

{job_description}
"""
    
    else:
        prompt = f"""
    You are an expert ATS Resume Analyzer.

Analyze the following resume and provide a professional ATS evaluation.

Return your answer in Markdown.

Include:

# Estimated ATS Score (out of 100)

# Resume Summary

# Strengths

# Weaknesses

# Recommended Job Roles

# Suggestions to Improve

Resume:

{resume_text}
"""
if uploaded_file is not None:
    if st.button(
    "🚀 Analyze Resume",
    use_container_width=True):

        try:
            with st.spinner("🤖 AI is analyzing your resume..."):

                if job_description.strip() != "":
                    skill_prompt = f"""

You are an expert recruiter.

Extract ONLY the technical skills from the following job description.

Return ONLY a Python list.

Example:
["Python", "SQL", "Docker", "AWS"]

Job Description:

{job_description}
"""
                # First Gemini call - Extract Skills
                    skills_response = client.models.generate_content(
                        model="gemini-3.1-flash-lite",
                        contents=skill_prompt
                    )


                    st.write(skills_response.text)
                    
                    st.subheader("Extracted Skills from Job Description")

                    import ast
                    skills = ast.literal_eval(skills_response.text)
                    st.subheader("📌 Skills Required")
                    cols = st.columns(4)
                    for i, skill in enumerate(skills):
                            cols[i % 4].success(skill)
                response = client.models.generate_content(
                    model="gemini-3.1-flash-lite",
                    contents=prompt
                )
                    
        except Exception as e:
            st.error(f"Something went wrong, Please try again later...:{e}")        

        st.success("✅ Analysis Complete!")
        import re 
        match = re.search(r'(\d{1,3})/100', response.text)
        if match:
            ats_score = int(match.group(1))
        else:
            ats_score = 0

        st.subheader(f"🎯 ATS Score: {ats_score}/100")
        st.progress(ats_score / 100)
        pdf_file = generate_pdf(response.text)
        tab1, tab2 = st.tabs(["📄 Report", "📥 Download"])

        with tab1:
            with st.expander("📄 View Full AI Analysis", expanded=True):
                st.markdown(response.text)

        with tab2:
            st.download_button(
                label="📄 Download PDF Report",
                data=pdf_file,
                file_name="resume_analysis.pdf",
                mime="application/pdf"
            )

    if uploaded_file is None:
        st.warning("Please upload a PDF resume.")
