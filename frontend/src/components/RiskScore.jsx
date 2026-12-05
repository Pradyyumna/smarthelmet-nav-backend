export default function RiskScore({ riskScore }) {
  const color = riskScore < 40 ? "#22c55e" : riskScore < 70 ? "#f59e0b" : "#ef4444";
  const label = riskScore < 40 ? "Low Risk" : riskScore < 70 ? "Moderate Risk" : "High Risk";
  return (
    <section className="console-panel risk-wrap">
      <header className="panel-heading">
        <h3 className="panel-title">Threat Index</h3>
      </header>
      <div className="risk-track">
        <div className="risk-fill" style={{ width: `${riskScore}%`, background: color }} />
      </div>
      <div className="risk-meta">
        <span className="risk-score">{riskScore}</span>
        <span className="risk-label" style={{ color }}>{label}</span>
      </div>
    </section>
  );
}

