from dotenv import load_dotenv
import streamlit as st
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

st.set_page_config(page_title="Blood Work Analyzer", layout="wide")

llm = ChatGoogleGenerativeAI(model="gemma-4-31b-it")

st.markdown("""
<style>
.scroll-box {
    height: 230px;
    overflow-y: auto;
    padding: 12px 16px;
    border: 1px solid #333;
    border-radius: 8px;
    background-color: #1e1e1e;
    font-size: 0.9rem;
    line-height: 1.6;
}
.scroll-box p, .scroll-box li {
    color: #e0e0e0;
}
.section-label {
    font-size: 1.1rem;
    font-weight: 600;
    margin-bottom: 6px;
}
</style>
""", unsafe_allow_html=True)

st.title("🩸 Blood Work Analyzer")
st.caption("Paste your blood report below to get an AI-powered health summary and Indian diet plan.")

left_col, right_col = st.columns(2)

with left_col:
    st.subheader("Paste Blood Report")
    blood_report = st.text_area("Blood Report Text", height=300, label_visibility="collapsed")
    analyze_clicked = st.button("Analyze")

with right_col:
    st.subheader("Health Summary")
    health_box = st.empty()
    health_box.markdown('<div class="scroll-box"></div>', unsafe_allow_html=True)

st.subheader("Suggested Diet Plan")
diet_box = st.empty()
diet_box.markdown('<div class="scroll-box"></div>', unsafe_allow_html=True)

if analyze_clicked:
    if not blood_report.strip():
        with left_col:
            st.warning("Please paste a blood work report before analyzing.")
    else:
        with st.spinner("Analyzing your blood work..."):

            # Stage 1: Extract and flag abnormal values
            extraction_prompt = f"""
You are a medical data extraction assistant.

From the blood report below, extract ALL test values and classify each one as HIGH, LOW, or NORMAL
based on the reference ranges provided in the report.

Format your response as:
- Test Name: value | Status: HIGH/LOW/NORMAL | Reference: range

Blood Report:
{blood_report}
"""
            extraction_response = llm.invoke(extraction_prompt)
            extracted_values = extraction_response.content

            # Stage 2: Health summary and Indian diet plan
            diet_prompt = f"""
You are a clinical nutritionist specializing in Indian dietary habits.

Based on the extracted blood test values below, provide your response in exactly two sections:

SECTION 1 - HEALTH SUMMARY:
Give a brief, plain-language summary of the patient's overall health based on any abnormal
(HIGH or LOW) values. If all values are normal, state that clearly.

SECTION 2 - INDIAN DIET PLAN:
Suggest a practical Indian diet plan (foods to include and avoid) tailored to address any
abnormal values found. If all values are normal, suggest a general healthy Indian diet.

Extracted Values:
{extracted_values}
"""
            diet_response = llm.invoke(diet_prompt)
            full_response = diet_response.content

            # Split response into two sections
            if "SECTION 2" in full_response:
                parts = full_response.split("SECTION 2")
                health_summary = parts[0].replace("SECTION 1 - HEALTH SUMMARY:", "").replace("SECTION 1", "").strip()
                diet_plan = ("SECTION 2" + parts[1]).replace("SECTION 2 - INDIAN DIET PLAN:", "").replace("SECTION 2", "").strip()
            else:
                health_summary = full_response
                diet_plan = ""

            # Render into fixed-height scrollable boxes
            health_box.markdown(
                f'<div class="scroll-box">{health_summary}</div>',
                unsafe_allow_html=True
            )
            diet_box.markdown(
                f'<div class="scroll-box">{diet_plan if diet_plan else full_response}</div>',
                unsafe_allow_html=True
            )