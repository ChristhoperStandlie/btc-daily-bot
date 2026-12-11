import requests
import os

# ==========================================
# KUNCI DARI GITHUB SECRETS
# ==========================================
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "MASUKKAN_TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID", "MASUKKAN_CHAT_ID_KAMU")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "MASUKKAN_GROQ_API_KEY")

def ambil_data_kripto():
    """Mengambil data BTC, ETH, dan XAUT dari CoinGecko"""
    try:
        url = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,ethereum,tether-gold&vs_currencies=usd,idr&include_24hr_change=true&include_market_cap=true"
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        data = response.json()
        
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
                hasil_text += f"🔹 <b>{symbol}</b>\n"
                hasil_text += f"   💵 Harga: ${c['usd']:,} (Rp {c['idr']:,})\n"
                hasil_text += f"   📊 Perubahan 24j: {c['usd_24h_change']:.2f}%\n\n"
                
                data_mentah += f"- {symbol}: ${c['usd']} (Perubahan: {c['usd_24h_change']:.2f}%)\n"
                
        return hasil_text, data_mentah
    except Exception as e:
        return f"⚠️ Gagal mengambil data: {str(e)}", ""

def analisa_dengan_ai(data_mentah):
    """Mengirim data ke Groq AI (Llama 3.3 70B) - PALING STABIL!"""
    try:
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }
        
        prompt = f"""Kamu adalah analis kripto dan aset digital profesional yang santai.

Data pasar hari ini:
{data_mentah}

Tugas kamu:
1. Berikan ringkasan singkat kondisi pasar hari ini (maksimal 3 kalimat).
2. Bandingkan pergerakan BTC, ETH, dan XAUT (Emas digital). Mana yang lebih kuat?
3. Berikan insight psikologis pasar (Fear/Takut atau Greed/Serakah).
4. Gunakan emoji yang relevan.
5. Akhiri dengan disclaimer "⚠️ Bukan nasihat keuangan (NFA)".

Format: Teks biasa yang rapi, mudah dibaca di HP. Maksimal 150 kata."""

        payload = {
            "model": "llama-3.3-70b-versatile",
            "messages": [
                {"role": "system", "content": "Kamu analis kripto profesional yang santai dan mudah dipahami."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 500
        }
        
        print(f"🔄 Mengirim ke Groq (Llama 3.3 70B)...")
        response = requests.post(url, json=payload, headers=headers, timeout=20)
        response.raise_for_status()
        hasil = response.json()
        
        if 'error' in hasil:
            return f"❌ Error AI: {hasil['error'].get('message', 'Unknown')}"
        
        print(f"✅ Sukses dapat analisa dari Groq!")
        return hasil['choices'][0]['message']['content']
    
    except Exception as e:
        return f"❌ Gagal analisa: {str(e)}"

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
    
    print("\n📊 Langkah 1: Mengambil data BTC, ETH, XAUT...")
    data_telegram, data_ai = ambil_data_kripto()
    print("✅ Data berhasil diambil.")
    
    print("\n🧠 Langkah 2: AI sedang menganalisa pasar...")
    analisa = analisa_dengan_ai(data_ai)
    print("✅ Analisa selesai.")
    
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
