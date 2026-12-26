
from app.database import SessionLocal
from app.match_models import Match


def create_demo_match():

    db = SessionLocal()

    try:
        match_id = "demo-live-6"
        match = db.get(Match, match_id)

        if match:
            print("Live demo match already exists.")
            return

        match = Match(
            id=match_id,
            team_a="India",
            team_b="Australia",
            total_runs=0,
            wickets=0,
            legal_balls=0,
            status="LIVE"
        )

        db.add(match)
        db.commit()

        print("Fresh live demo match created successfully!")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
