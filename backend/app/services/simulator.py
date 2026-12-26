
import asyncio

from sqlalchemy import select, func

from app.database import SessionLocal
from app.match_models import Match, Ball
from app.services.websocket_manager import manager
from app.services.commentary_service import generate_ball_commentary


# ==========================================
# CRICKET MATCH CONFIGURATION
# ==========================================

MAX_OVERS = 20
MAX_LEGAL_BALLS = MAX_OVERS * 6
MAX_WICKETS = 10

MATCH_ID = "demo-live-6"


# ==========================================
# DEMO DELIVERY OUTCOMES
# ==========================================

OUTCOMES = [
    {
        "batter_runs": 0,
        "extras": 0,
        "extra_type": None,
        "is_legal": True,
        "is_wicket": False
    },
    {
        "batter_runs": 1,
        "extras": 0,
        "extra_type": None,
        "is_legal": True,
        "is_wicket": False
    },
    {
        "batter_runs": 4,
        "extras": 0,
        "extra_type": None,
        "is_legal": True,
        "is_wicket": False
    },
    {
        "batter_runs": 2,
        "extras": 0,
        "extra_type": None,
        "is_legal": True,
        "is_wicket": False
    },
    {
        "batter_runs": 0,
        "extras": 0,
        "extra_type": None,
        "is_legal": True,
        "is_wicket": False
    },
    {
        "batter_runs": 0,
        "extras": 1,
        "extra_type": "wide",
        "is_legal": False,
        "is_wicket": False
    },
    {
        "batter_runs": 6,
        "extras": 0,
        "extra_type": None,
        "is_legal": True,
        "is_wicket": False
    },
    {
        "batter_runs": 0,
        "extras": 0,
        "extra_type": None,
        "is_legal": True,
        "is_wicket": True
    },
    {
        "batter_runs": 0,
        "extras": 1,
        "extra_type": "no_ball",
        "is_legal": False,
        "is_wicket": False
    }
]


# ==========================================
# SIMULATE ONE DELIVERY
# ==========================================

def simulate_one_ball():

    db = SessionLocal()

    try:
        match = db.execute(
            select(Match)
            .where(Match.id == MATCH_ID)
            .with_for_update()
             ).scalar_one_or_none()

        if not match or match.status != "LIVE":
            return None

        # Check innings limits
        if (
            match.legal_balls >= MAX_LEGAL_BALLS
            or match.wickets >= MAX_WICKETS
        ):
            match.status = "COMPLETED"
            db.commit()
            return None

        # Generate unique delivery sequence
        last_seq = db.scalar(
            select(func.max(Ball.seq)).where(
                Ball.match_id == MATCH_ID
            )
        ) or 0

        seq = last_seq + 1

        # Select demo delivery
        outcome = OUTCOMES[(seq - 1) % len(OUTCOMES)]

        # Calculate over and ball number
        over_number = match.legal_balls // 6
        ball_number = (match.legal_balls % 6) + 1

        # Create delivery record
        ball = Ball(
            match_id=MATCH_ID,
            seq=seq,
            innings=1,
            over_number=over_number,
            ball_number=ball_number,
            **outcome
        )

        db.add(ball)

        # Update match score
        match.total_runs += (
            outcome["batter_runs"] + outcome["extras"]
        )

        if outcome["is_wicket"]:
            match.wickets += 1

        if outcome["is_legal"]:
            match.legal_balls += 1

        # Flush so the delivery is included in extras calculation
        db.flush()

        # Calculate total extras
        current_extras = db.scalar(
            select(
                func.coalesce(func.sum(Ball.extras), 0)
            ).where(
                Ball.match_id == MATCH_ID
            )
        ) or 0

        # Check if innings is completed
        if (
            match.legal_balls >= MAX_LEGAL_BALLS
            or match.wickets >= MAX_WICKETS
        ):
            match.status = "COMPLETED"

        # Save delivery and score together
        db.commit()

        # Prepare delivery event
        ball_data = {
            "seq": seq,
            "over_number": over_number,
            "ball_number": ball_number,
            "batter_runs": outcome["batter_runs"],
            "extras": outcome["extras"],
            "extra_type": outcome["extra_type"],
            "is_legal": outcome["is_legal"],
            "is_wicket": outcome["is_wicket"],
            "wicket_type": None,
            "total_runs": (
                outcome["batter_runs"] + outcome["extras"]
            )
        }

        # Calculate overs
        overs = (
            f"{match.legal_balls // 6}."
            f"{match.legal_balls % 6}"
        )

        # Calculate run rate
        run_rate = (
            round(
                match.total_runs / (match.legal_balls / 6),
                2
            )
            if match.legal_balls > 0
            else 0
        )

        # Return complete event for frontend and AI
        return {
            "type": "delivery",
            "match_id": MATCH_ID,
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


# ==========================================
# RUN DEMO SIMULATOR
# ==========================================

async def run_demo_simulator():

    print("Krikbuzz demo simulator started!")

    while True:

        try:
            # Run database operation outside event loop
            result = await asyncio.to_thread(
                simulate_one_ball
            )

            if result is None:
                print(
                    "Simulator stopped: match is missing "
                    "or is no longer LIVE."
                )
                break

            print("New delivery:", result)

            # STEP 1: Broadcast live score immediately
            await manager.broadcast(
                MATCH_ID,
                result
            )

            # STEP 2: Generate Gemini commentary separately
            try:
                commentary_text = await asyncio.to_thread(
                    generate_ball_commentary,
                    result["team_a"],
                    result["team_b"],
                    result["ball"],
                    result["score"]
                )

                # STEP 3: Prepare commentary event
                commentary_event = {
                    "type": "commentary",
                    "match_id": MATCH_ID,
                    "seq": result["seq"],
                    "commentary": commentary_text
                }

                # STEP 4: Broadcast AI commentary
                await manager.broadcast(
                    MATCH_ID,
                    commentary_event
                )

                print("AI Commentary:", commentary_text)

            except Exception as ai_error:
                # AI failure must not stop live scoring
                print(
                    "AI commentary error:",
                    ai_error
                )

            # STEP 5: Stop after innings completion
            if result["score"]["status"] == "COMPLETED":
                print("Demo innings completed!")
                break

        except Exception as error:
            print("Simulator error:", error)
            break

        # Wait before next delivery
        await asyncio.sleep(3)
