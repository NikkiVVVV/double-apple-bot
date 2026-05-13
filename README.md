# Double Apple Bot

Telegram-бот «Эль Кальяна» — отвечает на сообщения и комменты в кальянно-андроидном
мем-стиле через [GigaChat](https://developers.sber.ru/portal/products/gigachat) API.

## Что умеет

- **Личка:** переписывает любой присланный текст в кальянный мем-формат
  («Я [глагол](english) [объект] по этим причинам ➡️➡️: ‼️‼️[причина] [эмодзи][эмодзи]…‼️‼️»).
  Лимит — N запросов в сутки на пользователя (по умолчанию 5).
- **Комменты канала (discussion group):**
  - на реплай боту или упоминание `@bot_username` — всегда отвечает в контексте предыдущей реплики
  - на чужие комменты — с вероятностью `REPLY_PROBABILITY` (по умолчанию 50%) вкидывает реакцию
- **Стиль ответа** — две части: короткий человеческий ответ + раскрутка ключевого слова
  в каноническом мем-формате.
- **Защита от отказов GigaChat:** если модель возвращает стандартную отписку
  («К сожалению, генеративные модели…») — переспрашивает в стилизационном промте;
  если и тут отказ — отдаёт одну из заранее заготовленных фолбэк-фраз. Пользователь
  никогда не видит технические отказы.

## Стек

- Python 3.11+
- [aiogram 3](https://aiogram.dev/) — Telegram Bot API
- [GigaChat](https://developers.sber.ru/portal/products/gigachat) — LLM
- aiohttp — HTTP-клиент

## Установка локально

```bash
git clone https://github.com/<your-username>/double-apple-bot.git
cd double-apple-bot

python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# заполни BOT_TOKEN и GIGACHAT_AUTH_KEY в .env

set -a; source .env; set +a
python bot.py
```

## Переменные окружения

| Переменная | Обязательная | По умолчанию | Описание |
|---|---|---|---|
| `BOT_TOKEN` | ✅ | — | Токен бота от [@BotFather](https://t.me/BotFather) |
| `GIGACHAT_AUTH_KEY` | ✅ | — | Basic-ключ GigaChat (base64) |
| `REPLY_PROBABILITY` | — | `0.5` | Вероятность ответа на чужой коммент в группе |
| `ALLOWED_CHANNEL` | — | (пусто) | Username канала без `@`. Бот работает только в его discussion group. Если пусто — только личка. |
| `DM_DAILY_LIMIT` | — | `5` | Лимит запросов в сутки на одного пользователя в личке |

## Деплой на Railway

```bash
railway login
railway init --name double-apple-bot
railway add --service double-apple-bot

railway variables \
  --set "BOT_TOKEN=..." \
  --set "GIGACHAT_AUTH_KEY=..." \
  --set "ALLOWED_CHANNEL=your_channel_username" \
  --set "REPLY_PROBABILITY=0.5" \
  --set "DM_DAILY_LIMIT=5"

railway up
```

Railway сам подберёт `Procfile` (`worker: python bot.py`) и установит зависимости из `requirements.txt`.

## Настройка бота в Telegram

1. **Создай бота** через [@BotFather](https://t.me/BotFather) — получи `BOT_TOKEN`.
2. **Выключи privacy mode** (иначе бот не видит чужие сообщения в группах):
   `/mybots` → выбери бота → `Bot Settings` → `Group Privacy` → `Turn off`.
3. **Добавь бота в discussion-group** твоего канала. Discussion group подцепится автоматически
   при старте бота через `ALLOWED_CHANNEL` (бот резолвит `linked_chat_id` канала).
4. **Получи GigaChat-ключ** на [developers.sber.ru](https://developers.sber.ru) → GigaChat API.

## Структура проекта

```
.
├── bot.py                # Точка входа + хэндлеры aiogram
├── gigachat_client.py    # Async-клиент GigaChat (OAuth + chat completions)
├── requirements.txt
├── Procfile              # для Railway/Heroku
├── runtime.txt
├── .env.example
├── .gitignore
└── .railwayignore
```

## Кастомизация стиля

Стиль ответа задан тремя промтами в `bot.py`:
- `COMMENT_PROMPT` — для комментов в группе (двухчастная структура с мем-раскруткой)
- `REWRITE_PROMPT` — для лички (полная перепись текста в мем-формат)
- `RETRY_PROMPT` — для повторной попытки, если GigaChat вернул отказ

Подмени `REFERENCE_MEME` и few-shot примеры — получишь бота на любую другую тематику.

## Лицензия

MIT.
