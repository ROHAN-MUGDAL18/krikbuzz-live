
import asyncio

from sqlalchemy import select, func, text

from app.database import engine, SessionLocal
from app.match_models import Match, Ball
from app.services.websocket_manager import manager
from app.services.commentary_service import generate_ball_commentary
from app.services.demo_match import create_demo_match


MAX_OVERS = 20
MAX_LEGAL_BALLS = MAX_OVERS * 6
MAX_WICKETS = 10

SIMULATOR_LOCK_ID = 72819461

OUTCOMES = [
    {"batter_runs": 0, "extras": 0, "extra_type": None, "is_legal": True, "is_wicket": False},
    {"batter_runs": 1, "extras": 0, "extra_type": None, "is_legal": True, "is_wicket": False},
    {"batter_runs": 4, "extras": 0, "extra_type": None, "is_legal": True, "is_wicket": False},
    {"batter_runs": 2, "extras": 0, "extra_type": None, "is_legal": True, "is_wicket": False},
    {"batter_runs": 0, "extras": 0, "extra_type": None, "is_legal": True, "is_wicket": False},
    {"batter_runs": 0, "extras": 1, "extra_type": "wide", "is_legal": False, "is_wicket": False},
    {"batter_runs": 6, "extras": 0, "extra_type": None, "is_legal": True, "is_wicket": False},
    {"batter_runs": 0, "extras": 0, "extra_type": None, "is_legal": True, "is_wicket": True},
    {"batter_runs": 0, "extras": 1, "extra_type": "no_ball", "is_legal": False, "is_wicket": False}
]


def simulate_one_ball(match_id):
    db = SessionLocal()

    try:
        match = db.execute(
            select(Match)
            .where(Match.id == match_id)
            .with_for_update()
        ).scalar_one_or_none()

        if not match or match.status != "LIVE":
            return None

        if (
            match.legal_balls >= MAX_LEGAL_BALLS
            or match.wickets >= MAX_WICKETS
        ):
            match.status = "COMPLETED"
            db.commit()
            return None

        last_seq = db.scalar(
            select(func.max(Ball.seq)).where(
                Ball.match_id == match_id
            )
        ) or 0

        seq = last_seq + 1
        outcome = OUTCOMES[(seq - 1) % len(OUTCOMES)]

        over_number = match.legal_balls // 6
        ball_number = (match.legal_balls % 6) + 1

        ball = Ball(
            match_id=match_id,
            seq=seq,
            innings=1,
            over_number=over_number,
            ball_number=ball_number,
            **outcome
        )

        db.add(ball)

        match.total_runs += (
            outcome["batter_runs"] + outcome["extras"]
        )

        if outcome["is_wicket"]:
            match.wickets += 1

        if outcome["is_legal"]:
            match.legal_balls += 1

        db.flush()

        current_extras = db.scalar(
            select(func.coalesce(func.sum(Ball.extras), 0)).where(
                Ball.match_id == match_id
            )
        ) or 0

        if (
            match.legal_balls >= MAX_LEGAL_BALLS
            or match.wickets >= MAX_WICKETS
        ):
            match.status = "COMPLETED"

        db.commit()

        overs = (
            f"{match.legal_balls // 6}."
            f"{match.legal_balls % 6}"
        )

        run_rate = (
            round(match.total_runs / (match.legal_balls / 6), 2)
            if match.legal_balls > 0 else 0
        )

        ball_data = {
            "seq": seq,
            "over_number": over_number,
            "ball_number": ball_number,
            "display_over": overs,
            "batter_runs": outcome["batter_runs"],
            "extras": outcome["extras"],
            "extra_type": outcome["extra_type"],
            "is_legal": outcome["is_legal"],
            "is_wicket": outcome["is_wicket"],
            "wicket_type": None,
            "total_runs": outcome["batter_runs"] + outcome["extras"]
        }

        return {
            "type": "delivery",
            "match_id": match_id,
            "seq": seq,
            "team_a": match.team_a,
            "team_b": match.team_b,
            "ball": ball_data,
            "score": {
                "total_runs": match.total_runs,
                "wickets": match.wickets,
                "legal_balls": match.legal_balls,
                "overs": overs,
                "run_rate": run_rate,
                "extras": current_extras,
                "status": match.status
            }
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


async def run_demo_simulator(match_id):
    print("Simulator started for:", match_id)

    while True:
        result = await asyncio.to_thread(
            simulate_one_ball,
            match_id
        )

        if result is None:
            print("Simulator stopped for:", match_id)
            break

        print("New delivery:", result)

        await manager.broadcast(match_id, result)

        try:
            commentary_text = await asyncio.to_thread(
                generate_ball_commentary,
                result["team_a"],
                result["team_b"],
                result["ball"],
                result["score"]
            )

            commentary_event = {
                "type": "commentary",
                "match_id": match_id,
                "seq": result["seq"],
                "commentary": commentary_text
            }

            await manager.broadcast(match_id, commentary_event)
            print("AI Commentary:", commentary_text)

        except Exception as ai_error:
            print("AI commentary error:", ai_error)

        if result["score"]["status"] == "COMPLETED":
            print("Match completed:", match_id)
            break

        await asyncio.sleep(3)


def acquire_simulator_lock():
    connection = engine.connect().execution_options(
        isolation_level="AUTOCOMMIT"
    )

    try:
        acquired = connection.execute(
            text("SELECT pg_try_advisory_lock(:lock_id)"),
            {"lock_id": SIMULATOR_LOCK_ID}
        ).scalar()

        if not acquired:
            connection.close()
            return None

        return connection

    except Exception:
        connection.close()
        raise


def release_simulator_lock(connection):
    if connection is None:
        return

    try:
        connection.execute(
            text("SELECT pg_advisory_unlock(:lock_id)"),
            {"lock_id": SIMULATOR_LOCK_ID}
        )
    finally:
        connection.close()


async def run_continuous_demo_simulator():
    lock_connection = acquire_simulator_lock()

    if lock_connection is None:
        print("Another instance is already running the simulator.")
        return

    print("Continuous Krikbuzz simulator started!")

    try:
        while True:
            match_id = await asyncio.to_thread(create_demo_match)

            if not match_id:
                await asyncio.sleep(5)
                continue

            await run_demo_simulator(match_id)

            print("Preparing the next live match...")
            await asyncio.sleep(5)

    finally:
        release_simulator_lock(lock_connection)
        print("Simulator advisory lock released.")
