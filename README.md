![Preview](preview.png)

# AI-Enhanced CRM & Ticket Management System

A minimal but fully functional AI-powered CRM and ticket management MVP. Built with FastAPI, SQLite, vanilla JavaScript, Google Gemini AI, and Telegram notifications.

## Features

- **Authentication** â€” JWT login, Agent and Manager roles, bcrypt password hashing
- **Customer Management** â€” Full CRUD with search/filter
- **Ticket Management** â€” CRUD, assign agents, status/priority updates, activity comments
- **AI (Google Gemini)** â€” Auto categorization, sentiment analysis, resolution summaries, FAQ chatbot
- **Telegram** â€” Notifications for new tickets, critical priority, and resolved tickets
- **Dashboard** â€” Stats cards + Chart.js doughnut chart

## Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | HTML, CSS, Vanilla JavaScript |
| Backend | Python FastAPI |
| Database | SQLite + SQLAlchemy |
| AI | Google Gemini API |
| Messaging | Telegram Bot API |
| Charts | Chart.js |
| Auth | JWT + bcrypt |

## Project Structure

```
aon_work/
â”œâ”€â”€ README.md
â”œâ”€â”€ backend/
â”‚   â”œâ”€â”€ main.py
â”‚   â”œâ”€â”€ database.py
â”‚   â”œâ”€â”€ config.py
â”‚   â”œâ”€â”€ auth/
â”‚   â”œâ”€â”€ models/
â”‚   â”œâ”€â”€ schemas/
â”‚   â”œâ”€â”€ routers/
â”‚   â”œâ”€â”€ services/
â”‚   â”œâ”€â”€ requirements.txt
â”‚   â””â”€â”€ .env.example
â””â”€â”€ frontend/
    â”œâ”€â”€ index.html
    â”œâ”€â”€ dashboard.html
    â”œâ”€â”€ customers.html
    â”œâ”€â”€ tickets.html
    â”œâ”€â”€ ticket-detail.html
    â”œâ”€â”€ chatbot.html
    â”œâ”€â”€ css/
    â””â”€â”€ js/
```

## Prerequisites

- Python 3.10 or higher
- pip
- (Optional) Google Gemini API key for AI features
- (Optional) Telegram bot token for notifications

## Setup & Installation

### 1. Navigate to the project

```powershell
cd c:\Users\hp\Desktop\aon_work\backend
```

### 2. Create virtual environment

```powershell
python -m venv venv
.\venv\Scripts\activate
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure environment

```powershell
copy .env.example .env
```

Edit `.env` with your values:

```env
SECRET_KEY=change-me-to-a-long-random-string
GEMINI_API_KEY=your-gemini-api-key
TELEGRAM_BOT_TOKEN=your-bot-token
TELEGRAM_CHAT_ID=your-chat-id
DATABASE_URL=sqlite:///./crm.db
GEMINI_MODEL=gemini-1.5-flash
```

> **Note:** The app works without Gemini/Telegram keys. AI will use defaults; Telegram notifications are skipped.

### 5. Run the application

```powershell
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

### 6. Open in browser

Visit: **http://127.0.0.1:8000/**

API docs: **http://127.0.0.1:8000/docs**

## Demo Credentials

| Role | Email | Password |
|------|-------|----------|
| Manager | admin@test.com | admin123 |
| Agent | agent@test.com | agent123 |

## Google Gemini API Setup

1. Go to [Google AI Studio](https://aistudio.google.com/apikey)
2. Create an API key
3. Add to `.env` as `GEMINI_API_KEY=your-key`

AI features:
- **Ticket creation** â€” Auto category (Billing, Technical, Account, Shipping, General) and sentiment (Positive, Neutral, Negative, Frustrated)
- **Ticket resolved** â€” AI-generated resolution summary saved to database
- **Chatbot** â€” FAQ assistant at `/chatbot.html`

## Telegram Bot Setup

1. Open Telegram and message [@BotFather](https://t.me/BotFather)
2. Send `/newbot` and follow prompts to get your **bot token**
3. Start a chat with your bot (send any message)
4. Get your **chat ID**:
   - Message [@userinfobot](https://t.me/userinfobot), or
   - Visit `https://api.telegram.org/bot<TOKEN>/getUpdates` and find `"chat":{"id":...}`
5. Add to `.env`:
   ```
   TELEGRAM_BOT_TOKEN=123456:ABC-DEF...
   TELEGRAM_CHAT_ID=your-chat-id
   ```

Notifications sent for:
- New ticket created
- Ticket marked Critical (on create or priority change)
- Ticket resolved

## Screenshots

<!-- Add screenshots after running the app -->

![Login](docs/screenshots/login.png)
*Login page*

![Dashboard](docs/screenshots/dashboard.png)
*Dashboard with stats and chart*

![Tickets](docs/screenshots/tickets.png)
*Ticket list with AI category and sentiment*

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/login` | Login |
| GET | `/api/auth/me` | Current user |
| GET/POST/PUT/DELETE | `/api/customers` | Customer CRUD |
| GET/POST/PUT/PATCH | `/api/tickets` | Ticket CRUD + assign/status |
| POST | `/api/tickets/{id}/comments` | Add comment |
| GET | `/api/dashboard/stats` | Dashboard statistics |
| POST | `/api/ai/chat` | Chatbot |
| GET | `/api/users/agents` | List agents |
| GET | `/api/health` | Health check |

## Troubleshooting

| Issue | Solution |
|-------|----------|
| AI not categorizing | Set `GEMINI_API_KEY` in `.env` and restart server |
| Telegram not sending | Verify token and chat ID; message the bot first |
| Database reset | Delete `backend/crm.db` and restart (re-seeds demo data) |
| 401 Unauthorized | Log out and log in again; token expires after 24h |
| Port in use | Use a different port: `uvicorn main:app --port 8001` |

## Reset Database

```powershell
cd backend
del crm.db
uvicorn main:app --reload
```

Demo users, customers, and tickets are re-created on startup.

## License

MIT â€” Demo/educational project.

