import telebot
import os
import threading
import time
from datetime import datetime, timedelta
import pytz
import requests
from flask import Flask # 👈 استيراد Flask
from threading import Thread # 👈 استيراد Thread

# *****************************************************************
# 🛠️ كود Keep-Alive (دمج Flask مع البوت)
# *****************************************************************
app = Flask('')

@app.route('/')
def home():
    return "Bot is alive and sending pings!"

def run_flask_server():
    """وظيفة لتشغيل خادم الويب في الخلفية"""
    # Host and port must be 0.0.0.0 and 8080 for Replit to work
    app.run(host='0.0.0.0', port=8080)

# الرابط الخاص بك الذي حصلت عليه من Healthchecks.io
HC_PING_URL = "https://hc-ping.com/b004e46d-648e-4938-88ac-feda50872740"

def start_ping_service():
    """وظيفة ترسل Ping إلى Healthchecks.io كل 3 دقائق"""
    PING_INTERVAL = 3 * 60 # 3 دقائق بالثواني
    ksa_tz = pytz.timezone('Asia/Riyadh')

    while True:
        try:
            requests.get(HC_PING_URL, timeout=10)
            print(f"✅ Ping sent to Healthchecks.io successfully at {datetime.now(ksa_tz).strftime('%H:%M:%S')}")
        except requests.exceptions.RequestException as e:
            print(f"⚠️ Failed to send ping to Healthchecks.io: {e}")

        time.sleep(PING_INTERVAL)

# *****************************************************************


# ================= إعدادات البوت =================
TOKEN = os.environ['TOKEN']
bot = telebot.TeleBot(TOKEN)

# 👇👇👇 إعداداتك الخاصة 👇👇👇

# أرقام القروبات المسموح لها (تأكد أنك حطيت الأرقام الصحيحة)
ALLOWED_GROUP_IDS = [-1003458901084, -1003037807275]

# رابط القروب
GROUP_LINK = "https://t.me/arcraidersAR/"

# وقت الحذف بالثواني (120 ثانية = دقيقتين)
DELETE_TIMEOUT = 120

# ================= مناطق الوقت والمسميات =================
utc_tz = pytz.timezone('UTC')
ksa_tz = pytz.timezone('Asia/Riyadh')

map_names = {
    "Dam": "Dam Battleground | الدام 🌊",
    "Buried City": "Buried City | المدينة المدفونة 🏜️",
    "Spaceport": "Spaceport | سبيس بورت 🚀",
    "Blue Gate": "Blue Gate | بلو قيت ⛩️",
    "Stella Montis": "Stella Montis | ستيلا مونتيس ❄️",
    "Global": "All Maps | كل المابات 🌍"
}

# ================= دالة الحذف التلقائي (المؤقت) =================
def schedule_delete(message):
    """دالة تقوم بحذف الرسالة بعد مرور الوقت المحدد"""
    def delete_task():
        try:
            time.sleep(DELETE_TIMEOUT)
            bot.delete_message(message.chat.id, message.message_id)
            print(f"🗑️ Deleted message {message.message_id} in chat {message.chat.id}")
        except Exception as e:
            print(f"⚠️ Failed to delete message: {e}")

    # تشغيل المؤقت في خيط منفصل (Thread) عشان ما يعلق البوت
    threading.Thread(target=delete_task).start()

# ================= دوال الترجمة والوقت =================
def get_bilingual_event(event_name):
    translations = {
        "Night Raid": "غارة ليلية (ظلام)",
        "Electromagnetic Storm": "عاصفة كهرومغناطيسية",
        "Harvester": "الكوين (Harvester)",
        "Matriarch": "ماتريارك",
        "Husk Graveyard": "مقبرة القشور (سكراب)",
        "Prospecting Probes": "مسابير التنقيب",
        "Launch Tower Loot": "لوت البرج",
        "Lush Blooms": "إزهار كثيف (توت)"
    }
    arabic_name = translations.get(event_name, event_name)
    return f"{event_name} | {arabic_name}"

def get_location_string(english_loc):
    return map_names.get(english_loc, english_loc)

# ================= الجدول الزمني =================
events_schedule = [
    {"h": 23, "m": 0, "loc": "Blue Gate", "name": "Husk Graveyard"},
    {"h": 0, "m": 0, "loc": "Buried City", "name": "Husk Graveyard"},
    {"h": 5, "m": 0, "loc": "Blue Gate", "name": "Husk Graveyard"},
    {"h": 8, "m": 0, "loc": "Buried City", "name": "Husk Graveyard"},
    {"h": 14, "m": 0, "loc": "Buried City", "name": "Husk Graveyard"},
    {"h": 16, "m": 0, "loc": "Dam", "name": "Husk Graveyard"},
    {"h": 17, "m": 0, "loc": "Dam", "name": "Husk Graveyard"},
    {"h": 21, "m": 0, "loc": "Stella Montis", "name": "Night Raid"},
    {"h": 23, "m": 0, "loc": "Buried City", "name": "Night Raid"},
    {"h": 0, "m": 0, "loc": "Blue Gate", "name": "Night Raid"},
    {"h": 1, "m": 0, "loc": "Dam", "name": "Night Raid"},
    {"h": 1, "m": 0, "loc": "Stella Montis", "name": "Night Raid"},
    {"h": 2, "m": 0, "loc": "Spaceport", "name": "Night Raid"},
    {"h": 3, "m": 0, "loc": "Stella Montis", "name": "Night Raid"},
    {"h": 3, "m": 0, "loc": "Buried City", "name": "Night Raid"},
    {"h": 4, "m": 0, "loc": "Buried City", "name": "Night Raid"},
    {"h": 4, "m": 0, "loc": "Spaceport", "name": "Night Raid"},
    {"h": 7, "m": 0, "loc": "Buried City", "name": "Night Raid"},
    {"h": 7, "m": 0, "loc": "Spaceport", "name": "Night Raid"},
    {"h": 7, "m": 0, "loc": "Dam", "name": "Night Raid"},
    {"h": 8, "m": 0, "loc": "Blue Gate", "name": "Night Raid"},
    {"h": 8, "m": 0, "loc": "Stella Montis", "name": "Night Raid"},
    {"h": 10, "m": 0, "loc": "Dam", "name": "Night Raid"},
    {"h": 11, "m": 0, "loc": "Buried City", "name": "Night Raid"},
    {"h": 12, "m": 0, "loc": "Blue Gate", "name": "Night Raid"},
    {"h": 13, "m": 0, "loc": "Spaceport", "name": "Night Raid"},
    {"h": 14, "m": 0, "loc": "Stella Montis", "name": "Night Raid"},
    {"h": 15, "m": 0, "loc": "Buried City", "name": "Night Raid"},
    {"h": 16, "m": 0, "loc": "Stella Montis", "name": "Night Raid"},
    {"h": 17, "m": 0, "loc": "Dam", "name": "Night Raid"},
    {"h": 17, "m": 0, "loc": "Blue Gate", "name": "Night Raid"},
    {"h": 21, "m": 0, "loc": "Buried City", "name": "Prospecting Probes"},
    {"h": 1, "m": 0, "loc": "Dam", "name": "Prospecting Probes"},
    {"h": 4, "m": 0, "loc": "Buried City", "name": "Prospecting Probes"},
    {"h": 11, "m": 0, "loc": "Spaceport", "name": "Prospecting Probes"},
    {"h": 12, "m": 0, "loc": "Buried City", "name": "Prospecting Probes"},
    {"h": 17, "m": 0, "loc": "Blue Gate", "name": "Prospecting Probes"},
    {"h": 2, "m": 0, "loc": "Blue Gate", "name": "Matriarch"},
    {"h": 3, "m": 0, "loc": "Spaceport", "name": "Matriarch"},
    {"h": 5, "m": 0, "loc": "Dam", "name": "Matriarch"},
    {"h": 8, "m": 0, "loc": "Blue Gate", "name": "Matriarch"},
    {"h": 13, "m": 0, "loc": "Dam", "name": "Matriarch"},
    {"h": 14, "m": 0, "loc": "Blue Gate", "name": "Matriarch"},
    {"h": 17, "m": 0, "loc": "Spaceport", "name": "Matriarch"},
    {"h": 21, "m": 0, "loc": "Blue Gate", "name": "Electromagnetic Storm"},
    {"h": 22, "m": 0, "loc": "Dam", "name": "Electromagnetic Storm"},
    {"h": 22, "m": 0, "loc": "Spaceport", "name": "Electromagnetic Storm"},
    {"h": 3, "m": 0, "loc": "Blue Gate", "name": "Electromagnetic Storm"},
    {"h": 4, "m": 0, "loc": "Spaceport", "name": "Electromagnetic Storm"},
    {"h": 6, "m": 0, "loc": "Dam", "name": "Electromagnetic Storm"},
    {"h": 9, "m": 0, "loc": "Spaceport", "name": "Electromagnetic Storm"},
    {"h": 10, "m": 0, "loc": "Blue Gate", "name": "Electromagnetic Storm"},
    {"h": 14, "m": 0, "loc": "Blue Gate", "name": "Electromagnetic Storm"},
    {"h": 15, "m": 0, "loc": "Dam", "name": "Electromagnetic Storm"},
    {"h": 16, "m": 0, "loc": "Spaceport", "name": "Electromagnetic Storm"},
    {"h": 17, "m": 0, "loc": "Blue Gate", "name": "Electromagnetic Storm"},
    {"h": 7, "m": 0, "loc": "Spaceport", "name": "Launch Tower Loot"},
    {"h": 15, "m": 0, "loc": "Spaceport", "name": "Launch Tower Loot"},
    {"h": 21, "m": 0, "loc": "Dam", "name": "Harvester"},
    {"h": 23, "m": 0, "loc": "Spaceport", "name": "Harvester"},
    {"h": 9, "m": 0, "loc": "Dam", "name": "Harvester"},
    {"h": 11, "m": 0, "loc": "Blue Gate", "name": "Harvester"},
    {"h": 18, "m": 0, "loc": "Blue Gate", "name": "Harvester"},
    {"h": 1, "m": 0, "loc": "Dam", "name": "Lush Blooms"},
    {"h": 5, "m": 0, "loc": "Buried City", "name": "Lush Blooms"},
    {"h": 7, "m": 0, "loc": "Blue Gate", "name": "Lush Blooms"},
    {"h": 7, "m": 0, "loc": "Spaceport", "name": "Lush Blooms"},
    {"h": 14, "m": 0, "loc": "Buried City", "name": "Lush Blooms"},
    {"h": 15, "m": 0, "loc": "Blue Gate", "name": "Lush Blooms"},
    {"h": 19, "m": 0, "loc": "Dam", "name": "Lush Blooms"},
]

def get_events(hours_ahead=6, filter_name=None):
    now_utc = datetime.now(utc_tz)
    start_search = now_utc - timedelta(minutes=59)
    end_search = now_utc + timedelta(hours=hours_ahead)
    upcoming = []

    for event in events_schedule:
        if filter_name:
            target = filter_name.lower()
            name = event['name'].lower()
            if target in ['queen', 'كوين', 'الكوين'] and 'harvester' not in name:
                continue
            elif target not in ['queen', 'كوين', 'الكوين'] and target not in name:
                continue

        event_time_utc = now_utc.replace(hour=event['h'], minute=event['m'], second=0, microsecond=0)

        targets = [
            event_time_utc - timedelta(days=1),
            event_time_utc,
            event_time_utc + timedelta(days=1)
        ]

        for t_utc in targets:
            if start_search <= t_utc <= end_search:
                diff = t_utc - now_utc
                t_ksa = t_utc.astimezone(ksa_tz)
                upcoming.append((diff, event, t_ksa))

    upcoming.sort(key=lambda x: x[0])
    return upcoming

def generate_event_schedule_response(message, filter_name, icon, header_ar):
    events = get_events(24, filter_name)

    if not events:
        sent_msg = bot.reply_to(message, f"⚠️ لم يتم العثور على {header_ar} قريباً.")
        schedule_delete(sent_msg) # حذف رسالة الخطأ أيضاً
        return

    response = f"{icon} **{header_ar} | {filter_name} Schedule:**\n\n"
    for diff, event, time_obj in events:
        seconds = int(diff.total_seconds())
        loc_str = get_location_string(event['loc'])
        t_str = time_obj.strftime("%I:%M %p")

        if seconds <= 0:
            remaining_seconds = 3600 + seconds
            rem_m = remaining_seconds // 60
            response += f"✅ <b>ACTIVE NOW! | نشطة الآن</b>\n📍 <b>{loc_str}</b>\n🕑 <b>تنتهي خلال: {rem_m} دقيقة</b>\n"
        else:
            h = seconds // 3600
            m = (seconds % 3600) // 60
            response += f"⏳ <b>بعد: {h}س {m}د</b>\n📍 {loc_str}\n⏰ {t_str}\n"

        response += "ـ ـ ـ ـ ـ ـ ـ ـ\n\n"

    # إضافة تنبيه في نهاية الرسالة
    response += f"<i>⏳ ستحذف هذه الرسالة تلقائياً بعد {int(DELETE_TIMEOUT/60)} دقيقة لتنظيف القروب.</i>"

    sent_msg = bot.reply_to(message, response, parse_mode="HTML")
    schedule_delete(sent_msg) # 🕒 تفعيل الحذف التلقائي

def send_commands_list(message):
    commands_message = (
        "👋 <b>مرحباً بك في ARC Raiders Tracker</b>\n"
        "إليك قائمة الأوامر المتاحة:\n\n"
        "--- ⏱️ <b>استعلامات النطاق الزمني</b> ---\n"
        "🔴 <u><b>الان</b></u>: الإيفنتات النشطة <i>حالياً</i>.\n"
        "📋 <u><b>احداث</b></u>: الإيفنتات القادمة خلال الـ <i>6 ساعات</i> القادمة.\n"
        "🌐 <u><b>جميع الاحداث</b></u>: جدول الإيفنتات الكامل لمدة <i>24 ساعة</i>.\n\n"
        "--- ⚡ <b>جداول الإيفنتات الفردية (24h)</b> ---\n"
        "👑 <u><b>كوين</b></u> (Harvester)\n"
        "🕷 <u><b>ماتريارك</b></u> (Matriarch)\n"
        "🌑 <u><b>ليل</b></u> (Night Raid)\n"
        "⛈ <u><b>ستورم</b></u> (Electromagnetic Storm)\n"
        "📡 <u><b>مسابير</b></u> (Prospecting Probes)\n"
        "⚙️ <u><b>سكراب</b></u> (Husk Graveyard)\n"
        "🌸 <u><b>توت</b></u> (Lush Blooms)\n"
        "🗼 <u><b>لوت</b></u> (Launch Tower Loot)\n"
        "------------------------------------\n"
        "📌 <i>لإظهار هذه القائمة، أرسل كلمة:</i> <u><b>امر</b></u>"
    )
    sent_msg = bot.reply_to(message, commands_message, parse_mode="HTML")
    schedule_delete(sent_msg) # 🕒 تفعيل الحذف التلقائي

# ================= التعامل مع الرسائل والتحقق =================

@bot.message_handler(func=lambda message: True)
def handle_messages(message):
    print(f"🆔 Chat ID: {message.chat.id} | Type: {message.chat.type}")

    # 🚫 1. التحقق من الخاص
    if message.chat.type == 'private':
        response_text = (
            "⛔ **عذراً، لا يمكنك استخدام البوت في الخاص!**\n\n"
            "هذا البوت مخصص للعمل حصرياً داخل قروبنا.\n"
            f"🔗 **تفضل بالانضمام إلينا:**\n{GROUP_LINK}"
        )
        # الرسائل في الخاص ما نحذفها عشان يقدر ينسخ الرابط
        bot.reply_to(message, response_text, parse_mode="HTML")
        return

    # 🚫 2. التحقق من القروبات المسموحة
    if message.chat.id not in ALLOWED_GROUP_IDS:
        return

    # ✅ معالجة الأوامر
    text = message.text.lower().strip()

    if text in ['/start', '/help', 'start', 'help', 'امر']:
        send_commands_list(message)
        return

    # --- أوامر الاختصارات ---
    if text in ['كوين', 'queen', 'harvester', 'هارفيستر', 'الكوين', 'ملكة']:
        generate_event_schedule_response(message, "Harvester", "👑", "جدول الكوين")
    elif text in ['ماتريارك', 'matriarch', 'متريارك', 'الماتريارك', 'عنكبوت']:
        generate_event_schedule_response(message, "Matriarch", "🕷", "جدول الماتريارك")
    elif text in ['ليل', 'ظلام', 'night', 'night raid', 'غاره']:
        generate_event_schedule_response(message, "Night Raid", "🌑", "جدول الغارات الليلية")
    elif text in ['عاصفة', 'ستورم', 'storm', 'electromagnetic storm']:
        generate_event_schedule_response(message, "Electromagnetic Storm", "⛈", "جدول العواصف")
    elif text in ['مسابير', 'بروبز', 'probes', 'prospecting probes', 'تنقيب', '📡']:
        generate_event_schedule_response(message, "Prospecting Probes", "📡", "جدول المسابير")
    elif text in ['سكراب', 'قشور', 'husk', 'husk graveyard', 'مقبرة', '⚙️']:
        generate_event_schedule_response(message, "Husk Graveyard", "⚙️", "جدول مقبرة القشور")
    elif text in ['توت', 'ازهار', 'blooms', 'lush blooms', 'إزهار', '🌸']:
        generate_event_schedule_response(message, "Lush Blooms", "🌸", "جدول الإزهار الكثيف")
    elif text in ['لوت', 'برج', 'tower', 'launch tower loot', '🗼']:
        generate_event_schedule_response(message, "Launch Tower Loot", "🗼", "جدول لوت البرج")

    # --- أوامر الوقت ---
    elif text in ['الان', 'الآن', 'now', 'current', 'الحدث الحالي', 'active']:
        events = get_events(1)
        found_active = False
        response = "🟢 **Active NOW | الإيفنتات الشغالة:**\n\n"

        for diff, event, time_obj in events:
            seconds = int(diff.total_seconds())
            if -3600 < seconds <= 0:
                found_active = True
                loc_str = get_location_string(event['loc'])
                name_display = get_bilingual_event(event['name'])
                remaining_seconds = 3600 + seconds
                rem_m = remaining_seconds // 60

                if "harvester" in event['name'].lower(): icon = "👑"
                elif "matriarch" in event['name'].lower(): icon = "🕷"
                elif "storm" in event['name'].lower(): icon = "⛈"
                elif "night" in event['name'].lower(): icon = "🌑"
                elif "probes" in event['name'].lower(): icon = "📡"
                elif "husk" in event['name'].lower(): icon = "⚙️"
                elif "blooms" in event['name'].lower(): icon = "🌸"
                elif "loot" in event['name'].lower(): icon = "🗼"
                else: icon = "🔹"

                response += f"{icon} <b>{name_display}</b>\n📍 <b>{loc_str}</b>\n⏳ <b>ينتهي خلال: {rem_m} دقيقة</b>\n"
                response += "ـ ـ ـ ـ ـ ـ ـ ـ\n\n"

        if not found_active:
            sent_msg = bot.reply_to(message, "💤 لا توجد إيفنتات رئيسية نشطة الآن.")
            schedule_delete(sent_msg) # حذف
        else:
            response += f"<i>⏳ ستحذف هذه الرسالة تلقائياً بعد {int(DELETE_TIMEOUT/60)} دقيقة لتنظيف القروب.</i>"
            sent_msg = bot.reply_to(message, response, parse_mode="HTML")
            schedule_delete(sent_msg) # حذف

    elif text in ['جميع الاحداث', 'all', 'الكل', 'full']:
        events = get_events(24)
        if not events:
            sent_msg = bot.reply_to(message, "💤 لا توجد إيفنتات قادمة خلال الـ 24 ساعة.")
            schedule_delete(sent_msg) # حذف
            return
        response = "🌐 **ALL Upcoming Events | جميع الإيفنتات القادمة (24h):**\n\n"
        for diff, event, time_obj in events:
            seconds = int(diff.total_seconds())
            loc_str = get_location_string(event['loc'])
            t_str = time_obj.strftime("%I:%M %p")
            name_display = get_bilingual_event(event['name'])

            if "harvester" in event['name'].lower(): icon = "👑"
            elif "matriarch" in event['name'].lower(): icon = "🕷"
            elif "storm" in event['name'].lower(): icon = "⛈"
            elif "night" in event['name'].lower(): icon = "🌑"
            elif "probes" in event['name'].lower(): icon = "📡"
            elif "husk" in event['name'].lower(): icon = "⚙️"
            elif "blooms" in event['name'].lower(): icon = "🌸"
            elif "loot" in event['name'].lower(): icon = "🗼"
            else: icon = "🔹"

            if seconds <= 0:
                remaining_seconds = 3600 + seconds
                rem_m = remaining_seconds // 60
                response += f"{icon} <b>{name_display}</b>\n🟢 Active | نشط\n📍 <b>{loc_str}</b>\n⏳ <b>ينتهي خلال: {rem_m} دقيقة</b>\n"
            else:
                h = seconds // 3600
                m = (seconds % 3600) // 60
                response += f"{icon} **{name_display}**\n📍 {loc_str}\n⏳ بعد: {h}س {m}د | ⏰ {t_str}\n"
            response += "ـ ـ ـ ـ ـ ـ ـ ـ\n"

        response += f"<i>⏳ ستحذف هذه الرسالة تلقائياً بعد {int(DELETE_TIMEOUT/60)} دقيقة لتنظيف القروب.</i>"
        sent_msg = bot.reply_to(message, response, parse_mode="HTML")
        schedule_delete(sent_msg) # حذف

    elif text in ['احداث', 'الأحداث', 'events', 'event', 'الاحداث']:
        events = get_events(6)
        if not events:
            sent_msg = bot.reply_to(message, "💤 لا توجد إيفنتات قادمة خلال الـ 6 ساعات القادمة.")
            schedule_delete(sent_msg) # حذف
            return
        response = "📋 **Upcoming Events | الإيفنتات القادمة (6h):**\n\n"
        for diff, event, time_obj in events:
            seconds = int(diff.total_seconds())
            loc_str = get_location_string(event['loc'])
            t_str = time_obj.strftime("%I:%M %p")
            name_display = get_bilingual_event(event['name'])

            if "harvester" in event['name'].lower(): icon = "👑"
            elif "matriarch" in event['name'].lower(): icon = "🕷"
            elif "storm" in event['name'].lower(): icon = "⛈"
            elif "night" in event['name'].lower(): icon = "🌑"
            elif "probes" in event['name'].lower(): icon = "📡"
            elif "husk" in event['name'].lower(): icon = "⚙️"
            elif "blooms" in event['name'].lower(): icon = "🌸"
            elif "loot" in event['name'].lower(): icon = "🗼"
            else: icon = "🔹"

            if seconds <= 0:
                remaining_seconds = 3600 + seconds
                rem_m = remaining_seconds // 60
                response += f"{icon} <b>{name_display}</b>\n🟢 Active | نشط\n📍 <b>{loc_str}</b>\n⏳ <b>ينتهي خلال: {rem_m} دقيقة</b>\n"
            else:
                h = seconds // 3600
                m = (seconds % 3600) // 60
                response += f"{icon} **{name_display}**\n📍 {loc_str}\n⏳ بعد: {h}س {m}د | ⏰ {t_str}\n"
            response += "ـ ـ ـ ـ ـ ـ ـ ـ\n"

        response += f"<i>⏳ ستحذف هذه الرسالة تلقائياً بعد {int(DELETE_TIMEOUT/60)} دقيقة لتنظيف القروب.</i>"
        sent_msg = bot.reply_to(message, response, parse_mode="HTML")
        schedule_delete(sent_msg) # حذف


# 🛑 نقطة التشغيل الرئيسية
# سنقوم بتشغيل خادم Flask و خدمة Ping قبل تشغيل البوت نفسه
threading.Thread(target=run_flask_server).start()
threading.Thread(target=start_ping_service).start()

print("🤖 Bot is running with AUTO-DELETE (2 mins) enabled...")
bot.infinity_polling()