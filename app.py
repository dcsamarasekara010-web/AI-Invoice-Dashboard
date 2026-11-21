import streamlit as st
import pdfplumber

# Set the page configuration (Title and Layout)
st.set_page_config(page_title="AI Invoice Extractor", layout="centered")

# Main Title and Description
st.title("📄 AI Invoice Extractor")
st.write("Upload your invoice as a PDF, and the system will automatically extract the data.")

# Create a file uploader widget
uploaded_file = st.file_uploader("Choose an Invoice (PDF format)", type=["pdf"])

# Check if a file has been uploaded by the user
if uploaded_file is not None:
    # Show a success message
    st.success("File uploaded successfully!")
    
    # Read the PDF file using pdfplumber
    with pdfplumber.open(uploaded_file) as pdf:
        # Extract text from the first page
        first_page = pdf.pages[0]
        extracted_text = first_page.extract_text()
        
        # Display the extracted text on the web dashboard
        st.subheader("Raw Extracted Text:")
        st.text(extracted_text)