import "./BallTimeline.css";
import React from "react";

function BallTimeline({ balls = [] }) {

  // Get the display label for each delivery
  const getBallLabel = (ball) => {
    if (ball.is_wicket) {
      return "W";
    }

    if (ball.extra_type === "wide") {
      return `${ball.extras}Wd`;
    }

    if (ball.extra_type === "no_ball") {
      return `${ball.batter_runs + ball.extras}Nb`;
    }

    if (ball.extras > 0) {
      return `${ball.extras}Ex`;
    }

    return String(ball.batter_runs);
  };

  // Assign a color based on the delivery result
  const getBallClass = (ball) => {
    if (ball.is_wicket) {
      return "ball-wicket";
    }

    if (ball.batter_runs === 6) {
      return "ball-six";
    }

    if (ball.batter_runs === 4) {
      return "ball-four";
    }

    if (ball.extras > 0) {
      return "ball-extra";
    }

    if (ball.batter_runs === 0) {
      return "ball-dot";
    }

    return "ball-normal";
  };

  if (!balls.length) {
    return (
      <div className="empty-timeline">
        Waiting for ball-by-ball updates...
      </div>
    );
  }

  return (
    <div className="ball-timeline">

      <div className="timeline-header">
        <h3>Recent Deliveries</h3>
        <span>{balls.length} deliveries</span>
      </div>

      <div className="balls-container">

        {balls.map((ball, index) => (
          <div
            key={ball.seq ?? index}
            className="ball-item"
            title={`Over ${ball.over_number}, Ball ${ball.ball_number}`}
          >

            <span className="ball-over">
              {ball.over_number}.{ball.ball_number}
            </span>

            <div
              className={`ball-circle ${getBallClass(ball)}`}
            >
              {getBallLabel(ball)}
            </div>

          </div>
        ))}

      </div>

    </div>
  );
}

export default BallTimeline;
