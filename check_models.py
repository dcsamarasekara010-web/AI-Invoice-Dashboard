'''import google.generativ
        eai as genai

# මෙතනට ඔයාගේ API Key එක දාන්න
genai.configure(api_key="AQ.Ab8RN6KSjNNNKJyoekA7rlHFfcP2ZVEBtGvKI4tFahtemzOAVQ") 

print("Available Models:")
for m in genai.list_models():
    if 'generateContent' in m.supported_generation_methods:
        print(m.name)

AQ.Ab8RN6KSjNNNKJyoekA7rlHFfcP2ZVEBtGvKI4tFahtemzOAVQ

        model = genai.GenerativeModel('gemini-3.8-flash')
        model = genai.GenerativeModel('gemini-3.5-flash-lite')
        #streamlit run ai_app.py'''