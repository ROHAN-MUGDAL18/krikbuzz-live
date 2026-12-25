
from app.database import SessionLocal
from app.match_models import Match


def create_demo_match():

    db = SessionLocal()

    try:
        match = db.get(Match, "demo")

        if match:
            print("Demo match already exists.")
            return

        match = Match(
            id="demo",
            team_a="India",
            team_b="Australia",
            total_runs=0,
            wickets=0,
            legal_balls=0,
            status="LIVE"
        )

        db.add(match)
        db.commit()

        print("Demo match created successfully!")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
