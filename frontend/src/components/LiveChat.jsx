
import React, { useEffect, useRef, useState } from "react";
import { apiRequest } from "../services/api";
import { useAuth } from "../context/AuthContext";
import "./LiveChat.css";

const API_URL =
  import.meta.env.VITE_API_URL || "http://localhost:8000";

const WS_URL = API_URL.replace(/^http/, "ws");

function LiveChat({ matchId }) {
  const { token, user } = useAuth();

  const [messages, setMessages] = useState([]);
  const [message, setMessage] = useState("");
  const [connected, setConnected] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const socketRef = useRef(null);
  const bottomRef = useRef(null);

  // Load previous messages and connect to chat.
  useEffect(() => {
    if (!token || !matchId) {
      setMessages([]);
      setConnected(false);
      return;
    }

    let cancelled = false;
    let socket;

    async function startChat() {
      setLoading(true);
      setError("");

      try {
        const data = await apiRequest(
          `/api/matches/${matchId}/chat`
        );

        if (cancelled) return;

        setMessages(data.messages || []);

        socket = new WebSocket(
          `${WS_URL}/api/matches/ws/chat/${matchId}?token=${encodeURIComponent(token)}`
        );

        socketRef.current = socket;

        socket.onopen = () => {
          if (!cancelled) {
            setConnected(true);
            setError("");
          }
        };

        socket.onmessage = (event) => {
          try {
            const data = JSON.parse(event.data);

            if (data.type === "chat_message" && data.message) {
              setMessages((previous) => {
                const exists = previous.some(
                  (item) => item.id === data.message.id
                );

                if (exists) return previous;

                return [...previous, data.message];
              });
            }

            if (data.type === "error") {
              setError(data.message);
            }
          } catch {
            setError("Unable to read chat message.");
          }
        };

        socket.onerror = () => {
          if (!cancelled) {
            setError("Chat connection error.");
          }
        };

        socket.onclose = () => {
          if (!cancelled) {
            setConnected(false);
          }
        };

      } catch (err) {
        if (!cancelled) {
          setError(err.message);
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    startChat();

    return () => {
      cancelled = true;

      if (socket) {
        socket.close();
      }

      socketRef.current = null;
      setConnected(false);
    };
  }, [matchId, token]);

  // Keep the newest message visible.
  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth"
    });
  }, [messages]);

  function sendMessage(event) {
    event.preventDefault();

    const text = message.trim();

    if (!text || !socketRef.current ||
        socketRef.current.readyState !== WebSocket.OPEN) {
      return;
    }

    if (text.length > 500) {
      setError("Message cannot exceed 500 characters.");
      return;
    }

    socketRef.current.send(
      JSON.stringify({ message: text })
    );

    setMessage("");
    setError("");
  }

  if (!user) {
    return (
      <section className="live-chat">
        <h3>💬 Live Match Chat</h3>
        <p>Please log in to join the conversation.</p>
      </section>
    );
  }

  return (
    <section className="live-chat">
      <div className="chat-header">
        <h3>💬 Live Match Chat</h3>

        <span className={connected ? "chat-online" : "chat-offline"}>
          ● {connected ? "Connected" : "Disconnected"}
        </span>
      </div>

      <div className="chat-messages">
        {loading && <p>Loading chat...</p>}

        {!loading && messages.length === 0 && (
          <p className="empty-chat">
            No messages yet. Start the conversation!
          </p>
        )}

        {messages.map((item) => (
          <div className="chat-message" key={item.id}>
            <div className="chat-message-header">
              <strong>{item.username}</strong>

              <span>
                {new Date(item.created_at).toLocaleTimeString()}
              </span>
            </div>

            <p>{item.message}</p>
          </div>
        ))}

        <div ref={bottomRef} />
      </div>

      {error && <p className="chat-error">{error}</p>}

      <form className="chat-form" onSubmit={sendMessage}>
        <input
          type="text"
          placeholder="Write a message..."
          value={message}
          onChange={(event) => setMessage(event.target.value)}
          maxLength={500}
          disabled={!connected}
        />

        <button
          type="submit"
          disabled={!connected || !message.trim()}
        >
          Send
        </button>
      </form>

      <p className="chat-note">
        Keep the conversation respectful. Messages may be moderated.
      </p>
    </section>
  );
}

export default LiveChat;
