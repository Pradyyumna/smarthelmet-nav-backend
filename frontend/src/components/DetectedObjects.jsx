export default function DetectedObjects({ detections }) {
  return (
    <section className="console-panel">
      <header className="panel-heading">
        <h3 className="panel-title">Object Radar</h3>
        <span>{detections.length} tracks</span>
      </header>
      <div className="list-scroll">
        {detections.length === 0 && <div className="empty-note">No detections</div>}
        {detections.map((d, i) => (
          <div key={`${d.label}-${i}`} className="detection-row">
            <span className="detection-name">{d.label} ({d.category})</span>
            <span className="detection-confidence">{(d.confidence * 100).toFixed(1)}%</span>
          </div>
        ))}
      </div>
    </section>
  );
}

