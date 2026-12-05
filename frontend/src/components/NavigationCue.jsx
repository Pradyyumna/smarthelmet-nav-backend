export default function NavigationCue({ cue }) {
  return (
    <section className="console-panel" style={{ borderColor: cue?.color || "#22c55e" }}>
      <header className="panel-heading">
        <h3 className="panel-title">Navigation Directive</h3>
      </header>
      <p className="cue-main" style={{ color: cue?.color || "#22c55e" }}>{cue?.cue || "GO STRAIGHT"}</p>
      <p className="cue-confidence">Confidence: {cue?.confidence ?? 0}%</p>
    </section>
  );
}

