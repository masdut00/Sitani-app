<script setup>
import { ref } from 'vue'
import axios from 'axios'

// State
const konteks = ref('')
const fileGambar = ref(null) // Menyimpan file yang dipilih
const previewGambar = ref(null) // Untuk menampilkan preview di layar
const hasilDiagnosa = ref('')
const isLoading = ref(false)

// Fungsi saat user memilih file
const handleFileUpload = (event) => {
  const file = event.target.files[0]
  if (file) {
    fileGambar.value = file
    // Bikin preview gambar biar user yakin
    previewGambar.value = URL.createObjectURL(file)
  }
}

// Fungsi Kirim Diagnosa
const kirimDiagnosa = async () => {
  if (!fileGambar.value) {
    alert("Pilih foto daun dulu!")
    return
  }

  isLoading.value = true
  hasilDiagnosa.value = ''

  try {
    // 1. Bungkus data dalam FormData (Wajib jika kirim file)
    const formData = new FormData()
    formData.append('file', fileGambar.value)
    formData.append('context', konteks.value || "Tidak ada info tambahan")

    // 2. Kirim ke Backend
    const response = await axios.post('http://127.0.0.1:8000/api/diagnose', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })

    // 3. Tampilkan Hasil
    hasilDiagnosa.value = response.data.reply

  } catch (error) {
    console.error(error)
    hasilDiagnosa.value = "Gagal mendiagnosa. Cek koneksi backend."
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div class="container">
    <div class="header">
      <h1>🍃 Dokter Tanaman AI</h1>
      <p>Upload foto daun, dapatkan solusi instan.</p>
    </div>

    <div class="card input-section">
      <div class="upload-box">
        <input type="file" @change="handleFileUpload" accept="image/*" />
        <p v-if="!previewGambar">Klik untuk ambil foto / pilih file</p>
        <img v-if="previewGambar" :src="previewGambar" class="preview-img" />
      </div>

      <input 
        v-model="konteks" 
        type="text" 
        placeholder="Info tambahan (Cth: Daun cabai, umur 2 minggu...)" 
        class="text-input"
      />

      <button @click="kirimDiagnosa" :disabled="isLoading || !fileGambar">
        {{ isLoading ? 'Sedang Menganalisa...' : '🔍 Diagnosa Sekarang' }}
      </button>
    </div>

    <div v-if="hasilDiagnosa" class="card result-section">
      <h3>📋 Hasil Analisa:</h3>
      <div class="result-text">{{ hasilDiagnosa }}</div>
    </div>
  </div>
</template>

<style scoped>
/* GAYA TAMPILAN MODERN */
.container {
  max-width: 500px;
  margin: 0 auto;
  padding: 20px;
  font-family: 'Segoe UI', sans-serif;
  color: #333;
}

.header { text-align: center; margin-bottom: 20px; }
.header h1 { color: #2e7d32; margin: 0; }

.card {
  background: white;
  border-radius: 15px;
  padding: 20px;
  box-shadow: 0 4px 10px rgba(0,0,0,0.1);
  margin-bottom: 20px;
}

.upload-box {
  border: 2px dashed #42b983;
  border-radius: 10px;
  padding: 20px;
  text-align: center;
  margin-bottom: 15px;
  cursor: pointer;
  position: relative;
  background: #f0fdf4;
}

.upload-box input {
  position: absolute;
  top: 0; left: 0; width: 100%; height: 100%;
  opacity: 0; /* Sembunyikan input asli */
  cursor: pointer;
}

.preview-img {
  max-width: 100%;
  max-height: 200px;
  border-radius: 8px;
}

.text-input {
  width: 100%;
  padding: 12px;
  margin-bottom: 15px;
  border: 1px solid #ddd;
  border-radius: 8px;
  box-sizing: border-box; /* Agar padding gak bikin lebar */
}

button {
  width: 100%;
  padding: 15px;
  background: #2e7d32;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  font-weight: bold;
  cursor: pointer;
  transition: background 0.3s;
}

button:hover { background: #1b5e20; }
button:disabled { background: #ccc; cursor: not-allowed; }

.result-section { background: #e8f5e9; border: 1px solid #c8e6c9; }
.result-text { white-space: pre-line; line-height: 1.6; }
</style>