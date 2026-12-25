
from sqlalchemy import (
    Column,
    String,
    Integer,
    Boolean,
    DateTime,
    ForeignKey,
    UniqueConstraint
)
from datetime import datetime, timezone

from app.database import Base


class Match(Base):
    __tablename__ = "matches"

    id = Column(String, primary_key=True)

    team_a = Column(String, nullable=False)
    team_b = Column(String, nullable=False)

    total_runs = Column(Integer, default=0)
    wickets = Column(Integer, default=0)
    legal_balls = Column(Integer, default=0)

    status = Column(String, default="LIVE")
    winner_team = Column(String(100), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )


class Ball(Base):
    __tablename__ = "balls"

    __table_args__ = (
        UniqueConstraint(
            "match_id",
            "seq",
            name="uq_match_ball_sequence"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    match_id = Column(
        String,
        ForeignKey("matches.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    seq = Column(Integer, nullable=False)

    innings = Column(Integer, default=1)

    over_number = Column(Integer, nullable=False)
    ball_number = Column(Integer, nullable=False)

    batter_runs = Column(Integer, default=0)
    extras = Column(Integer, default=0)

    extra_type = Column(String, nullable=True)

    is_legal = Column(Boolean, default=True)
    is_wicket = Column(Boolean, default=False)

    wicket_type = Column(String, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    @property
    def total_runs(self):
        return self.batter_runs + self.extras
