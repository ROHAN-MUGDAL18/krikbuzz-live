# Krikbuzz Live — System Architecture

## 1. Architecture Overview

Krikbuzz Live follows a frontend-backend architecture.

- React provides the user interface.
- FastAPI handles APIs, authentication and business logic.
- PostgreSQL stores users, matches, balls, predictions and chat data.
- WebSockets deliver live match updates to connected users.
- Google Gemini API powers Ask Match and AI chat moderation.

## 2. Data Flow

1. The cricket simulator generates a delivery.
2. The backend calculates runs, wickets and extras.
3. Match and ball information is saved in PostgreSQL.
4. The backend broadcasts the update through WebSockets.
5. Connected React clients receive and display the update.

## 3. Main Components

| Component | Responsibility |
|---|---|
| React frontend | User interface and live score display |
| FastAPI backend | REST APIs and application logic |
| Simulator | Generates cricket deliveries |
| PostgreSQL | Persistent application data |
| WebSockets | Real-time match and chat communication |
| Gemini API | AI match insights and moderation |
| Vercel | Frontend hosting |
| Render | Backend hosting |

## 4. Main Data Models

- User: account and role information.
- Match: teams, score, wickets, legal balls and match status.
- Ball: delivery sequence, batter runs, extras and wicket information.
- Prediction: user predictions and scoring.
- Chat message: fan messages and moderation information.

## 5. Engineering Decisions and Trade-offs

- PostgreSQL provides persistent match and user data.
- WebSockets avoid relying only on repeated HTTP polling for live updates.
- The simulator generates demo match deliveries.
- Prediction logic currently uses a baseline run-rate heuristic.
- Commentary generation uses deterministic Python rules.
- Gemini is used for AI-powered match question answering and chat moderation.
- Chat rate limiting currently uses in-memory state.

## 6. Future Improvements

- Test 50 or more simultaneous public WebSocket clients.
- Improve reconnect and replay reliability.
- Enhance prediction accuracy using richer match context.
- Add multi-innings match support.
- Improve automated testing and monitoring.
