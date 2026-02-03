import os
import httpx
import uvicorn
import base64
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import datetime

# 1. Load Environment Variables
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")
SHEET_URL = os.getenv("APPS_SCRIPT_URL")
# URL API Google
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={API_KEY}"

app = FastAPI()

# 2. CORS (Tetap sama)
origins = ["http://localhost:5173", "http://127.0.0.1:5173"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# --- FUNGSI BANTUAN: SIMPAN KE SPREADSHEET ---
async def simpan_ke_sheet(info_tanaman, hasil_ai):
    # 1. Ambil waktu sekarang
    waktu = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # 2. Siapkan data sesuai format Apps Script yang kita buat
    payload = {
        "nama_sheet": "riwayat",  # Sesuai nama tab di Google Sheet
        "aksi": "tambah",
        "isi_baris": [waktu, info_tanaman, hasil_ai]
    }
    
    # 3. Kirim "tembakan" data ke Google (Fire & Forget)
    # Kita pakai try-except agar kalau DB error, aplikasi tidak macet
    async with httpx.AsyncClient() as client:
        try:
            await client.post(SHEET_URL, json=payload, timeout=5.0)
            print("✅ Data berhasil disimpan ke Sheet!")
        except Exception as e:
            print(f"⚠️ Gagal simpan ke DB: {e}")

# --- FUNGSI BANTUAN: GEMINI VISION (MANUAL) ---
async def tanya_gemini_vision(prompt_text: str, image_bytes: bytes = None):
    headers = {"Content-Type": "application/json"}
    
    # 1. Siapkan Bagian Teks
    parts = [{"text": prompt_text}]
    
    # 2. Jika ada gambar, tambahkan Bagian Gambar (Base64)
    if image_bytes:
        # Ubah gambar jadi text base64
        base64_image = base64.b64encode(image_bytes).decode('utf-8')
        parts.append({
            "inline_data": {
                "mime_type": "image/jpeg", # Anggap semua jpeg biar mudah
                "data": base64_image
            }
        })

    # 3. Rakit Payload JSON
    payload = {
        "contents": [{"parts": parts}]
    }

    # 4. Kirim Request
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(GEMINI_URL, json=payload, headers=headers, timeout=60.0) # Timeout dilamain dikit buat upload
            if response.status_code != 200:
                return f"Error Google: {response.text}"
            data = response.json()
            return data["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:
            return f"Error Server: {str(e)}"

# --- ENDPOINT BARU: DIAGNOSA (Menerima Gambar) ---
@app.post("/api/diagnose")
async def diagnose_endpoint(
    file: UploadFile = File(...),   # Menerima File Gambar
    context: str = Form(...)        # Menerima Teks Konteks (Umur/Cuaca)
):
    # Baca isi file gambar
    image_content = await file.read()
    
    # Buat Prompt Khusus Dokter Tanaman
    system_prompt = f"""
    Kamu adalah Ahli Patologi Tanaman (Si Tani).
    Konteks Petani: {context}
    
    Tugas:
    1. Identifikasi penyakit/hama dari gambar daun tersebut.
    2. Berikan solusi organik/nabati terlebih dahulu.
    3. Jika tanaman terlihat sehat, katakan sehat.
    
    Jawab dengan format poin-poin singkat.
    """
    
    # Kirim ke Gemini
    hasil_diagnosa = await tanya_gemini_vision(system_prompt, image_content)
    await simpan_ke_sheet(context, hasil_diagnosa)
    return {"reply": hasil_diagnosa}

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)