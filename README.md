# 🏏 Krikbuzz Live — AI-Powered Real-Time Cricket Platform

**Krikbuzz Live** is an AI-powered real-time cricket platform designed to deliver an interactive cricket experience through live ball-by-ball score updates, match insights, fan engagement and match predictions.

The platform combines modern web technologies, real-time communication and Google's Gemini AI to provide live cricket information and intelligent match-related assistance.

## 🚀 Project Highlights

- Real-time cricket score updates.
- Ball-by-ball match tracking.
- Live match broadcasting using WebSockets.
- User authentication and role-based access.
- Interactive fan chat with message moderation.
- Match predictions and leaderboard.
- AI-powered Ask Match functionality.
- Match history and scorecard information.

## ✨ Key Features

### 1. Live Cricket Score

- Displays live match information.
- Tracks runs, wickets, overs and extras.
- Provides ball-by-ball updates.
- Updates connected users in real time.

### 2. Real-Time Communication

- Uses WebSockets for live match broadcasting.
- Supports multiple connected users.
- Delivers match updates without relying only on repeated HTTP requests.

### 3. AI-Powered Ask Match

- Integrated with Google Gemini API.
- Allows users to ask questions about match information.
- Uses available match context to generate responses.

### 4. Fan Chat and Moderation

- Enables users to interact during matches.
- Supports real-time chat communication.
- Uses AI-powered message moderation.
- Includes message validation and rate limiting.

### 5. Match Predictions and Leaderboard

- Provides match score predictions using a baseline run-rate heuristic.
- Supports user predictions.
- Includes leaderboard and prediction scoring functionality.

### 6. Match Commentary

- Generates delivery-based commentary using deterministic Python logic.
- Provides updates based on runs, wickets and extras.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| React | Frontend development |
| Python | Backend programming |
| FastAPI | REST API development |
| PostgreSQL | Database management |
| Neon | Cloud database hosting |
| WebSockets | Real-time communication |
| Google Gemini API | AI-powered features |
| Vercel | Frontend deployment |
| Render | Backend deployment |

## 🏗️ System Architecture

The application follows a frontend-backend architecture.

1. React provides the user interface.
2. FastAPI manages application APIs and business logic.
3. PostgreSQL stores user, match, ball, prediction and chat information.
4. The cricket simulator generates match deliveries.
5. WebSockets broadcast live updates to connected clients.
6. Google Gemini API supports AI-powered match question answering and chat moderation.

For detailed architecture, database models, data flow and engineering decisions, see [ARCHITECTURE.md](./ARCHITECTURE.md).

## 🌐 Live Deployment

**Live Application:**  
https://krikbuzz-live-tau-seven.vercel.app

**Backend API Documentation:**  
https://krikbuzz-live-xz58.onrender.com/docs

**GitHub Repository:**  
https://github.com/ROHAN-MUGDAL18/krikbuzz-live

## 💻 Local Setup

### Prerequisites

- Python
- Node.js and npm
- PostgreSQL database
- Git

### Backend Setup

1. Clone the repository:

```bash
git clone https://github.com/ROHAN-MUGDAL18/krikbuzz-live.git
```

2. Navigate to the project directory:

```bash
cd krikbuzz-live
```

3. Navigate to the backend:

```bash
cd backend
```

4. Create a virtual environment:

```bash
python -m venv venv
```

5. Activate the environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

6. Install the dependencies:

```bash
pip install -r requirements.txt
```

7. Configure the required environment variables using `.env.example` or the project's configuration instructions.

8. Start the backend using the project's configured FastAPI startup command.

### Frontend Setup

1. Open another terminal.
2. Navigate to the frontend directory:

```bash
cd frontend
```

3. Install dependencies:

```bash
npm install
```

4. Configure the backend API URL.
5. Start the development server:

```bash
npm run dev
```

## 🔐 Environment Configuration

The application requires environment-specific configuration for database connectivity, authentication and AI integration.

Keep sensitive values in environment variables, including:

- Database connection URL.
- JWT signing secret.
- Gemini API key.
- Frontend/backend configuration.

Never commit `.env` files, passwords, API keys or other secrets to GitHub.

## 🤖 AI Usage

Google Gemini API is used for:

- AI-powered match question answering.
- Chat message moderation.

Other platform functionality uses deterministic or rule-based logic where appropriate, including match commentary and baseline score prediction.

## 📌 Current Project Status

Krikbuzz Live has been deployed with its core application features implemented and tested.

Current development priorities include:

- Further public WebSocket load testing.
- Improving reconnection and replay reliability.
- Enhancing prediction logic.
- Expanding cricket match support.
- Improving automated testing and monitoring.

## 🔮 Future Scope

- Multi-innings cricket support.
- Advanced match prediction models.
- Enhanced AI-generated match insights.
- Improved large-scale real-time performance.
- Additional cricket statistics and analytics.

## 👨‍💻 Project Information

**Project Name:** Krikbuzz Live  
**Category:** AI and Real-Time Web Application  
**Frontend:** React  
**Backend:** Python FastAPI  
**Database:** PostgreSQL  
**AI Integration:** Google Gemini API

**Built as a real-time cricket platform combining AI, live data and fan engagement.**
