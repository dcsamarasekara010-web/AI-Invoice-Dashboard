import streamlit as st
import pdfplumber
import pandas as pd
import google.generativeai as genai
import json
import time 
import plotly.express as px  
import io  
import sqlite3
import hashlib

# ==========================================
# 0. API SETUP & DATABASE INIT
# ==========================================
API_KEY = "AQ.Ab8RN6KSjNNNKJyoekA7rlHFfcP2ZVEBtGvKI4tFahtemzOAVQ" 
genai.configure(api_key=API_KEY)
model = genai.GenerativeModel('gemini-3.5-flash-lite')

st.set_page_config(page_title="Pro Invoice AI", page_icon="⚡", layout="wide")

# Database Connection setup
conn = sqlite3.connect('app_database.db', check_same_thread=False)
c = conn.cursor()

# Create Tables if they don't exist
c.execute('CREATE TABLE IF NOT EXISTS users(username TEXT PRIMARY KEY, password TEXT)')
c.execute('CREATE TABLE IF NOT EXISTS invoices(username TEXT, file_name TEXT, invoice_num TEXT, date TEXT, total_amount TEXT, raw_amount REAL)')
conn.commit()

# Password Hashing Functions for Security
def make_hashes(password):
    return hashlib.sha256(str.encode(password)).hexdigest()

def check_hashes(password, hashed_text):
    return make_hashes(password) == hashed_text

# ==========================================
# 1. ADVANCED CUSTOM CSS (FOREST & EMERALD THEME)
# ==========================================
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;800&display=swap');
    
    /* Apply Inter font globally */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif !important;
        color: #FFFFFF;
    }

    /* Main App Background - Deep Forest Green */
    .stApp {
        background-color: #08442B;
    }

    /* Main Title - Clean Bold White */
    .neon-title {
        text-align: center;
        font-size: 3.2rem;
        font-weight: 800;
        color: #FFFFFF;
        letter-spacing: -0.5px;
        margin-bottom: 10px;
        margin-top: -20px;
    }

    /* Subtitle - Vibrant Emerald Green */
    .neon-subtitle {
        text-align: center;
        color: #22C55E;
        font-size: 1.2rem;
        font-weight: 600;
        margin-bottom: 30px;
    }

    /* Metric Cards - Sleek Dark Forest Glass */
    div[data-testid="stMetric"] {
        background-color: #052E1D;
        border-radius: 14px;
        padding: 22px;
        border: 1px solid rgba(34, 197, 94, 0.25);
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
        transition: all 0.3s ease;
    }
    div[data-testid="stMetric"]:hover {
        border-color: #22C55E;
        transform: translateY(-4px);
        box-shadow: 0 8px 25px rgba(34, 197, 94, 0.2);
    }
    div[data-testid="stMetricLabel"] > div {
        color: #B8D4C5 !important;
        font-weight: 500;
    }
    div[data-testid="stMetricValue"] > div {
        color: #22C55E !important;
        font-weight: 800;
    }

    /* Primary Buttons - Solid Emerald Green */
    div.stButton > button, div.stDownloadButton > button {
        background-color: #22C55E !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 10px 24px !important;
        font-weight: 600 !important;
        letter-spacing: 0.3px !important;
        transition: all 0.25s ease-in-out !important;
        box-shadow: 0 4px 12px rgba(34, 197, 94, 0.25) !important;
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover {
        background-color: #16A34A !important;
        color: #FFFFFF !important;
        box-shadow: 0 6px 18px rgba(34, 197, 94, 0.4) !important;
        transform: translateY(-2px) !important;
    }

    /* Text Inputs for Login & Signup */
    div[data-baseweb="input"] {
        background-color: #052E1D !important;
        border: 1px solid rgba(184, 212, 197, 0.3) !important;
        border-radius: 8px !important;
        color: #FFFFFF !important;
    }
    div[data-baseweb="input"]:focus-within {
        border-color: #22C55E !important;
        box-shadow: 0 0 0 2px rgba(34, 197, 94, 0.3) !important;
    }

    /* Tabs Styling (Login / Signup) */
    button[data-baseweb="tab"] {
        background-color: transparent !important;
        color: #B8D4C5 !important;
        font-size: 1.1rem !important;
        font-weight: 600 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #22C55E !important;
        border-bottom: 2px solid #22C55E !important;
    }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #052E1D;
        border-right: 1px solid rgba(34, 197, 94, 0.15);
    }
    [data-testid="stSidebar"] img {
        filter: brightness(0) invert(1);
    }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. AUTHENTICATION (LOGIN / SIGNUP)
# ==========================================
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""

if not st.session_state.logged_in:
    st.write(" ")
    st.write(" ")
    st.markdown('<div class="neon-title">⚡ AI Invoice Center</div>', unsafe_allow_html=True)
    st.markdown('<div class="neon-subtitle">Secure Cloud Access Gateway</div>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 1.5, 1])
    
    with col2:
        tab1, tab2 = st.tabs(["🔐 Secure Login", "✨ Create Account"])
        
        with tab1:
            st.write(" ")
            username = st.text_input("Username", placeholder="Enter your username", key="login_user")
            password = st.text_input("Password", type='password', placeholder="Enter your password", key="login_pass")
            st.write(" ")
            if st.button("Access Dashboard ⚡", use_container_width=True):
                c.execute("SELECT password FROM users WHERE username = ?", (username,))
                result = c.fetchone()
                if result and check_hashes(password, result[0]):
                    st.session_state.logged_in = True
                    st.session_state.username = username
                    st.rerun()
                else:
                    st.error("❌ Incorrect Username or Password!")
                    
        with tab2:
            st.write(" ")
            new_user = st.text_input("New Username", placeholder="Choose a username", key="reg_user")
            new_password = st.text_input("New Password", type='password', placeholder="Create a strong password", key="reg_pass")
            st.write(" ")
            if st.button("Register Now 🚀", use_container_width=True):
                c.execute("SELECT * FROM users WHERE username = ?", (new_user,))
                if c.fetchone():
                    st.warning("⚠️ Username already exists! Please go to Login.")
                else:
                    c.execute("INSERT INTO users(username, password) VALUES (?,?)", (new_user, make_hashes(new_password)))
                    conn.commit()
                    st.success("✅ Account Created Successfully! Please switch to Login tab.")
                    
    # Stop execution here if not logged in
    st.stop()

# ==========================================
# 3. SIDEBAR (LOGGED IN VIEW)
# ==========================================
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/8636/8636986.png", width=80) 
    st.title(f"👤 Welcome, {st.session_state.username}")
    uploaded_files = st.file_uploader("Drop PDF Invoices", type=["pdf"], accept_multiple_files=True)
    
    process_btn = st.button("🚀 Process Invoices", use_container_width=True)
    
    st.markdown("---")
    if st.button("Logout 🚪", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.rerun()
    st.caption("Developed by Damidu Chalaanya Samarasekara | AI Automation Solutions")

st.markdown('<div class="neon-title">Generative AI Invoice Dashboard</div>', unsafe_allow_html=True)

# ==========================================
# 4. PROCESS LOGIC & DATABASE INSERT
# ==========================================
if process_btn and uploaded_files:
    with st.status("🧠 AI is analyzing documents...", expanded=True) as status:
        for file in uploaded_files:
            st.write(f"📄 Extracting data from: **{file.name}**...")
            max_retries = 3
            for attempt in range(max_retries):
                try:
                    with pdfplumber.open(file) as pdf:
                        text = pdf.pages[0].extract_text()
                    
                    prompt = f"""
                    Extract details from the invoice text below. 
                    Keys must be exactly: "Invoice Number", "Date", and "Total Amount". 
                    "Total Amount" must be a simple number without currency symbols.
                    Invoice Text:
                    {text}
                    """
                    response = model.generate_content(prompt, generation_config={"response_mime_type": "application/json"})
                    ai_data = json.loads(response.text)
                    
                    inv_num = str(ai_data.get("Invoice Number", "Not Found"))
                    inv_date = str(ai_data.get("Date", "Not Found"))
                    raw_amt = float(ai_data.get("Total Amount", 0.0))
                    formatted_amt = f"Rs. {raw_amt:,.2f}"
                    
                    # Insert directly into SQLite Database
                    c.execute("INSERT INTO invoices(username, file_name, invoice_num, date, total_amount, raw_amount) VALUES (?,?,?,?,?,?)",
                              (st.session_state.username, file.name, inv_num, inv_date, formatted_amt, raw_amt))
                    conn.commit()
                    
                    time.sleep(2) 
                    break 
                except Exception as e:
                    if attempt == max_retries - 1:
                        c.execute("INSERT INTO invoices(username, file_name, invoice_num, date, total_amount, raw_amount) VALUES (?,?,?,?,?,?)",
                                  (st.session_state.username, file.name, "Error", "Error", "Rs. 0.00", 0.0))
                        conn.commit()
                    else:
                        time.sleep(60)
        
        status.update(label="✅ Processing Complete & Saved to Database!", state="complete", expanded=False)

# ==========================================
# 5. FETCH FROM DATABASE & DATA EDITOR
# ==========================================
df_db = pd.read_sql_query(f"SELECT file_name AS 'File Name', invoice_num AS 'Invoice Number', date AS 'Date', total_amount AS 'Total Amount', raw_amount AS 'Raw Amount' FROM invoices WHERE username='{st.session_state.username}'", conn)

if not df_db.empty:
    st.subheader("📑 Database (CRUD Operations)")
    
    edited_df = st.data_editor(df_db, use_container_width=True, num_rows="dynamic", hide_index=True, key="data_editor")
    
    # Save button to sync Data Editor changes back to SQLite
    if st.button("💾 Save Changes to Database"):
        c.execute("DELETE FROM invoices WHERE username=?", (st.session_state.username,))
        for _, row in edited_df.iterrows():
            c.execute("INSERT INTO invoices(username, file_name, invoice_num, date, total_amount, raw_amount) VALUES (?,?,?,?,?,?)",
                      (st.session_state.username, row['File Name'], row['Invoice Number'], row['Date'], row['Total Amount'], row['Raw Amount']))
        conn.commit()
        st.success("Database Updated Successfully! ✅")
        time.sleep(1)
        st.rerun()

    st.write("---")

    # ==========================================
    # 6. METRICS & CHARTS 
    # ==========================================
    total_processed = len(edited_df)
    total_revenue = edited_df["Raw Amount"].sum()
    
    col1, col2, col3 = st.columns(3)
    col1.metric("📂 Total Processed", total_processed)
    col2.metric("💰 Extracted Revenue", f"Rs. {total_revenue:,.2f}")
    col3.metric("🟢 Database Status", "Active (SQLite)")
    
    st.write("---")
    st.subheader("📊 Revenue Analytics")
    
    df_charts = edited_df[edited_df["Invoice Number"] != "Error"]
    
    if not df_charts.empty and len(df_charts) > 0:
        chart_col1, chart_col2 = st.columns(2)
        with chart_col1:
            fig_bar = px.bar(
                df_charts, x="Invoice Number", y="Raw Amount", text="Raw Amount", 
                title="Revenue by Invoice", color_discrete_sequence=['#22C55E'], template="plotly_dark"
            )
            fig_bar.update_traces(texttemplate='Rs. %{text:,.2f}', textposition='outside')
            fig_bar.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', margin=dict(t=50, l=25, r=25, b=25))
            st.plotly_chart(fig_bar, use_container_width=True)
            
        with chart_col2:
            fig_pie = px.pie(
                df_charts, names="Invoice Number", values="Raw Amount", hole=0.5, 
                title="Revenue Distribution", color_discrete_sequence=['#22C55E', '#16A34A', '#15803D', '#86EFAC'], template="plotly_dark"
            )
            fig_pie.update_traces(textposition='inside', textinfo='percent+label')
            fig_pie.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', margin=dict(t=50, l=25, r=25, b=25))
            st.plotly_chart(fig_pie, use_container_width=True)

    # ==========================================
    # 7. EXCEL EXPORT
    # ==========================================
    st.write("---")
    df_display = edited_df.drop(columns=["Raw Amount"]) if "Raw Amount" in edited_df.columns else edited_df
    
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='xlsxwriter') as writer:
        df_display.to_excel(writer, index=False, sheet_name='Invoice_Data')
        workbook  = writer.book
        worksheet = writer.sheets['Invoice_Data']
        header_format = workbook.add_format({'bold': True, 'fg_color': '#08442B', 'font_color': '#FFFFFF', 'border': 1, 'align': 'center', 'valign': 'vcenter'})
        cell_format = workbook.add_format({'border': 1, 'align': 'left'})
        
        for col_num, value in enumerate(df_display.columns.values):
            worksheet.write(0, col_num, value, header_format)
            
        worksheet.set_column('A:D', 25, cell_format)  

    st.download_button(label="📊 Export Final Database as Excel", data=buffer.getvalue(), file_name=f'{st.session_state.username}_invoice_database.xlsx', mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

else:
    st.info("Welcome to your personal dashboard! Upload invoices from the sidebar to start building your secure database.")