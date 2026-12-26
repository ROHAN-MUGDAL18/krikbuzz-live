
import React, { useEffect, useState } from "react";
import LiveMatch from "./pages/LiveMatch";
import MatchList from "./pages/MatchList";
import AdminDashboard from "./pages/AdminDashboard";
import AuthPanel from "./components/AuthPanel";
import "./App.css";

const API_URL =
  import.meta.env.VITE_API_URL || "http://localhost:8000";

function App() {
  const [selectedMatch, setSelectedMatch] = useState(() => {
    try {
      const savedMatch = localStorage.getItem("krikbuzz_selected_match");
      return savedMatch ? JSON.parse(savedMatch) : null;
    } catch {
      localStorage.removeItem("krikbuzz_selected_match");
      return null;
    }
  });

  const [currentPath, setCurrentPath] = useState(
    window.location.pathname
  );

  useEffect(() => {
    if (selectedMatch) {
      localStorage.setItem(
        "krikbuzz_selected_match",
        JSON.stringify(selectedMatch)
      );
    } else {
      localStorage.removeItem("krikbuzz_selected_match");
    }
  }, [selectedMatch]);

  useEffect(() => {
    function handleNavigation() {
      setCurrentPath(window.location.pathname);
    }

    window.addEventListener("popstate", handleNavigation);
    return () => window.removeEventListener("popstate", handleNavigation);
  }, []);

  // Automatically switch to the next LIVE match when the selected one completes.
  useEffect(() => {
    if (!selectedMatch || currentPath === "/admin") return;

    let active = true;

    const checkLiveMatch = async () => {
      try {
        const response = await fetch(`${API_URL}/api/matches`);

        if (!response.ok) return;

        const data = await response.json();
        const matches = Array.isArray(data)
        ? data
        : data.matches || [];

if (!active || !Array.isArray(matches)) return;
        ? data
        : data.matches || [];

if (!active || !Array.isArray(matches)) return;

        const currentMatch = matches.find(
          (match) => match.id === selectedMatch.id
        );

        if (currentMatch?.status === "LIVE") {
          setSelectedMatch(currentMatch);
          return;
        }

        const nextLiveMatch = matches.find(
          (match) => match.status === "LIVE"
        );

        if (nextLiveMatch) {
          setSelectedMatch(nextLiveMatch);
        } else {
          setSelectedMatch(null);
        }
      } catch (error) {
        console.error("Unable to check live matches:", error);
      }
    };

    checkLiveMatch();
    const interval = setInterval(checkLiveMatch, 5000);

    return () => {
      active = false;
      clearInterval(interval);
    };
  }, [selectedMatch?.id, currentPath]);

  function navigate(path) {
    window.history.pushState({}, "", path);
    setCurrentPath(path);
    setSelectedMatch(null);
  }

  function handleBackToMatches() {
    setSelectedMatch(null);
    navigate("/");
  }

  return (
    <div className="app">
      <header className="app-header">
        <div className="brand">
          <span className="brand-icon">🏏</span>
          <h1>Krikbuzz Live</h1>
        </div>

        <span className="app-tagline">
          Your live cricket experience
        </span>

        <button onClick={() => navigate("/admin")}>
          Admin Dashboard
        </button>
      </header>

      <main className="app-main">
        <AuthPanel />

        {currentPath === "/admin" ? (
          <AdminDashboard />
        ) : selectedMatch ? (
          <>
            <button
              className="back-button"
              onClick={handleBackToMatches}
            >
              ← Back to Matches
            </button>

            <LiveMatch matchId={selectedMatch.id} />
          </>
        ) : (
          <MatchList onSelectMatch={setSelectedMatch} />
        )}
      </main>

      <footer className="app-footer">
        <p>Krikbuzz Live © 2026 | India AI Open</p>
      </footer>
    </div>
  );
}

export default App;
