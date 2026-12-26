from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session, joinedload

from database import Base, engine, get_db
from models import Match

Base.metadata.create_all(bind=engine)

app = FastAPI(title="BBtracker API")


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
    return [
        {
            "id": m.id,
            "competition": m.competition,
            "status": m.status,
            "quarter": m.quarter,
            "clock": m.clock,
            "home_team": {"name": m.home_team.name, "score": m.home_score},
            "away_team": {"name": m.away_team.name, "score": m.away_score},
        }
        for m in matches
    ]
