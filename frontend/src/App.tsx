
import { useEffect, useState } from "react";
import { checkBackendHealth } from "./services/api";
import type { HealthResponse } from "./services/api";
import "./App.css";

function App() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    checkBackendHealth()
      .then(setHealth)
      .catch((err: Error) => setError(err.message));
  }, []);

  return (
    <main className="app">
      <header className="header">
        <h1>SpendSentry</h1>
        <span>LOCAL BUSINESS INTELLIGENCE</span>
      </header>

      <section className="welcome">
        <p className="eyebrow">COST INTELLIGENCE PLATFORM</p>
        <h2>Take control of your business spending.</h2>
        <p>
          Discover unnecessary expenses, investigate cost leaks
          and identify potential savings.
        </p>

        <div className="connection">
          <span className={`status-dot ${health ? "online" : "offline"}`} />
          Backend:{" "}
          {health
            ? `${health.status} · ${health.mode}`
            : error ?? "Connecting..."}
        </div>
      </section>
    </main>
  );
}

export default App;
