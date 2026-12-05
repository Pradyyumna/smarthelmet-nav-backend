const labels = [
  "Frame Capture",
  "Object Detection",
  "Depth Estimation",
  "Risk Assessment",
  "Navigation Decision"
];

export default function PipelineStatus({ pipelineStatus }) {
  return (
    <section className="console-panel">
      <header className="panel-heading">
        <h3 className="panel-title">Processing Stages</h3>
      </header>
      <div className="pipeline-grid">
        {labels.map((label, idx) => {
          const state = pipelineStatus[idx] || "waiting";
          const color = state === "processing" ? "#fbbf24" : state === "done" ? "#22c55e" : "#6b7280";
          return (
            <div key={label} className="pipeline-node">
              <div className="pipeline-light" style={{ color, background: color }} />
              <small className="pipeline-label">{label}</small>
            </div>
          );
        })}
      </div>
    </section>
  );
}

