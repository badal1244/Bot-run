import asyncio, json, os, random, time, threading
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, InputFile, BotCommand
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters
from telegram.error import RetryAfter, TimedOut, NetworkError, Forbidden
import logging
from concurrent.futures import ThreadPoolExecutor
import signal
import sys

# ---------------------------
# CONFIG (Set by sensei)
# ---------------------------
# WARNING: Aggressive settings (low delay, many bots) will lead to Telegram API rate limits
# and potential temporary or permanent bans of your bot tokens. Use with EXTREME caution.
TOKENS = [
     "8614074215:AAGIdd9N75RkQmlJb-5oC2WInXq9hDBhQx0",
    "8282444875:AAETnQ6I2TQjjZenLgBQcs3GF2LXFN1lv3s",
    "7848499465:AAHxNQPINUMJamEwQCmHEn-t_n8BUkC79yM",
    "8443813380:AAHMPKJ4XJu_Cw95ZTc6OVu2mBfKq95lfUc",
    "8196966190:AAEdRsUpo-uVmRvfZg1q4imLnoERZCTSeNw",
    "8445944754:AAE-jGYAR1AitZTSMU11HtKVZ6WxUkzJ8T0",
    "8641881951:AAGN6-uW0avSQkpoN_KODBoJFOQl8-tn8Yk",
    "8535078549:AAFaHf4U_MPW6Ux_PUW6VhvtQ3JURz3rED4",
    "8681101100:AAGRew9dRLUS7HD86t2HsyCZwJrXx9TJZ5Y",
   "8692349403:AAFBJFdZweXqpkiDLBoq8Xe4yE7n_OQ4nQM",
    "8603362680:AAFtzogk9HwAhZDupsP65o1TdTjwV4XYOJ8",
    "8319728619:AAGvwNVTH-tNBghA340qeCSPBnDgckwJrJY",
    "8549265202:AAF2R2lulFfQh4pFMKyq68GUFtLKxdhFnig",
    "8608360078:AAFqWvALQnMuQSkVe-e19TWZ1HeEgXF1yPE",
    "8130315271:AAGmG99lW7qxD24JrqCat3l00MA3R6H0xkw",
    "8682666099:AAGOZlxIKJipLD3SJ_PiYiZ_gZwrysZTCsw",
    "8732608375:AAGmes8cZnJeVmM9CEELRaDF-FNTv8JCWw0",
    "8393004600:AAGAZJqMGm8HPUTgXOltd0Nsw9wG6SyD_nY",
    "8651558939:AAEVpNePO34ghMbJnq6iqrtyR47-MDI7d1g",
    "8362915044:AAFoXqkmLzSkkeTBFbBwOHdDg5xSB4Z88PI",
   "8676621716:AAF7z6TrKNjA9mhzITkmthu2mgzmCBHAzi8",
    "8774709787:AAHFepQSYP9o3MA3pF7UKAgk86joXDVgfzg",
    "8563333519:AAHo9JSMJ5rdTvUmiTqfMx9aLmaQtBJQWMw",
    "8672143246:AAHxS9yuw7oJ5vmKvnBo9al-UFZPzhbm914",
    "8288183398:AAGx-HqwnVWJ7dogerUw-N9DjsdOkBQIsWw",
    "8531122571:AAHIsFkkiCIHR4oyVb3kkd5Ke3Z6VuF_-ik",
    "8651606634:AAET3xjDfvByX5yQtubTNJlw8XIroKGok5w",
    "8309703684:AAEjOzZ6HFPOu5omTJBoTGu3ZBl5nkL4euQ",]

OWNER_ID = 7069720635
SUDO_FILE = "sudo_users.json"

# Nc lines with NAME placeholder
NC_LINES = [
    "YOUR X DAD 𝐆𝐎𝐉𝐎 !! 3NT3R~♥",
    "CHUDAKAD 🌺",
    "SPEED BHADA MC ⚡",
    "TERI CHUDI KAISE~??📌",
    "MC 🩸",
    "GC CAPTURED BY 𝐆𝐎𝐉𝐎 !! 🎯",
    "GC NAME BADAL 🤣🌺",
    "MC TERA BAAP 𝐆𝐎𝐉𝐎 !! 😎",
    "BIKHARI KI AULAD ✅",
    "KAMJOR PILLE🤣🎀",
    "GULAM🥱",
    "CHUD🪷",
    "GC NAME CHANGE KAR🔥",
    "LAND CHUS💔",
    "GOD OF SPAMER 𝐆𝐎𝐉𝐎 !!🍷💓",
    "YOUR X DAD 𝐆𝐎𝐉𝐎 !! 3NT3R~♥",
    "CHUDAKAD 🌺",
    "SPEED BHADA MC ⚡",
    "TERI CHUDI KAISE~??📌",
    "MC 🩸",
    "GC CAPTURED BY 𝐆𝐎𝐉𝐎 !! 🎯",
    "GC NAME BADAL 🤣🌺",
    "MC TERA BAAP 𝐆𝐎𝐉𝐎 !! 😎",
    "BIKHARI KI AULAD ✅",
    "KAMJOR PILLE🤣🎀",
    "GULAM🥱",
    "CHUD🪷",
    "GC NAME CHANGE KAR🔥",
    "LAND CHUS💔",
    "GOD OF SPAMMER 𝐆𝐎𝐉𝐎 !!🍷💓",
]

# Spam templates with NAME placeholder
SPAM_TEMPLATES = [
    "{ NAME } ANDI MANDI SANDI TERI MAA  MERI RANDI🩵---------------------------------------------------\n{ NAME } ANDI MANDI SANDI TERI MAA  MERI RANDI🩵---------------------------------------------------\n{ NAME } ANDI MANDI SANDI TERI MAA  MERI RANDI🩵---------------------------------------------------\n{ NAME } ANDI MANDI SANDI TERI MAA  MERI RANDI🩵---------------------------------------------------\n{ NAME } ANDI MANDI SANDI TERI MAA  MERI RANDI🩵---------------------------------------------------\n{ NAME } ANDI MANDI SANDI TERI MAA  MERI RANDI🩵---------------------------------------------------\n{ NAME } ANDI MANDI SANDI TERI MAA  MERI RANDI🩵---------------------------------------------------\n{ NAME } ANDI MANDI SANDI TERI MAA  MERI RANDI🩵---------------------------------------------------\n{ NAME } ANDI MANDI SANDI TERI MAA  MERI RANDI🩵---------------------------------------------------\n{ NAME } ANDI MANDI SANDI TERI MAA  MERI RANDI🩵---------------------------------------------------\n{ NAME } ANDI MANDI SANDI TERI MAA  MERI RANDI🩵---------------------------------------------------\n{ NAME } ANDI MANDI SANDI TERI MAA  MERI RANDI🩵---------------------------------------------------\n{ NAME } ANDI MANDI SANDI TERI MAA  MERI RANDI🩵---------------------------------------------------\n{ NAME } ANDI MANDI SANDI TERI MAA  MERI RANDI🩵---------------------------------------------------\n{ NAME } ANDI MANDI SANDI TERI MAA  MERI RANDI🩵---------------------------------------------------\n{ NAME } ANDI MANDI SANDI TERI MAA  MERI RANDI🩵---------------------------------------------------",
    "ღ 𝐀ɴᴛᴀʀ 𝐌ᴀɴᴛᴀʀ 𝐒ʜᴀɪᴛᴀɴɪ 𝐊ʜᴏᴘᴅᴀ NAME 𝐆ᴀʀɪʙ 𝐊ɪ 𝐌ᴀ 𝐊ᴀ 𝐁ʜᴏsᴅᴀ ━━━━━━━━ ✩°𓏲⋆🌿. ⋆⸜ 🍵✮˚   ღ 𝐀ɴᴛᴀʀ 𝐌ᴀɴᴛᴀʀ 𝐒ʜᴀɪᴛᴀɴɪ 𝐊ʜᴏᴘᴅᴀ NAME 𝐆ᴀʀɪʙ 𝐊ɪ 𝐌ᴀ 𝐊ᴀ 𝐁ʜᴏsᴅᴀ ━━━━━━━━ ✩°𓏲⋆🌿. ⋆⸜ 🍵✮˚   ღ 𝐀ɴᴛᴀʀ 𝐌ᴀɴᴛᴀʀ 𝐒ʜᴀɪᴛᴀɴɪ 𝐊ʜᴏᴘᴅᴀ NAME 𝐆ᴀʀɪʙ 𝐊ɪ 𝐌ᴀ 𝐊ᴀ 𝐁ʜᴏsᴅᴀ ━━━━━━━━ ✩°𓏲⋆🌿. ⋆⸜ 🍵✮˚   ღ 𝐀ɴᴛᴀʀ 𝐌ᴀɴᴛᴀʀ 𝐒ʜᴀɪᴛᴀɴɪ 𝐊ʜᴏᴘᴅᴀ NAME 𝐆ᴀʀɪʙ 𝐊ɪ 𝐌ᴀ 𝐊ᴀ 𝐁ʜᴏsᴅᴀ ━━━━━━━━ ✩°𓏲⋆🌿. ⋆⸜ 🍵✮˚   ღ 𝐀ɴᴛᴀʀ 𝐌ᴀɴᴛᴀʀ 𝐒ʜᴀɪᴛᴀɴɪ 𝐊ʜᴏᴘᴅᴀ NAME 𝐆ᴀʀɪʙ 𝐊ɪ 𝐌ᴀ 𝐊ᴀ 𝐁ʜᴏsᴅᴀ ━━━━━━━━ ✩°𓏲⋆🌿. ⋆⸜ 🍵✮˚   ღ 𝐀ɴᴛᴀʀ 𝐌ᴀɴᴛᴀʀ 𝐒ʜᴀɪᴛᴀɴɪ 𝐊ʜᴏᴘᴅᴀ NAME 𝐆ᴀʀɪʙ 𝐊ɪ 𝐌ᴀ 𝐊ᴀ 𝐁ʜᴏsᴅᴀ ━━━━━━━━ ✩°𓏲⋆🌿. ⋆⸜ 🍵✮˚   ღ 𝐀ɴᴛᴀʀ 𝐌ᴀɴᴛᴀʀ 𝐒ʜᴀɪᴛᴀɴɪ 𝐊ʜᴏᴘᴅᴀ NAME 𝐆ᴀʀɪʙ 𝐊ɪ 𝐌ᴀ 𝐊ᴀ 𝐁ʜᴏsᴅᴀ ━━━━━━━━ ✩°𓏲⋆🌿. ⋆⸜ 🍵✮˚   ღ 𝐀ɴᴛᴀʀ 𝐌ᴀɴᴛᴀʀ 𝐒ʜᴀɪᴛᴀɴɪ 𝐊ʜᴏᴘᴅᴀ NAME 𝐆ᴀʀɪʙ 𝐊ɪ 𝐌ᴀ 𝐊ᴀ 𝐁ʜᴏsᴅᴀ ━━━━━━━━ ✩°𓏲⋆🌿. ⋆⸜ 🍵✮˚   ღ 𝐀ɴᴛᴀʀ 𝐌ᴀɴᴛᴀʀ 𝐒ʜᴀɪᴛᴀɴɪ 𝐊ʜᴏᴘᴅᴀ NAME 𝐆ᴀʀɪʙ 𝐊ɪ 𝐌ᴀ 𝐊ᴀ 𝐁ʜᴏsᴅᴀ ━━━━━━━━ ✩°𓏲⋆🌿. ⋆⸜ 🍵✮˚   ღ 𝐀ɴᴛᴀʀ 𝐌ᴀɴᴛᴀʀ 𝐒ʜᴀɪᴛᴀɴɪ 𝐊ʜᴏᴘᴅᴀ NAME 𝐆ᴀʀɪʙ 𝐊ɪ 𝐌ᴀ 𝐊ᴀ 𝐁ʜᴏsᴅᴀ ━━━━━━━━ ✩°𓏲⋆🌿. ⋆⸜ 🍵✮˚   ღ 𝐀ɴᴛᴀʀ 𝐌ᴀɴᴛᴀʀ 𝐒ʜᴀɪᴛᴀɴɪ 𝐊ʜᴏᴘᴅᴀ NAME 𝐆ᴀʀɪʙ 𝐊ɪ 𝐌ᴀ 𝐊ᴀ 𝐁ʜᴏsᴅᴀ ━━━━━━━━ ✩°𓏲⋆🌿. ⋆⸜ 🍵✮˚   ღ 𝐀ɴᴛᴀʀ 𝐌ᴀɴᴛᴀʀ 𝐒ʜᴀɪᴛᴀɴɪ 𝐊ʜᴏᴘᴅᴀ NAME 𝐆ᴀʀɪʙ 𝐊ɪ 𝐌ᴀ 𝐊ᴀ 𝐁ʜᴏsᴅᴀ ━━━━━━━━ ✩°𓏲⋆🌿. ⋆⸜ 🍵✮˚   ღ 𝐀ɴᴛᴀʀ 𝐌ᴀɴᴛᴀʀ 𝐒ʜᴀɪᴛᴀɴɪ 𝐊ʜᴏᴘᴅᴀ NAME 𝐆ᴀʀɪʙ 𝐊ɪ 𝐌ᴀ 𝐊ᴀ 𝐁ʜᴏsᴅᴀ ━━━━━━━━ ✩°𓏲⋆🌿. ⋆⸜ 🍵✮˚   ღ 𝐀ɴᴛᴀʀ 𝐌ᴀɴᴛᴀʀ 𝐒ʜᴀɪᴛᴀɴɪ 𝐊ʜᴏᴘᴅᴀ NAME 𝐆ᴀʀɪʙ 𝐊ɪ 𝐌ᴀ 𝐊ᴀ 𝐁ʜᴏsᴅᴀ ━━━━━━━━ ✩°𓏲⋆🌿. ⋆⸜ 🍵✮˚   ღ 𝐀ɴᴛᴀʀ 𝐌ᴀɴᴛᴀʀ 𝐒ʜᴀɪᴛᴀɴɪ 𝐊ʜᴏᴘᴅᴀ NAME 𝐆ᴀʀɪʙ 𝐊ɪ 𝐌ᴀ 𝐊ᴀ 𝐁ʜᴏsᴅᴀ ━━━━━━━━ ✩°𓏲⋆🌿. ⋆⸜ 🍵✮˚   ღ 𝐀ɴᴛᴀʀ 𝐌ᴀɴᴛᴀʀ 𝐒ʜᴀɪᴛᴀɴɪ 𝐊ʜᴏᴘᴅᴀ NAME 𝐆ᴀʀɪʙ 𝐊ɪ 𝐌ᴀ 𝐊ᴀ 𝐁ʜᴏsᴅᴀ ━━━━━━━━ ✩°𓏲⋆🌿. ⋆⸜ 🍵✮˚   ღ 𝐀ɴᴛᴀʀ 𝐌ᴀɴᴛᴀʀ 𝐒ʜᴀɪᴛᴀɴɪ 𝐊ʜᴏᴘᴅᴀ NAME 𝐆ᴀʀɪʙ 𝐊ɪ 𝐌ᴀ 𝐊ᴀ 𝐁ʜᴏsᴅᴀ ━━━━━━━━ ✩°𓏲⋆🌿. ⋆⸜ 🍵✮˚   ღ 𝐀ɴᴛᴀʀ 𝐌ᴀɴᴛᴀʀ 𝐒ʜᴀɪᴛᴀɴɪ 𝐊ʜᴏᴘᴅᴀ NAME 𝐆ᴀʀɪʙ 𝐊ɪ 𝐌ᴀ 𝐊ᴀ 𝐁ʜᴏsᴅᴀ ━━━━━━━━ ✩°𓏲⋆🌿. ⋆⸜ 🍵✮˚   ღ 𝐀ɴᴛᴀʀ 𝐌ᴀɴᴛᴀʀ 𝐒ʜᴀɪᴛᴀɴɪ 𝐊ʜᴏᴘᴅᴀ NAME 𝐆ᴀʀɪʙ 𝐊ɪ 𝐌ᴀ 𝐊ᴀ 𝐁ʜᴏsᴅᴀ ━━━━━━━━ ✩°𓏲⋆🌿. ⋆⸜ 🍵✮˚   ღ 𝐀ɴᴛᴀʀ 𝐌ᴀɴᴛᴀʀ 𝐒ʜᴀɪᴛᴀɴɪ 𝐊ʜᴏᴘᴅᴀ NAME 𝐆ᴀʀɪʙ 𝐊ɪ 𝐌ᴀ 𝐊ᴀ 𝐁ʜᴏsᴅᴀ ━━━━━━━━ ✩°𓏲⋆🌿. ⋆⸜ 🍵✮˚   ღ 𝐀ɴᴛᴀʀ 𝐌ᴀɴᴛᴀʀ 𝐒ʜᴀɪᴛᴀɴɪ 𝐊ʜᴏᴘᴅᴀ NAME 𝐆ᴀʀɪʙ 𝐊ɪ 𝐌ᴀ 𝐊ᴀ 𝐁ʜᴏsᴅᴀ ━━━━━━━━ ✩°𓏲⋆🌿. ⋆⸜ 🍵✮˚   ღ 𝐀ɴᴛᴀʀ 𝐌ᴀɴᴛᴀʀ 𝐒ʜᴀɪᴛᴀɴɪ 𝐊ʜᴏᴘᴅᴀ NAME 𝐆ᴀʀɪʙ 𝐊ɪ 𝐌ᴀ 𝐊ᴀ 𝐁ʜᴏsᴅᴀ ━━━━━━━━ ✩°𓏲⋆🌿. ⋆⸜ 🍵✮˚   ღ 𝐀ɴᴛᴀʀ 𝐌ᴀɴᴛᴀʀ 𝐒ʜᴀɪᴛᴀɴɪ 𝐊ʜᴏᴘᴅᴀ NAME 𝐆ᴀʀɪʙ 𝐊ɪ 𝐌ᴀ 𝐊ᴀ 𝐁ʜᴏsᴅᴀ ━━━━━━━━ ✩°𓏲⋆🌿. ⋆⸜ 🍵✮˚ ",
    "{ NAME } TERI MAA CHUDWANE PAKISTAN GAYI THI NA YAHA KYA KAR RAHA RANDI  KE BACHE --------------------------------------------------------------❤‍🩹\n{ NAME } TERI MAA CHUDWANE PAKISTAN GAYI THI NA YAHA KYA KAR RAHA RANDI  KE BACHE --------------------------------------------------------------❤‍🩹\n{ NAME } TERI MAA CHUDWANE PAKISTAN GAYI THI NA YAHA KYA KAR RAHA RANDI  KE BACHE --------------------------------------------------------------❤‍🩹\n{ NAME } TERI MAA CHUDWANE PAKISTAN GAYI THI NA YAHA KYA KAR RAHA RANDI  KE BACHE --------------------------------------------------------------❤‍🩹\n{ NAME } TERI MAA CHUDWANE PAKISTAN GAYI THI NA YAHA KYA KAR RAHA RANDI  KE BACHE --------------------------------------------------------------❤‍🩹\n{ NAME } TERI MAA CHUDWANE PAKISTAN GAYI THI NA YAHA KYA KAR RAHA RANDI  KE BACHE --------------------------------------------------------------❤‍🩹\n{ NAME } TERI MAA CHUDWANE PAKISTAN GAYI THI NA YAHA KYA KAR RAHA RANDI  KE BACHE --------------------------------------------------------------❤‍🩹\n{ NAME } TERI MAA CHUDWANE PAKISTAN GAYI THI NA YAHA KYA KAR RAHA RANDI  KE BACHE --------------------------------------------------------------❤‍🩹\n{ NAME } TERI MAA CHUDWANE PAKISTAN GAYI THI NA YAHA KYA KAR RAHA RANDI  KE BACHE --------------------------------------------------------------❤‍🩹\n{ NAME } TERI MAA CHUDWANE PAKISTAN GAYI THI NA YAHA KYA KAR RAHA RANDI  KE BACHE --------------------------------------------------------------❤️‍🩹"
]

# ---------------------------
# FOLDERS SETUP
# ---------------------------
try:
    PFP_IMAGES = [os.path.join("pfps", f) for f in os.listdir("pfps") if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif'))]
    if not PFP_IMAGES: logging.warning("WARNING: 'pfps' folder is empty.")
except FileNotFoundError: 
    PFP_IMAGES = []
    logging.warning("WARNING: 'pfps' folder not found.")

try:
    VOICE_FILES = [os.path.join("voices", f) for f in os.listdir("voices") if f.lower().endswith(('.mp3', '.ogg', '.wav'))]
    if not VOICE_FILES: logging.warning("WARNING: 'voices' folder is empty.")
except FileNotFoundError: 
    VOICE_FILES = []
    logging.warning("WARNING: 'voices' folder not found.")

try:
    VIDEO_FILES = [os.path.join("videos", f) for f in os.listdir("videos") if f.lower().endswith(('.mp4', '.mov', '.avi'))]
    if not VIDEO_FILES: logging.warning("WARNING: 'videos' folder is empty.")
except FileNotFoundError: 
    VIDEO_FILES = []
    logging.warning("WARNING: 'videos' folder not found.")

# ---------------------------
# GLOBAL STATE
# ---------------------------
if os.path.exists(SUDO_FILE):
    try:
        with open(SUDO_FILE, "r") as f: 
            SUDO_USERS = set(int(x) for x in json.load(f))
    except: 
        SUDO_USERS = {OWNER_ID}
else: 
    SUDO_USERS = {OWNER_ID}

def save_sudo():
    with open(SUDO_FILE, "w") as f: 
        json.dump(list(SUDO_USERS), f)

# Simple global variables
apps, bots = [], []
# MODIFIED: Set a very low delay for maximum speed in fights.
delay = 0.05
swipe_mode = {}
attack_running = False
active_attacks = {}  # Track attacks per chat
gcvr_mode = {}  # Track GC CVR mode per chat
spam_messages = {}  # Track spam messages for deletion
rate_limits = {}  # Track rate limits per bot
nc_fight_mode = {}  # Track NC fight mode per chat


# Ab yeh karein
executor = ThreadPoolExecutor(max_workers=800) # Good for 2 vCPU and 8GB RAM

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("bot.log"),
        logging.StreamHandler()
    ]
)

# ---------------------------
# DECORATORS (UPDATED WITH ERROR HANDLING)
# ---------------------------
def only_owner(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if update.effective_user.id != OWNER_ID:
            try:
                return await update.message.reply_text("❌ Sirf SENSEI papa isko use kar sakte hai.")
            except Forbidden:
                logging.warning(f"Could not send 'owner only' message to user {update.effective_user.id}. User might have blocked the bot.")
                return
        return await func(update, context)
    return wrapper

def only_sudo(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if update.effective_user.id not in SUDO_USERS:
            try:
                return await update.message.reply_text("❌ AUKAT BANA H1JDE.")
            except Forbidden:
                logging.warning(f"Could not send 'sudo only' message to user {update.effective_user.id}. User might have blocked the bot.")
                return
        return await func(update, context)
    return wrapper

# ---------------------------
# LOOP FUNCTIONS (STABILIZED)
# ---------------------------
async def nc_fight_loop(bot, chat_id, target_name):
    """
    Stabilized NC fight loop with proper error handling and rate limiting.
    """
    i = 0
    while chat_id in nc_fight_mode and nc_fight_mode[chat_id]:
        try:
            text = f"{target_name} {random.choice(NC_LINES)}"
            await bot.set_chat_title(chat_id, text)
            i += 1
            await asyncio.sleep(delay)  # Use global delay for consistency
        except RetryAfter as e:
            logging.warning(f"Rate limited on NC fight. Retrying after {e.retry_after} seconds.")
            await asyncio.sleep(e.retry_after)
        except Exception as e:
            logging.error(f"[NC Fight Error] {e}. Retrying after delay.")
            await asyncio.sleep(1)  # Wait longer on errors

async def gcnc_loop(bot, chat_id, base_text, initial_delay=0):
    await asyncio.sleep(initial_delay) # Staggered start
    i = 0
    while chat_id in active_attacks and active_attacks[chat_id]:
        try:
            text = f"{base_text} {NC_LINES[i % len(NC_LINES)]}"
            await bot.set_chat_title(chat_id, text)
            i += 1
            await asyncio.sleep(delay)
        except RetryAfter as e:
            logging.warning(f"Rate limited on GCNC. Retrying after {e.retry_after} seconds.")
            await asyncio.sleep(e.retry_after)
        except Exception as e:
            logging.error(f"[GCNC Error] {e}. Retrying after delay.")
            await asyncio.sleep(1)

async def name_spam_loop(bot, chat_id, target_name):
    while chat_id in active_attacks and active_attacks[chat_id]:
        try:
            template = random.choice(SPAM_TEMPLATES)
            spam_text = template.replace("NAME", target_name)
            msg = await bot.send_message(chat_id, spam_text)
            if chat_id not in spam_messages: 
                spam_messages[chat_id] = []
            spam_messages[chat_id].append(msg.message_id)
            await asyncio.sleep(delay)
        except RetryAfter as e:
            logging.warning(f"Rate limited on spam. Retrying after {e.retry_after} seconds.")
            await asyncio.sleep(e.retry_after)
        except Exception as e:
            logging.error(f"[Name Spam Error] {e}. Retrying after delay.")
            await asyncio.sleep(1)

async def gcpfp_loop(bot, chat_id):
    if not PFP_IMAGES: return
    i = 0
    while chat_id in active_attacks and active_attacks[chat_id]:
        try:
            image_path = PFP_IMAGES[i % len(PFP_IMAGES)]
            with open(image_path, 'rb') as photo_file:
                await bot.set_chat_photo(chat_id, photo=photo_file)
            i += 1
            # PFP changes are slower, so a small delay is still needed to avoid errors
            await asyncio.sleep(delay * 2) 
        except RetryAfter as e:
            logging.warning(f"Rate limited on PFP change. Retrying after {e.retry_after} seconds.")
            await asyncio.sleep(e.retry_after)
        except Exception as e:
            logging.error(f"[PFP Error] {e}. Retrying after delay.")
            await asyncio.sleep(2)

async def gc_cvr_loop(bot, chat_id, target_name):
    while chat_id in gcvr_mode and gcvr_mode[chat_id]:
        try:
            text = f"{target_name} {random.choice(NC_LINES)}"
            await bot.set_chat_title(chat_id, text)
            template = random.choice(SPAM_TEMPLATES)
            spam_text = template.replace("NAME", target_name)
            msg = await bot.send_message(chat_id, spam_text)
            if chat_id not in spam_messages: 
                spam_messages[chat_id] = []
            spam_messages[chat_id].append(msg.message_id)
            if PFP_IMAGES and random.random() < 0.5:
                image_path = random.choice(PFP_IMAGES)
                with open(image_path, 'rb') as photo_file:
                    await bot.set_chat_photo(chat_id, photo=photo_file)
            if random.random() < 0.3:
                pin_text = f"{target_name} {random.choice(NC_LINES)}"
                msg = await bot.send_message(chat_id, pin_text)
                await bot.pin_chat_message(chat_id, msg.message_id)
            await asyncio.sleep(delay)
        except RetryAfter as e:
            logging.warning(f"Rate limited on GC CVR. Retrying after {e.retry_after} seconds.")
            await asyncio.sleep(e.retry_after)
        except Exception as e:
            logging.error(f"[GC CVR Error] {e}. Retrying after delay.")
            await asyncio.sleep(1)

# ---------------------------
# COMMANDS (STREAMLINED)
# ---------------------------
@only_sudo
async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.args:
        target_name = " ".join(context.args)
        keyboard = [
            [InlineKeyboardButton("🚀 ATTACK", callback_data=f"attack|{target_name}|full")],
            [InlineKeyboardButton("📝 GCNC", callback_data=f"attack|{target_name}|gcnc")],
            [InlineKeyboardButton("🖼️ GCPFP", callback_data=f"attack|{target_name}|gcpfp")],
            [InlineKeyboardButton("💬 SPAM", callback_data=f"attack|{target_name}|spam")],
            [InlineKeyboardButton("🌐 GC CVR", callback_data=f"gcvr|{target_name}")],
            [InlineKeyboardButton("🛑 STOP", callback_data="stop")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(f"Target: {target_name}\nChoose attack type:", reply_markup=reply_markup)
    else:
        help_text = """
𝐆𝐎𝐉𝐎 !! 𝐇𝐄𝐑𝐄 𝐀𝐋𝐋 ❤️‍🩹ꨄ︎ | GC Tool

**How to use:**
`/start <target_name>` - Shows attack options for the target
`/attack <target_name> [type]` - Direct attack on the target
`/stop` - Stop all attacks

**Attack Types:**
`full` - All attacks (recommended)
`gcnc` - Group chat name change
`gcpfp` - Group chat profile photo
`spam` - Text message spam

🎯 **Trolling:**
`/swipe <name>` - Auto-reply on any message
`/stopswipe` - Stop auto-reply

👑 **Owner Only:**
`/addsudo` (reply to a user)
`/delsudo` (reply to a user)
`/listsudo`

⚙️ **Settings:**
`/delay <sec>` - Set speed (default: 0.05s)
`/restart` - Restart all bots
        """
        await update.message.reply_text(help_text)

@only_sudo
async def attack(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("⚠️ Usage: /attack <target_name> [type]")
    target_name = context.args[0]
    attack_type = context.args[1] if len(context.args) > 1 else "full"
    chat_id = update.message.chat_id
    await start_all_attacks(target_name, chat_id, context, attack_type)

@only_sudo
async def stop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global attack_running
    attack_running = False
    chat_id = update.message.chat_id
    active_attacks[chat_id] = False
    gcvr_mode[chat_id] = False
    nc_fight_mode[chat_id] = False
    swipe_mode.pop(chat_id, None)
    await update.message.reply_text("🛑 All attacks stopped.")

# --- TROLLING & SUDO ---
@only_sudo
async def swipe(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args: 
        return await update.message.reply_text("⚠️ Usage: /swipe <name>")
    swipe_mode[update.message.chat_id] = " ".join(context.args)
    await update.message.reply_text(f"👻 Auto-reply STARTED: {swipe_mode[update.message.chat_id]}")

@only_sudo
async def stopswipe(update: Update, context: ContextTypes.DEFAULT_TYPE):
    swipe_mode.pop(update.message.chat_id, None)
    await update.message.reply_text("🐼 Auto-reply STOPPED.")

@only_owner
async def addsudo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message: 
        return await update.message.reply_text("Reply to a user to add them as sudo.")
    uid = update.message.reply_to_message.from_user.id
    SUDO_USERS.add(uid)
    save_sudo()
    await update.message.reply_text(f"✅ {uid} added as sudo.")

@only_owner
async def delsudo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message: 
        return await update.message.reply_text("Reply to a user to remove them from sudo.")
    uid = update.message.reply_to_message.from_user.id
    if uid in SUDO_USERS: 
        SUDO_USERS.remove(uid)
        save_sudo()
    await update.message.reply_text(f"🗑 {uid} removed from sudo.")

@only_sudo
async def listsudo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👑 SUDO USERS:\n" + "\n".join(map(str, SUDO_USERS)))

@only_sudo
async def delay_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global delay
    if not context.args: 
        if delay == 0:
            speed_text = "⚡ Speed: MAXIMUM (No delay)"
        else:
            speed_text = f"⚡ Speed: {1/delay:.1f} actions/second"
        return await update.message.reply_text(f"⏱ Current delay: {delay}s\n{speed_text}")
    try:
        new_delay = float(context.args[0])
        if 0 <= new_delay <= 10:
            delay = new_delay
            if delay == 0:
                speed_text = "⚡ Speed: MAXIMUM (No delay)"
                warning_text = "\n⚠️ WARNING: Running at maximum speed has a very high risk of getting your bots banned!"
            else:
                speed_text = f"⚡ Speed: {1/delay:.1f} actions/second"
                warning_text = ""
            await update.message.reply_text(f"✅ Delay set to {delay}s\n{speed_text}{warning_text}")
        else:
            await update.message.reply_text("⚠️ Delay must be between 0 and 10 seconds.")
    except:
        await update.message.reply_text("⚠️ Invalid number.")

@only_owner
async def restart_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🔄 Restarting all bots...")
    global attack_running
    attack_running = False
    active_attacks.clear()
    gcvr_mode.clear()
    nc_fight_mode.clear()
    swipe_mode.clear()
    os.execv(sys.executable, ['python'] + sys.argv)

# --- BUTTON CALLBACK HANDLER ---
@only_sudo
async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    chat_id = query.message.chat_id

    if data.startswith("attack|"):
        parts = data.split("|")
        target_name = parts[1]
        attack_type = parts[2] if len(parts) > 2 else "full"
        await start_all_attacks(target_name, chat_id, context, attack_type)
    elif data.startswith("gcvr|"):
        target_name = data.split("|", 1)[1]
        active_attacks[chat_id] = False
        nc_fight_mode[chat_id] = False
        await asyncio.sleep(0.1)
        gcvr_mode[chat_id] = True
        for bot in bots:
            asyncio.create_task(gc_cvr_loop(bot, chat_id, target_name))
        swipe_mode[chat_id] = target_name
        speed_text = "MAXIMUM" if delay == 0 else f"{1/delay:.1f}"
        await query.edit_message_text(f"🌐 COMPREHENSIVE GC CVR STARTED ON {target_name}! 🔥\n⚡ Speed: {speed_text} actions/second")
    elif data == "stop":
        global attack_running
        attack_running = False
        active_attacks[chat_id] = False
        gcvr_mode[chat_id] = False
        nc_fight_mode[chat_id] = False
        swipe_mode.pop(chat_id, None)
        await query.edit_message_text("🛑 All attacks stopped.")

# --- AUTO-REPLY HANDLER ---
async def auto_replies(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    if chat_id in swipe_mode:
        reply_text = f"{swipe_mode[chat_id]} {random.choice(NC_LINES)}"
        await update.message.reply_text(reply_text)

# ---------------------------
# HELPER FUNCTION FOR ATTACKS
# ---------------------------
async def start_all_attacks(target_name, chat_id, context, attack_type="full"):
    global attack_running
    active_attacks[chat_id] = False
    nc_fight_mode[chat_id] = False
    gcvr_mode[chat_id] = False
    await asyncio.sleep(0.1)
    attack_running = True
    active_attacks[chat_id] = True
    
    tasks = []
    
    # GCNC attacks with staggered start
    if attack_type in ["full", "gcnc"]:
        for i, bot in enumerate(bots):
            staggered_delay = i * 0.05 # Stagger each bot by 0.05s
            tasks.append(asyncio.create_task(gcnc_loop(bot, chat_id, target_name, staggered_delay)))
    
    # GCPFP attacks
    if attack_type in ["full", "gcpfp"] and PFP_IMAGES:
        for bot in bots:
            tasks.append(asyncio.create_task(gcpfp_loop(bot, chat_id)))
    
    # Spam attacks
    if attack_type in ["full", "spam"]:
        for bot in bots:
            tasks.append(asyncio.create_task(name_spam_loop(bot, chat_id, target_name)))
    
    swipe_mode[chat_id] = target_name
    attack_types = {"full": "FULL SCALE", "gcnc": "GCNC", "gcpfp": "GCPFP", "spam": "SPAM"}
    speed_text = "MAXIMUM" if delay == 0 else f"{1/delay:.1f}"
    await context.bot.send_message(chat_id, f"🚀 {attack_types.get(attack_type, 'FULL SCALE')} ATTACK STARTED ON {target_name}! 🔥\n⚡ Speed: {speed_text} actions/second")

# ---------------------------
# SCRIPT KO RUN KARNE KE LIYE
# ---------------------------
async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Log all errors."""
    logging.error(f"Exception while handling an update: {context.error}")

def build_app(token):
    """
    Builds application with an error handler to prevent crashes.
    """
    app = Application.builder().token(token).build()

    # Add an error handler
    app.add_error_handler(error_handler)

    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CommandHandler("attack", attack))
    app.add_handler(CommandHandler("stop", stop))
    app.add_handler(CommandHandler("swipe", swipe))
    app.add_handler(CommandHandler("stopswipe", stopswipe))
    app.add_handler(CommandHandler("addsudo", addsudo))
    app.add_handler(CommandHandler("delsudo", delsudo))
    app.add_handler(CommandHandler("listsudo", listsudo))
    app.add_handler(CommandHandler("delay", delay_cmd))
    app.add_handler(CommandHandler("restart", restart_cmd))
    app.add_handler(CallbackQueryHandler(button_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, auto_replies))
    return app

async def run_all_bots():
    global apps, bots
    for token in TOKENS:
        if token.strip():
            try:
                app = build_app(token)
                apps.append(app)
                bots.append(app.bot)
            except Exception as e: 
                print("Failed building app:", e)
    
    try:
        for app in apps:
            await app.initialize()
            await app.start()
            await app.updater.start_polling()
        print("✅ All bots are running by sensei. Press Ctrl+C to stop.")
        await asyncio.Event().wait()
    except KeyboardInterrupt: 
        print("\nShutdown signal received. Stopping bots...")
    finally:
        for app in apps:
            try: 
                await app.updater.stop()
                await app.stop()
                await app.shutdown()
            except Exception as e: 
                print(f"Error stopping app: {e}")
        print("All bots stopped. Exiting.")

def signal_handler(sig, frame):
    print("\nShutdown signal received. Stopping bots...")
    for app in apps:
        try:
            asyncio.run(app.updater.stop())
            asyncio.run(app.stop())
            asyncio.run(app.shutdown())
        except Exception as e: 
            print(f"Error stopping app: {e}")
    print("All bots stopped. Exiting.")
    sys.exit(0)

if __name__ == "__main__":
    signal.signal(signal.SIGINT, signal_handler)
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(run_all_bots())