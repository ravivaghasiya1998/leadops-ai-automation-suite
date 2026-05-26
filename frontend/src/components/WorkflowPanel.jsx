function formatDate(value) {
  if (!value) return "Not run yet";
  return new Date(value).toLocaleString();
}

export default function WorkflowPanel({ runs, onRun, isRunning }) {
  const latest = runs[0];

  return (
    <section className="panel panel-highlight">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Automation control</p>
          <h2>Lead qualification and outreach workflow</h2>
        </div>
        <button className="primary-button" onClick={onRun} disabled={isRunning}>
          {isRunning ? "Running..." : "Run workflow"}
        </button>
      </div>

      <div className="workflow-summary">
        <div>
          <span>Latest run</span>
          <strong>{latest ? latest.id : "No runs yet"}</strong>
        </div>
        <div>
          <span>Processed</span>
          <strong>{latest ? latest.processed_count : 0}</strong>
        </div>
        <div>
          <span>Qualified</span>
          <strong>{latest ? latest.qualified_count : 0}</strong>
        </div>
        <div>
          <span>Started</span>
          <strong>{formatDate(latest?.started_at)}</strong>
        </div>
      </div>

      <div className="workflow-notes">
        {(latest?.notes || [
          "No workflow execution yet. Run the automation to score leads, generate outreach, and sync CRM data.",
        ]).map((note) => (
          <p key={note}>{note}</p>
        ))}
      </div>
    </section>
  );
}

