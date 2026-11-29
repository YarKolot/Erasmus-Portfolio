# Koohat — Real-time Quiz Application

A Django-based real-time quiz platform with WebSocket-powered multiplayer gameplay. Create quizzes, host live game rooms, and play with friends in real-time.

## 🌐 Language Versions

- [English](README.md) (current)
- [Русский](README_RU.md)
- [Polski](README_PL.md)

---

## ✨ Features

- **User Authentication** — Registration, login, profile management
- **Quiz Creation** — Build quizzes with multiple questions and answer options
- **Live Game Rooms** — Host creates a room, players join via room code
- **Real-time Synchronization** — WebSocket-powered lobby, question flow, and leaderboard
- **Timer & Scoring** — Per-question timer, backend answer validation, live leaderboard
- **Results Screen** — Detailed results with scores and correct answers
- **Dark/Light Theme** — Persistent theme preference

---

## 🛠 Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Django 4.2+, Django Channels 4.x |
| Real-time | WebSockets (Daphne ASGI), Channels-Redis |
| Database | SQLite (dev), PostgreSQL (prod-ready) |
| Frontend | Vanilla JS (ES6 modules), CSS Variables |
| Deployment | Docker, Cloudflare Tunnel / ngrok, Redis |

---

## 📋 Requirements

- **Python** 3.8+ (recommended: 3.10+)
- **Redis** 6+ (required for WebSocket synchronization)
- **Docker Desktop** (for Redis container, or install Redis natively)
- **Virtual environment** (venv / virtualenv)

Dependencies in `requirements.txt`:
```
Django>=4.2,<5
channels>=4.1,<5
daphne>=4.1,<5
channels-redis>=4.2,<5
redis>=5.2,<6
```

---

## 🚀 Quick Start (Local)

### Linux / macOS

```bash
# 1. Clone & enter
git clone https://github.com/YarKolot/Erasmus-Portfolio.git
cd Erasmus-Portfolio/Koohat

# 2. Virtual environment & deps
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. Database & superuser
python manage.py migrate
python manage.py createsuperuser  # optional

# 4. Run the local server
python manage.py runserver
```

Open `http://127.0.0.1:8000/`

### Windows (PowerShell)

```powershell
# 1. Clone & enter
git clone https://github.com/YarKolot/Erasmus-Portfolio.git
cd Erasmus-Portfolio/Koohat

# 2. Virtual environment & deps
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 3. Database & superuser
python manage.py migrate
python manage.py createsuperuser  # optional

# 4. Run the local server
python manage.py runserver
```

> **Note:** `manage.py runserver` serves the app (including WebSockets) via the ASGI config, so no separate Daphne process is needed for local use. Multiplayer sync across devices additionally requires a running Redis (see below); on a single machine everything works out of the box.

### Redis (optional, for real-time sync)

Real-time synchronization uses Redis as the Channels layer. Start it with Docker:

```bash
docker run -d --name koohat-redis -p 6379:6379 redis:7-alpine
```

Then run the server as above. Without Redis, single-machine gameplay still works, but cross-device sync won't.

---

## 🌍 Public Sharing (ngrok / Cloudflare Tunnel)

Share your local server over HTTPS with stable WebSockets.

### Option A: ngrok (used during development)

```powershell
# 1. Configure ngrok once
ngrok config add-authtoken <YOUR_TOKEN>

# 2. Start public server with ngrok tunnel
./scripts/start_public_server_ngrok.ps1

# 3. Copy the HTTPS URL from ngrok output and share it

# 4. Stop when done
./scripts/stop_public_server.ps1
```

### Option B: Cloudflare Tunnel (recommended for production-like)

```powershell
# 1. Install cloudflared
# 2. Start
./scripts/start_public_server.ps1

# 3. Copy the HTTPS URL and share

# 4. Stop
./scripts/stop_public_server.ps1
```

Scripts auto-start Redis via Docker, run Daphne ASGI, and expose the tunnel.

---

## 📁 Project Structure

```
Koohat/
├─ manage.py
├─ requirements.txt
├─ .env.example
├─ README.md / README_RU.md / README_PL.md
├─ scripts/                    # Public server start/stop scripts
├─ accounts/                   # User auth (signup, login, profile)
│  ├─ models.py
│  ├─ views/
│  ├─ forms.py
│  └─ templates/accounts/
├─ koohat_site/                # Django project config
│  ├─ settings.py
│  ├─ asgi.py                  # ASGI + Channels routing
│  └─ wsgi.py
├─ quiz/                       # Quiz logic & WebSocket consumers
│  ├─ models.py                # Quiz, Question, Room, Participant, Answer
│  ├─ consumers.py             # WebSocket consumer (real-time sync)
│  ├─ routing.py               # WebSocket URL patterns
│  ├─ views/                   # HTTP views (create, host, join, play, results)
│  └─ templates/quiz/
├─ static/
│  ├─ css/                     # Component-scoped CSS + variables.css
│  ├─ js/                      # ES6 modules (theme, quiz_creator, play_quiz, etc.)
│  └─ img/                     # Logos, theme icons
└─ templates/                  # Base templates (base.html, index.html)
```

---

## ⚙️ Configuration

Copy `.env.example` to `.env` and adjust:

```env
DJANGO_SECRET_KEY=your-secure-random-key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost,your-ngrok-domain.ngrok.io
DJANGO_CSRF_TRUSTED_ORIGINS=https://your-ngrok-domain.ngrok.io
REDIS_HOST=127.0.0.1
REDIS_PORT=6379
```

---

## 🎮 How to Play

1. **Register** or log in
2. **Create a quiz** — add questions with multiple choice answers
3. **Host a room** — get a room code
4. **Share the code** with players
5. **Players join** via "Join Room" page
6. **Host starts** the game — questions sync in real-time
7. **Answer within timer** — leaderboard updates live
8. **View results** — scores, correct answers, rankings

---

## 👥 Team & Credits

This project was built as a **school project** by a team of two:

| Member | Role | GitHub |
|--------|------|--------|
| **Progyark** | Frontend (HTML/CSS/JS), Client-side logic, UI/UX Design, ngrok hosting & deployment | [@YarKolot](https://github.com/YarKolot) |
| **SOWERofDEATH** | Backend (Django, Channels, WebSocket consumers), Database models, ASGI/Redis setup | [@SOWERofDEATH](https://github.com/SOWERofDEATH) |

> **Note:** The project was hosted during development via **ngrok** from a local machine for real-time testing across devices.

---

## 📝 License

MIT License — feel free to use for learning or personal projects.

---

## 🔗 Links

- Repository: [github.com/YarKolot/Erasmus-Portfolio](https://github.com/YarKolot/Erasmus-Portfolio)