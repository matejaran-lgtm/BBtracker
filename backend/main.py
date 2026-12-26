from typing import Optional
from fastapi import Depends, FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session, joinedload

from database import Base, engine, get_db
from models import Match

Base.metadata.create_all(bind=engine)

app = FastAPI(title="BBtracker API")


class ConnectionManager:
    def __init__(self) -> None:
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, payload: dict) -> None:
        stale: list[WebSocket] = []
        for connection in self.active_connections:
            try:
                await connection.send_json(payload)
            except Exception:
                stale.append(connection)
        for connection in stale:
            self.disconnect(connection)


manager = ConnectionManager()


class ScoreUpdate(BaseModel):
    home_score: int = Field(..., ge=0)
    away_score: int = Field(..., ge=0)
    status: Optional[str] = Field(default=None, pattern="^(SCHEDULED|LIVE|FT)$")
    quarter: Optional[str] = None
    clock: Optional[str] = None


def serialize_match(match: Match) -> dict:
    return {
        "id": match.id,
        "competition": match.competition,
        "status": match.status,
        "quarter": match.quarter,
        "clock": match.clock,
        "home_team": {"name": match.home_team.name, "score": match.home_score},
        "away_team": {"name": match.away_team.name, "score": match.away_score},
    }


def get_match_or_404(db: Session, match_id: int) -> Match:
    match = (
        db.query(Match)
        .options(
            joinedload(Match.home_team),
            joinedload(Match.away_team),
        )
        .filter(Match.id == match_id)
        .first()
    )
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
    return match


@app.get("/api/matches")
def get_matches(db: Session = Depends(get_db)):
    matches = (
        db.query(Match)
        .options(
            joinedload(Match.home_team),
            joinedload(Match.away_team),
        )
        .all()
    )
    return [serialize_match(m) for m in matches]


@app.get("/api/matches/{match_id}")
def get_match(match_id: int, db: Session = Depends(get_db)):
    match = get_match_or_404(db, match_id)
    return serialize_match(match)


@app.patch("/api/matches/{match_id}/score")
async def update_match_score(
    match_id: int,
    payload: ScoreUpdate,
    db: Session = Depends(get_db),
):
    match = get_match_or_404(db, match_id)
    match.home_score = payload.home_score
    match.away_score = payload.away_score

    if payload.status is not None:
        match.status = payload.status
    if payload.quarter is not None:
        match.quarter = payload.quarter
    if payload.clock is not None:
        match.clock = payload.clock

    db.commit()
    db.refresh(match)

    data = serialize_match(match)
    await manager.broadcast({"event": "match_updated", "match": data})
    return data


@app.websocket("/ws/matches")
async def websocket_matches(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
