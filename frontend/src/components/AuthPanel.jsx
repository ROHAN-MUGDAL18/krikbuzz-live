
import React, { useState } from "react";
import { apiRequest } from "../services/api";
import { useAuth } from "../context/AuthContext";

function AuthPanel() {
  const { login, logout, user } = useAuth();

  const [mode, setMode] = useState("login");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setMessage("");
    setLoading(true);

    try {
      if (mode === "signup") {
        await apiRequest("/api/auth/signup", "POST", {
          name,
          email,
          password
        });

        setMessage("Account created! Please log in.");
        setMode("login");
        setPassword("");
      } else {
        const data = await apiRequest(
          "/api/auth/login",
          "POST",
          { email, password }
        );

        login(data);
        setPassword("");
        setMessage("Login successful!");
      }
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
    }
  }

  if (user) {
    return (
      <section className="auth-panel">
        <p>Welcome, <strong>{user.name}</strong>!</p>
        <button onClick={logout}>Logout</button>
      </section>
    );
  }

  return (
    <section className="auth-panel">
      <h2>{mode === "login" ? "Fan Login" : "Create Fan Account"}</h2>

      <form onSubmit={handleSubmit}>
        {mode === "signup" && (
          <input
            type="text"
            placeholder="Full name"
            value={name}
            onChange={(e) => setName(e.target.value)}
            minLength={2}
            maxLength={100}
            required
          />
        )}

        <input
          type="email"
          placeholder="Email address"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
        />

        <input
          type="password"
          placeholder="Password (minimum 8 characters)"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          minLength={mode === "signup" ? 8 : undefined}
          required
        />

        <button type="submit" disabled={loading}>
          {loading
            ? "Please wait..."
            : mode === "login"
            ? "Login"
            : "Create Account"}
        </button>
      </form>

      <p>{message}</p>

      <button
        type="button"
        className="auth-switch"
        onClick={() => {
          setMode(mode === "login" ? "signup" : "login");
          setMessage("");
        }}
      >
        {mode === "login"
          ? "New fan? Create an account"
          : "Already registered? Login"}
      </button>
    </section>
  );
}

export default AuthPanel;
