import os
from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# Environment variables (Railway’da kiritiladi)
BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHANNEL_ID = int(os.environ.get("CHANNEL_ID"))  # yopiq kanal ID (-100 bilan)
SUB_CHANNEL = os.environ.get("SUB_CHANNEL")     # majburiy obuna kanali (@belgisi bilan)

# Kod → message_id ro‘yxati
VIDEOS = {
    "A1": 13,  # misol: A1 kodi → message_id 13
    "A2": 14,  # misol: A2 kodi → message_id 14
}

app = Client("video_bot", bot_token=BOT_TOKEN)

# Majburiy obuna tekshirish
async def is_subscribed(client, user_id):
    try:
        member = await client.get_chat_member(SUB_CHANNEL, user_id)
        return member.status in ["member", "administrator", "creator"]
    except:
        return False

# Start komandasi
@app.on_message(filters.private & filters.command("start"))
async def start_cmd(client, message):
    await message.reply_text(
        "🎬 Kodni yuboring (masalan: A1) — video olish uchun.\n"
        f"⚠️ Avval {SUB_CHANNEL} kanaliga obuna bo‘ling.",
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton("📢 Kanalga obuna bo‘lish", url=f"https://t.me/{SUB_CHANNEL.strip('@')}")]]
        )
    )

# Kod orqali video olish
@app.on_message(filters.private & filters.text & ~filters.command("start"))
async def send_video(client, message):
    user_id = message.from_user.id
    code = message.text.strip()

    # Majburiy obuna tekshirish
    if not await is_subscribed(client, user_id):
        await message.reply_text(
            f"❌ Avval {SUB_CHANNEL} kanaliga obuna bo‘ling!",
            reply_markup=InlineKeyboardMarkup(
                [[InlineKeyboardButton("📢 Obuna bo‘lish", url=f"https://t.me/{SUB_CHANNEL.strip('@')}")]]
            )
        )
        return

    # Kodni tekshirish
    if code in VIDEOS:
        try:
            await client.forward_messages(
                chat_id=message.chat.id,
                from_chat_id=CHANNEL_ID,
                message_ids=VIDEOS[code]
            )
        except Exception as e:
            await message.reply_text("❌ Video yuborishda xatolik yuz berdi.")
            print(f"Xatolik: {e}")
    else:
        await message.reply_text("❌ Bunday kod mavjud emas.")

if __name__ == "__main__":
    app.run()
