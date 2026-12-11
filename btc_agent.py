import requests
import os
import time

# ==========================================
# KUNCI DARI GITHUB SECRETS
# ==========================================
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
CHAT_ID = os.environ.get("CHAT_ID", "")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

PROMPT = """Kamu analis kripto santai. Data hari ini:
{data}
Tugas:
1. Ringkasan pasar (2 kalimat).
2. Bandingkan BTC, ETH, XAUT.
3. Insight psikologis (Fear/Greed).
4. Pakai emoji.
5. Akhiri dengan "⚠️ NFA".
Format: Teks biasa, max 100 kata."""

def ambil_data():
    url = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,ethereum,tether-gold&vs_currencies=usd,idr&include_24hr_change=true"
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    data = response.json()
    
    coins = {'bitcoin': 'BTC', 'ethereum': 'ETH', 'tether-gold': 'XAUT'}
    text_tg = "💰 <b>Data Kripto Hari Ini:</b>\n\n"
    text_ai = ""
    
    for cid, sym in coins.items():
        if cid in data:
            c = data[cid]
            text_tg += f"🔹 <b>{sym}</b>\n💵 ${c['usd']:,} (Rp {c['idr']:,})\n📊 {c['usd_24h_change']:.2f}%\n\n"
            text_ai += f"- {sym}: ${c['usd']} ({c['usd_24h_change']:.2f}%)\n"
    return text_tg, text_ai

def analisa_groq(data_ai):
    """Mesin Utama: Groq (Llama 3.3)"""
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [{"role": "user", "content": PROMPT.format(data=data_ai)}],
        "temperature": 0.7, "max_tokens": 500
    }
    response = requests.post(url, json=payload, headers=headers, timeout=20)
    response.raise_for_status()
    hasil = response.json()
    if 'error' in hasil: raise Exception(hasil['error'].get('message'))
    return hasil['choices'][0]['message']['content']

def analisa_gemini(data_ai):
    """Mesin Backup: Gemini"""
    models = ["gemini-3.8-flash", "gemini-3.5-flash-lite"]
    prompt_final = PROMPT.format(data=data_ai)
    
    for model in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={GEMINI_API_KEY}"
        payload = {"contents": [{"parts": [{"text": prompt_final}]}]}
        response = requests.post(url, json=payload, timeout=20)
        response.raise_for_status()
        hasil = response.json()
        if 'error' in hasil: continue
        if 'candidates' in hasil and len(hasil['candidates']) > 0:
            return hasil['candidates'][0]['content']['parts'][0]['text']
    raise Exception("Semua model Gemini gagal")

def analisa_ai(data_ai):
    """Logika Fallback: Groq dulu, kalau gagal baru Gemini"""
    # 1. Coba Groq (3x retry)
    if GROQ_API_KEY and GROQ_API_KEY != "MASUKKAN_GROQ_API_KEY":
        for attempt in range(3):
            try:
                print(f"🔄 [Groq] Mencoba attempt {attempt+1}/3...")
                return analisa_groq(data_ai)
            except Exception as e:
                print(f"⚠️ [Groq] Gagal: {e}")
                if attempt < 2: time.sleep(2)
        print("⚠️ Groq gagal total, beralih ke Gemini...")
    
    # 2. Coba Gemini (Backup)
    if GEMINI_API_KEY and GEMINI_API_KEY != "MASUKKAN_API_KEY_GEMINI":
        for attempt in range(2):
            try:
                print(f"🔄 [Gemini] Mencoba attempt {attempt+1}/2...")
                return analisa_gemini(data_ai)
            except Exception as e:
                print(f"⚠️ [Gemini] Gagal: {e}")
                if attempt < 1: time.sleep(2)
                
    return "⚠️ Semua AI sedang sibuk. Data harga tetap valid di atas."

def kirim_telegram(pesan):
    for attempt in range(3):
        try:
            url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
            payload = {"chat_id": CHAT_ID, "text": pesan, "parse_mode": "HTML"}
            response = requests.post(url, json=payload, timeout=15)
            response.raise_for_status()
            print("✅ Terkirim ke Telegram!")
            return True
        except Exception as e:
            print(f"⚠️ Kirim gagal {attempt+1}: {e}")
            time.sleep(2)
    return False

if __name__ == "__main__":
    print("🤖 AI Agent Kripto Dimulai...")
    
    if not TELEGRAM_TOKEN or not CHAT_ID:
        print("❌ Token/Chat ID kosong! Cek Secrets.")
        exit(1)

    print("📊 Mengambil data...")
    data_tg, data_ai = ambil_data()
    
    print("🧠 Menganalisa...")
    analisa = analisa_ai(data_ai)
    
    print("📤 Mengirim...")
    pesan = f"{data_tg}🧠 <b>Analisa AI:</b>\n\n{analisa}"
    
    if kirim_telegram(pesan):
        print("🎉 SELESAI!")
    else:
        print("❌ GAGAL kirim Telegram!")
        exit(1)
