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
API_KEY = "PASTE_YOUR_API_KEY_HERE" 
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
# 1. ADVANCED CUSTOM CSS (NEON EFFECTS)
# ==========================================
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;800&display=swap');
    html, body, [class*="css"]  { font-family: 'Poppins', sans-serif; }
    
    /* Main Glowing Title */
    .neon-title {
        text-align: center; font-size: 3.5rem; font-weight: 800; color: #ffffff;
        text-transform: uppercase; letter-spacing: 2px;
        text-shadow: 0 0 5px #00e5ff, 0 0 15px #00e5ff, 0 0 30px #00e5ff; 
        margin-bottom: 20px; margin-top: -20px;
    }

    /* Subtitles glowing effect */
    .neon-subtitle {
        text-align: center; color: #00e5ff; font-weight: 600; margin-bottom: 20px;
    }

    /* Glassmorphism Metric Cards */
    div[data-testid="stMetric"] {
        background: rgba(17, 17, 27, 0.6); backdrop-filter: blur(10px);
        border-radius: 20px; padding: 25px; border: 1px solid rgba(0, 229, 255, 0.2); 
        box-shadow: 0 8px 32px 0 rgba(0, 229, 255, 0.1);
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    }
    div[data-testid="stMetric"]:hover {
        border-color: #00e5ff; box-shadow: 0 0 25px rgba(0, 229, 255, 0.5); 
        transform: translateY(-8px) scale(1.02);
    }
    div[data-testid="stMetricValue"] > div { color: #00e5ff; font-weight: 800; }

    /* Neon Glowing Buttons (All buttons including login/signup) */
    div.stButton > button, div.stDownloadButton > button {
        background-color: transparent !important; color: #00e5ff !important;
        border: 2px solid #00e5ff !important; border-radius: 10px !important;
        padding: 10px 24px !important; font-weight: 600 !important;
        text-transform: uppercase !important; letter-spacing: 1px !important;
        transition: all 0.3s ease-in-out !important; box-shadow: 0 0 10px rgba(0, 229, 255, 0.2) !important;
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover {
        background-color: #00e5ff !important; color: #000000 !important;
        box-shadow: 0 0 20px rgba(0, 229, 255, 0.8), 0 0 40px rgba(0, 229, 255, 0.4) !important;
        transform: scale(1.02) !important;
    }
    
    /* Neon Glowing Text Inputs for Login & Signup */
    div[data-baseweb="input"] {
        background-color: rgba(17, 17, 27, 0.6) !important;
        border: 1px solid rgba(0, 229, 255, 0.3) !important;
        border-radius: 8px !important;
        color: #ffffff !important;
        transition: all 0.3s ease;
    }
    div[data-baseweb="input"]:focus-within {
        border-color: #00e5ff !important;
        box-shadow: 0 0 15px rgba(0, 229, 255, 0.5) !important;
    }

    /* Tabs Styling (Login/Signup Tabs) */
    button[data-baseweb="tab"] {
        background-color: transparent !important; color: #cccccc !important;
        font-size: 1.2rem !important; font-weight: 600 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #00e5ff !important; border-bottom: 2px solid #00e5ff !important;
        text-shadow: 0 0 10px rgba(0, 229, 255, 0.5);
    }
    
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: #0b0b14; border-right: 1px solid rgba(0, 229, 255, 0.1);
    }
    [data-testid="stSidebar"] img { filter: brightness(0) invert(1); }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. AUTHENTICATION (BEAUTIFIED LOGIN/SIGNUP)
# ==========================================
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""

if not st.session_state.logged_in:
    st.write(" ") # Top padding
    st.write(" ")
    st.markdown('<div class="neon-title">⚡ AI Invoice Center</div>', unsafe_allow_html=True)
    st.markdown('<div class="neon-subtitle">Secure Cloud Access Gateway</div>', unsafe_allow_html=True)
    
    # Create columns to center the Login/Signup box on the screen
    col1, col2, col3 = st.columns([1, 1.5, 1])
    
    with col2:
        # Using Modern Tabs instead of Radio buttons
        tab1, tab2 = st.tabs(["🔐 Secure Login", "✨ Create Account"])
        
        with tab1:
            st.write(" ")
            username = st.text_input("Username", placeholder="Enter your username", key="login_user")
            password = st.text_input("Password", type='password', placeholder="Enter your password", key="login_pass")
            st.write(" ")
            # use_container_width=True makes the button full width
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
# Read current user's data from Database
df_db = pd.read_sql_query(f"SELECT file_name AS 'File Name', invoice_num AS 'Invoice Number', date AS 'Date', total_amount AS 'Total Amount', raw_amount AS 'Raw Amount' FROM invoices WHERE username='{st.session_state.username}'", conn)

if not df_db.empty:
    st.subheader("📑 Database ")
    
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
    col3.metric("🟢 Database Status", "Cloud Ready")
    
    st.write("---")
    st.subheader("📊 Revenue Analytics")
    
    df_charts = edited_df[edited_df["Invoice Number"] != "Error"]
    
    if not df_charts.empty and len(df_charts) > 0:
        chart_col1, chart_col2 = st.columns(2)
        with chart_col1:
            fig_bar = px.bar(df_charts, x="Invoice Number", y="Raw Amount", text="Raw Amount", title="Revenue by Invoice", color_discrete_sequence=['#00e5ff'], template="plotly_dark")
            fig_bar.update_traces(texttemplate='Rs. %{text:,.2f}', textposition='outside')
            fig_bar.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', margin=dict(t=50, l=25, r=25, b=25))
            st.plotly_chart(fig_bar, use_container_width=True)
            
        with chart_col2:
            fig_pie = px.pie(df_charts, names="Invoice Number", values="Raw Amount", hole=0.5, title="Revenue Distribution", color_discrete_sequence=['#00e5ff', '#00b8cc', '#008b99', '#005c66'], template="plotly_dark")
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
        header_format = workbook.add_format({'bold': True, 'fg_color': '#00e5ff', 'font_color': '#000000', 'border': 1, 'align': 'center', 'valign': 'vcenter'})
        cell_format = workbook.add_format({'border': 1, 'align': 'left'})
        
        for col_num, value in enumerate(df_display.columns.values):
            worksheet.write(0, col_num, value, header_format)
            
        worksheet.set_column('A:D', 25, cell_format)  

    st.download_button(label="📊 Export Final Database as Excel", data=buffer.getvalue(), file_name=f'{st.session_state.username}_invoice_database.xlsx', mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

else:
    st.info("Welcome to your personal dashboard! Upload invoices to start building your secure database.")