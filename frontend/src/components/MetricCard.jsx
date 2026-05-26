export default function MetricCard({ label, value, hint }) {
  return (
    <section className="metric-card">
      <p className="metric-label">{label}</p>
      <strong className="metric-value">{value}</strong>
      <p className="metric-hint">{hint}</p>
    </section>
  );
}

