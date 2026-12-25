
import { useEffect, useState, useCallback } from "react";
import { apiRequest } from "../services/api";
import { useAuth } from "../context/AuthContext";
import "./AdminDashboard.css";

export default function AdminDashboard() {
  const { token, user } = useAuth();

  const [stats, setStats] = useState(null);
  const [users, setUsers] = useState([]);
  const [matches, setMatches] = useState([]);
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const isAdmin =
    user?.role === "ADMIN" || user?.role === "admin";

  const loadDashboard = useCallback(async () => {
    if (!token || !isAdmin) {
      setLoading(false);
      return;
    }

    try {
      setLoading(true);
      setError("");

      const [statsData, usersData, matchesData, chatData] =
        await Promise.all([
          apiRequest("/api/admin/stats", "GET", null, token),
          apiRequest("/api/admin/users", "GET", null, token),
          apiRequest("/api/admin/matches", "GET", null, token),
          apiRequest("/api/admin/chat", "GET", null, token)
        ]);

      setStats(statsData);
      setUsers(usersData.users || []);
      setMatches(matchesData.matches || []);
      setMessages(chatData.messages || []);
    } catch (err) {
      setError(err.message || "Unable to load admin dashboard.");
    } finally {
      setLoading(false);
    }
  }, [token, isAdmin]);

  async function deleteMessage(messageId) {
    const confirmed = window.confirm(
      "Are you sure you want to delete this chat message?"
    );

    if (!confirmed) return;

    try {
      // Existing backend endpoint in chat.py:
      await apiRequest(
        `/api/matches/chat/messages/${messageId}`,
        "DELETE",
        null,
        token
      );

      setMessages(previous =>
        previous.map(message =>
          message.id === messageId
            ? { ...message, is_deleted: true }
            : message
        )
      );
    } catch (err) {
      window.alert(err.message || "Unable to delete message.");
    }
  }

  useEffect(() => {
    loadDashboard();
  }, [loadDashboard]);

  if (!token || !user) {
    return (
      <div className="admin-error">
        <h3>Login Required</h3>
        <p>Please log in with your administrator account.</p>
      </div>
    );
  }

  if (!isAdmin) {
    return (
      <div className="admin-error">
        <h3>Access Denied</h3>
        <p>This dashboard is only available to administrators.</p>
      </div>
    );
  }

  if (loading) {
    return <p className="admin-loading">Loading Admin Dashboard...</p>;
  }

  if (error) {
    return (
      <div className="admin-error">
        <h3>Admin Dashboard Error</h3>
        <p>{error}</p>
        <button onClick={loadDashboard}>Retry</button>
      </div>
    );
  }

  return (
    <main className="admin-dashboard">
      <header className="admin-header">
        <div>
          <h1>Admin Dashboard</h1>
          <p>Krikbuzz Live Management Panel</p>
        </div>

        <button onClick={loadDashboard}>Refresh</button>
      </header>

      <section className="admin-stats">
        <div className="admin-stat-card">
          <span>Total Users</span>
          <strong>{stats?.total_users ?? 0}</strong>
        </div>

        <div className="admin-stat-card">
          <span>Total Matches</span>
          <strong>{stats?.total_matches ?? 0}</strong>
        </div>

        <div className="admin-stat-card">
          <span>Total Chat Messages</span>
          <strong>{stats?.total_messages ?? 0}</strong>
        </div>
      </section>

      <section className="admin-section">
        <h2>Registered Users</h2>

        <div className="admin-table-wrapper">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Name</th>
                <th>Email</th>
                <th>Role</th>
              </tr>
            </thead>

            <tbody>
              {users.map(item => (
                <tr key={item.id}>
                  <td>{item.id}</td>
                  <td>{item.name}</td>
                  <td>{item.email}</td>
                  <td>{item.role}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="admin-section">
        <h2>Match Management</h2>

        <div className="admin-table-wrapper">
          <table>
            <thead>
              <tr>
                <th>Match ID</th>
                <th>Teams</th>
                <th>Score</th>
                <th>Overs</th>
                <th>Status</th>
              </tr>
            </thead>

            <tbody>
              {matches.map(match => (
                <tr key={match.id}>
                  <td>{match.id}</td>
                  <td>{match.team_a} vs {match.team_b}</td>
                  <td>{match.total_runs}/{match.wickets}</td>
                  <td>
                    {Math.floor(match.legal_balls / 6)}.
                    {match.legal_balls % 6}
                  </td>
                  <td>{match.status}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="admin-section">
        <h2>Chat Moderation</h2>

        <div className="admin-chat-list">
          {messages.map(message => (
            <article className="admin-chat-item" key={message.id}>
              <div>
                <strong>{message.username}</strong>
                <p>{message.message}</p>
                <small>
                  Match: {message.match_id} | Message ID: {message.id}
                </small>
              </div>

              {message.is_deleted ? (
                <span className="deleted-label">Deleted</span>
              ) : (
                <button
                  className="delete-message-button"
                  onClick={() => deleteMessage(message.id)}
                >
                  Delete
                </button>
              )}
            </article>
          ))}
        </div>
      </section>
    </main>
  );
}
