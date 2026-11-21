import streamlit as st
import pdfplumber
import re
import pandas as pd

# Dashboard එකේ පෙනුම "Wide" (පුළුල්) කිරීම
st.set_page_config(page_title="Pro Invoice AI", page_icon="💼", layout="wide")

# ==========================================
# 1. SIDEBAR (පැති මෙනුව නිර්මාණය කිරීම)
# ==========================================
st.sidebar.title("⚙️ Control Panel")
st.sidebar.write("Upload your invoices here:")

# File upload කරන කොටස Sidebar එකට ගෙන යාම
uploaded_files = st.sidebar.file_uploader("Choose PDFs", type=["pdf"], accept_multiple_files=True)

st.sidebar.markdown("---")
# Portfolio එක සඳහා ඔයාගේ නම මෙහි ඇතුළත් කර ඇත
st.sidebar.info("Developed by Damidu | AI Automation") 

# ==========================================
# 2. MAIN DASHBOARD (ප්‍රධාන අතුරු මුහුණත)
# ==========================================
st.title("💼 AI Smart Invoice Dashboard")
st.markdown("Automate your data entry and analyze revenue instantly.")

if uploaded_files:
    all_data = []
    total_revenue = 0.0  # මුළු ආදායම ගණනය කිරීමට
    
    # Process වෙන බව පෙන්වීමට Spinner එකක් යෙදීම
    with st.spinner("Processing invoices..."):
        for file in uploaded_files:
            with pdfplumber.open(file) as pdf:
                text = pdf.pages[0].extract_text()
                
                # --- Regex Data Parsing ---
                inv_pattern = re.search(r"(?:INV|Invoice|No)[^\w]?\s*#?\s*([A-Za-z0-9\-]+)", text, re.IGNORECASE)
                invoice_num = inv_pattern.group(1) if inv_pattern else "Not Found"
                
                date_pattern = re.search(r"(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2}, \d{4})", text, re.IGNORECASE)
                invoice_date = date_pattern.group(1) if date_pattern else "Not Found"
                
                amount_pattern = re.search(r"(?:Total|Amount Due|Balance)[^\d]*([\d,]+\.\d{2})", text, re.IGNORECASE)
                total_amount_str = amount_pattern.group(1) if amount_pattern else "0.00"
                
                # ගණනය කිරීම් සඳහා String අගය Float බවට පත් කිරීම (කොමා ඉවත් කර)
                clean_amount = float(total_amount_str.replace(',', ''))
                total_revenue += clean_amount
                
                all_data.append({
                    "File Name": file.name,
                    "Invoice Number": invoice_num,
                    "Date": invoice_date,
                    "Total Amount": f"Rs. {clean_amount:,.2f}" # ලස්සනට Format කිරීම
                })

    # ==========================================
    # 3. ANALYTICS & METRICS (දත්ත විශ්ලේෂණය)
    # ==========================================
    st.subheader("📈 Business Analytics")
    
    # කොටු 3කට (Columns 3කට) කඩා දත්ත පෙන්වීම
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Invoices", len(uploaded_files))
    col2.metric("Total Revenue", f"Rs. {total_revenue:,.2f}")
    col3.metric("System Status", "Processed ✅")
    
    st.markdown("---")
    
    # ==========================================
    # 4. DATA TABLE & DOWNLOAD
    # ==========================================
    st.subheader("📄 Extracted Data")
    df = pd.DataFrame(all_data)
    st.dataframe(df, use_container_width=True) # Table එක සම්පූර්ණ තිරයේ දිගටම පෙන්වීම
    
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Excel/CSV Report",
        data=csv,
        file_name='professional_invoice_report.csv',
        mime='text/csv',
    )
else:
    # PDF දාලා නැති වෙලාවට පෙන්වන පණිවිඩය
    st.info("👈 Please upload invoice PDFs from the sidebar to view analytics.")