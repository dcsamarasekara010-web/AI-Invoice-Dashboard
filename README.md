# ⚡ Generative AI Invoice Processing & Analytics Dashboard

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Google_Gemini_AI-8E75B2?style=for-the-badge&logo=google&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)

An end-to-end, AI-powered web application that automates PDF invoice data extraction, stores records persistently in a local database, visualizes revenue analytics, and exports professionally formatted Excel reports—wrapped in a modern Neon-themed dark UI.

---

## 📸 Screenshots

<img width="1897" height="912" alt="Screenshot 2026-11-21 182735" src="https://github.com/user-attachments/assets/914c0885-61bb-4d2f-8e9b-cdacce1e8d33" />

<img width="1901" height="917" alt="Screenshot 2026-11-21 182847" src="https://github.com/user-attachments/assets/f7fa7723-4b1b-418a-9915-4947693506d1" />

<img width="1897" height="900" alt="Screenshot 2026-11-21 182903" src="https://github.com/user-attachments/assets/f80d2106-ec61-4033-b2e3-86803e47a8de" />

---

## ✨ Key Features

- **🤖 Automated AI Extraction:** Extracts `Invoice Number`, `Date`, and `Total Amount` from uploaded PDF invoices in structured JSON format using **Google Gemini 3.5 Flash-Lite** and `pdfplumber`.
- **🔐 Secure Authentication:** Multi-user **Login & Sign Up** gateway with SHA-256 password hashing (`hashlib`) so each user manages their own isolated invoice records.
- **🗄️ Persistent CRUD Database:** Built-in **SQLite** database (`app_database.db`) with an interactive `st.data_editor` table to view, edit, add, or delete records and sync changes back to storage.
- **📊 Interactive Revenue Analytics:** Real-time KPI metric cards paired with **Plotly** dark-mode Bar and Donut charts to visualize revenue breakdown and distribution.
- **📥 Formatted Excel Export:** One-click export to `.xlsx` using `XlsxWriter` with styled headers, borders, and auto-adjusted column widths.
- **🛡️ Robust Error Handling:** Built-in API rate-limit retry logic (with automatic cooldown) and graceful handling of unreadable or corrupted PDF files.

---

## 🛠️ Tech Stack

| Category | Technology |
| :--- | :--- |
| **Frontend / UI** | Streamlit, Custom HTML/CSS (Neon Glassmorphism Theme) |
| **AI & PDF Parsing** | Google Generative AI (`gemini-3.5-flash-lite`), `pdfplumber` |
| **Database & Auth** | SQLite3, `hashlib` (SHA-256) |
| **Data & Analytics** | Pandas, Plotly Express |
| **Reporting** | XlsxWriter |

---

## 📂 Project Structure

```text
Invoice_Automation/
├── ai_app.py              # Main Streamlit application
├── requirements.txt       # Python dependencies
├── .gitignore             # Excludes local DB and cache files
└── README.md              # Project documentation

🔮 Future Roadmap
[ ] Migrate local SQLite storage to a cloud-native PostgreSQL database (Supabase or AWS RDS) for multi-user SaaS deployment.

[ ] Add OCR support for scanned image-based invoices.

[ ] Implement date-range filtering and monthly revenue trend forecasting.
