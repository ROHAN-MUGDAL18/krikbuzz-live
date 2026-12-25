
import React from "react";
import "./LiveScoreboard.css";

function LiveScoreboard({ score }) {

  // Handle empty score data
  if (!score) {
    return (
      <div className="score-loading">
        Waiting for live match data...
      </div>
    );
  }

  const {
    team_a = "India",
    team_b = "Australia",
    total_runs = score.runs ?? 0,
    wickets = score.wickets ?? 0,
    overs = score.overs ?? "0.0",
    run_rate = score.run_rate ?? 0,
    extras = score?.extras ?? 0,
    status = score?.status || "UNKNOWN",
  } = score;

  return (
    <section className="live-scoreboard">

      {/* Match status */}
      <div className="scoreboard-header">
        <div>
          <span className="match-label">
            INDIA AI OPEN
          </span>

          <h2>{team_a} vs {team_b}</h2>
        </div>

        <span className="match-status">
          ● {status}
        </span>
      </div>

      {/* Main score */}
      <div className="main-score">

        <div className="team-name">
          {team_a}
        </div>

        <div className="score-number">
          {total_runs}/{wickets}
        </div>

        <div className="overs">
          Overs: {overs}
        </div>

      </div>

      {/* Statistics */}
      <div className="score-statistics">

        <div className="stat-card">
          <span>Run Rate</span>
          <strong>{Number(run_rate).toFixed(2)}</strong>
        </div>

        <div className="stat-card">
          <span>Extras</span>
          <strong>{extras}</strong>
        </div>

        <div className="stat-card">
          <span>Wickets</span>
          <strong>{wickets}</strong>
        </div>

      </div>

      <div className="scoreboard-footer">
        <span> Match ID: {score.id || "Unknown"}</span>
        <span>Live Score Updates</span>
      </div>

    </section>
  );
}

export default LiveScoreboard;
