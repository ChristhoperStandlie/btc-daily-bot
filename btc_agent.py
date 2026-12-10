import requests
import os

# Kunci dibaca dari GitHub Secrets (AMAN!)
# Untuk testing lokal, bisa isi manual di bagian default value
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "MASUKKAN_TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID", "MASUKKAN_CHAT_ID_KAMU")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "MASUKKAN_API_KEY_GEMINI")

def ambil_data_kripto():
    """Mengambil data BTC, ETH, dan XAUT dari CoinGecko"""
    try:
        # Tambahkan ethereum dan tether-gold (XAUT) di parameter ids
        url = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,ethereum,tether-gold&vs_currencies=usd,idr&include_24hr_change=true&include_market_cap=true"
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        data = response.json()
        
        # Mapping ID CoinGecko ke simbol yang kita mau
        coins = {
            'bitcoin': 'BTC',
            'ethereum': 'ETH',
            'tether-gold': 'XAUT'
        }
        
        hasil_text = "💰 <b>Data Kripto Hari Ini:</b>\n\n"
        data_mentah = ""
        
        for coin_id, symbol in coins.items():
            if coin_id in data:
                c = data[coin_id]
                # Format untuk Telegram (HTML)
                hasil_text += f"🔹 <b>{symbol}</b>\n"
                hasil_text += f"   💵 Harga: ${c['usd']:,} (Rp {c['idr']:,})\n"
                hasil_text += f"   📊 Perubahan 24j: {c['usd_24h_change']:.2f}%\n\n"
                
                # Format untuk AI (Teks biasa)
                data_mentah += f"- {symbol}: ${c['usd']} (Perubahan: {c['usd_24h_change']:.2f}%)\n"
                
        return hasil_text, data_mentah
    except Exception as e:
        return f"⚠️ Gagal mengambil data: {str(e)}", ""

def analisa_dengan_ai(data_mentah):
    """Mengirim data ke Google Gemini untuk dianalisa"""
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={GEMINI_API_KEY}"
        
        prompt = f"""Kamu adalah analis kripto dan aset digital profesional yang santai.

Data pasar hari ini:
{data_mentah}

Tugas kamu:
1. Berikan ringkasan singkat kondisi pasar hari ini berdasarkan data di atas (maksimal 3 kalimat).
2. Bandingkan sedikit pergerakan antara BTC, ETH, dan XAUT (Emas digital). Apakah kripto sedang lebih kuat dari emas atau sebaliknya?
3. Berikan insight psikologis pasar (Fear/Takut atau Greed/Serakah).
4. Gunakan emoji yang relevan.
5. Akhiri dengan disclaimer "⚠️ Bukan nasihat keuangan (NFA)".

Format: Teks biasa yang rapi, mudah dibaca di HP."""

        payload = {
            "contents": [{"parts": [{"text": prompt}]}]
        }
        
        response = requests.post(url, json=payload, timeout=15)
        response.raise_for_status()
        hasil = response.json()
        
        if 'error' in hasil:
            return f"❌ Error dari AI: {hasil['error'].get('message', 'Unknown error')}"
        
        return hasil['candidates'][0]['content']['parts'][0]['text']
    
    except Exception as e:
        return f"❌ Gagal menganalisa: {str(e)}"

def kirim_ke_telegram(pesan):
    """Mengirim hasil analisa ke Telegram"""
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        payload = {
            "chat_id": CHAT_ID,
            "text": pesan,
            "parse_mode": "HTML"
        }
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        return True
    except Exception as e:
        print(f"❌ Gagal kirim ke Telegram: {str(e)}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("🤖 AI Agent Kripto Harian - Dimulai...")
    print("=" * 50)
    
    # Langkah 1: Ambil data
    print("\n📊 Langkah 1: Mengambil data BTC, ETH, XAUT...")
    data_telegram, data_ai = ambil_data_kripto()
    print("✅ Data berhasil diambil.")
    
    # Langkah 2: Analisa AI
    print("\n🧠 Langkah 2: AI sedang menganalisa pasar...")
    analisa = analisa_dengan_ai(data_ai)
    print("✅ Analisa selesai.")
    
    # Langkah 3: Gabungkan dan Kirim
    print("\n📤 Langkah 3: Mengirim ke Telegram...")
    pesan_lengkap = f"{data_telegram}🧠 <b>Analisa AI:</b>\n\n{analisa}"
    sukses = kirim_ke_telegram(pesan_lengkap)
    
    if sukses:
        print("✅ Pesan berhasil dikirim ke Telegram!")
    else:
        print("❌ Gagal mengirim pesan.")
    
    print("\n" + "=" * 50)
    print("🎉 SELESAI!")
    print("=" * 50)
