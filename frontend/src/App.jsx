import { useEffect, useState } from "react";
import ActivityFeed from "./components/ActivityFeed";
import LeadTable from "./components/LeadTable";
import MarkdownText from "./components/MarkdownText";
import MetricCard from "./components/MetricCard";
import WorkflowPanel from "./components/WorkflowPanel";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";
const TOKEN_KEY = "leadops.access_token";

function formatApiError(payload, fallback) {
  if (!payload) {
    return fallback;
  }

  if (typeof payload.detail === "string") {
    return payload.detail;
  }

  if (Array.isArray(payload.detail)) {
    return payload.detail
      .map((item) => {
        const path = Array.isArray(item.loc) ? item.loc.join(".") : "request";
        return `${path}: ${item.msg}`;
      })
      .join(" | ");
  }

  return fallback;
}

async function request(path, token, options = {}) {
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };

  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    const fallback = `Request failed: ${response.status}`;
    let message = fallback;
    try {
      const payload = await response.json();
      message = formatApiError(payload, fallback);
    } catch {}
    throw new Error(message);
  }

  return response.json();
}

export default function App() {
  const [token, setToken] = useState(() => localStorage.getItem(TOKEN_KEY) || "");
  const [user, setUser] = useState(null);
  const [dashboard, setDashboard] = useState(null);
  const [leads, setLeads] = useState([]);
  const [selectedLead, setSelectedLead] = useState(null);
  const [isRunning, setIsRunning] = useState(false);
  const [busyLeadId, setBusyLeadId] = useState("");
  const [error, setError] = useState("");
  const [authMode, setAuthMode] = useState("login");
  const [authBusy, setAuthBusy] = useState(false);
  const [authForm, setAuthForm] = useState({
    full_name: "LeadOps Demo",
    email: "demo@leadops-suite.com",
    password: "DemoPass123!",
  });

  async function loadData() {
    const [dashboardData, leadData] = await Promise.all([
      request("/api/dashboard", token),
      request("/api/leads", token),
    ]);
    setDashboard(dashboardData);
    setLeads(leadData.items);
    setSelectedLead((current) => {
      if (!current) {
        return leadData.items[0] || null;
      }
      return leadData.items.find((lead) => lead.id === current.id) || leadData.items[0] || null;
    });
    setError("");
    return leadData.items;
  }

  useEffect(() => {
    if (!token) {
      return;
    }

    Promise.all([request("/api/auth/me", token), loadData()])
      .then(([currentUser]) => {
        setUser(currentUser);
        setError("");
      })
      .catch((err) => {
        localStorage.removeItem(TOKEN_KEY);
        setToken("");
        setUser(null);
        setDashboard(null);
        setLeads([]);
        setSelectedLead(null);
        setError(err.message);
      });
  }, [token]);

  function updateAuthField(event) {
    const { name, value } = event.target;
    setAuthForm((current) => ({ ...current, [name]: value }));
  }

  async function handleAuthSubmit(event) {
    event.preventDefault();
    setAuthBusy(true);
    setError("");

    try {
      if (authMode === "register") {
        await request("/api/auth/register", "", {
          method: "POST",
          body: JSON.stringify(authForm),
        });
      }

      const loginResponse = await request("/api/auth/login", "", {
        method: "POST",
        body: JSON.stringify({
          email: authForm.email,
          password: authForm.password,
        }),
      });
      localStorage.setItem(TOKEN_KEY, loginResponse.access_token);
      setToken(loginResponse.access_token);
      setUser(loginResponse.user);
    } catch (err) {
      setError(err.message);
    } finally {
      setAuthBusy(false);
    }
  }

  function logout() {
    localStorage.removeItem(TOKEN_KEY);
    setToken("");
    setUser(null);
    setDashboard(null);
    setLeads([]);
    setSelectedLead(null);
  }

  async function handleRunWorkflow() {
    try {
      setIsRunning(true);
      await request("/api/workflows/run", token, {
        method: "POST",
        body: JSON.stringify({}),
      });
      await loadData();
    } catch (err) {
      setError(err.message);
    } finally {
      setIsRunning(false);
    }
  }

  async function handleQualify(leadId) {
    try {
      setBusyLeadId(leadId);
      await request(`/api/leads/${leadId}/qualify`, token, {
        method: "POST",
        body: JSON.stringify({}),
      });
      const refreshed = await loadData();
      setSelectedLead(refreshed.find((lead) => lead.id === leadId) || null);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusyLeadId("");
    }
  }

  async function handleOutreach(leadId) {
    try {
      setBusyLeadId(leadId);
      await request(`/api/leads/${leadId}/outreach`, token, {
        method: "POST",
        body: JSON.stringify({}),
      });
      const refreshed = await loadData();
      const matchedLead = refreshed.find((lead) => lead.id === leadId) || null;
      setSelectedLead(matchedLead);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusyLeadId("");
    }
  }

  const detailLead =
    leads.find((lead) => lead.id === selectedLead?.id) ||
    selectedLead ||
    leads[0] ||
    null;

  if (!token || !user) {
    return (
      <main className="auth-shell">
        <section className="auth-card">
          <div className="auth-copy">
            <p className="eyebrow">Portfolio project</p>
            <h1>LeadOps AI Automation Suite</h1>
            <p>
              Sign in to access the persisted lead workspace, workflow runs, and OpenAI-backed
              outreach generation.
            </p>
            <ul className="auth-bullets">
              <li>SQLAlchemy persistence with PostgreSQL-ready configuration</li>
              <li>Token-based authentication and seeded demo account</li>
              <li>Optional OpenAI Responses API integration for outreach drafts</li>
            </ul>
          </div>

          <form className="auth-form" onSubmit={handleAuthSubmit}>
            <div className="auth-toggle">
              <button
                type="button"
                className={authMode === "login" ? "toggle-active" : ""}
                onClick={() => setAuthMode("login")}
              >
                Login
              </button>
              <button
                type="button"
                className={authMode === "register" ? "toggle-active" : ""}
                onClick={() => setAuthMode("register")}
              >
                Register
              </button>
            </div>

            {authMode === "register" ? (
              <label>
                Full name
                <input
                  name="full_name"
                  value={authForm.full_name}
                  onChange={updateAuthField}
                  placeholder="LeadOps Demo"
                />
              </label>
            ) : null}

            <label>
              Email
              <input
                name="email"
                type="email"
                value={authForm.email}
                onChange={updateAuthField}
                placeholder="demo@leadops-suite.com"
              />
            </label>

            <label>
              Password
              <input
                name="password"
                type="password"
                value={authForm.password}
                onChange={updateAuthField}
                placeholder="DemoPass123!"
              />
            </label>

            <button className="primary-button auth-submit" type="submit" disabled={authBusy}>
              {authBusy ? "Working..." : authMode === "login" ? "Sign in" : "Create account"}
            </button>

            <p className="auth-hint">
              Demo login: <strong>demo@leadops-suite.com</strong> / <strong>DemoPass123!</strong>
            </p>
            {error ? <p className="error-inline">{error}</p> : null}
          </form>
        </section>
      </main>
    );
  }

  return (
    <main className="app-shell">
      <section className="hero">
        <div>
          <p className="eyebrow">Portfolio project</p>
          <h1>LeadOps AI Automation Suite</h1>
          <p className="hero-copy">
            A full-stack sales-operations dashboard with persisted lead data, secured access,
            workflow automation, and optional LLM-generated outreach.
          </p>
        </div>
        <div className="hero-stat">
          <span>Signed in as</span>
          <strong>{user.full_name}</strong>
          <p>{user.email}</p>
          <button className="secondary-button hero-logout" onClick={logout}>
            Sign out
          </button>
        </div>
      </section>

      {error ? <p className="error-banner">{error}</p> : null}

      <section className="metrics-grid">
        {(dashboard?.metrics || []).map((metric) => (
          <MetricCard key={metric.label} {...metric} />
        ))}
      </section>

      <section className="content-grid">
        <div className="content-main">
          <WorkflowPanel
            runs={dashboard?.workflow_runs || []}
            onRun={handleRunWorkflow}
            isRunning={isRunning}
          />
          <LeadTable
            leads={leads}
            onLeadSelect={setSelectedLead}
            onQualify={handleQualify}
            onOutreach={handleOutreach}
            busyLeadId={busyLeadId}
          />
        </div>

        <aside className="content-side">
          <section className="panel detail-panel">
            <div className="panel-header">
              <div>
                <p className="eyebrow">Lead detail</p>
                <h2>{detailLead?.company || "Select a lead"}</h2>
              </div>
            </div>

            {detailLead ? (
              <div className="detail-stack">
                <div className="detail-block">
                  <span>Contact</span>
                  <strong>
                    {detailLead.name} - {detailLead.role}
                  </strong>
                </div>
                <div className="detail-block">
                  <span>Qualification</span>
                  <strong>
                    {detailLead.qualification?.score ?? "Not scored"}{" "}
                    {detailLead.qualification?.tier ? `- ${detailLead.qualification.tier}` : ""}
                  </strong>
                </div>
                <div className="detail-block">
                  <span>Next step</span>
                  <strong>{detailLead.qualification?.next_step || "Run scoring first"}</strong>
                </div>
                <div className="detail-block">
                  <span>Generated outreach</span>
                  <strong>{detailLead.outreach?.subject || "No outreach generated yet"}</strong>
                  {detailLead.outreach?.provider ? (
                    <span className="detail-meta">
                      Provider: {detailLead.outreach.provider}
                      {detailLead.outreach.fallback_reason ? ` | ${detailLead.outreach.fallback_reason}` : ""}
                    </span>
                  ) : null}
                  {detailLead.outreach?.body ? (
                    <MarkdownText text={detailLead.outreach.body} />
                  ) : (
                    <p>Draft outreach to preview it here.</p>
                  )}
                </div>
              </div>
            ) : (
              <p className="empty-state">No lead selected.</p>
            )}
          </section>

          <ActivityFeed items={dashboard?.recent_activity || []} />
        </aside>
      </section>
    </main>
  );
}
