
from uuid import uuid4

from sqlalchemy import select

from app.database import SessionLocal
from app.match_models import Match


def create_demo_match():
    db = SessionLocal()

    try:
        # Resume an existing live match instead of creating duplicates.
        live_match = db.execute(
            select(Match)
            .where(Match.status == "LIVE")
            .order_by(Match.created_at.desc())
        ).scalars().first()

        if live_match:
            print("Resuming live match:", live_match.id)
            return live_match.id

        match_id = f"demo-live-{uuid4().hex[:10]}"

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

        print("New live match created:", match_id)
        return match_id

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
