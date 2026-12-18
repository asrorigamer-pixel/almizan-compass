#!/usr/bin/env python3
"""Al-Mizan Compass - Daily Life, Recruiter SPX & Trading Assistant Bot (Character & Activity Persona Edition)."""

import csv
import json
import os
import random
import sys
import time
import traceback
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

WIB = ZoneInfo("Asia/Jakarta")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(BASE_DIR, "state", "daily_state.json")
CSV_FILE = os.path.join(BASE_DIR, "state", "riwayat_aktivitas.csv")
FLAG_FILE = os.path.join(BASE_DIR, "state", "continue")

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()
GEMINI_KEYS = [k.strip() for k in [
    os.getenv("GEMINI_KEY_1", ""),
    os.getenv("GEMINI_KEY_2", ""),
    os.getenv("GEMINI_KEY_3", ""),
] if k.strip()]

GEMINI_MODELS = ["gemini-2.5-flash", "gemini-2.0-flash"]
LOOP_MINUTES = float(os.getenv("LOOP_MINUTES", "340"))

BOT_BRAND_HEADER = "✦ 𝗔𝗟-𝗠𝗜𝗭𝗔𝗡 𝗖𝗢𝗠𝗣𝗔𝗦𝗦 ✦"
CAT_BADGE = {
    "Ibadah": "🕌 𝗜𝗕𝗔𝗗𝗔𝗛 & 𝗔𝗠𝗔𝗟𝗔𝗡",
    "Kerja": "💼 𝗞𝗔𝗥𝗜𝗘𝗥 & 𝗥𝗘𝗞𝗥𝗨𝗧𝗠𝗘𝗡",
    "Keluarga": "🏡 𝗞𝗘𝗟𝗨𝗔𝗥𝗚𝗔 & 𝗦𝗜𝗟𝗔𝗧𝗨𝗥𝗔𝗛𝗠𝗜",
    "Istirahat": "🌿 𝗥𝗘𝗛𝗔𝗧 & 𝗣𝗘𝗠𝗨𝗟𝗜𝗛𝗔𝗡",
    "Trading": "📈 𝗠𝗔𝗥𝗞𝗘𝗧 & 𝗧𝗥𝗔𝗗𝗜𝗡𝗚"
}

ACTIVITY_CHARACTERS = {
    "sahur_subuh": {
        "char": "🍽️ ➔ 🧎‍♂️🤲",
        "scene": "〔 𝗦𝗮𝗵𝘂𝗿 𝗕𝗲𝗿𝗸𝗮𝗵 & 𝗦𝘂𝗷𝘂𝗱 𝗙𝗮𝗷𝗮𝗿 〕"
    },
    "subuh": {
        "char": "🧎‍♂️🤲 🕌",
        "scene": "〔 𝗠𝗲𝗻𝗴𝗵𝗮𝗱𝗮𝗽 𝗦𝗮𝗻𝗴 𝗣𝗲𝗺𝗶𝗹𝗶𝗸 𝗥𝗲𝘇𝗲𝗸𝗶 〕"
    },
    "dzikir_pagi": {
        "char": "📿🧘‍♂️✨",
        "scene": "〔 𝗪𝗶𝗿𝗶𝗱 𝗣𝗮𝗴𝗶 & 𝗣𝗲𝗿𝗶𝘀𝗮𝗶 𝗗𝗶𝗿𝗶 〕"
    },
    "dhuha": {
        "char": "☀️🧎‍♂️🤲",
        "scene": "〔 𝗣𝗲𝗺𝗯𝘂𝗸𝗮 𝗣𝗶𝗻𝘁𝘂 𝗥𝗲𝘇𝗲𝗸𝗶 𝗣𝗮𝗴𝗶 〕"
    },
    "absen_masuk": {
        "char": "📍👨‍💼📲",
        "scene": "〔 𝗖𝗵𝗲𝗰𝗸-𝗜𝗻 𝗠𝗼𝗱𝗲 𝗣𝗿𝗼𝗳𝗲𝘀𝗶𝗼𝗻𝗮𝗹 〕"
    },
    "onboarding_pagi": {
        "char": "🤝👷‍♂️📋",
        "scene": "〔 𝗠𝗲𝗻𝗴𝗮𝘄𝗮𝗹 𝗞𝗮𝗻𝗱𝗶𝗱𝗮𝘁 𝗦𝗶𝗮𝗽 𝗧𝗲𝗿𝗷𝘂𝗻 〕"
    },
    "koordinasi_gudang": {
        "char": "🏭🗣️👨‍💼",
        "scene": "〔 𝗦𝗶𝗻𝗸𝗿𝗼𝗻𝗶𝘀𝗮𝘀𝗶 𝗞𝘂𝗼𝘁𝗮 𝗢𝗻-𝗦𝗶𝘁𝗲 〕"
    },
    "gali_data_lama": {
        "char": "🕵️‍♂️📂🔍",
        "scene": "〔 𝗠𝗲𝗻𝗴𝗴𝗮𝗹𝗶 𝗛𝗮𝗿𝘁𝗮 𝗞𝗮𝗿𝘂𝗻 𝗗𝗮𝘁𝗮𝗯𝗮𝘀𝗲 〕"
    },
    "posting_batch1": {
        "char": "📢📲💬",
        "scene": "〔 𝗧𝗲𝗯𝗮𝗿 𝗝𝗮𝗿𝗶𝗻𝗴 & 𝗦𝗮𝗽𝘂 𝗕𝗲𝗿𝘀𝗶𝗵 𝗖𝗵𝗮𝘁 〕"
    },
    "zuhur_pulang": {
        "char": "🏠🧎‍♂️🤲",
        "scene": "〔 𝗝𝗲𝗱𝗮 𝗧𝗲𝗻𝗴𝗮𝗵 𝗛𝗮𝗿𝗶 & 𝗦𝘂𝗷𝘂𝗱 𝗭𝘂𝗵𝘂𝗿 〕"
    },
    "keluarga_siang": {
        "char": "👨‍👩‍👦🍚🍼",
        "scene": "〔 𝗠𝗼𝗱𝗲 𝗔𝘆𝗮𝗵 & 𝗦𝘂𝗮𝗺𝗶 𝗦𝗶𝗮𝗴𝗮 〕"
    },
    "power_nap": {
        "char": "🛌💤🔋",
        "scene": "〔 𝗜𝘀𝘁𝗶𝗿𝗮𝗵𝗮𝘁 𝗧𝗮𝗻𝗽𝗮 𝗟𝗮𝘆𝗮𝗿 𝗛𝗣 〕"
    },
    "kerja_sore": {
        "char": "👨‍💻📊⚡",
        "scene": "〔 𝗘𝗸𝘀𝗲𝗸𝘂𝘀𝗶 𝗦𝗼𝗿𝗲 & 𝗣𝗮𝗻𝘁𝗮𝘂 𝗘𝗿𝗼𝗽𝗮 〕"
    },
    "ashar": {
        "char": "🌤️🧎‍♂️🤲",
        "scene": "〔 𝗦𝘂𝗷𝘂𝗱 𝗔𝘀𝗵𝗮𝗿 𝗣𝗲𝗻𝗲𝗻𝗮𝗻𝗴 𝗛𝗮𝘁𝗶 〕"
    },
    "mengajar_tpq": {
        "char": "📖👨‍🏫👦👧",
        "scene": "〔 𝗠𝗮𝗷𝗲𝗹𝗶𝘀 𝗜𝗹𝗺𝘂 & 𝗣𝗲𝗻𝗴𝗮𝗯𝗱𝗶𝗮𝗻 𝗧𝗣𝗤 〕"
    },
    "dzikir_sore": {
        "char": "🌇📿🤲",
        "scene": "〔 𝗪𝗶𝗿𝗶𝗱 𝗣𝗲𝘁𝗮𝗻𝗴 𝗣𝗲𝗻𝘂𝘁𝘂𝗽 𝗔𝗸𝘁𝗶𝘃𝗶𝘁𝗮𝘀 〕"
    },
    "maghrib": {
        "char": "🌆🧎‍♂️📿",
        "scene": "〔 𝗦𝗮𝗹𝗮𝗺 𝗣𝗲𝗹𝗮𝗻𝗰𝗮𝗿 𝗥𝗲𝘇𝗲𝗸𝗶 & 𝗠𝗮𝗴𝗵𝗿𝗶𝗯 〕"
    },
    "keluarga_malam": {
        "char": "👨‍👩‍👦❤️🧸",
        "scene": "〔 𝗤𝘂𝗮𝗹𝗶𝘁𝘆 𝗧𝗶𝗺𝗲 𝗧𝗮𝗻𝗽𝗮 𝗚𝗮𝗻𝗴𝗴𝘂𝗮𝗻 〕"
    },
    "isya_berkas": {
        "char": "🌙🧎‍♂️ ➔ 📝📂",
        "scene": "〔 𝗦𝘂𝗷𝘂𝗱 𝗜𝘀𝘆𝗮 & 𝗥𝗮𝗽𝗶𝗸𝗮𝗻 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝘀𝗶 〕"
    },
    "trading_malam": {
        "char": "🎯📊🕯️",
        "scene": "〔 𝗠𝗼𝗱𝗲 𝗦𝗻𝗶𝗽𝗲𝗿 𝗣𝗮𝘀𝗰𝗮-𝗡𝗲𝘄𝘀 〕"
    },
    "niat_puasa_besok": {
        "char": "🥛🌙🤲",
        "scene": "〔 𝗣𝗲𝗿𝘀𝗶𝗮𝗽𝗮𝗻 𝗦𝗮𝗵𝘂𝗿 & 𝗡𝗶𝗮𝘁 𝗣𝘂𝗮𝘀𝗮 〕"
    },
    "visit_ortu": {
        "char": "👴👵❤️🏠",
        "scene": "〔 𝗕𝗮𝗸𝘁𝗶 & 𝗦𝗶𝗹𝗮𝘁𝘂𝗿𝗮𝗵𝗺𝗶 𝗢𝗿𝗮𝗻𝗴 𝗧𝘂𝗮 〕"
    },
    "zuhur_libur": {
        "char": "🕌🧎‍♂️ ➔ 🛋️☕",
        "scene": "〔 𝗭𝘂𝗵𝘂𝗿 & 𝗥𝗲𝗵𝗮𝘁 𝗔𝗸𝗵𝗶𝗿 𝗣𝗲𝗸𝗮𝗻 〕"
    },
    "visit_mertua": {
        "char": "🚗👨‍👩‍👦🏡",
        "scene": "〔 𝗦𝗶𝗹𝗮𝘁𝘂𝗿𝗮𝗵𝗺𝗶 𝗞𝗲𝗹𝘂𝗮𝗿𝗴𝗮 𝗕𝗲𝘀𝗮𝗿 〕"
    },
    "ashar_dzikir_libur": {
        "char": "🧎‍♂️📿✨",
        "scene": "〔 𝗔𝘀𝗵𝗮𝗿 & 𝗪𝗶𝗿𝗶𝗱 𝗦𝗼𝗿𝗲 𝗚𝘂𝘀 𝗕𝗮𝗵𝗮 〕"
    },
    "absen_pulang": {
        "char": "🏁👨‍💼🚪",
        "scene": "〔 𝗧𝘂𝘁𝘂𝗽 𝗕𝘂𝗸𝘂 𝗞𝗲𝗿𝗷𝗮 𝗛𝗮𝗿𝗶 𝗜𝗻𝗶 〕"
    }
}

DAILY_THEMES = {
    0: {
        "tema": "Senin Akselerasi & Rapih Data",
        "fokus_pagi": "Audit rekap Google Keep & pastikan semua berkas kandidat akhir pekan masuk Google Form.",
        "fokus_sore": "Cek kandidat yang nyangkut di tahap screening OPS agar cepat naik status."
    },
    1: {
        "tema": "Selasa Berkah & Pengabdian TPQ",
        "fokus_pagi": "Maksimalkan sourcing & koordinasi gudang di pagi-siang karena pukul 16.00 fokus ke TPQ.",
        "fokus_sore": "Persiapan mengajar TPQ (masuk 16.15 WIB). Lepaskan sejenak urusan kerjaan."
    },
    2: {
        "tema": "Rabu Konsisten & Pengabdian TPQ",
        "fokus_pagi": "Kejar target registrasi harian sebelum siang agar sore tenang berangkat ke TPQ.",
        "fokus_sore": "Persiapan mengajar TPQ (masuk 16.15 WIB). Niatkan lillahi ta'ala."
    },
    3: {
        "tema": "Kamis Ekspansi & Gali Peluang Baru",
        "fokus_pagi": "Cari grup FB loker baru di area target + gali database kurir lama (>3 bulan).",
        "fokus_sore": "Follow up BPO untuk akun-akun yang belum aktif menjelang akhir pekan."
    },
    4: {
        "tema": "Jumat Berkah & Perbanyak Shalawat",
        "fokus_pagi": "Perbanyak shalawat & sedekah subuh/jumat semampunya sebelum mulai kontak kandidat.",
        "fokus_sore": "Rapikan capaian batch mingguan & pastikan tidak ada berkas yang tertinggal."
    },
    5: {
        "tema": "Sabtu Evaluasi Batch / Libur Fleksibel",
        "fokus_pagi": "Cek sisa selisih target KPI Batch 7 hari & kejar kandidat yang siap langsung onboarding.",
        "fokus_sore": "Kurangi layar HP menjelang malam, nikmati ritme akhir pekan."
    },
    6: {
        "tema": "Minggu Refleksi & Recharge Energi",
        "fokus_pagi": "Jaga ritme santai, utamakan kualitas daripada kuantitas layar.",
        "fokus_sore": "Siapkan mental dan energi bersih untuk pekan baru."
    }
}

INTROS = {
    "Ibadah": [
        "Waktunya jeda sejenak dari urusan dunia, menghadap Sang Pemilik Rezeki.",
        "Tenangkan pikiran dulu, kita jaga tiang utama hari ini.",
        "Rezeki sudah diatur, tugas kita menjaga kedekatan dengan-Nya."
    ],
    "Kerja": [
        "Fokus sebentar tapi tajam—gunakan jalur VIP dulu, jangan habis energi di hal receh.",
        "Ingat aturan main: kerjakan per sesi, jangan biarkan WA mengendalikan waktumu.",
        "Satu langkah terukur jauh lebih efektif daripada buru-buru tapi berantakan."
    ],
    "Keluarga": [
        "Layar HP bisa menunggu, tapi momen bersama keluarga tidak terulang.",
        "Waktunya hadir utuh sebagai suami, ayah, dan anak.",
        "Istirahatkan jempol dari chat kerja, berikan senyum terbaik untuk rumah."
    ],
    "Istirahat": [
        "Mesin saja butuh didinginkan, apalagi tubuh dan pikiranmu.",
        "Bayar utang tidur malam sebentar agar nanti malam tetap tajam dan waras.",
        "Rebahan 30 menit tanpa layar HP adalah investasi energi terbaikmu hari ini."
    ],
    "Trading": [
        "Jadilah sniper: tunggu harga datang ke garis sakti, bukan mengejar candle.",
        "Ingat batas harian (3–5 setup sehat). Kalau market liar, tutup MT5 tanpa ragu.",
        "Profit konsisten lahir dari kesabaran menunggu konfirmasi M5."
    ]
}


def gregorian_to_hijri(dt_wib):
    y, m, d = dt_wib.year, dt_wib.month, dt_wib.day
    if m < 3:
        y -= 1
        m += 12
    a = y // 100
    b = 2 - a + (a // 4)
    jd = int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + d + b - 1524
    l = jd - 1948440 + 10632
    n = (l - 1) // 10631
    l = l - 10631 * n + 354
    j = ((10985 - l) // 5316) * ((50 * l) // 17719) + (l // 5670) * ((43 * l) // 15238)
    l = l - ((30 - j) // 15) * ((17719 * j) // 50) - (j // 16) * ((15238 * j) // 43) + 29
    h_month = (24 * l) // 709
    h_day = l - (709 * h_month) // 24
    h_year = 30 * n + j - 30
    return h_year, h_month, h_day


def check_fasting_status(dt_wib):
    _, h_month, h_day = gregorian_to_hijri(dt_wib)
    wd = dt_wib.weekday()
    if h_month == 9:
        return "RAMADHAN", "🌙 Puasa Wajib Ramadhan"
    if (h_month == 10 and h_day == 1) or (h_month == 12 and h_day in (10, 11, 12, 13)):
        return "HARAM", "Hari Raya / Tasyrik (Dilarang Puasa)"
    reasons = []
    if wd == 0:
        reasons.append("Puasa Sunnah Senin")
    elif wd == 3:
        reasons.append("Puasa Sunnah Kamis")
    if h_day in (13, 14, 15):
        reasons.append(f"Ayyamul Bidh ({h_day} Hijriah)")
    if h_month == 1 and h_day in (9, 10):
        reasons.append("Tasu'a / Asyura")
    if h_month == 12 and h_day == 9:
        reasons.append("Puasa Arafah")
    if reasons:
        return "SUNNAH", "✨ " + " & ".join(reasons)
    return "NONE", ""


def load_state():
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {
            "offset": 0,
            "off_day": "minggu",
            "kpi": {
                "batch": "Batch Berjalan",
                "reg_t": 42,
                "acc_t": 27,
                "onb_t": 27,
                "reg_c": 0,
                "acc_c": 0,
                "onb_c": 0
            },
            "bpo_queue": [],
            "days": {}
        }


def save_state(state):
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)


def append_csv(date_str, task_id, title, category, status, score, click_time):
    os.makedirs(os.path.dirname(CSV_FILE), exist_ok=True)
    file_exists = os.path.isfile(CSV_FILE)
    with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["Tanggal", "ID_Tugas", "Kegiatan", "Kategori", "Status", "Skor", "Waktu_Klik"])
        writer.writerow([date_str, task_id, title, category, status, score, click_time])


def tg_request(method, payload=None):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/{method}"
    data = json.dumps(payload).encode("utf-8") if payload else None
    headers = {"Content-Type": "application/json"} if payload else {}
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(f"[WARN] Telegram {method} error: {e}", flush=True)
        return None


def send_msg(text, reply_markup=None):
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True
    }
    if reply_markup:
        payload["reply_markup"] = reply_markup
    res = tg_request("sendMessage", payload)
    return res.get("result", {}).get("message_id") if res and res.get("ok") else None


def edit_msg(message_id, text):
    tg_request("editMessageText", {
        "chat_id": TELEGRAM_CHAT_ID,
        "message_id": message_id,
        "text": text,
        "parse_mode": "HTML"
    })


def answer_callback(callback_id, text):
    tg_request("answerCallbackQuery", {"callback_query_id": callback_id, "text": text})


def get_daily_schedule(dt_wib, state):
    wd = dt_wib.weekday()
    off_map = {"senin": 0, "selasa": 1, "rabu": 2, "kamis": 3, "jumat": 4, "sabtu": 5, "minggu": 6}
    is_off_day = (wd == off_map.get(state.get("off_day", "minggu").lower(), 6))
    is_tpq_day = wd in (1, 2)
    theme = DAILY_THEMES.get(wd, DAILY_THEMES[0])

    fast_mode, fast_label = check_fasting_status(dt_wib)
    tomorrow_mode, tomorrow_label = check_fasting_status(dt_wib + timedelta(days=1))

    tasks = []

    if fast_mode in ("RAMADHAN", "SUNNAH"):
        tasks.append({
            "id": "sahur_subuh", "time": "04:15", "cat": "Ibadah",
            "title": f"Sahur & Salat Subuh ({fast_label})",
            "desc": "Bangun sahur, pasang niat puasa, lanjut Salat Subuh & wirid ringkas."
        })
    else:
        tasks.append({
            "id": "subuh", "time": "04:50", "cat": "Ibadah",
            "title": "Salat Subuh & Wirid Ringkas",
            "desc": "Salat Subuh + Astaghfirullah 3x, Allahumma antas-salam, & Al-Baaqiyaatush Shaalihaat."
        })

    tasks.append({
        "id": "dzikir_pagi", "time": "05:30", "cat": "Ibadah",
        "title": "Paket Dzikir Pagi Gus Baha",
        "desc": "Sayyidul Istighfar (1x), Tasbih Juwairiyah (3x), Doa Ibnu Wasi' (1x), Doa Wali Abdal (3x), Tasbih (100x)."
    })

    tasks.append({
        "id": "dhuha", "time": "07:30", "cat": "Ibadah",
        "title": "Salat Dhuha (2–4 Rakaat)",
        "desc": f"Tema hari ini: <b>{theme['tema']}</b>. Awali hari dengan Dhuha sebelum membuka layar kerja."
    })

    if is_off_day:
        tasks.extend([
            {
                "id": "visit_ortu", "time": "09:00", "cat": "Keluarga",
                "title": "Tengok Orang Tua (5–7 Menit dari Rumah)",
                "desc": "Mumpung libur kerja, sempatkan mampir menengok Bapak & Ibu yang tinggal berdua."
            },
            {
                "id": "zuhur_libur", "time": "12:05", "cat": "Ibadah",
                "title": "Salat Zuhur & Istirahat Siang",
                "desc": "Salat Zuhur, makan bersama keluarga, dan rebahan santai tanpa beban target."
            },
            {
                "id": "visit_mertua", "time": "14:30", "cat": "Keluarga",
                "title": "Silaturahmi ke Rumah Mertua (30–45 Menit)",
                "desc": "Jadwal fleksibel mengunjungi mertua atau quality time penuh bersama istri & bayi."
            },
            {
                "id": "ashar_dzikir_libur", "time": "15:45", "cat": "Ibadah",
                "title": "Salat Ashar & Dzikir Sore Gus Baha",
                "desc": "Sayyidul Istighfar (1x), Al-Fatihah (100x/semampunya), Al-Ikhlas (40x), Shalawat (100x)."
            }
        ])
    else:
        tasks.extend([
            {
                "id": "absen_masuk", "time": "08:00", "cat": "Kerja", "auto_time": True,
                "title": "Absensi Login Kerja (POI / Kantor)",
                "desc": "Klik tepat waktu! ≤08:15 (100%), 08:16–08:45 (Sedang), >08:45 (Telat). Otomatis hitung +9 jam pulang."
            },
            {
                "id": "onboarding_pagi", "time": "08:45", "cat": "Kerja",
                "title": "Kawal Onboarding Kurir Sesi 09.00",
                "desc": "Pastikan kandidat yang jadwal onboarding jam 09.00 sudah standby & terhubung OPS."
            },
            {
                "id": "koordinasi_gudang", "time": "09:30", "cat": "Kerja",
                "title": "Koordinasi Kepala Gudang / OPS & Cek BPO",
                "desc": f"Cek kebutuhan kuota Hub on-site. Fokus harian: {theme['fokus_pagi']}"
            },
            {
                "id": "gali_data_lama", "time": "10:30", "cat": "Kerja",
                "title": "Gali Database Lama (>3 Bln) & Input Form",
                "desc": "Fokus 45 menit ulik rekap Google Keep kurir lama & input registrasi Google Form."
            },
            {
                "id": "posting_batch1", "time": "11:15", "cat": "Kerja",
                "title": "Posting Loker & Sapu Bersih Chat Pagi",
                "desc": "Update status WA/grup FB & balas serentak chat kandidat reguler yang masuk sejak malam."
            },
            {
                "id": "zuhur_pulang", "time": "12:05", "cat": "Ibadah",
                "title": "Pulang Siang: Salat Zuhur & Wirid",
                "desc": "Waktunya pulang ke rumah dari kantor/lapangan untuk Salat Zuhur."
            },
            {
                "id": "keluarga_siang", "time": "12:45", "cat": "Keluarga",
                "title": "Kawal Onboarding 13.00, Makan, & Urus Bayi",
                "desc": "Cek singkat kandidat onboarding jam 13.00, lanjut makan siang & bantu istri urus bayi."
            },
            {
                "id": "power_nap", "time": "13:30", "cat": "Istirahat",
                "title": "Power Nap / Rebahan Tanpa Layar HP",
                "desc": "Istirahat 30–45 menit untuk membayar utang tidur malam agar kepala tetap segar."
            },
            {
                "id": "kerja_sore", "time": "14:20", "cat": "Kerja",
                "title": "Sapu Bersih Chat Siang & Pantau Sesi London",
                "desc": f"Proses pemberkasan sore & cek notif bot_xau sesi Eropa. Catatan sore: {theme['fokus_sore']}"
            },
            {
                "id": "ashar", "time": "15:30", "cat": "Ibadah",
                "title": "Salat Ashar & Wirid Ringkas",
                "desc": "Salat Ashar tepat waktu sebelum masuk jadwal sore."
            }
        ])

        if is_tpq_day:
            tasks.append({
                "id": "mengajar_tpq", "time": "16:00", "cat": "Ibadah",
                "title": "Berangkat Mengajar TPQ (Masuk 16.15 WIB)",
                "desc": "Persiapan berangkat mengajar TPQ (pulang sekitar pukul 17.30 WIB)."
            })
        else:
            tasks.append({
                "id": "dzikir_sore", "time": "16:00", "cat": "Ibadah",
                "title": "Dzikir Sore Gus Baha & Rekap Berkas Sore",
                "desc": "Sayyidul Istighfar, Al-Fatihah, Al-Ikhlas, Shalawat + input registrasi berkas sore."
            })

    maghrib_desc = (
        "Salat Maghrib + Dzikir Sore Gus Baha (susulan sepulang mengajar TPQ)."
        if (is_tpq_day and not is_off_day)
        else "Salat Maghrib berjamaah/awal waktu + baca Salam Pelancar Rezeki saat masuk rumah."
    )
    tasks.extend([
        {
            "id": "maghrib", "time": "18:05", "cat": "Ibadah",
            "title": "Salat Maghrib" + (" & Dzikir Sore" if (is_tpq_day and not is_off_day) else ""),
            "desc": maghrib_desc
        },
        {
            "id": "keluarga_malam", "time": "18:40", "cat": "Keluarga",
            "title": "Quality Time Keluarga (Mode Senyap WA Reguler)",
            "desc": "Fokus istri & bayi. Biarkan pelamar reguler mendapat auto-reply dulu."
        },
        {
            "id": "isya_berkas", "time": "19:30", "cat": "Ibadah",
            "title": "Salat Isya & Rapikan Berkas Kandidat Malam",
            "desc": "Salat Isya, lalu sisihkan 20–30 menit input kandidat yang baru kelar pemberkasan sore/malam."
        },
        {
            "id": "trading_malam", "time": "20:30", "cat": "Trading",
            "title": "Sesi Trading Malam (Pasca-News USD)",
            "desc": "Tunggu notif konfirmasi bot_xau setelah berita merah reda. Target 3–5 setup (maks 9–13), disiplin SL!"
        }
    ])

    if tomorrow_mode in ("RAMADHAN", "SUNNAH"):
        tasks.append({
            "id": "niat_puasa_besok", "time": "21:15", "cat": "Ibadah",
            "title": f"Persiapan Sahur Besok ({tomorrow_label})",
            "desc": "Siapkan air minum/makanan sahur dan pasang niat puasa sebelum tidur."
        })

    return tasks


def generate_human_evaluation(summary_text, period_label):
    prompt = (
        f"Kamu adalah sahabat dekat sekaligus mentor hidup yang hangat, pengertian, dan tidak menghakimi. "
        f"Temanmu ini bekerja sebagai recruiter lapangan SPB SPX dengan target tinggi, punya istri dan bayi, "
        f"mengajar TPQ tiap Selasa-Rabu, rutin mengamalkan dzikir Gus Baha, dan melakukan scalping XAU di malam hari. "
        f"Buatkan evaluasi {period_label} berdasarkan data berikut dengan bahasa Indonesia sehari-hari yang sangat "
        f"humanis, mengalir seperti obrolan kopi, tidak kaku seperti robot, beri apresiasi atas hal yang sudah berhasil, "
        f"dan beri 1-2 saran ringan yang membumi (termasuk mengingatkan batas begadang). Maksimal 3 paragraf pendek.\n\n"
        f"DATA PENCAPAIAN:\n{summary_text}"
    )
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8")
    for model in GEMINI_MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        for key in GEMINI_KEYS:
            req = urllib.request.Request(
                url, data=body, headers={"Content-Type": "application/json", "x-goog-api-key": key}
            )
            try:
                with urllib.request.urlopen(req, timeout=25) as resp:
                    res = json.loads(resp.read().decode("utf-8"))
                    text = res["candidates"][0]["content"]["parts"][0]["text"].strip()
                    if text:
                        return text.replace("*", "")
            except Exception:
                continue
    return (
        "Tetap semangat ya! Hari ini kamu sudah berjuang menyeimbangkan nafkah, keluarga, dan ibadah. "
        "Jangan lupa istirahat cukup malam ini agar besok energi kembali penuh."
    )


def build_recap(state, dt_wib, mode="HARIAN"):
    today_str = dt_wib.strftime("%Y-%m-%d")
    day_data = state.get("days", {}).get(today_str, {})
    tasks = day_data.get("tasks", {})

    total = len(tasks)
    done = sum(1 for t in tasks.values() if t.get("score", 0) >= 100)
    partial = sum(1 for t in tasks.values() if 0 < t.get("score", 0) < 100)
    missed = sum(1 for t in tasks.values() if t.get("score", 0) == 0)
    avg_score = round(sum(t.get("score", 0) for t in tasks.values()) / total, 1) if total else 0

    kpi = state.get("kpi", {})
    lines = [
        f"<b>{BOT_BRAND_HEADER}</b>",
        f"📜 <b>𝗥𝗘𝗙𝗟𝗘𝗞𝗦𝗜 &amp; 𝗘𝗩𝗔𝗟𝗨𝗔𝗦𝗜 {mode}</b>  🌙🧘‍♂️",
        f"🗓 <code>{today_str}</code>",
        "━━━━━━━━━━━━━━━━━━━━",
        f"📌 Total Jadwal: <b>{total}</b> kegiatan",
        f"✅ Tuntas: <b>{done}</b>  |  ⚠️ Sebagian: <b>{partial}</b>  |  ❌ Terlewat: <b>{missed}</b>",
        f"✨ Skor Keseimbangan Hari Ini: <b>{avg_score}%</b>",
        "",
        f"🎯 <b>𝗣𝗿𝗼𝗴𝗿𝗲𝘀 𝗞𝗣𝗜 {kpi.get('batch', '𝗠𝗶𝗻𝗴𝗴𝘂𝗮𝗻')}:</b>",
        f"• Reg: <b>{kpi.get('reg_c', 0)}/{kpi.get('reg_t', 0)}</b>  |  "
        f"Acc: <b>{kpi.get('acc_c', 0)}/{kpi.get('acc_t', 0)}</b>  |  "
        f"Onb: <b>{kpi.get('onb_c', 0)}/{kpi.get('onb_t', 0)}</b>"
    ]

    if missed > 0:
        missed_names = [t["title"] for t in tasks.values() if t.get("score", 0) == 0]
        lines.append("\n⏳ <b>Belum Tercentang:</b> " + ", ".join(missed_names[:5]))

    summary_for_ai = "\n".join(lines)
    ai_note = generate_human_evaluation(summary_for_ai, mode.lower())

    lines.extend([
        "━━━━━━━━━━━━━━━━━━━━",
        "💬 <b>𝗖𝗮𝘁𝗮𝘁𝗮𝗻 𝗦𝗮𝗵𝗮𝗯𝗮𝘁 𝗠𝗮𝗹𝗮𝗺 𝗜𝗻𝗶:</b>",
        f"<blockquote><i>{ai_note}</i></blockquote>",
        "🧎‍♂️🤲 <i>Jangan lupa Salat Witir (1/3 rakaat) sebelum tidur &amp; istirahatkan mata dari layar HP.</i>"
    ])
    return "\n".join(lines)


def process_updates(state, dt_wib):
    res = tg_request("getUpdates", {"offset": state.get("offset", 0), "timeout": 1})
    if not res or not res.get("ok"):
        return False

    changed = False
    today_str = dt_wib.strftime("%Y-%m-%d")
    day_box = state.setdefault("days", {}).setdefault(today_str, {"tasks": {}})

    for upd in res.get("result", []):
        state["offset"] = upd["update_id"] + 1
        changed = True

        if "callback_query" in upd:
            cb = upd["callback_query"]
            cb_id = cb["id"]
            data = cb.get("data", "")
            msg = cb.get("message", {})
            msg_id = msg.get("message_id")

            parts = data.split("|")
            if len(parts) == 4 and parts[0] == "chk":
                _, d_str, t_id, code = parts
                t_box = state.setdefault("days", {}).setdefault(d_str, {"tasks": {}}).setdefault("tasks", {})
                task_info = t_box.get(t_id, {"title": t_id, "cat": "Umum"})
                persona = ACTIVITY_CHARACTERS.get(t_id, {"char": "◈", "scene": ""})
                now_hm = dt_wib.strftime("%H:%M")

                if code == "DONE":
                    if t_id == "absen_masuk":
                        mins = dt_wib.hour * 60 + dt_wib.minute
                        if mins <= 8 * 60 + 15:
                            status_lbl, score = f"✅ Tepat Waktu ({now_hm})", 100
                        elif mins <= 8 * 60 + 45:
                            status_lbl, score = f"⚠️ Sedang ({now_hm})", 70
                        else:
                            status_lbl, score = f"❌ Telat ({now_hm})", 30
                        logout_dt = dt_wib + timedelta(hours=9)
                        day_box["logout_target"] = logout_dt.strftime("%H:%M")
                    else:
                        status_lbl, score = f"✅ Berhasil ({now_hm})", 100
                elif code == "PARTIAL":
                    status_lbl, score = f"⚠️ Kurang Maksimal ({now_hm})", 50
                else:
                    status_lbl, score = f"❌ Tidak Dikerjakan ({now_hm})", 0

                task_info["status"] = status_lbl
                task_info["score"] = score
                t_box[t_id] = task_info
                append_csv(d_str, t_id, task_info["title"], task_info.get("cat", "-"), status_lbl, score, now_hm)

                answer_callback(cb_id, f"Tercatat: {status_lbl}")
                if msg_id:
                    extra_logout = (
                        f"\n⏰ <i>Pengingat Absen Pulang diset pukul <b>{day_box['logout_target']} WIB</b> (+9 jam).</i>"
                        if t_id == "absen_masuk" and "logout_target" in day_box
                        else ""
                    )
                    edit_msg(
                        msg_id,
                        f"<b>{BOT_BRAND_HEADER}</b>\n"
                        f"━━━━━━━━━━━━━━━━━━━━\n"
                        f"{persona['char']} <b>{task_info['title']}</b>\n"
                        f"Status: <b>{status_lbl}</b>{extra_logout}"
                    )

            elif len(parts) == 3 and parts[0] == "bpo":
                _, action, bpo_idx = parts
                idx = int(bpo_idx)
                queue = state.get("bpo_queue", [])
                if 0 <= idx < len(queue):
                    item = queue[idx]
                    if action == "done":
                        item["done"] = True
                        answer_callback(cb_id, "Mantap! Antrean BPO ditutup.")
                        if msg_id:
                            edit_msg(
                                msg_id,
                                f"<b>{BOT_BRAND_HEADER}</b>\n"
                                f"━━━━━━━━━━━━━━━━━━━━\n"
                                f"🤝✅ <b>𝗙𝗼𝗹𝗹𝗼𝘄-𝗨𝗽 𝗕𝗣𝗢 𝗦𝗲𝗹𝗲𝘀𝗮𝗶:</b> {item['name']}"
                            )
                    elif action == "snooze":
                        item["due_ts"] = (dt_wib + timedelta(days=3)).timestamp()
                        item["notified"] = False
                        answer_callback(cb_id, "Diundur 3 hari lagi.")
                        if msg_id:
                            edit_msg(
                                msg_id,
                                f"<b>{BOT_BRAND_HEADER}</b>\n"
                                f"━━━━━━━━━━━━━━━━━━━━\n"
                                f"⏳📲 <b>𝗙𝗼𝗹𝗹𝗼𝘄-𝗨𝗽 𝗕𝗣𝗢 𝗗𝗶𝘂𝗻𝗱𝘂𝗿 𝟯 𝗛𝗮𝗿𝗶:</b> {item['name']}"
                            )

        elif "message" in upd and "text" in upd["message"]:
            txt = upd["message"]["text"].strip()
            low = txt.lower()

            if low.startswith("/libur"):
                arg = low.replace("/libur", "").strip()
                if arg in ("sabtu", "minggu", "senin", "selasa", "rabu", "kamis", "jumat"):
                    state["off_day"] = arg
                    send_msg(
                        f"<b>{BOT_BRAND_HEADER}</b>\n"
                        f"🏡🗓 Siap! Hari libur mingguanmu diatur ke hari <b>{arg.capitalize()}</b>."
                    )
                else:
                    send_msg("Gunakan format: <code>/libur sabtu</code> atau <code>/libur minggu</code>")

            elif low.startswith("/kpi"):
                nums = [int(x) for x in txt.split()[1:] if x.isdigit()]
                if len(nums) >= 3:
                    state["kpi"].update({"reg_t": nums[0], "acc_t": nums[1], "onb_t": nums[2]})
                    send_msg(
                        f"<b>{BOT_BRAND_HEADER}</b>\n"
                        f"🎯👨‍💼 <b>𝗧𝗮𝗿𝗴𝗲𝘁 𝗞𝗣𝗜 𝗕𝗮𝘁𝗰𝗵 𝗗𝗶𝗽𝗲𝗿𝗯𝗮𝗿𝘂𝗶:</b>\n"
                        f"• Registered: <b>{nums[0]}</b>\n"
                        f"• Account: <b>{nums[1]}</b>\n"
                        f"• Onboarded: <b>{nums[2]}</b>"
                    )
                else:
                    send_msg("Format: <code>/kpi 42 27 27</code> (Target Reg, Account, Onboard)")

            elif low.startswith("/progres"):
                nums = [int(x) for x in txt.split()[1:] if x.isdigit()]
                if len(nums) >= 3:
                    state["kpi"].update({"reg_c": nums[0], "acc_c": nums[1], "onb_c": nums[2]})
                    send_msg(
                        f"<b>{BOT_BRAND_HEADER}</b>\n"
                        f"📈👨‍💻 <b>𝗣𝗿𝗼𝗴𝗿𝗲𝘀 𝗞𝗣𝗜 𝗗𝗶𝗰𝗮𝘁𝗮𝘁:</b>\n"
                        f"• Registered: <b>{nums[0]}/{state['kpi']['reg_t']}</b>\n"
                        f"• Account: <b>{nums[1]}/{state['kpi']['acc_t']}</b>\n"
                        f"• Onboarded: <b>{nums[2]}/{state['kpi']['onb_t']}</b>"
                    )
                else:
                    send_msg("Format: <code>/progres 5 3 2</code> (Capaian Reg, Account, Onboard)")

            elif low.startswith("/bpo"):
                kandidat = txt[4:].strip()
                if kandidat:
                    due = dt_wib + timedelta(days=3)
                    state.setdefault("bpo_queue", []).append({
                        "name": kandidat,
                        "created_ts": dt_wib.timestamp(),
                        "due_ts": due.timestamp(),
                        "notified": False,
                        "done": False
                    })
                    send_msg(
                        f"<b>{BOT_BRAND_HEADER}</b>\n"
                        f"⏱📲 Antrean Follow-Up BPO dicatat untuk <b>{kandidat}</b>.\n"
                        f"Bot akan menagih otomatis pada <code>{due:%d/%m %H:%M} WIB</code> (3 hari lagi)."
                    )
                else:
                    send_msg("Format: <code>/bpo Nama Kandidat</code>")

            elif low.startswith("/rekap"):
                send_msg(build_recap(state, dt_wib, "MANUAL"))

            elif low.startswith("/help") or low.startswith("/start"):
                send_msg(
                    f"<b>{BOT_BRAND_HEADER}</b>\n"
                    f"<i>Asisten Penyeimbang Ibadah, Keluarga &amp; Karier</i>\n"
                    f"━━━━━━━━━━━━━━━━━━━━\n"
                    f"• <code>/libur sabtu</code> atau <code>/libur minggu</code> → Atur hari libur kerja\n"
                    f"• <code>/kpi 42 27 27</code> → Set target KPI Batch 7 hari\n"
                    f"• <code>/progres 3 2 2</code> → Update pencapaian KPI saat ini\n"
                    f"• <code>/bpo Nama Kurir</code> → Alarm follow-up BPO 3 hari\n"
                    f"• <code>/rekap</code> → Cek evaluasi &amp; progres kapan saja"
                )

    return changed


def check_schedules(state, dt_wib):
    changed = False
    today_str = dt_wib.strftime("%Y-%m-%d")
    now_hm = dt_wib.strftime("%H:%M")
    day_box = state.setdefault("days", {}).setdefault(today_str, {"tasks": {}})
    tasks_box = day_box.setdefault("tasks", {})

    for t in get_daily_schedule(dt_wib, state):
        t_id = t["id"]
        if t_id not in tasks_box and now_hm >= t["time"]:
            sched_h, sched_m = map(int, t["time"].split(":"))
            sched_dt = dt_wib.replace(hour=sched_h, minute=sched_m, second=0, microsecond=0)
            if (dt_wib - sched_dt).total_seconds() > 7200:
                tasks_box[t_id] = {
                    "title": t["title"],
                    "cat": t["cat"],
                    "status": "Terlewat (Bot Offline)",
                    "score": 0
                }
                changed = True
                continue

            kb = {"inline_keyboard": [[
                {"text": "✅ Berhasil", "callback_data": f"chk|{today_str}|{t_id}|DONE"},
                {"text": "⚠️ Kurang Maksimal", "callback_data": f"chk|{today_str}|{t_id}|PARTIAL"},
                {"text": "❌ Tidak", "callback_data": f"chk|{today_str}|{t_id}|NONE"}
            ]]}
            badge = CAT_BADGE.get(t["cat"], t["cat"])
            persona = ACTIVITY_CHARACTERS.get(t_id, {"char": "◈", "scene": ""})
            intro = random.choice(INTROS.get(t["cat"], ["Tetap semangat dan fokus!"]))
            msg_text = (
                f"<b>{BOT_BRAND_HEADER}</b>\n"
                f"{badge}  •  <code>{t['time']} WIB</code>\n"
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"{persona['char']}  <b>{persona['scene']}</b>\n"
                f"◈ <b>{t['title']}</b>\n"
                f"<i>“{intro}”</i>\n"
                f"<blockquote>{t['desc']}</blockquote>"
            )
            if send_msg(msg_text, kb):
                tasks_box[t_id] = {
                    "title": t["title"],
                    "cat": t["cat"],
                    "status": "Belum Dicentang",
                    "score": 0
                }
                changed = True

    logout_target = day_box.get("logout_target")
    if logout_target and "absen_pulang" not in tasks_box and now_hm >= logout_target:
        persona = ACTIVITY_CHARACTERS["absen_pulang"]
        kb = {"inline_keyboard": [[
            {"text": "✅ Sudah Logout", "callback_data": f"chk|{today_str}|absen_pulang|DONE"},
            {"text": "❌ Belum", "callback_data": f"chk|{today_str}|absen_pulang|NONE"}
        ]]}
        msg_logout = (
            f"<b>{BOT_BRAND_HEADER}</b>\n"
            f"💼 <b>𝗞𝗔𝗥𝗜𝗘𝗥 &amp; 𝗥𝗘𝗞𝗥𝗨𝗧𝗠𝗘𝗡</b>  •  <code>{logout_target} WIB</code>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"{persona['char']}  <b>{persona['scene']}</b>\n"
            f"◈ <b>Waktunya Absen Pulang (+9 Jam Kerja)</b>\n"
            f"<blockquote>Sudah 9 jam sejak kamu absen masuk pagi tadi. Jangan lupa klik Logout!</blockquote>"
        )
        if send_msg(msg_logout, kb):
            tasks_box["absen_pulang"] = {
                "title": "Absensi Logout Kerja (+9 Jam)",
                "cat": "Kerja",
                "status": "Belum Dicentang",
                "score": 0
            }
            changed = True

    for idx, item in enumerate(state.get("bpo_queue", [])):
        if not item.get("done") and not item.get("notified") and dt_wib.timestamp() >= item["due_ts"]:
            kb = {"inline_keyboard": [[
                {"text": "✅ Akun Jadi / Selesai", "callback_data": f"bpo|done|{idx}"},
                {"text": "⏳ Tagih Lagi 3 Hari", "callback_data": f"bpo|snooze|{idx}"}
            ]]}
            msg_bpo = (
                f"<b>{BOT_BRAND_HEADER}</b>\n"
                f"🚨 <b>𝗣𝗥𝗜𝗢𝗥𝗜𝗧𝗔𝗦 𝗙𝗢𝗟𝗟𝗢𝗪-𝗨𝗣 𝗕𝗣𝗢 (𝟯 𝗛𝗔𝗥𝗜)</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"🗣️📲  <b>〔 𝗧𝗮𝗴𝗶𝗵 𝗣𝗿𝗼𝗴𝗿𝗲𝘀 𝗔𝗸𝘂𝗻 𝗞𝘂𝗿𝗶𝗿 〕</b>\n"
                f"◈ Kandidat: <b>{item['name']}</b>\n"
                f"<blockquote>Sudah 3 hari sejak pengajuan. Segera follow up BPO agar akun kurir cepat aktif!</blockquote>"
            )
            if send_msg(msg_bpo, kb):
                item["notified"] = True
                changed = True

    if now_hm >= "22:00" and not day_box.get("recap_sent"):
        mode = (
            "BULANAN"
            if (dt_wib + timedelta(days=1)).day == 1
            else ("MINGGUAN" if dt_wib.weekday() == 6 else "HARIAN")
        )
        if send_msg(build_recap(state, dt_wib, mode)):
            day_box["recap_sent"] = True
            changed = True
        for old_d in sorted(state["days"].keys())[:-35]:
            del state["days"][old_d]

    return changed


def main():
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        print("[ERROR] TELEGRAM_BOT_TOKEN atau TELEGRAM_CHAT_ID belum diatur!", flush=True)
        return 1

    if os.path.exists(FLAG_FILE):
        try:
            os.remove(FLAG_FILE)
        except OSError:
            pass

    state = load_state()
    end_time = time.time() + (LOOP_MINUTES * 60)
    print(f"[INFO] Al-Mizan Compass berjalan real-time selama {LOOP_MINUTES} menit...", flush=True)

    last_save = time.time()
    dirty = False

    while time.time() < end_time - 20:
        dt_wib = datetime.now(WIB)
        try:
            if process_updates(state, dt_wib):
                dirty = True
            if check_schedules(state, dt_wib):
                dirty = True

            if dirty and (time.time() - last_save >= 10):
                save_state(state)
                last_save = time.time()
                dirty = False
        except Exception as e:
            print(f"[ERROR] Loop error: {e}", flush=True)
            traceback.print_exc()

        time.sleep(2.5)

    save_state(state)
    os.makedirs(os.path.dirname(FLAG_FILE), exist_ok=True)
    with open(FLAG_FILE, "w", encoding="utf-8") as f:
        f.write("lanjut")
    return 0


if __name__ == "__main__":
    sys.exit(main())
