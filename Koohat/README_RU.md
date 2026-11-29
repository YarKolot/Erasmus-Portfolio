# Koohat — Приложение для живых викторин

Django-платформа для создания и проведения викторин в реальном времени с поддержкой WebSocket для мультиплеера. Создавайте викторины, запускайте игровые комнаты и играйте с друзьями онлайн.

## 🌐 Версии на других языках

- [English](README.md)
- [Русский](README_RU.md) (текущий)
- [Polski](README_PL.md)

---

## ✨ Возможности

- **Аутентификация пользователей** — Регистрация, вход, управление профилем
- **Создание викторин** — Добавление вопросов с вариантами ответов
- **Живые игровые комнаты** — Ведущий создаёт комнату, игроки присоединяются по коду
- **Реальное время** — WebSocket-синхронизация лобби, потока вопросов и таблицы лидеров
- **Таймер и подсчёт очков** — Таймер на вопрос, валидация ответов на бэкенде, живой рейтинг
- **Экран результатов** — Подробная статистика: очки, правильные ответы, места
- **Тёмная/светлая тема** — Сохранение предпочтений

---

## 🛠 Технологический стек

| Слой | Технология |
|------|------------|
| Бэкенд | Django 4.2+, Django Channels 4.x |
| Реальное время | WebSockets (Daphne ASGI), Channels-Redis |
| База данных | SQLite (dev), PostgreSQL (готов для продакшена) |
| Фронтенд | Vanilla JS (ES6 модули), CSS Variables |
| Деплой | Docker, Cloudflare Tunnel / ngrok, Redis |

---

## 📋 Требования

- **Python** 3.8+ (рекомендуется 3.10+)
- **Redis** 6+ (обязателен для синхронизации WebSocket)
- **Docker Desktop** (для контейнера Redis, или установите Redis нативно)
- **Виртуальное окружение** (venv / virtualenv)

Зависимости в `requirements.txt`:
```
Django>=4.2,<5
channels>=4.1,<5
daphne>=4.1,<5
channels-redis>=4.2,<5
redis>=5.2,<6
```

---

## 🚀 Быстрый старт (Локально)

### Linux / macOS

```bash
# 1. Клонирование и вход в папку
git clone https://github.com/YarKolot/Erasmus-Portfolio.git
cd Erasmus-Portfolio/Koohat

# 2. Виртуальное окружение и зависимости
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. База данных и суперпользователь
python manage.py migrate
python manage.py createsuperuser  # опционально

# 4. Запуск локального сервера
python manage.py runserver
```

Откройте `http://127.0.0.1:8000/`

### Windows (PowerShell)

```powershell
# 1. Клонирование и вход в папку
git clone https://github.com/YarKolot/Erasmus-Portfolio.git
cd Erasmus-Portfolio/Koohat

# 2. Виртуальное окружение и зависимости
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 3. База данных и суперпользователь
python manage.py migrate
python manage.py createsuperuser  # опционально

# 4. Запуск локального сервера
python manage.py runserver
```

> **Важно:** `manage.py runserver` поднимает приложение (включая WebSockets) через ASGI-конфиг, поэтому отдельный процесс Daphne для локального запуска не нужен. Для мультиплеерной синхронизации между устройствами дополнительно нужен запущенный Redis (см. ниже); на одной машине всё работает из коробки.

### Redis (опционально, для real-time синхронизации)

Real-time синхронизация использует Redis как слой Channels. Запустите его через Docker:

```bash
docker run -d --name koohat-redis -p 6379:6379 redis:7-alpine
```

Затем запустите сервер командой выше. Без Redis одиночная игра на одной машине работает, но синхронизация между устройствами — нет.

---

## 🌍 Публичный доступ (ngrok / Cloudflare Tunnel)

Делитесь локальным сервером через HTTPS со стабильными WebSockets.

### Вариант А: ngrok (использовался во время разработки)

```powershell
# 1. Настройка ngrok (один раз)
ngrok config add-authtoken <ВАШ_ТОКЕН>

# 2. Запуск публичного сервера с туннелем ngrok
./scripts/start_public_server_ngrok.ps1

# 3. Скопируйте HTTPS-URL из вывода ngrok и поделитесь им

# 4. Остановка
./scripts/stop_public_server.ps1
```

### Вариант Б: Cloudflare Tunnel (рекомендуется для продакшена)

```powershell
# 1. Установите cloudflared
# 2. Запуск
./scripts/start_public_server.ps1

# 3. Скопируйте HTTPS-URL и поделитесь

# 4. Остановка
./scripts/stop_public_server.ps1
```

Скрипты автоматически запускают Redis через Docker, поднимают Daphne ASGI и выдают туннель.

---

## 📁 Структура проекта

```
Koohat/
├─ manage.py
├─ requirements.txt
├─ .env.example
├─ README.md / README_RU.md / README_PL.md
├─ scripts/                    # Скрипты запуска/остановки публичного сервера
├─ accounts/                   # Аутентификация (регистрация, вход, профиль)
│  ├─ models.py
│  ├─ views/
│  ├─ forms.py
│  └─ templates/accounts/
├─ koohat_site/                # Конфигурация Django-проекта
│  ├─ settings.py
│  ├─ asgi.py                  # ASGI + маршрутизация Channels
│  └─ wsgi.py
├─ quiz/                       # Логика викторин и WebSocket consumers
│  ├─ models.py                # Quiz, Question, Room, Participant, Answer
│  ├─ consumers.py             # WebSocket consumer (синхронизация в реальном времени)
│  ├─ routing.py               # WebSocket URL-паттерны
│  ├─ views/                   # HTTP views (создание, хост, вход, игра, результаты)
│  └─ templates/quiz/
├─ static/
│  ├─ css/                     # Компонентные CSS + variables.css
│  ├─ js/                      # ES6 модули (theme, quiz_creator, play_quiz и др.)
│  └─ img/                     # Логотипы, иконки тем
└─ templates/                  # Базовые шаблоны (base.html, index.html)
```

---

## ⚙️ Конфигурация

Скопируйте `.env.example` в `.env` и настройте:

```env
DJANGO_SECRET_KEY=ваш-безопасный-случайный-ключ
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost,ваш-домен.ngrok.io
DJANGO_CSRF_TRUSTED_ORIGINS=https://ваш-домен.ngrok.io
REDIS_HOST=127.0.0.1
REDIS_PORT=6379
```

---

## 🎮 Как играть

1. **Зарегистрируйтесь** или войдите
2. **Создайте викторину** — добавьте вопросы с вариантами ответов
3. **Запустите комнату** — получите код комнаты
4. **Поделитесь кодом** с игроками
5. **Игроки заходят** через страницу "Присоединиться к комнате"
6. **Ведущий стартует** игру — вопросы синхронизируются в реальном времени
7. **Отвечайте за таймер** — таблица лидеров обновляется живой
8. **Смотрите результаты** — очки, правильные ответы, места

---

## 👥 Команда и авторы

Проект создан в рамках **школьного проекта** командой из двух человек:

| Участник | Роль | GitHub |
|----------|------|--------|
| **Progyark** | Фронтенд (HTML/CSS/JS), клиентская логика, UI/UX дизайн, хостинг через ngrok и деплой | [@YarKolot](https://github.com/YarKolot) |
| **SOWERofDEATH** | Бэкенд (Django, Channels, WebSocket consumers), модели БД, настройка ASGI/Redis | [@SOWERofDEATH](https://github.com/SOWERofDEATH) |

> **Примечание:** Во время разработки проект хостился через **ngrok** с локального компьютера для тестирования в реальном времени на разных устройствах.

---

## 📝 Лицензия

MIT License — свободно используйте для обучения или личных проектов.

---

## 🔗 Ссылки

- Репозиторий: [github.com/YarKolot/Erasmus-Portfolio](https://github.com/YarKolot/Erasmus-Portfolio)