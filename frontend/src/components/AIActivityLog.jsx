export default function AIActivityLog({ logs }) {
  return (
    <section className="console-panel">
      <header className="panel-heading">
        <h3 className="panel-title">Telemetry Log</h3>
      </header>
      <div className="log-screen">
        {logs.length === 0 ? (
          <span className="empty-note">No activity yet</span>
        ) : (
          logs.map((line, i) => <div className="log-line" key={i}>{line}</div>)
        )}
      </div>
    </section>
  );
}

