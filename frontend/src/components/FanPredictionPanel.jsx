
import React, { useEffect, useState } from "react";
import { apiRequest } from "../services/api";
import { useAuth } from "../context/AuthContext";
import "./FanPredictionPanel.css";

function FanPredictionPanel({
  matchId,
  matchStatus,
  teamA = "Team A",
  teamB = "Team B"
}) {
  const { token, user } = useAuth();

  const [predictedScore, setPredictedScore] = useState("");
  const [predictedWinner, setPredictedWinner] = useState("");
  const [leaderboard, setLeaderboard] = useState([]);
  const [alreadyPredicted, setAlreadyPredicted] = useState(false);
  const [loading, setLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  async function loadLeaderboard() {
    try {
      setLoading(true);
      setError("");

      const data = await apiRequest(
        `/api/matches/${matchId}/leaderboard`
      );

      const entries = data.leaderboard || [];
      setLeaderboard(entries);

      const myPrediction = entries.find(
        (entry) => entry.user_id === user?.id
      );

      setAlreadyPredicted(Boolean(myPrediction));

    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    setAlreadyPredicted(false);
    setMessage("");
    setError("");
    setPredictedScore("");
    setPredictedWinner("");

    loadLeaderboard();
  }, [matchId, user?.id]);

  async function handleSubmit(event) {
    event.preventDefault();

    setMessage("");
    setError("");

    if (!token || !user) {
      setError("Please log in before submitting a prediction.");
      return;
    }

    const value = Number(predictedScore);

    if (!Number.isInteger(value) || value < 0 || value > 500) {
      setError("Enter a valid score between 0 and 500.");
      return;
    }

    if (![teamA, teamB].includes(predictedWinner)) {
      setError("Please select the winning team.");
      return;
    }

    try {
      setSubmitting(true);

      const data = await apiRequest(
        `/api/matches/${matchId}/fan-predictions`,
        "POST",
        {
          predicted_score: value,
          predicted_winner: predictedWinner
        },
        token
      );

      setMessage(
        data.message || "Prediction submitted successfully!"
      );

      setAlreadyPredicted(true);
      setPredictedScore("");
      setPredictedWinner("");

      await loadLeaderboard();

    } catch (err) {
      setError(err.message);
      await loadLeaderboard();
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <section className="fan-prediction-panel">

      <h3>🏏 Fan Match Prediction</h3>

      <p className="match-teams">
        {teamA} vs {teamB}
      </p>

      {!user ? (
        <p className="fan-info">
          Please log in to predict the match.
        </p>
      ) : alreadyPredicted ? (
        <p className="fan-success">
          You have already submitted your prediction for this match!
        </p>
      ) : matchStatus !== "LIVE" ? (
        <p className="fan-info">
          Predictions are closed for this match.
        </p>
      ) : (
        <form onSubmit={handleSubmit}>

          <label>Who will win?</label>

          <div className="team-selection">
            <button
              type="button"
              className={
                predictedWinner === teamA ? "team-option selected" : "team-option"
              }
              onClick={() => setPredictedWinner(teamA)}
            >
              {teamA}
            </button>

            <button
              type="button"
              className={
                predictedWinner === teamB ? "team-option selected" : "team-option"
              }
              onClick={() => setPredictedWinner(teamB)}
            >
              {teamB}
            </button>
          </div>

          <label htmlFor="predictedScore">
            Predict the final team score
          </label>

          <input
            id="predictedScore"
            type="number"
            min="0"
            max="500"
            step="1"
            placeholder="Enter your predicted score"
            value={predictedScore}
            onChange={(e) => setPredictedScore(e.target.value)}
            required
          />

          <button
            type="submit"
            disabled={submitting || !predictedWinner}
          >
            {submitting ? "Submitting..." : "Submit My Prediction"}
          </button>

        </form>
      )}

      {message && (
        <p className="fan-success">{message}</p>
      )}

      {error && (
        <p className="fan-error">{error}</p>
      )}

      <div className="leaderboard-section">

        <div className="leaderboard-heading">
          <h3>🏆 Fan Leaderboard</h3>

          <button
            type="button"
            onClick={loadLeaderboard}
            disabled={loading}
          >
            {loading ? "Loading..." : "Refresh"}
          </button>
        </div>

        {leaderboard.length === 0 ? (
          <p>No fan predictions yet. Be the first!</p>
        ) : (
          <div className="leaderboard-table">
            <table>
              <thead>
                <tr>
                  <th>Rank</th>
                  <th>Fan</th>
                  <th>Winner</th>
                  <th>Predicted Score</th>
                  <th>Points</th>
                </tr>
              </thead>

              <tbody>
                {leaderboard.map((entry) => (
                  <tr key={`${entry.rank}-${entry.username}`}>
                    <td>#{entry.rank}</td>
                    <td>{entry.username}</td>
                    <td>{entry.predicted_winner || "—"}</td>
                    <td>{entry.predicted_score}</td>
                    <td>{entry.points}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <p className="points-info">
        Score points: Exact score = 100 | Within 5 runs = 50 |
        Within 10 runs = 25.
      </p>

    </section>
  );
}

export default FanPredictionPanel;
