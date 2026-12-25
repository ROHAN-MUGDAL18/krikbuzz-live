
import React, { useEffect, useState } from "react";
import { apiRequest } from "../services/api";

function MatchList({ onSelectMatch }) {
  const [matches, setMatches] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadMatches() {
    try {
      setLoading(true);
      setError("");

      const data = await apiRequest("/api/matches");

      const matchList = Array.isArray(data)
        ? data
        : data.matches || [];

      setMatches(matchList);
    } catch (err) {
      setError(err.message || "Unable to load matches");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadMatches();
  }, []);

  if (loading) {
    return <p>Loading matches...</p>;
  }

  if (error) {
    return (
      <section className="match-list">
        <p className="error-message">{error}</p>
        <button onClick={loadMatches}>
          Try Again
        </button>
      </section>
    );
  }

  if (matches.length === 0) {
    return (
      <section className="match-list">
        <h2>No matches available</h2>
        <button onClick={loadMatches}>
          Refresh
        </button>
      </section>
    );
  }

  return (
    <section className="match-list">
      <h2>Available Matches</h2>

      <div className="matches-grid">
        {matches.map((match) => (
          <article className="match-card" key={match.id}>
            <span className="match-status">
              {match.status || "UPCOMING"}
            </span>

            <h3>
              {match.team_a} vs {match.team_b}
            </h3>

            <p>
              Match ID: {match.id}
            </p>

            <p>
              Score: {match.total_runs ?? 0}/
              {match.wickets ?? 0}
            </p>

            <button
              onClick={() => onSelectMatch(match)}
            >
              View Match
            </button>
          </article>
        ))}
      </div>
    </section>
  );
}

export default MatchList;
