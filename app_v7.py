import streamlit as st
import pdfplumber
import re
import pandas as pd

st.set_page_config(page_title="Pro Invoice AI", page_icon="⚡", layout="wide")

# ==========================================
# 0. CUSTOM CSS (Modern UI Styling)
# ==========================================
# HTML සහ CSS යොදාගෙන පද්ධතියට Neon සහ Modern පෙනුමක් ලබා දීම
st.markdown("""
    <style>
    /* ප්‍රධාන මාතෘකාවට Neon Glow එකක් ලබා දීම */
    .neon-title {
        text-align: center;
        font-size: 3.5rem;
        font-weight: 800;
        color: #ffffff;
        text-shadow: 0 0 10px #00e5ff, 0 0 20px #00e5ff, 0 0 40px #00e5ff;
        margin-bottom: 30px;
    }
    
    /* Metric Cards (දත්ත පෙන්වන කොටු) ආකර්ෂණීය කිරීම */
    div[data-testid="stMetric"] {
        background-color: #11111b;
        border-radius: 15px;
        padding: 20px;
        border: 1px solid #2a2a35;
        box-shadow: 0 4px 15px rgba(0, 229, 255, 0.05);
        transition: all 0.3s ease-in-out;
    }
    
    /* කොටු මතට මවුස් එක ගෙන ගිය විට (Hover) දිලිසෙන පෙනුම */
    div[data-testid="stMetric"]:hover {
        border-color: #00e5ff;
        box-shadow: 0 0 20px rgba(0, 229, 255, 0.4);
        transform: translateY(-5px);
    }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 1. SIDEBAR
# ==========================================
st.sidebar.title("⚡ Control Center")
uploaded_files = st.sidebar.file_uploader("Upload Invoice PDFs", type=["pdf"], accept_multiple_files=True)

st.sidebar.markdown("---")
st.sidebar.info("Developed by Damidu | AI Automation Solutions") 

# ==========================================
# 2. MAIN DASHBOARD
# ==========================================
# Custom CSS මාතෘකාව Dashboard එකට ඇතුළත් කිරීම
st.markdown('<div class="neon-title">AI Smart Invoice Dashboard</div>', unsafe_allow_html=True)

if uploaded_files:
    all_data = []
    total_revenue = 0.0
    
    with st.spinner("Extracting data... Please wait."):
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
                
                clean_amount = float(total_amount_str.replace(',', ''))
                total_revenue += clean_amount
                
                all_data.append({
                    "File Name": file.name,
                    "Invoice Number": invoice_num,
                    "Date": invoice_date,
                    "Total Amount": f"Rs. {clean_amount:,.2f}"
                })

    # ==========================================
    # 3. ANALYTICS & METRICS
    # ==========================================
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Invoices Processed", len(uploaded_files))
    col2.metric("Total Extracted Revenue", f"Rs. {total_revenue:,.2f}")
    col3.metric("System AI Status", "Active & Processed ✅")
    
    st.markdown("---")
    
    # ==========================================
    # 4. DATA TABLE & DOWNLOAD
    # ==========================================
    st.subheader("📑 Extracted Data Overview")
    df = pd.DataFrame(all_data)
    st.dataframe(df, use_container_width=True)
    
    st.write(" ")
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Export Data as CSV",
        data=csv,
        file_name='modern_invoice_report.csv',
        mime='text/csv',
    )
else:
    st.info("👈 Please upload invoice PDFs from the sidebar to activate the AI dashboard.")