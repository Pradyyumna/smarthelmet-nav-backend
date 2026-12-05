export default function Navbar({ isProcessing }) {
  const status = isProcessing ? "Processing" : "Ready";
  const statusClass = isProcessing ? "badge badge--warn" : "badge badge--ok";
  return (
    <section className="console-panel topbar">
      <div>
        <h1 className="topbar-brand">Smart Helmet Navigation Software</h1>
        <p className="topbar-sub">Vision Navigation Cockpit</p>
      </div>
      <div className="status-strip">
        <span className={statusClass}>
          <span className="badge-dot" />
          {status}
        </span>
      </div>
      <div className="scroll-strip">
        <div className="scroll-strip-track">
          REAL-TIME OBJECT DETECTION • MONOCULAR DEPTH ESTIMATION • AI RISK SCORING • TRAJECTORY PREDICTION • NAVIGATION CUE GENERATION •
        </div>
      </div>
    </section>
  );
}

