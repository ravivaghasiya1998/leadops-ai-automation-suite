import { useEffect, useState } from "react";
import ActivityFeed from "./components/ActivityFeed";
import LeadTable from "./components/LeadTable";
import MetricCard from "./components/MetricCard";
import WorkflowPanel from "./components/WorkflowPanel";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

async function request(path, options) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
    },
    ...options,
  });

  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }

  return response.json();
}

export default function App() {
  const [dashboard, setDashboard] = useState(null);
  const [leads, setLeads] = useState([]);
  const [selectedLead, setSelectedLead] = useState(null);
  const [isRunning, setIsRunning] = useState(false);
  const [busyLeadId, setBusyLeadId] = useState("");
  const [error, setError] = useState("");

  async function loadData() {
    const [dashboardData, leadData] = await Promise.all([request("/api/dashboard"), request("/api/leads")]);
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
    loadData().catch((err) => setError(err.message));
  }, []);

  async function handleRunWorkflow() {
    try {
      setIsRunning(true);
      await request("/api/workflows/run", {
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
      await request(`/api/leads/${leadId}/qualify`, {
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
      await request(`/api/leads/${leadId}/outreach`, {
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

  return (
    <main className="app-shell">
      <section className="hero">
        <div>
          <p className="eyebrow">Portfolio project</p>
          <h1>LeadOps AI Automation Suite</h1>
          <p className="hero-copy">
            A full-stack sales-operations dashboard for qualifying leads, generating outreach,
            and simulating CRM automation.
          </p>
        </div>
        <div className="hero-stat">
          <span>Average score</span>
          <strong>{dashboard?.system_summary?.average_score ?? "-"}</strong>
          <p>across processed pipeline</p>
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
                    {detailLead.name} · {detailLead.role}
                  </strong>
                </div>
                <div className="detail-block">
                  <span>Qualification</span>
                  <strong>
                    {detailLead.qualification?.score ?? "Not scored"}{" "}
                    {detailLead.qualification?.tier ? `· ${detailLead.qualification.tier}` : ""}
                  </strong>
                </div>
                <div className="detail-block">
                  <span>Next step</span>
                  <strong>{detailLead.qualification?.next_step || "Run scoring first"}</strong>
                </div>
                <div className="detail-block">
                  <span>Generated outreach</span>
                  <strong>{detailLead.outreach?.subject || "No outreach generated yet"}</strong>
                  <p>{detailLead.outreach?.body || "Draft outreach to preview it here."}</p>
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
