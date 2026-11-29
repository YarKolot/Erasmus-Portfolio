# Koohat — Aplikacja do quizów na żywo

Platforma Django do tworzenia i przeprowadzania quizów w czasie rzeczywistym z obsługą WebSocket dla trybu wieloosobowego. Twórz quizy, uruchamiaj pokoje gry i graj z przyjaciółmi online.

## 🌐 Wersje językowe

- [English](README.md)
- [Русский](README_RU.md)
- [Polski](README_PL.md) (obecna)

---

## ✨ Funkcje

- **Uwierzytelnianie użytkowników** — Rejestracja, logowanie, zarządzanie profilem
- **Tworzenie quizów** — Dodawanie pytań z wieloma opcjami odpowiedzi
- **Żywe pokoje gry** — Prowadzący tworzy pokój, gracze dołączają kodem
- **Czas rzeczywisty** — Synchronizacja WebSocket: lobby, przepływ pytań, tablica wyników
- **Timer i punktacja** — Czas na pytanie, walidacja odpowiedzi na backendzie, żywa tablica liderów
- **Ekran wyników** — Szczegółowa statystyka: punkty, poprawne odpowiedzie, miejsca
- **Motyw ciemny/jasny** — Zapamiętywanie preferencji

---

## 🛠 Stos technologiczny

| Warstwa | Technologia |
|---------|-------------|
| Backend | Django 4.2+, Django Channels 4.x |
| Czas rzeczywisty | WebSockets (Daphne ASGI), Channels-Redis |
| Baza danych | SQLite (dev), PostgreSQL (gotowe do produkcji) |
| Frontend | Vanilla JS (moduły ES6), CSS Variables |
| Wdrożenie | Docker, Cloudflare Tunnel / ngrok, Redis |

---

## 📋 Wymagania

- **Python** 3.8+ (zalecane 3.10+)
- **Redis** 6+ (wymagany do synchronizacji WebSocket)
- **Docker Desktop** (dla kontenera Redis, lub zainstaluj Redis natywnie)
- **Środowisko wirtualne** (venv / virtualenv)

Zależności w `requirements.txt`:
```
Django>=4.2,<5
channels>=4.1,<5
daphne>=4.1,<5
channels-redis>=4.2,<5
redis>=5.2,<6
```

---

## 🚀 Szybki start (Lokalnie)

### Linux / macOS

```bash
# 1. Klonowanie i wejście do folderu
git clone https://github.com/YarKolot/Erasmus-Portfolio.git
cd Erasmus-Portfolio/Koohat

# 2. Środowisko wirtualne i zależności
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. Baza danych i superużytkownik
python manage.py migrate
python manage.py createsuperuser  # opcjonalnie

# 4. Uruchomienie lokalnego serwera
python manage.py runserver
```

Otwórz `http://127.0.0.1:8000/`

### Windows (PowerShell)

```powershell
# 1. Klonowanie i wejście do folderu
git clone https://github.com/YarKolot/Erasmus-Portfolio.git
cd Erasmus-Portfolio/Koohat

# 2. Środowisko wirtualne i zależności
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 3. Baza danych i superużytkownik
python manage.py migrate
python manage.py createsuperuser  # opcjonalnie

# 4. Uruchomienie lokalnego serwera
python manage.py runserver
```

> **Ważne:** `manage.py runserver` uruchamia aplikację (wraz z WebSocketami) przez konfigurację ASGI, więc do lokalnego użytku nie potrzeba osobnego procesu Daphne. Synchronizacja wieloosobowa między urządzeniami wymaga dodatkowo działającego Redis (patrz niżej); na jednej maszynie wszystko działa od razu.

### Redis (opcjonalnie, do synchronizacji real-time)

Synchronizacja real-time używa Redis jako warstwy Channels. Uruchom go przez Docker:

```bash
docker run -d --name koohat-redis -p 6379:6379 redis:7-alpine
```

Następnie uruchom serwer poleceniem powyżej. Bez Redis gra jednoosobowa na jednej maszynie działa, ale synchronizacja między urządzeniami — nie.

---

## 🌍 Udostępnianie publiczne (ngrok / Cloudflare Tunnel)

Udostępnij lokalny serwer przez HTTPS ze stabilnymi WebSocketami.

### Opcja A: ngrok (używany podczas rozwoju)

```powershell
# 1. Konfiguracja ngrok (raz)
ngrok config add-authtoken <TWÓJ_TOKEN>

# 2. Uruchomienie publicznego serwera z tunelem ngrok
./scripts/start_public_server_ngrok.ps1

# 3. Skopiuj HTTPS-URL z wyjścia ngrok i udostępnij

# 4. Zatrzymanie
./scripts/stop_public_server.ps1
```

### Opcja B: Cloudflare Tunnel (zalecane dla produkcji)

```powershell
# 1. Zainstaluj cloudflared
# 2. Uruchom
./scripts/start_public_server.ps1

# 3. Skopiuj HTTPS-URL i udostępnij

# 4. Zatrzymanie
./scripts/stop_public_server.ps1
```

Skrypty automatycznie uruchamiają Redis przez Docker, podnoszą Daphne ASGI i udostępniają tunel.

---

## 📁 Struktura projektu

```
Koohat/
├─ manage.py
├─ requirements.txt
├─ .env.example
├─ README.md / README_RU.md / README_PL.md
├─ scripts/                    # Skrypty start/stop serwera publicznego
├─ accounts/                   # Uwierzytelnianie (rejestracja, logowanie, profil)
│  ├─ models.py
│  ├─ views/
│  ├─ forms.py
│  └─ templates/accounts/
├─ koohat_site/                # Konfiguracja projektu Django
│  ├─ settings.py
│  ├─ asgi.py                  # ASGI + routing Channels
│  └─ wsgi.py
├─ quiz/                       # Logika quizów i WebSocket consumers
│  ├─ models.py                # Quiz, Question, Room, Participant, Answer
│  ├─ consumers.py             # WebSocket consumer (sync w czasie rzeczywistym)
│  ├─ routing.py               # WebSocket URL patterns
│  ├─ views/                   # HTTP views (tworzenie, host, dołączenie, gra, wyniki)
│  └─ templates/quiz/
├─ static/
│  ├─ css/                     # Komponentowe CSS + variables.css
│  ├─ js/                      # Moduły ES6 (theme, quiz_creator, play_quiz itd.)
│  └─ img/                     # Logo, ikony motywów
└─ templates/                  # Szablony bazowe (base.html, index.html)
```

---

## ⚙️ Konfiguracja

Skopiuj `.env.example` do `.env` i dostosuj:

```env
DJANGO_SECRET_KEY=twój-bezpieczny-losowy-klucz
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost,twój-domen.ngrok.io
DJANGO_CSRF_TRUSTED_ORIGINS=https://twój-domen.ngrok.io
REDIS_HOST=127.0.0.1
REDIS_PORT=6379
```

---

## 🎮 Jak grać

1. **Zarejestruj się** lub zaloguj
2. **Utwórz quiz** — dodaj pytania z opcjami odpowiedzi
3. **Uruchom pokój** — otrzymasz kod pokoju
4. **Podziel się kodem** z graczami
5. **Gracze dołączają** przez stronę "Dołącz do pokoju"
6. **Prowadzący startuje** grę — pytania synchronizują się w czasie rzeczywistym
7. **Odpowiadaj w limicie czasu** — tablica liderów aktualizuje się na żywo
8. **Zobacz wyniki** — punkty, poprawne odpowiedzi, miejsca

---

## 👥 Zespół i autorzy

Projekt powstał jako **projekt szkolny** zespołu dwóch osób:

| Członek | Rola | GitHub |
|---------|------|--------|
| **Progyark** | Frontend (HTML/CSS/JS), logika klienta, UI/UX design, hosting przez ngrok i wdrożenie | [@YarKolot](https://github.com/YarKolot) |
| **SOWERofDEATH** | Backend (Django, Channels, WebSocket consumers), modele bazy danych, konfiguracja ASGI/Redis | [@SOWERofDEATH](https://github.com/SOWERofDEATH) |

> **Uwaga:** Podczas rozwoju projekt był hostowany przez **ngrok** z komputera lokalnego do testów w czasie rzeczywistym na różnych urządzeniach.

---

## 📝 Licencja

Licencja MIT — wolne użytkowanie do celów edukacyjnych i projektów prywatnych.

---

## 🔗 Linki

- Repozytorium: [github.com/YarKolot/Erasmus-Portfolio](https://github.com/YarKolot/Erasmus-Portfolio)