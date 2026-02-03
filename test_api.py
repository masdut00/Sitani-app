import google.generativeai as genai

# Ganti dengan API Key kamu
genai.configure(api_key="AIzaSyDkocDVcF3X5yXqrLDKFUZ-vblMabhiDH0")

# List semua model yang tersedia
models = genai.list_models()

print("Daftar Model Gemini:")
for model in models:
    if "generateContent" in model.supported_generation_methods:
        print(f"- {model.name}")
