import asyncio
import os
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from pptx import Presentation

# Loglarni sozlash
logging.basicConfig(level=logging.INFO)

TOKEN = "8786285006:AAEliNGvqjPfpygZdL1WDqHDpEbkJF1rzGk"

bot = Bot(token=TOKEN)
dp = Dispatcher()

# Bosqichlarni belgilaymiz
class SlaydStates(StatesGroup):
    choosing_subject = State() # Fan tanlash bosqichi
    waiting_for_text = State() # Matn kutish bosqichi

SUBJECTS = {
    "math": "🧮 Matematika",
    "phys": "⚡️ Fizika",
    "chem": "🧪 Kimyo",
    "bio": "🌿 Biologiya",
    "hist": "📜 Tarix",
    "it": "💻 Informatika",
    "geo": "🌍 Geografiya",
    "lit": "📚 Adabiyot",
    "native1": "🇺🇿 Ona tili",
    "native2": "✍️ Ona tili (Amaliy)"
}

def create_presentation(text, subject_name, user_id):
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = subject_name
    slide.placeholders[1].text = "Taqdimot bot orqali tayyorlandi"

    slide2 = prs.slides.add_slide(prs.slide_layouts[1])
    slide2.shapes.title.text = "Asosiy ma'lumotlar"
    slide2.placeholders[1].text = text
    
    file_name = f"slayd_{user_id}.pptx"
    prs.save(file_name)
    return file_name

def get_subjects_keyboard():
    builder = InlineKeyboardBuilder()
    for code, name in SUBJECTS.items():
        builder.add(types.InlineKeyboardButton(text=name, callback_data=f"sub_{code}"))
    builder.adjust(2)
    return builder.as_markup()

@dp.message(Command("start"))
async def start_handler(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "👋 Xush kelibsiz! Slayd yaratish uchun avval **fanni tanlang**:",
        reply_markup=get_subjects_keyboard(),
        parse_mode="Markdown"
    )
    await state.set_state(SlaydStates.choosing_subject)

@dp.callback_query(F.data.startswith("sub_"), SlaydStates.choosing_subject)
async def subject_chosen(callback: types.CallbackQuery, state: FSMContext):
    subject_code = callback.data.split("_")[1]
    subject_name = SUBJECTS.get(subject_code)
    
    # Tanlangan fanni xotirada saqlaymiz
    await state.update_data(chosen_subject=subject_name)
    
    await callback.message.edit_text(
        f"✅ Tanlangan fan: **{subject_name}**\n\nEndi slayd ichida bo'ladigan **matnni yuboring**:",
        parse_mode="Markdown"
    )
    # Keyingi bosqichga o'tamiz
    await state.set_state(SlaydStates.waiting_for_text)
    await callback.answer()

@dp.message(SlaydStates.waiting_for_text)
async def text_received(message: types.Message, state: FSMContext):
    if not message.text:
        await message.answer("Iltimos, faqat matn yuboring.")
        return

    # Xotiradan fanni qayta o'qiymiz
    data = await state.get_data()
    subject_name = data.get("chosen_subject")
    
    wait_msg = await message.answer(f"⏳ {subject_name} fani bo'yicha slayd tayyorlanmoqda...")
    
    try:
        file_path = create_presentation(message.text, subject_name, message.from_user.id)
        document = types.FSInputFile(file_path)
        
        await message.answer_document(document, caption=f"✅ {subject_name} bo'yicha slayd tayyor!")
        os.remove(file_path)
        
        # Jarayon tugagach holatni tozalaymiz va qaytadan boshlashni taklif qilamiz
        await state.clear()
        await message.answer("Yana slayd yaratishni xohlaysizmi? /start bosing.")
        
    except Exception as e:
        await message.answer(f"Xatolik: {e}")

async def main():
    print("FSM Slayd bot ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())