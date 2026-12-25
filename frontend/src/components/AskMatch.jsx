
import { useState } from "react";
import { apiRequest } from "../services/api";

export default function AskMatch({ matchId = "demo" }) {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleAsk(e) {
    e.preventDefault();

    if (!question.trim()) return;

    setLoading(true);
    setError("");
    setAnswer("");

    try {
      const data = await apiRequest(
        `/api/matches/${matchId}/ask`,
        "POST",
        { question: question.trim() }
      );

      setAnswer(data.answer);
    } catch (err) {
      setError(err.message || "Unable to get an answer.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="ask-match">
      <h3>🤖 Ask Match AI</h3>
      <p>Ask anything about the current match.</p>

      <form onSubmit={handleAsk}>
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="What is the current score?"
          maxLength={500}
        />

        <button
          type="submit"
          disabled={loading || !question.trim()}
        >
          {loading ? "Thinking..." : "Ask AI"}
        </button>
      </form>

      {error && (
        <p className="ask-error">{error}</p>
      )}

      {answer && (
        <div className="ask-answer">
          <strong>AI Answer</strong>
          <p>{answer}</p>
        </div>
      )}
    </section>
  );
}
