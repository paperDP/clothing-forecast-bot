# 👕 Прогноз одежды — Telegram-бот

Telegram-бот, который узнаёт погоду в любом городе и советует, что лучше надеть сегодня.

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![aiogram](https://img.shields.io/badge/aiogram-2.25-blue?style=flat-square)
![SQLite](https://img.shields.io/badge/SQLite-3-lightgrey?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)

## 🚀 Что умеет

- Принимает название города и запрашивает погоду через OpenWeatherMap API
- Показывает температуру, ветер, влажность и погодное условие
- Даёт совет по одежде в зависимости от температуры и ветра
- Сохраняет пользователей в SQLite через SQLAlchemy
- Уведомляет администратора о новых пользователях
- Команда `/users` — список всех пользователей (только для админа)
- Команда `/broadcast` — рассылка сообщений всем пользователям (только для админа)

## 🛠 Стек

- **Python** + aiogram 2.x (FSM, хэндлеры, inline-клавиатуры)
- **OpenWeatherMap API** (REST, JSON-парсинг)
- **SQLite** + SQLAlchemy ORM
- **python-dotenv** для хранения токенов

## ⚙️ Запуск

**1. Клонируй репозиторий:**
```bash
git clone https://github.com/your-username/clothing-forecast-bot.git
cd clothing-forecast-bot
```

**2. Установи зависимости:**
```bash
pip install -r requirements.txt
```

**3. Создай файл `.env` на основе `.env.example`:**
```bash
cp .env.example .env
```
Заполни значения:
- `BOT_TOKEN` — токен бота от @BotFather
- `WEATHER_TOKEN` — API ключ с [openweathermap.org](https://openweathermap.org/api)
- `ADMIN_ID` — твой Telegram ID (узнать через @userinfobot)

**4. Запусти бота:**
```bash
python main.py
```

## 📁 Структура

```
clothing-forecast-bot/
├── main.py          # Основной файл: бот, хэндлеры, логика
├── .env.example     # Пример переменных окружения
├── .env             # Твои токены (не коммитится!)
├── requirements.txt
├── .gitignore
└── README.md
```

## 💡 Планы

- [ ] Сохранение города пользователя (не вводить каждый раз)
- [ ] Утренние рассылки с прогнозом
- [ ] Прогноз на несколько дней вперёд
- [ ] Inline-кнопки вместо текстовых команд

## 📄 Лицензия

MIT
