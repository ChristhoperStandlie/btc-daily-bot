import requests
import os

# Kunci dibaca dari GitHub Secrets (AMAN!)
# Untuk testing lokal, bisa isi manual di bagian default value
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "MASUKKAN_TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID", "MASUKKAN_CHAT_ID_KAMU")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "MASUKKAN_API_KEY_GEMINI")

def ambil_data_btc():
    try:
        url = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd,idr&include_24hr_change=true&include_market_cap=true"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        btc = data['bitcoin']
        return f"Harga BTC: ${btc['usd']:,} (Rp {btc['idr']:,})\nPerubahan 24j: {btc['usd_24h_change']:.2f}%"
    except Exception as e:
        return f"Gagal mengambil data: {str(e)}"

def analisa_dengan_ai(data_harga):
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={GEMINI_API_KEY}"
        prompt = f"Kamu analis kripto santai. Data BTC: {data_harga}. Berikan ringkasan 2-3 kalimat + insight psikologis + emoji + disclaimer NFA."
        payload = {"contents": [{"parts": [{"text": prompt}]}]}
        response = requests.post(url, json=payload, timeout=15)
        response.raise_for_status()
        hasil = response.json()
        if 'error' in hasil:
            return f"Error AI: {hasil['error'].get('message')}"
        return hasil['candidates'][0]['content']['parts'][0]['text']
    except Exception as e:
        return f"Gagal analisa: {str(e)}"

def kirim_ke_telegram(pesan):
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        payload = {"chat_id": CHAT_ID, "text": pesan}
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        return True
    except Exception as e:
        print(f"Gagal kirim: {str(e)}")
        return False

if __name__ == "__main__":
    print("AI Agent BTC dimulai...")
    data_btc = ambil_data_btc()
    print("Data BTC diambil.")
    analisa = analisa_dengan_ai(data_btc)
    print("Analisa selesai.")
    pesan = f"Analisa BTC Harian:\n\n{analisa}"
    if kirim_ke_telegram(pesan):
        print("Pesan terkirim ke Telegram!")
    else:
        print("Gagal kirim pesan.")
    print("Selesai!")
