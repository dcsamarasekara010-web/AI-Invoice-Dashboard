import streamlit as st
import pdfplumber
import re  # දත්ත වෙන් කරගැනීමට Regular Expressions (Regex) යොදාගැනීම සඳහා

# Set the page configuration
st.set_page_config(page_title="AI Data Extractor", layout="centered")

st.title("📄 AI Document Extractor")
st.write("Upload your PDF, and the system will automatically extract specific data.")

uploaded_file = st.file_uploader("Choose a PDF document", type=["pdf"])

if uploaded_file is not None:
    st.success("File uploaded successfully!")
    
    with pdfplumber.open(uploaded_file) as pdf:
        first_page = pdf.pages[0]
        text = first_page.extract_text()
        
        # --- Data Parsing (දත්ත වෙන් කර ගැනීම) ---
        
        # 1. Course Code එක සෙවීම (රටාව: PMAT වලට පස්සේ ඉලක්කම් 5ක්)
        course_match = re.search(r"PMAT\d{5}", text)
        course_code = course_match.group() if course_match else "Not Found"
        
        # 2. දිනය සෙවීම (රටාව: ඉලක්කම් 2ක් / ඉලක්කම් 2ක් / ඉලක්කම් 4ක් - DD/MM/YYYY)
        date_match = re.search(r"\d{2}/\d{2}/\d{4}", text)
        date = date_match.group() if date_match else "Not Found"

        # --- Dashboard එකේ ප්‍රතිඵල පෙන්වීම ---
        st.subheader("📌 Extracted Information:")
        
        # තීරූ (Columns) 2කට කඩා දත්ත පෙන්වීම
        col1, col2 = st.columns(2)
        col1.metric("Course Code", course_code)
        col2.metric("Submit Date", date)

        # මුල් අකුරු ටික පහළින් පෙන්වීම
        st.write("---")
        st.subheader("Raw Extracted Text:")
        st.text(text)