from fastapi import FastAPI

app = FastAPI(title="BBtracker API")

@app.get("/api/matches")
def get_matches():
    return [
        {
            "id": 901,
            "competition": "EuroLeague",
            "status": "LIVE",
            "quarter": "Q3",
            "clock": "04:18",
            "home_team": {"name": "Crvena zvezda", "score": 61},
            "away_team": {"name": "Partizan", "score": 58},
        }
    ]