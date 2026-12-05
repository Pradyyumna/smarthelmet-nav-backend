export default function VideoFeed({ annotatedFrame, frameCount, fps }) {
  return (
    <section className="console-panel video-shell">
      <header className="panel-heading">
        <h3 className="panel-title">Sensor Frame</h3>
      </header>
      <div className="video-frame">
        {annotatedFrame ? (
          <img src={annotatedFrame} alt="annotated" />
        ) : (
          <div className="video-placeholder">
            No frame signal
          </div>
        )}
      </div>
      <div className="video-metrics">
        <span className="badge">
          Frames
          <strong>{frameCount}</strong>
        </span>
        <span className="badge">
          FPS
          <strong>{fps.toFixed(2)}</strong>
        </span>
        <span className="badge badge--signal">
          Stream
          <strong>{annotatedFrame ? "Live" : "Idle"}</strong>
        </span>
      </div>
    </section>
  );
}
