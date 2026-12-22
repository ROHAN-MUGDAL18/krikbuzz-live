
import { useState } from "react";
import { apiRequest } from "./api";
import "./App.css";

function App() {
  const [mode, setMode] = useState("signup");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [token, setToken] = useState(
    localStorage.getItem("token")
  );
  const [user, setUser] = useState(null);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setMessage("");
    setLoading(true);

    try {
      if (mode === "signup") {
        await apiRequest(
          "/api/auth/signup",
          "POST",
          { name, email, password }
        );

        setMessage("Registration successful! Please log in.");
        setMode("login");
      } else {
        const result = await apiRequest(
          "/api/auth/login",
          "POST",
          { email, password }
        );

        localStorage.setItem("token", result.token);
        setToken(result.token);
        setUser(result.user);
        setMessage("Login successful!");
      }
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
    }
  }

  async function loadProfile() {
    try {
      const profile = await apiRequest(
        "/api/me",
        "GET",
        null,
        token
      );

      setUser(profile);
      setMessage("Profile loaded successfully.");
    } catch (error) {
      setMessage(error.message);
    }
  }

  function logout() {
    localStorage.removeItem("token");
    setToken(null);
    setUser(null);
    setMessage("Logged out successfully.");
  }

  return (
    <main className="page">
      <section className="auth-card">
        <h1>🏏 Krikbuzz Live</h1>
        <p className="subtitle">
          Your live cricket experience starts here.
        </p>

        {token ? (
          <>
            <h2>Welcome back!</h2>
            <p>You are authenticated.</p>

            <button onClick={loadProfile}>
              Load my profile
            </button>

            {user && (
              <div className="profile">
                <p>Name: {user.name}</p>
                <p>Email: {user.email}</p>
                <p>Role: {user.role}</p>
              </div>
            )}

            <button className="secondary" onClick={logout}>
              Logout
            </button>
          </>
        ) : (
          <>
            <h2>
              {mode === "signup" ? "Create Account" : "Login"}
            </h2>

            <form onSubmit={handleSubmit}>
              {mode === "signup" && (
                <input
                  placeholder="Your name"
                  value={name}
                  onChange={e => setName(e.target.value)}
                  required
                  minLength={2}
                />
              )}

              <input
                type="email"
                placeholder="Email address"
                value={email}
                onChange={e => setEmail(e.target.value)}
                required
              />

              <input
                type="password"
                placeholder="Password (minimum 8 characters)"
                value={password}
                onChange={e => setPassword(e.target.value)}
                required
                minLength={mode === "signup" ? 8 : 1}
              />

              <button disabled={loading}>
                {loading
                  ? "Please wait..."
                  : mode === "signup"
                    ? "Create Account"
                    : "Login"}
              </button>
            </form>

            <button
              className="secondary"
              onClick={() => {
                setMode(
                  mode === "signup" ? "login" : "signup"
                );
                setMessage("");
              }}
            >
              {mode === "signup"
                ? "Already registered? Login"
                : "New user? Create account"}
            </button>
          </>
        )}

        {message && (
          <p className="message" role="status">
            {message}
          </p>
        )}
      </section>
    </main>
  );
}

export default App;
