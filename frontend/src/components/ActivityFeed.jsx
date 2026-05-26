function formatDate(value) {
  return new Date(value).toLocaleString();
}

export default function ActivityFeed({ items }) {
  return (
    <section className="panel">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Operational trace</p>
          <h2>Recent activity</h2>
        </div>
      </div>

      <div className="activity-list">
        {items.map((item) => (
          <article key={`${item.timestamp}-${item.message}`} className="activity-item">
            <div className={`activity-marker activity-${item.category}`} />
            <div>
              <p>{item.message}</p>
              <span>{formatDate(item.timestamp)}</span>
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}

