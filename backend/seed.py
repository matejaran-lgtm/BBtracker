from database import Base, SessionLocal, engine
from models import Match, Player, Team

Base.metadata.create_all(bind=engine)

db = SessionLocal()
try:
    zvezda = db.query(Team).filter_by(name="Crvena zvezda").first()
    if not zvezda:
        zvezda = Team(name="Crvena zvezda", short_name="CZV")
        partizan = Team(name="Partizan", short_name="PAR")
        db.add_all([zvezda, partizan])
        db.flush()

        db.add_all([
            Player(team_id=zvezda.id, name="Test Player CZ", number=4, position="PG"),
            Player(team_id=partizan.id, name="Test Player PAR", number=10, position="SG"),
        ])
        db.add(
            Match(
                id=901,
                competition="EuroLeague",
                status="LIVE",
                quarter="Q3",
                clock="04:18",
                home_team_id=zvezda.id,
                away_team_id=partizan.id,
                home_score=61,
                away_score=58,
            )
        )
        db.commit()
finally:
    db.close()
