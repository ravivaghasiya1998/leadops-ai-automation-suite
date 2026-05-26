function scoreBadge(lead) {
  const score = lead.qualification?.score ?? "-";
  const tier = lead.qualification?.tier ?? "new";
  return (
    <span className={`badge badge-${tier}`}>
      {score}
      {score !== "-" ? ` · ${tier}` : ""}
    </span>
  );
}

export default function LeadTable({ leads, onLeadSelect, onQualify, onOutreach, busyLeadId }) {
  return (
    <section className="panel">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Lead inbox</p>
          <h2>Revenue operations queue</h2>
        </div>
      </div>

      <div className="table-shell">
        <table>
          <thead>
            <tr>
              <th>Account</th>
              <th>Need</th>
              <th>Status</th>
              <th>Owner</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {leads.map((lead) => (
              <tr key={lead.id} onClick={() => onLeadSelect(lead)} className="table-row-clickable">
                <td>
                  <div className="account-cell">
                    <strong>{lead.company}</strong>
                    <span>
                      {lead.name} · {lead.role}
                    </span>
                  </div>
                </td>
                <td>{lead.need}</td>
                <td>{scoreBadge(lead)}</td>
                <td>{lead.owner}</td>
                <td>
                  <div className="action-row">
                    <button
                      className="secondary-button"
                      onClick={(event) => {
                        event.stopPropagation();
                        onQualify(lead.id);
                      }}
                      disabled={busyLeadId === lead.id}
                    >
                      Score
                    </button>
                    <button
                      className="secondary-button"
                      onClick={(event) => {
                        event.stopPropagation();
                        onOutreach(lead.id);
                      }}
                      disabled={busyLeadId === lead.id}
                    >
                      Draft outreach
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
