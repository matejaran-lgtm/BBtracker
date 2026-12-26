# BBtracker

Mobilna aplikacija za praćenje košarkaških rezultata uživo (MVP inspirisan Sofascore-om).

## Tech Stack
- **Backend:** FastAPI (Python)
- **Baza:** SQLite -> PostgreSQL
- **Mobilni klijent:** Flutter
- **Real-time:** WebSockets

## Roadmap
- [x] Inicijalna struktura repozitorijuma
- [ ] Mock FastAPI endpoint (`/api/matches`)
- [ ] Šema baze i API ugovori
- [ ] Flutter ekran za listu utakmica
- [ ] WebSocket live ažuriranje

## Pokretanje lokalno

### Backend
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install fastapi uvicorn sqlalchemy psycopg2-binary
uvicorn main:app --reload```

