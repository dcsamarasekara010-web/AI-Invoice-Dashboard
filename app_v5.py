import streamlit as st
import pdfplumber
import re
import pandas as pd

st.set_page_config(page_title="AI Smart Invoice Extractor", layout="wide")

st.title("📄 AI Smart Invoice Extractor")
st.write("Upload your Invoices (PDF). The AI will find Invoice Numbers, Dates, and Total Amounts.")

uploaded_files = st.file_uploader("Choose PDF Invoices", type=["pdf"], accept_multiple_files=True)

if uploaded_files:
    st.success(f"{len(uploaded_files)} invoices uploaded successfully!")
    
    all_data = []
    
    for file in uploaded_files:
        with pdfplumber.open(file) as pdf:
            first_page = pdf.pages[0]
            text = first_page.extract_text()
            
            # --- Smart Data Parsing (Regex Patterns) ---
            
            # 1. Invoice Number සෙවීම 
            # රටාව: "INV", "Invoice", "No" වැනි වචනයකට පසු එන ඉලක්කම් හෝ අකුරු (උදා: INV-1023, Invoice #455)
            inv_pattern = re.search(r"(?:INV|Invoice|No)[^\w]?\s*#?\s*([A-Za-z0-9\-]+)", text, re.IGNORECASE)
            invoice_num = inv_pattern.group(1) if inv_pattern else "Not Found"
            
            # 2. Date සෙවීම 
            # රටාව: DD/MM/YYYY, DD-MM-YYYY, YYYY/MM/DD, හෝ මාසයේ නම සහිත දින (උදා: 27/09/2026, Sep 27, 2026)
            date_pattern = re.search(r"(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2}, \d{4})", text, re.IGNORECASE)
            invoice_date = date_pattern.group(1) if date_pattern else "Not Found"
            
            # 3. Total Amount (මුළු මුදල) සෙවීම
            # රටාව: "Total", "Amount Due" වැනි වචනයකට පසු එන මුදල් අගය (උදා: Total: Rs. 1500.00, $45.99)
            amount_pattern = re.search(r"(?:Total|Amount Due|Balance)[^\d]*([\d,]+\.\d{2})", text, re.IGNORECASE)
            total_amount = amount_pattern.group(1) if amount_pattern else "Not Found"
            
            # දත්ත list එකට ඇතුළත් කිරීම
            all_data.append({
                "File Name": file.name,
                "Invoice Number": invoice_num,
                "Date": invoice_date,
                "Total Amount": total_amount
            })

    # --- Dashboard View ---
    st.subheader("📊 Extracted Invoice Data")
    
    df = pd.DataFrame(all_data)
    st.dataframe(df, use_container_width=True)
    
    # --- Download Options ---
    st.write("---")
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="Download Report as CSV",
        data=csv,
        file_name='invoice_report.csv',
        mime='text/csv',
    )