
import React, { useEffect, useState } from "react";
import "./LiveMatch.css";
import FanPredictionPanel from "../components/FanPredictionPanel";
import useLiveMatch from "../hooks/useLiveMatch";
import LiveScoreboard from "../components/LiveScoreboard";
import BallTimeline from "../components/BallTimeline";
import LiveChat from "../components/LiveChat";
import AskMatch from "../components/AskMatch";

const API_URL =
  import.meta.env.VITE_API_URL || "http://localhost:8000";

function LiveMatch({ matchId = "demo" }) {
  const {
  score,
  balls,
  commentaries,
  connected,
  error,
  loading
} = useLiveMatch(matchId);
  const [prediction, setPrediction] = useState(null);
  const [predictionLoading, setPredictionLoading] = useState(false);
  const [predictionError, setPredictionError] = useState("");

  // Fetch prediction whenever a new delivery arrives
  useEffect(() => {
    let cancelled = false;

    async function fetchPrediction() {
      try {
        setPredictionLoading(true);
        setPredictionError("");

        const response = await fetch(
          `${API_URL}/api/matches/${matchId}/prediction`
        );

        if (!response.ok) {
          throw new Error("Unable to load prediction");
        }

        const data = await response.json();

        if (!cancelled) {
          setPrediction(data);
        }
      } catch (err) {
        if (!cancelled) {
          setPredictionError(err.message);
        }
      } finally {
        if (!cancelled) {
          setPredictionLoading(false);
        }
      }
    }

    fetchPrediction();

    return () => {
      cancelled = true;
    };
  }, [matchId, balls.length, score?.status]);

  return (
    <div className="live-match">
  
      {loading && <p>Loading live match...</p>}

      {/* Match Header */}
      <div className="match-header">
        <div>
          <span
            className={`live-indicator ${
              score?.status === "COMPLETED"
                ? "completed"
                : "live"
            }`}
          >
            ● {score?.status || "LOADING"}
          </span>

          <h2>
            {score?.team_a || "Team A"} vs{" "}
            {score?.team_b || "Team B"}
          </h2>

          <p>India AI Open - Demo Match</p>
        </div>

        <div className="connection-status">
          <span className={connected ? "online" : "offline"}>
            ●
          </span>
          {connected ? "Connected" : "Disconnected"}
        </div>
      </div>

      {error && (
        <div className="error-message">{error}</div>
      )}

      {/* Live Scoreboard */}
      <LiveScoreboard score={score} />

      {/* Day 5: Prediction Card */}
      <section className="prediction-card">
        <h3>AI Score Prediction</h3>

        {predictionLoading && (
          <p>Calculating prediction...</p>
        )}

        {predictionError && (
          <p className="prediction-error">
            {predictionError}
          </p>
        )}

        {prediction && (
          <>
            <div className="predicted-score">
              {prediction.predicted_final_score}
            </div>

            <p className="prediction-label">
              Predicted Final Score
            </p>

            <div className="prediction-stats">
              <div>
                <span>Current Run Rate</span>
                <strong>
                  {prediction.current_run_rate}
                </strong>
              </div>

              <div>
                <span>Projected Run Rate</span>
                <strong>
                  {prediction.projected_run_rate}
                </strong>
              </div>

              <div>
                <span>Remaining Overs</span>
                <strong>
                  {prediction.remaining_overs}
                </strong>
              </div>

              <div>
                <span>Confidence</span>
                <strong>
                  {prediction.confidence}%
                </strong>
              </div>
            </div>

            <div className="confidence-track">
              <div
                className="confidence-fill"
                style={{
                  width: `${Math.min(
                    100,
                    Math.max(0, prediction.confidence)
                  )}%`
                }}
              />
            </div>

            <p className="model-name">
              Model: {prediction.model}
            </p>
          </>
        )}
      </section>

      {/* Ball Timeline */}
      <section className="timeline-section">
        <h3>Ball-by-Ball Commentary</h3>
        <BallTimeline balls={balls} />
        <div className="ai-commentary">
  <h3>🤖 AI Match Commentary</h3>

  {commentaries.length === 0 ? (
    <p>Waiting for AI commentary...</p>
  ) : (
    commentaries.map((item) => (
      <div key={item.seq} className="commentary-item">
        <span>Ball {item.seq}</span>
        <p>{item.commentary}</p>
      </div>
    ))
  )}
</div>
      </section>

      {/* Match Information */}
      <section className="match-info">
        <h3>Match Information</h3>

        <p>Match ID: {matchId}</p>

        <p>
          Live updates:{" "}
          {connected ? "Active" : "Waiting for connection"}
        </p>
      </section>
      <FanPredictionPanel
        matchId={matchId}
        matchStatus={score?.status}
        teamA={score?.team_a}
        teamB={score?.team_b}
      />
      <AskMatch matchId={matchId} />
      <LiveChat matchId={matchId} />

    </div>
  );
}

export default LiveMatch;

