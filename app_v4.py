import streamlit as st
import pdfplumber
import re
import pandas as pd

st.set_page_config(page_title="AI Batch Data Extractor", layout="wide")

st.title("📄 AI Batch Document Extractor")
st.write("Upload multiple PDFs, and the system will extract data from all of them into a single file.")

# accept_multiple_files=True යෙදීමෙන් ගොනු කිහිපයක් එකවර upload කිරීමට ඉඩ ලබා දේ
uploaded_files = st.file_uploader("Choose PDF documents", type=["pdf"], accept_multiple_files=True)

# ගොනු upload කර ඇත්දැයි පරීක්ෂා කිරීම (දැන් මෙය list එකක් බැවින් 'if uploaded_files:' ලෙස යොදාගනී)
if uploaded_files:
    st.success(f"{len(uploaded_files)} files uploaded successfully!")
    
    # සියලුම දත්ත එකතු කිරීමට හිස් list එකක් සෑදීම
    all_data = []
    
    # එකින් එක PDF ගොනුව කියවීම සඳහා For Loop එකක් භාවිතා කිරීම
    for file in uploaded_files:
        with pdfplumber.open(file) as pdf:
            first_page = pdf.pages[0]
            text = first_page.extract_text()
            
            # --- Data Parsing ---
            course_match = re.search(r"PMAT\d{5}", text)
            course_code = course_match.group() if course_match else "Not Found"
            
            date_match = re.search(r"\d{2}/\d{2}/\d{4}", text)
            date = date_match.group() if date_match else "Not Found"
            
            # කියවාගත් දත්ත list එකට ඇතුළත් කිරීම (PDF එකේ නමත් සමග)
            all_data.append({
                "File Name": file.name,
                "Course Code": course_code,
                "Submit Date": date
            })

    # --- Dashboard ---
    st.subheader("📌 Extracted Information (Master Table):")
    
    # List එක Pandas DataFrame එකක් බවට පත් කිරීම
    df = pd.DataFrame(all_data)
    
    # Dashboard එකේ දත්ත Table එකක් ලෙස පෙන්වීම
    st.dataframe(df, use_container_width=True)
    
    # --- Export Master Data to CSV ---
    st.write("---")
    st.subheader("💾 Download Master Data")
    
    csv = df.to_csv(index=False).encode('utf-8')
    
    st.download_button(
        label="Download All Data as CSV",
        data=csv,
        file_name='batch_extracted_data.csv',
        mime='text/csv',
    )