
import { useEffect, useRef, useState } from "react";

const API_URL =
  import.meta.env.VITE_API_URL || "http://localhost:8000";

const WS_URL =
  import.meta.env.VITE_WS_URL ||
  API_URL.replace(/^http/, "ws");

function useLiveMatch(matchId) {
  const [score, setScore] = useState(null);
  const [balls, setBalls] = useState([]);
  const [commentaries, setCommentaries] = useState([]);
  const [connected, setConnected] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  const lastSeqRef = useRef(0);
  const seenSeqRef = useRef(new Set());
  const seenCommentaryRef = useRef(new Set());

  const socketRef = useRef(null);
  const reconnectTimerRef = useRef(null);
  const stableTimerRef = useRef(null);
  const reconnectAttemptsRef = useRef(0);
  const stoppedRef = useRef(false);

  async function loadScore() {
    const response = await fetch(
      `${API_URL}/api/matches/${matchId}`
    );

    if (!response.ok) {
      throw new Error("Unable to load match score");
    }

    const data = await response.json();
    setScore(data);
  }

  async function loadBalls(since = 0) {
    const response = await fetch(
      `${API_URL}/api/matches/${matchId}/balls?since=${since}`
    );

    if (!response.ok) {
      throw new Error("Unable to load ball history");
    }

    const data = await response.json();

    const newBalls = Array.isArray(data)
      ? data
      : data.balls || [];

    addNewBalls(newBalls);
  }

  function addNewBalls(newBalls) {
    const uniqueBalls = [];

    for (const ball of newBalls) {
      if (!seenSeqRef.current.has(ball.seq)) {
        seenSeqRef.current.add(ball.seq);
        uniqueBalls.push(ball);

        if (ball.seq > lastSeqRef.current) {
          lastSeqRef.current = ball.seq;
        }
      }
    }

    if (uniqueBalls.length > 0) {
      setBalls((previousBalls) =>
        [...previousBalls, ...uniqueBalls].sort(
          (a, b) => a.seq - b.seq
        )
      );
    }
  }

  function addCommentary(message) {
  console.log("ADDING COMMENTARY:", message);

  if (!message.commentary || message.seq == null) {
    console.warn("Invalid commentary message:", message);
    return;
  }

  setCommentaries((previous) => {
    if (previous.some((item) => item.seq === message.seq)) {
      return previous;
    }

    const updated = [
      ...previous,
      {
        seq: message.seq,
        commentary: message.commentary
      }
    ];

    console.log("UPDATED COMMENTARIES:", updated);

    return updated;
  });
}

  function handleMessage(event) {
  try {
    const message = JSON.parse(event.data);

    console.log("WEBSOCKET EVENT RECEIVED:", message);

    if (message.type === "delivery") {
      const ball = message.ball;

      if (ball && !seenSeqRef.current.has(ball.seq)) {
        addNewBalls([ball]);
      }

      if (message.score) {
        setScore((previousScore) => ({
          ...(previousScore || {}),
          ...(message.team_a
            ? { team_a: message.team_a }
            : {}),
          ...(message.team_b
            ? { team_b: message.team_b }
            : {}),
          ...message.score
        }));
      }

      return;
    }

    if (message.type === "commentary") {
      console.log("AI COMMENTARY RECEIVED:", message.commentary);
      addCommentary(message);
      return;
    }

    console.warn("Unknown WebSocket event:", message.type);

  } catch (err) {
    console.error("Invalid WebSocket message:", err);
  }
}

  function connectWebSocket() {
    if (stoppedRef.current) return;

    const socket = new WebSocket(
      `${WS_URL}/ws/matches/${matchId}?since=${lastSeqRef.current}`
    );

    socketRef.current = socket;

    socket.onopen = () => {
      setConnected(true);
      setError("");

      clearTimeout(stableTimerRef.current);

      stableTimerRef.current = setTimeout(() => {
        reconnectAttemptsRef.current = 0;
      }, 10000);
    };

    socket.onmessage = handleMessage;

    socket.onerror = () => {
      setError("Live connection error");
    };

    socket.onclose = () => {
      setConnected(false);
      clearTimeout(stableTimerRef.current);

      if (stoppedRef.current) return;

      const delay = Math.min(
        1000 * 2 ** reconnectAttemptsRef.current,
        15000
      );

      reconnectAttemptsRef.current += 1;

      reconnectTimerRef.current = setTimeout(async () => {
        if (stoppedRef.current) return;

        try {
          await loadBalls(lastSeqRef.current);
          await loadScore();
          setError("");
        } catch (err) {
          setError("Unable to recover live match data");
        }

        if (!stoppedRef.current) {
          connectWebSocket();
        }
      }, delay);
    };
  }

  useEffect(() => {
    stoppedRef.current = false;

    lastSeqRef.current = 0;
    seenSeqRef.current = new Set();
    seenCommentaryRef.current = new Set();

    setScore(null);
    setBalls([]);
    setCommentaries([]);
    setConnected(false);
    setError("");
    setLoading(true);

    async function startLiveMatch() {
      try {
        await loadScore();
        await loadBalls(0);

        if (!stoppedRef.current) {
          connectWebSocket();
        }
      } catch (err) {
        setError(err.message);
      } finally {
        if (!stoppedRef.current) {
          setLoading(false);
        }
      }
    }

    startLiveMatch();

    return () => {
      stoppedRef.current = true;

      clearTimeout(reconnectTimerRef.current);
      clearTimeout(stableTimerRef.current);

      if (socketRef.current) {
        socketRef.current.close();
        socketRef.current = null;
      }
    };
  }, [matchId]);

  return {
    score,
    balls,
    commentaries,
    connected,
    error,
    loading
  };
}

export default useLiveMatch;
