# mafia_bot_multi.py
import asyncio, json, os, random, time
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
import logging

# ---------------------------
# CONFIG
# ---------------------------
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
    "8309703684:AAEjOzZ6HFPOu5omTJBoTGu3ZBl5nkL4euQ",
    
]

OWNER_ID =7263290399,7069720635
SUDO_FILE = "sudo.json"

# ---------------------------
# RAID TEXTS
# ---------------------------
RAID_TEXTS = [
    "𝐒𝐀𝐘 𝐆𝐎𝐉𝐎 !! ON TOP",
    "😂😂😂😂 𝐓ᴇRI Mᴀᴀ GOJO sᴇ ᴄʜᴅɪ 😂😂😂😂",
    "𝐏ɪʟʟᴇ  ᴋᴜᴛᴛɪʏᴀ ᴋᴇ ʙᴀᴄᴄʜᴇ ᴄᴜᴅ😆💔🖕🏽",
    "𝑻𝑴𝑲𝑪 𝑷𝑬 𝑪𝑯𝑨𝑷𝑷𝑨𝑳 𝑴𝑨𝑹𝑼 !!🔥😂🩴",
    "𝑻𝑬𝑹𝑨 𝑩𝑨𝑨𝑷 𝑨𝑴𝑨𝑵🤢🤢🤢",
    "𝐂ʜʟ 𝐇ᴀʀᴍᴢᴀᴅ𝐈 𝐊ᴇ लड़के 💛🤍🩵",
    "𝐘ᴇ 𝐃ᴇᴋ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐂ᴏᴅᴋᴇ 🏃 𝐀ɪꜱᴇ 𝐁ʜᴀɢᴀ 𝐓ʜᴀ?",
    "अबे गंदी नाली के कीड़े, तू अपनी औकात में रह! 🤢👊",
    "𝐆ᴀʟᴀᴛ 𝐉ᴀᴡᴀʙ  𝐀ʙ 𝐓ᴜ 𝐂ᴜᴅᴇɢA/~😏🙌 ⚡",
    "𝗧ᴇ𝗥ɪ 𝗠ᴀ तो 𝗛ᴇ𝗟ɪ𝗖ᴏ𝗣ᴛ𝗘ʀ में चोदूंगा रंडीके 🤣🤣🔥",
    "𝘢𝘣𝘦 𝘩𝘢𝘵𝘵 सस्ती Rᴀɴᴅɪ ᴋᴀ काला 𝘉𝘢𝘤𝘤𝘩𝘢🤢",
    "𝐀ᴀ𝐉 𝐌ᴇ𝐀 𝐊ʜᴀᴜ𝐍ɢʜ𝐀 𝐁ᴜʀɢᴇ𝐑 𝐓ᴇ𝐑ɪ 𝐁ᴇʜᴇ𝐍 को chodunga घर घर 😹🖕😹🖕😹",
    "𝐓ᴜᴊʜ𝐄 𝐂ᴏᴏ𝐋 𝐁ᴏʟ𝐔 𝐘ᴀ 𝐑ᴀɴᴅɪᴋ𝐀  𝐁ᴀᴄᴄʜ𝐀 😑👏🏻😑👏🏻?",
    "Tere baap 𝐆𝐎𝐉𝐎 !! ? 💓🤪💓🤪💓🤪💓🤪💓🤪💓🤪💓🤪💓🤪",
    "𝐒ᴀʏ 𝐑ᴀ𝐏ɪsᴛ GOJO  पिता जी 🤢¿? Mere मां mat चोदो प्लेस 🙏🏻🔥",
]

# ---------------------------
# NCEMO EMOJIS
# ---------------------------
NCEMO_EMOJIS = [
    "😋","😝","😜","🤪","😑","🤫","🤭","🥱","🤗","😡","😠","😤",
    "😮‍💨","🙄","😒","🥶","🥵","🤢","😎","🥸",
    "😹","💫","😼","😽","🙀","😿","😾",
    "🙈","🙉","🙊",
    "⭐","🌟","✨","⚡","💥","💨",
    "💛","💙","💜","🤎","🤍","💘","💝"
]

# ---------------------------
# GLOBAL STATE
# ---------------------------
if os.path.exists(SUDO_FILE):
    try:
        with open(SUDO_FILE, "r") as f:
            _loaded = json.load(f)
            SUDO_USERS = set(int(x) for x in _loaded)
    except Exception:
        SUDO_USERS = {7069720635}
else:
    SUDO_USERS = {7069720635}
with open(SUDO_FILE, "w") as f: json.dump(list(SUDO_USERS), f)

def save_sudo():
    with open(SUDO_FILE, "w") as f: json.dump(list(SUDO_USERS), f)

group_tasks = {}         
slide_targets = set()    
slidespam_targets = set()
swipe_mode = {}
apps, bots = [], []
delay = 1

logging.basicConfig(level=logging.INFO)

# ---------------------------
# DECORATORS
# ---------------------------
def only_sudo(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        uid = update.effective_user.id
        if uid not in SUDO_USERS:
            return await update.message.reply_text("❌ You are not SUDO.")
        return await func(update, context)
    return wrapper

def only_owner(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        uid = update.effective_user.id
        if uid != OWNER_ID:
            return await update.message.reply_text("❌ Only 𝐆ᴏᴊᴏ 𝐋ɪᴠᴇ 🪽 can do this.")
        return await func(update, context)
    return wrapper

# ---------------------------
# LOOP FUNCTION
# ---------------------------
async def bot_loop(bot, chat_id, base, mode):
    i = 0
    while True:
        try:
            if mode == "raid":
                text = f"{base} {RAID_TEXTS[i % len(RAID_TEXTS)]}"
            else:
                text = f"{base} {NCEMO_EMOJIS[i % len(NCEMO_EMOJIS)]}"
            await bot.set_chat_title(chat_id, text)
            i += 1
            await asyncio.sleep(delay)
        except Exception as e:
            print(f"[WARN] Bot error in chat {chat_id}: {e}")
            await asyncio.sleep(2)

# ---------------------------
# COMMANDS
# ---------------------------
async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("💗𝐖𝐄𝐋𝐂𝐎𝐌𝐄 𝐓𝐎 𝐆𝐎𝐉𝐎 !! 𝐁𝐎𝐓𝐒!\nUse /help to see all commands.")

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "𝐆𝐎𝐉𝐎 !! 𝐋𝐎𝐑𝐃 𝐇𝐄𝐋𝐏 𝐌𝐄𝐍𝐔\n\n"
        "⚡ GC Loops:\n"
        "/gcnc <text>\n/ncemo <text>\n/stopgcnc\n/stopall\n/delay <sec>\n/status\n\n"
        "🎯 Slide & Spam:\n"
        "/targetslide (reply)\n/stopslide (reply)\n/slidespam (reply)\n/stopslidespam (reply)\n\n"
        "⚡ Swipe Mode:\n"
        "/swipe <name>\n/stopswipe\n\n"
        "👑 SUDO Management:\n"
        "/addsudo (reply)\n/delsudo (reply)\n/listsudo\n\n"
        "🛠 Misc:\n/myid\n/ping"
    )

async def ping_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    start_time = time.time()
    msg = await update.message.reply_text("🏓 Pinging...")
    end_time = time.time()
    latency = int((end_time - start_time) * 1000)
    await msg.edit_text(f"🏓 Pong! ✅ {latency} ms")

async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"🆔 Your ID: {update.effective_user.id}")

# --- GC Loops ---
@only_sudo
async def gcnc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args: return await update.message.reply_text("⚠️ Usage: /gcnc <text>")
    base = " ".join(context.args)
    chat_id = update.message.chat_id
    group_tasks.setdefault(chat_id, {})
    for bot in bots:
        if bot.id not in group_tasks[chat_id]:
            task = asyncio.create_task(bot_loop(bot, chat_id, base, "raid"))
            group_tasks[chat_id][bot.id] = task
    await update.message.reply_text("🔄 GC name loop started with raid texts.")

@only_sudo
async def ncemo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args: return await update.message.reply_text("⚠️ Usage: /ncemo <text>")
    base = " ".join(context.args)
    chat_id = update.message.chat_id
    group_tasks.setdefault(chat_id, {})
    for bot in bots:
        if bot.id not in group_tasks[chat_id]:
            task = asyncio.create_task(bot_loop(bot, chat_id, base, "emoji"))
            group_tasks[chat_id][bot.id] = task
    await update.message.reply_text("🔄 Emoji loop started with all bots.")

@only_sudo
async def stopgcnc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    if chat_id in group_tasks:
        for task in group_tasks[chat_id].values():
            task.cancel()
        group_tasks[chat_id] = {}
        await update.message.reply_text("⏹ Loop stopped in this GC.")

@only_sudo
async def stopall(update: Update, context: ContextTypes.DEFAULT_TYPE):
    for chat_id in list(group_tasks.keys()):
        for task in group_tasks[chat_id].values():
            task.cancel()
        group_tasks[chat_id] = {}
    await update.message.reply_text("⏹ All loops stopped.")

@only_sudo
async def delay_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global delay
    if not context.args: return await update.message.reply_text(f"⏱ Current delay: {delay}s")
    try:
        delay = max(0.5, float(context.args[0]))
        await update.message.reply_text(f"✅ Delay set to {delay}s")
    except: await update.message.reply_text("⚠️ Invalid number.")

@only_sudo
async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = "📊 Active Loops:\n"
    for chat_id, tasks in group_tasks.items():
        msg += f"Chat {chat_id}: {len(tasks)} bots running\n"
    await update.message.reply_text(msg)

# --- SUDO ---
@only_owner
async def addsudo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:
        uid = update.message.reply_to_message.from_user.id
        SUDO_USERS.add(uid); save_sudo()
        await update.message.reply_text(f"✅ {uid} added as sudo.")

@only_owner
async def delsudo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:
        uid = update.message.reply_to_message.from_user.id
        if uid in SUDO_USERS:
            SUDO_USERS.remove(uid); save_sudo()
            await update.message.reply_text(f"🗑 {uid} removed from sudo.")

@only_sudo
async def listsudo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👑 SUDO USERS:\n" + "\n".join(map(str, SUDO_USERS)))

# --- Slide / Spam / Swipe ---
@only_sudo
async def targetslide(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:
        slide_targets.add(update.message.reply_to_message.from_user.id)
        await update.message.reply_text("🎯 Target slide added.")

@only_sudo
async def stopslide(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:
        uid = update.message.reply_to_message.from_user.id
        slide_targets.discard(uid)
        await update.message.reply_text("🛑 Target slide stopped.")

@only_sudo
async def slidespam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:
        slidespam_targets.add(update.message.reply_to_message.from_user.id)
        await update.message.reply_text("💥 Slide spam started.")

@only_sudo
async def stopslidespam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:
        slidespam_targets.discard(update.message.reply_to_message.from_user.id)
        await update.message.reply_text("🛑 Slide spam stopped.")

@only_sudo
async def swipe(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args: return await update.message.reply_text("⚠️ Usage: /swipe <name>")
    swipe_mode[update.message.chat_id] = " ".join(context.args)
    await update.message.reply_text(f"⚡ Swipe mode ON with name: {swipe_mode[update.message.chat_id]}")

@only_sudo
async def stopswipe(update: Update, context: ContextTypes.DEFAULT_TYPE):
    swipe_mode.pop(update.message.chat_id, None)
    await update.message.reply_text("🛑 Swipe mode stopped.")

# --- Auto Replies ---
async def auto_replies(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid, chat_id = update.message.from_user.id, update.message.chat_id
    if uid in slide_targets:
        for text in RAID_TEXTS: await update.message.reply_text(text)
    if uid in slidespam_targets:
        for text in RAID_TEXTS: await update.message.reply_text(text)
    if chat_id in swipe_mode:
        for text in RAID_TEXTS: await update.message.reply_text(f"{swipe_mode[chat_id]} {text}")

# ---------------------------
# BUILD APP & RUN
# ---------------------------
def build_app(token):
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("ping", ping_cmd))
    app.add_handler(CommandHandler("myid", myid))
    app.add_handler(CommandHandler("gcnc", gcnc))
    app.add_handler(CommandHandler("ncemo", ncemo))
    app.add_handler(CommandHandler("stopgcnc", stopgcnc))
    app.add_handler(CommandHandler("stopall", stopall))
    app.add_handler(CommandHandler("delay", delay_cmd))
    app.add_handler(CommandHandler("status", status_cmd))
    app.add_handler(CommandHandler("addsudo", addsudo))
    app.add_handler(CommandHandler("delsudo", delsudo))
    app.add_handler(CommandHandler("listsudo", listsudo))
    app.add_handler(CommandHandler("targetslide", targetslide))
    app.add_handler(CommandHandler("stopslide", stopslide))
    app.add_handler(CommandHandler("slidespam", slidespam))
    app.add_handler(CommandHandler("stopslidespam", stopslidespam))
    app.add_handler(CommandHandler("swipe", swipe))
    app.add_handler(CommandHandler("stopswipe", stopswipe))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, auto_replies))
    return app

async def run_all_bots():
    global apps, bots
    for token in TOKENS:
        if token.strip():
            try:
                app = build_app(token)
                apps.append(app); bots.append(app.bot)
            except Exception as e:
                print("Failed building app:", e)

    for app in apps:
        try:
            await app.initialize(); await app.start(); await app.updater.start_polling()
        except Exception as e:
            print("Failed starting app:", e)

    print("🚀 𝐆𝐎𝐉𝐎 !! bots is running  (all bots started).")
    await asyncio.Event().wait()

if __name__ == "__main__":
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(run_all_bots())