export default function InputPanel({
  isProcessing,
  onStart,
  onStop,
  onModeChange,
  inputMode,
  onUploadSelected,
  uploadFileName
}) {
  return (
    <section className="console-panel">
      <header className="panel-heading">
        <h3 className="panel-title">Input Controls</h3>
      </header>
      <div className="control-row" style={{ marginBottom: "0.55rem" }}>
        <button
          className={`mode-pill ${inputMode === "webcam" ? "is-active" : ""}`}
          onClick={() => onModeChange("webcam")}
          disabled={isProcessing && inputMode === "webcam"}
        >
          Webcam
        </button>
        <button
          className={`mode-pill ${inputMode === "upload" ? "is-active" : ""}`}
          onClick={() => onModeChange("upload")}
          disabled={isProcessing && inputMode === "upload"}
        >
          Upload
        </button>
      </div>
      {inputMode === "upload" && (
        <div style={{ marginBottom: "0.65rem" }}>
          <input className="file-control" type="file" accept="video/*" onChange={onUploadSelected} />
          <div className="file-note">
            {uploadFileName ? `Selected: ${uploadFileName}` : "Select a video file"}
          </div>
        </div>
      )}
      <div className="control-row">
        <button className="action-btn action-btn--start" onClick={onStart} disabled={isProcessing}>
          Start
        </button>
        <button className="action-btn action-btn--stop" onClick={onStop} disabled={!isProcessing}>
          Stop
        </button>
      </div>
    </section>
  );
}

