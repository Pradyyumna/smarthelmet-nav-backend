import { useEffect, useRef, useState } from "react";
import AIActivityLog from "./components/AIActivityLog";
import DetectedObjects from "./components/DetectedObjects";
import InputPanel from "./components/InputPanel";
import Navbar from "./components/Navbar";
import NavigationCue from "./components/NavigationCue";
import PipelineStatus from "./components/PipelineStatus";
import RiskScore from "./components/RiskScore";
import VideoFeed from "./components/VideoFeed";
import { processFrame, startWebcam, stopWebcam } from "./api/helmetApi";

export default function App() {
  const [isProcessing, setIsProcessing] = useState(false);
  const [inputMode, setInputMode] = useState("webcam");
  const [currentCue, setCurrentCue] = useState({ cue: "GO STRAIGHT", confidence: 0, color: "#22c55e", risk_score: 0 });
  const [detections, setDetections] = useState([]);
  const [logs, setLogs] = useState([]);
  const [pipelineStatus, setPipelineStatus] = useState(["waiting", "waiting", "waiting", "waiting", "waiting"]);
  const [annotatedFrame, setAnnotatedFrame] = useState(null);
  const [frameCount, setFrameCount] = useState(0);
  const [fps, setFps] = useState(0);
  const [riskScore, setRiskScore] = useState(0);
  const [uploadFileName, setUploadFileName] = useState("");

  const isProcessingRef = useRef(false);
  const lastFrameAtRef = useRef(performance.now());
  const webcamVideoRef = useRef(null);
  const uploadVideoRef = useRef(null);
  const captureCanvasRef = useRef(null);
  const webcamStreamRef = useRef(null);
  const uploadUrlRef = useRef(null);

  const pushLog = (line) => {
    setLogs((prev) => [...prev.slice(-100), `${new Date().toLocaleTimeString()}  ${line}`]);
  };

  useEffect(() => {
    const canvas = document.createElement("canvas");
    canvas.width = 640;
    canvas.height = 480;
    captureCanvasRef.current = canvas;
  }, []);

  const stopInputSources = () => {
    if (webcamStreamRef.current) {
      webcamStreamRef.current.getTracks().forEach((track) => track.stop());
      webcamStreamRef.current = null;
    }
    if (webcamVideoRef.current) {
      webcamVideoRef.current.srcObject = null;
    }
    if (uploadVideoRef.current) {
      uploadVideoRef.current.pause();
      uploadVideoRef.current.currentTime = 0;
      uploadVideoRef.current.src = "";
    }
    if (uploadUrlRef.current) {
      URL.revokeObjectURL(uploadUrlRef.current);
      uploadUrlRef.current = null;
    }
  };

  const getCurrentFrame = () => {
    const source = inputMode === "webcam" ? webcamVideoRef.current : uploadVideoRef.current;
    if (!source || source.readyState < 2) {
      return null;
    }

    if (inputMode === "upload" && source.ended) {
      return null;
    }

    const canvas = captureCanvasRef.current;
    const ctx = canvas.getContext("2d");
    ctx.drawImage(source, 0, 0, canvas.width, canvas.height);
    return canvas.toDataURL("image/jpeg", 0.75);
  };

  const setupWebcamInput = async () => {
    const stream = await navigator.mediaDevices.getUserMedia({ video: { width: 640, height: 480 }, audio: false });
    webcamStreamRef.current = stream;
    const video = webcamVideoRef.current;
    video.srcObject = stream;
    await video.play();
  };

  const setupUploadInput = async () => {
    const video = uploadVideoRef.current;
    if (!video || !video.src) {
      throw new Error("Please select a video file first");
    }
    video.currentTime = 0;
    await video.play();
  };

  useEffect(() => {
    if (!isProcessing) return undefined;
    const interval = setInterval(async () => {
      if (isProcessingRef.current) return;
      isProcessingRef.current = true;
      setPipelineStatus(["processing", "waiting", "waiting", "waiting", "waiting"]);
      try {
        const frame = getCurrentFrame();
        if (!frame) {
          if (inputMode === "upload" && uploadVideoRef.current?.ended) {
            pushLog("upload playback ended");
            setIsProcessing(false);
          }
          setPipelineStatus(["waiting", "waiting", "waiting", "waiting", "waiting"]);
          return;
        }
        setPipelineStatus(["done", "processing", "processing", "processing", "processing"]);
        const result = await processFrame(frame);
        setCurrentCue(result.cue);
        setDetections(result.detections || []);
        setAnnotatedFrame(result.annotated_frame || null);
        setRiskScore(result.risk_score || 0);
        setFrameCount((v) => v + 1);
        setPipelineStatus(["done", "done", "done", "done", "done"]);

        const now = performance.now();
        const delta = now - lastFrameAtRef.current;
        lastFrameAtRef.current = now;
        if (delta > 0) setFps(1000 / delta);

        pushLog(`cue=${result?.cue?.cue ?? "NA"} risk=${result?.risk_score ?? 0} detections=${result?.detections?.length ?? 0}`);
      } catch (error) {
        pushLog(`error=${error.message}`);
        setPipelineStatus(["waiting", "waiting", "waiting", "waiting", "waiting"]);
      } finally {
        isProcessingRef.current = false;
      }
    }, 50);
    return () => clearInterval(interval);
  }, [isProcessing, inputMode]);

  const onStart = async () => {
    try {
      if (inputMode === "webcam") {
        await setupWebcamInput();
        await startWebcam();
        pushLog("webcam started");
      } else {
        await setupUploadInput();
        pushLog("upload started");
      }
      setIsProcessing(true);
    } catch (error) {
      pushLog(`start failed: ${error.message}`);
    }
  };

  const onStop = async () => {
    setIsProcessing(false);
    stopInputSources();
    if (inputMode === "webcam") {
      await stopWebcam();
      pushLog("webcam stopped");
    } else {
      pushLog("upload stopped");
    }
  };

  const onUploadSelected = async (event) => {
    const file = event.target.files?.[0];
    if (!file) {
      return;
    }
    setUploadFileName(file.name);
    if (uploadUrlRef.current) {
      URL.revokeObjectURL(uploadUrlRef.current);
    }
    const fileUrl = URL.createObjectURL(file);
    uploadUrlRef.current = fileUrl;
    const video = uploadVideoRef.current;
    video.src = fileUrl;
    await new Promise((resolve, reject) => {
      const onLoaded = () => {
        video.removeEventListener("loadeddata", onLoaded);
        video.removeEventListener("error", onError);
        resolve();
      };
      const onError = () => {
        video.removeEventListener("loadeddata", onLoaded);
        video.removeEventListener("error", onError);
        reject(new Error("Unable to load selected video"));
      };
      video.addEventListener("loadeddata", onLoaded);
      video.addEventListener("error", onError);
      video.load();
    });
    pushLog(`upload file selected: ${file.name}`);
  };

  useEffect(() => {
    if (isProcessing) {
      setIsProcessing(false);
    }
    stopInputSources();
  }, [inputMode]);

  useEffect(() => {
    return () => {
      stopInputSources();
    };
  }, []);

  return (
    <main className="cockpit-shell">
      <Navbar isProcessing={isProcessing} />
      <section className="flow-stack">
        <InputPanel
          isProcessing={isProcessing}
          inputMode={inputMode}
          onStart={onStart}
          onStop={onStop}
          onModeChange={setInputMode}
          onUploadSelected={onUploadSelected}
          uploadFileName={uploadFileName}
        />
        <PipelineStatus pipelineStatus={pipelineStatus} />
        <VideoFeed annotatedFrame={annotatedFrame} frameCount={frameCount} fps={fps} />
        <NavigationCue cue={currentCue} />
        <RiskScore riskScore={riskScore} />
        <DetectedObjects detections={detections} />
        <AIActivityLog logs={logs} />
      </section>
      <video ref={webcamVideoRef} playsInline muted className="sr-video" />
      <video ref={uploadVideoRef} playsInline muted className="sr-video" />
    </main>
  );
}

