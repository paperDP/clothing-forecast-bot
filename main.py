import asyncio
import logging
import os
import random
import sqlite3
import requests

from datetime import datetime
from dotenv import load_dotenv

from aiogram import Bot, types
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from aiogram.dispatcher import Dispatcher, FSMContext
from aiogram.dispatcher.filters.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ParseMode
from aiogram.utils import executor

from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# загружаем переменные окружения из .env файла
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
WEATHER_TOKEN = os.getenv("WEATHER_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

logging.basicConfig(level=logging.INFO)

# база данных
Base = declarative_base()
engine = create_engine("sqlite:///users.db")


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String)
    registered_at = Column(DateTime)

    def __repr__(self):
        return f"<User id={self.id} username={self.username}>"


Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)


# состояния FSM
class BotStates(StatesGroup):
    waiting_for_city = State()
    waiting_for_broadcast = State()


# инициализация бота
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(bot, storage=MemoryStorage())


# ---- вспомогательные функции ----

def get_weather(city: str) -> dict | None:
    """Получаем погоду через OpenWeatherMap API"""
    url = f"http://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": city,
        "appid": WEATHER_TOKEN,
        "units": "metric"
    }
    try:
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        logging.error(f"Ошибка при запросе погоды: {e}")
        return None


def get_clothing_advice(temp: float, wind: float) -> str:
    """Возвращает совет по одежде на основе температуры и ветра"""

    # очень холодно (ниже -20)
    if temp < -20:
        options = [
            "Оденьтесь максимально тепло: зимняя куртка, теплые штаны, варежки и шапка.",
            "Такой мороз требует зимней куртки, теплых штанов и варежек.",
            "Лучше надеть зимний пуховик, теплые штаны и хорошие варежки."
        ]
    # холодно (-20 до -5)
    elif temp < -5:
        options = [
            "Сегодня достаточно свитера под теплую куртку и шапки.",
            "Наденьте тёплую куртку, шапку и не забудьте про подштанники.",
            "Сегодня подойдет тёплая куртка и шапка."
        ]
    # прохладно (-5 до 10), но ветрено
    elif temp < 10 and wind > 5:
        options = [
            "Прохладно и ветрено — возьмите куртку с шарфом и шапкой.",
            "Из-за ветра стоит одеться потеплее: куртка, шарф, шапка.",
        ]
    # прохладно (-5 до 10)
    elif temp < 10:
        options = [
            "Наденьте обычную куртку, шапку и джинсы.",
            "Сегодня хорошо подойдет осенняя куртка с шапкой.",
            "Нежарко — возьмите куртку и шапку."
        ]
    # тепло (10 до 20)
    elif temp < 20:
        options = [
            "Сегодня достаточно джинсов и тёплой кофты или свитера.",
            "Подойдет лёгкая куртка или тёплая кофта.",
            "Хорошо будет в свитере или толстовке."
        ]
    # жарко (выше 20)
    else:
        options = [
            "Сегодня тепло — шорты и футболка в самый раз.",
            "Можно надеть лёгкое платье или шорты с футболкой.",
            "Жарко! Оденьтесь полегче."
        ]

    return random.choice(options)


def get_weather_emoji(condition: str) -> str:
    """Возвращает эмодзи для погодного условия"""
    emoji_map = {
        "Clear": "☀️",
        "Clouds": "☁️",
        "Rain": "🌧️",
        "Drizzle": "🌦️",
        "Thunderstorm": "⛈️",
        "Snow": "❄️",
        "Mist": "🌫️",
        "Fog": "🌫️"
    }
    return emoji_map.get(condition, "🌡️")


# ---- обработчики команд ----

@dp.message_handler(commands=["start"])
async def cmd_start(message: types.Message):
    user_id = message.from_user.id
    username = message.from_user.username

    # сохраняем нового пользователя в базу
    session = Session()
    existing = session.query(User).filter_by(id=user_id).first()
    if not existing:
        new_user = User(id=user_id, username=username, registered_at=datetime.now())
        session.add(new_user)
        session.commit()

        # уведомляем админа
        try:
            await bot.send_message(ADMIN_ID, f"Новый пользователь: @{username} (id: {user_id})")
        except Exception:
            pass  # если нет доступа к админу — просто пропускаем

    session.close()

    await message.answer(
        "Привет! 👋\n"
        "Я помогу тебе одеться по погоде.\n\n"
        "Просто напиши название города, и я скажу, что лучше надеть сегодня 🌤️"
    )


@dp.message_handler(commands=["help"])
async def cmd_help(message: types.Message):
    await message.answer(
        "Как пользоваться:\n"
        "• Напиши название города — получишь погоду и совет по одежде\n"
        "• /start — начать заново\n"
        "• /help — эта справка"
    )


# команда только для админа — список пользователей
@dp.message_handler(commands=["users"])
async def cmd_users(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        await message.reply("У вас нет доступа к этой команде.")
        return

    session = Session()
    users = session.query(User).all()
    session.close()

    text = f"Всего пользователей: {len(users)}\n\n"
    for u in users:
        text += f"• @{u.username} (id: {u.id}) — {u.registered_at.strftime('%d.%m.%Y')}\n"

    await message.answer(text)


# команда рассылки — только для админа
@dp.message_handler(commands=["broadcast"])
async def cmd_broadcast(message: types.Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        await message.reply("У вас нет доступа к этой команде.")
        return

    await message.answer("Введите текст для рассылки:")
    await BotStates.waiting_for_broadcast.set()


@dp.message_handler(state=BotStates.waiting_for_broadcast)
async def process_broadcast(message: types.Message, state: FSMContext):
    text = message.text

    session = Session()
    users = session.query(User).all()
    session.close()

    sent = 0
    for user in users:
        try:
            await bot.send_message(user.id, text)
            sent += 1
        except Exception:
            pass  # пользователь мог заблокировать бота

    await message.answer(f"Рассылка завершена. Отправлено: {sent}/{len(users)}")
    await state.finish()


# основной обработчик — запрос погоды по городу
@dp.message_handler()
async def process_city(message: types.Message):
    city = message.text.strip()

    await message.answer("⏳ Запрашиваю погоду...")

    data = get_weather(city)

    if not data or data.get("cod") != 200:
        await message.reply("❌ Город не найден. Попробуй ещё раз — например, напиши 'Москва' или 'Novosibirsk'.")
        return

    temp = data["main"]["temp"]
    feels_like = data["main"]["feels_like"]
    humidity = data["main"]["humidity"]
    wind_speed = data["wind"]["speed"]
    condition = data["weather"][0]["main"]
    city_name = data["name"]

    emoji = get_weather_emoji(condition)
    advice = get_clothing_advice(temp, wind_speed)

    response = (
        f"{emoji} *{city_name}*\n\n"
        f"🌡️ Температура: {temp:.0f}°C (ощущается как {feels_like:.0f}°C)\n"
        f"💨 Ветер: {wind_speed} м/с\n"
        f"💧 Влажность: {humidity}%\n\n"
        f"👕 *Что надеть:*\n{advice}"
    )

    await message.reply(response, parse_mode=ParseMode.MARKDOWN)


if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)
