import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.types import Message
from groq import Groq

# --- TOKENS & KEYS ---
BOT_TOKEN = "8652774734:AAHSNIAdsSfxyMtCOHTq08rGdrVad6rn6OQ"  # Telegram bot tokeningizni bu yerga yozing
GROQ_API_KEY = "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"

# Loggingni sozlash
logging.basicConfig(level=logging.INFO)

# Bot va Dispatcher obyektlari
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Groq mijozini (client) yaratamiz
groq_client = Groq(api_key=GROQ_API_KEY)

# AI'dan javob oluvchi asinxron funksiya
async def get_ai_response(user_message: str) -> str:
    try:
        # Groq API so'rovi (Asinxron ishlashi uchun xatoga yo'l qo'ymaslik maqsadida run_in_executor ishlatamiz)
        loop = asyncio.get_event_loop()
        
        def call_groq():
            return groq_client.chat.completions.create(
                messages=[
                    {
                        "role": "user",
                        "content": user_message,
                    }
                ],
                model="llama-3.3-70b-versatile",  # Kuchli va tezkor Llama modeli
            )

        completion = await loop.run_in_executor(None, call_groq)
        return completion.choices[0].message.content
        
    except Exception as e:
        return f"Xatolik yuz berdi: {str(e)}"

# /start komandasi uchun handler
@dp.message(CommandStart())
async def command_start_handler(message: Message) -> None:
    await message.answer(
        f"Salom, {message.from_user.full_name}!\n"
        f"Men Groq AI bilan ishlaydigan aqlli botman. "
        f"Menga istalgan savolingizni bering, javob qaytaraman!"
    )

# Foydalanuvchining har qanday xabariga AI orqali javob qaytaruvchi handler
@dp.message()
async def ai_chat_handler(message: Message) -> None:
    user_text = message.text
    
    # Bot o'ylayotganini bildirish uchun status yuboramiz (Typing...)
    await bot.send_chat_action(chat_id=message.chat.id, action="typing")
    
    # AI'dan javobni olish
    ai_answer = await get_ai_response(user_text)
    
    # Javobni foydalanuvchiga yuborish
    await message.answer(ai_answer)

# Botni ishga tushirish
async def main() -> None:
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())