import streamlit as st
import pdfplumber
import re
import pandas as pd  # දත්ත Excel/CSV බවට පත් කිරීමට යොදාගනී

st.set_page_config(page_title="AI Data Extractor", layout="centered")

st.title("📄 AI Document Extractor")
st.write("Upload your PDF, and the system will automatically extract specific data.")

uploaded_file = st.file_uploader("Choose a PDF document", type=["pdf"])

if uploaded_file is not None:
    st.success("File uploaded successfully!")
    
    with pdfplumber.open(uploaded_file) as pdf:
        first_page = pdf.pages[0]
        text = first_page.extract_text()
        
        # --- Data Parsing ---
        course_match = re.search(r"PMAT\d{5}", text)
        course_code = course_match.group() if course_match else "Not Found"
        
        date_match = re.search(r"\d{2}/\d{2}/\d{4}", text)
        date = date_match.group() if date_match else "Not Found"

        # --- Dashboard ---
        st.subheader("📌 Extracted Information:")
        col1, col2 = st.columns(2)
        col1.metric("Course Code", course_code)
        col2.metric("Submit Date", date)
        
        # --- Export to CSV (Excel) ---
        st.write("---")
        st.subheader("💾 Download Data")
        
        # 1. ලබාගත් දත්ත Dictionary එකක් විදියට සකස් කිරීම
        data = {
            "Course Code": [course_code],
            "Submit Date": [date]
        }
        
        # 2. එය Pandas DataFrame එකක් බවට පත් කිරීම
        df = pd.DataFrame(data)
        
        # 3. DataFrame එක CSV ආකෘතියට පරිවර්තනය කිරීම
        csv = df.to_csv(index=False).encode('utf-8')
        
        # 4. Streamlit Download Button එක නිර්මාණය කිරීම
        st.download_button(
            label="Download as CSV",
            data=csv,
            file_name='extracted_data.csv',
            mime='text/csv',
        )