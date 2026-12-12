from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
import json, os
from datetime import date

TOKEN = "9227705445:AAHhGR7QZmA6itcdrPXd4KZ60tFergbXQx4"
ADMIN_ID = 8812191359
BOT_USERNAME = "andnmninn_bot"
CHANNEL_LINK = "https://whatsapp.com/channel/0029VbEgpGA11ulMrIb3Jr0Z"
DATA_FILE = "users.json"

if os.path.exists(DATA_FILE):
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        users = json.load(f)
else:
    users = {}

def save():
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)

def get_user(user_id):
    uid = str(user_id)
    if uid not in users:
        users[uid] = {"points": 0, "last_daily": "", "invited": 0, "subscribed": False}
    return users[uid]

def join_keyboard():
    keyboard = [
        [InlineKeyboardButton("📢 اشترك في القناة الأول", url=CHANNEL_LINK)],
        [InlineKeyboardButton("✅ انا اشتركت، فعل البوت", callback_data="check_sub")]
    ]
    return InlineKeyboardMarkup(keyboard)

def main_keyboard(user_id):
    keyboard = [
        [InlineKeyboardButton("🎁 هديتي اليومية (نقطة)", callback_data="daily")],
        [InlineKeyboardButton("👥 رابط دعوتي الخاص", callback_data="invite")],
        [InlineKeyboardButton("⭐ نقاطي", callback_data="points")],
        [InlineKeyboardButton("🎁 استبدل نقاطي", callback_data="gift")]
    ]
    return InlineKeyboardMarkup(keyboard)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    me = get_user(user.id)
    if context.args and context.args[0].startswith("ref_"):
        ref_id = context.args[0].replace("ref_", "")
        if ref_id != str(user.id) and ref_id in users:
            if not me.get("referred_by"):
                me["referred_by"] = ref_id
                users[ref_id]["points"] += 20
                users[ref_id]["invited"] += 1
                save()
                try:
                    await context.bot.send_message(chat_id=int(ref_id), text=f"🎉 مبروك! شخص جديد دخل من رابطك وكسبت 20 نقطة!\nنقاطك دلوقتي: {users[ref_id]['points']} ⭐")
                except: pass
    save()
    if not me["subscribed"]:
        await update.message.reply_text(
            "⚠️ عشان تستخدم البوت لازم تشترك في القناة الأول\n\n1. دوس اشترك\n2. ارجع ودوس انا اشتركت",
            reply_markup=join_keyboard()
        )
        return
    link = f"https://t.me/{BOT_USERNAME}?start=ref_{user.id}"
    await update.message.reply_text(
        f"أهلاً بيك يا {user.first_name} في Blue Team Bot 🛡️\n\n"
        f"⭐ نقاطك: {me['points']}\n"
        f"👥 دعيت: {me['invited']} شخص\n\n"
        f"🎁 كل يوم ليك نقطة هدية\n"
        f"👥 كل شخص تدعيه تاخد 20 نقطة\n\n"
        f"🔗 رابطك الخاص:\n`{link}`\n\n"
        "ابعته لصحابك وخليهم يدخلوا منه عشان تكسب!",
        reply_markup=main_keyboard(user.id),
        parse_mode="Markdown"
    )

async def check_sub(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    me = get_user(query.from_user.id)
    me["subscribed"] = True
    save()
    await query.edit_message_text(
        "✅ تم تفعيل البوت بنجاح!\n\n🎁 هديتك اليومية جاهزة، دوس على الزرار وخد نقطتك.",
        reply_markup=main_keyboard(query.from_user.id)
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    me = get_user(user_id)
    if query.data == "daily":
        today = str(date.today())
        if me["last_daily"] == today:
            await query.edit_message_text(f"⏳ انت خدت هديتك النهاردة خلاص!\nارجع بكرة وخد نقطة جديدة.\n\n⭐ نقاطك: {me['points']}", reply_markup=main_keyboard(user_id))
            return
        me["last_daily"] = today
        me["points"] += 1
        save()
        await query.edit_message_text(f"🎉 مبروك! خدت نقطة هدية اليوم!\n\n⭐ نقاطك بقت: {me['points']}\n👥 دعيت: {me['invited']} شخص", reply_markup=main_keyboard(user_id))
    elif query.data == "invite":
        link = f"https://t.me/{BOT_USERNAME}?start=ref_{user_id}"
        await query.edit_message_text(
            f"🔗 ده رابطك الخاص:\n\n`{link}`\n\n"
            "ابعته لأي حد، ولو دخل منه هتاخد 20 نقطة فوراً!\n\n"
            f"👥 دعيت لحد دلوقتي: {me['invited']} شخص\n⭐ نقاطك: {me['points']}",
            reply_markup=main_keyboard(user_id),
            parse_mode="Markdown"
        )
    elif query.data == "points":
        await query.edit_message_text(f"⭐ نقاطك: {me['points']}\n👥 دعيت: {me['invited']} شخص\n\nعايز تزودهم؟ ابعت رابطك لصحابك!", reply_markup=main_keyboard(user_id))
    elif query.data == "gift":
        if me["points"] >= 50:
            me["points"] -= 50
            save()
            await query.edit_message_text(f"🎁 مبروك! استبدلت 50 نقطة!\n\nكود هديتك: `GIFT-{user_id}-50`\nابعته للأدمن عشان يفعلهولك.\n\n⭐ نقاطك المتبقية: {me['points']}", reply_markup=main_keyboard(user_id), parse_mode="Markdown")
        else:
            await query.edit_message_text(f"😅 لسه بدري!\nمحتاج 50 نقطة عشان تاخد هدية.\nنقاطك دلوقتي: {me['points']}\nناقصلك: {50 - me['points']} نقطة", reply_markup=main_keyboard(user_id))

async def check_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    me = get_user(update.effective_user.id)
    if not me["subscribed"]:
        await update.message.reply_text("⚠️ لازم تشترك في القناة الأول", reply_markup=join_keyboard())
        return
    text = update.message.text.lower()
    if ".xyz" in text or ".top" in text or "مبروك كسبت" in text:
        await update.message.reply_text("🔴 خطر! ده شكله لينك تصيد، متدوسش عليه.")
    else:
        await update.message.reply_text("🟢 اللينك شكله آمن.")

async def admin_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    total_users = len(users)
    total_points = sum(u["points"] for u in users.values())
    await update.message.reply_text(f"📊 لوحة الأدمن:\n\n👥 عدد المستخدمين: {total_users}\n⭐ إجمالي النقاط: {total_points}")

if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("admin", admin_cmd))
    app.add_handler(CallbackQueryHandler(check_sub, pattern="check_sub"))
    app.add_handler(CallbackQueryHandler(button_handler, pattern="^(daily|invite|points|gift)$"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, check_link))
    print("البوت شغال...")
    app.run_polling()
