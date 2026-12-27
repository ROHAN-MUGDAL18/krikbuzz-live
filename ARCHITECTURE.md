# Krikbuzz Live — System Architecture

## 1. Project Overview

Krikbuzz Live is an AI-powered real-time cricket platform designed to provide live match updates, ball-by-ball scores, fan interaction, match predictions and AI-powered match insights.

The application uses a React frontend, FastAPI backend, PostgreSQL database, WebSockets and Google Gemini API.

## 2. Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | React | User interface |
| Backend | Python, FastAPI | APIs and business logic |
| Database | PostgreSQL (Neon) | Persistent data storage |
| Real-time communication | WebSockets | Live score and chat updates |
| AI integration | Google Gemini API | Ask Match and chat moderation |
| Frontend deployment | Vercel | Application hosting |
| Backend deployment | Render | API hosting |

## 3. System Architecture

```text
             USERS
               |
               v
       REACT FRONTEND
          (Vercel)
               |
               v
       FASTAPI BACKEND
          (Render)
               |
       +-------+--------+
       |       |        |
       v       v        v
    AUTH    MATCH    AI SERVICES
            APIs      Gemini API
       |       |        |
       |       v        |
       |    SIMULATOR   |
       |       |        |
       +-------+--------+
               |
               v
       POSTGRESQL DATABASE
             (Neon)
               |
               v
        WEBSOCKET MANAGER
               |
               v
       CONNECTED USERS
       LIVE SCORE UPDATES
```

## 4. Real-Time Match Data Flow

1. The cricket simulator generates a ball delivery.
2. The backend processes runs, wickets, extras and legal balls.
3. Match and ball information is stored in PostgreSQL.
4. The backend broadcasts the latest delivery through WebSockets.
5. Connected React clients receive the update.
6. The frontend refreshes the live score and match information.

WebSockets provide real-time communication between the backend and connected clients.

## 5. Database Design

### User
Stores user account and role information.

- User ID
- Name
- Email
- Password hash
- Role

### Match
Stores match-level information.

- Match ID
- Team A
- Team B
- Total runs
- Wickets
- Legal balls
- Match status
- Winner team
- Created timestamp

### Ball
Stores individual delivery information.

- Ball ID
- Match ID
- Delivery sequence
- Innings
- Over number
- Ball number
- Batter runs
- Extras
- Extra type
- Legal delivery status
- Wicket information

### Prediction
Stores user match predictions and scoring information.

### Chat Message
Stores fan messages and moderation information.

## 6. AI Integration

Google Gemini API is integrated into the platform for:

- Ask Match: answering questions using match context.
- Chat moderation: evaluating messages for inappropriate content.

Other features use different approaches:

- Match commentary uses deterministic Python rules.
- Match predictions use a baseline run-rate heuristic.

## 7. Main Backend Modules

- Authentication and user management.
- Match and ball management.
- Cricket simulator.
- WebSocket communication.
- Fan chat and moderation.
- Match prediction and leaderboard.
- AI-powered match question answering.

## 8. Engineering Decisions and Trade-offs

1. PostgreSQL provides persistent storage for match and user data.
2. WebSockets are used for real-time score broadcasting instead of relying only on repeated HTTP polling.
3. FastAPI provides API routing and backend functionality.
4. The simulator generates demo cricket deliveries for live match testing.
5. Predictions currently use a baseline run-rate heuristic rather than a trained machine-learning model.
6. Commentary uses deterministic Python logic.
7. Gemini API provides AI-powered match insights and chat moderation.
8. Chat rate limiting currently uses in-memory state.

## 9. Deployment Architecture

- Frontend: Vercel
- Backend: Render
- Database: Neon PostgreSQL
- AI service: Google Gemini API

The frontend communicates with the deployed backend through HTTP APIs and WebSockets.

## 10. Future Improvements

- Validate performance with 50 or more simultaneous public WebSocket clients.
- Further improve WebSocket reconnection and replay reliability.
- Enhance prediction accuracy using additional match context.
- Support multi-innings cricket matches.
- Expand automated testing and monitoring.

---

**Project:** Krikbuzz Live  
**Repository:** https://github.com/ROHAN-MUGDAL18/krikbuzz-live  
**Live Application:** https://krikbuzz-live-tau-seven.vercel.app
