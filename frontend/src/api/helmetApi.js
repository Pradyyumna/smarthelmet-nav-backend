import axios from "axios";

const BACKEND_URL = import.meta.env.VITE_BACKEND_URL || "http://localhost:5000";

const api = axios.create({
  baseURL: BACKEND_URL,
  timeout: 15000
});

export async function healthCheck() {
  const { data } = await api.get("/health");
  return data;
}

export async function processFrame(frame) {
  const { data } = await api.post("/api/process_frame", { frame });
  return data;
}

export async function startWebcam() {
  const { data } = await api.get("/api/start_webcam");
  return data;
}

export async function stopWebcam() {
  const { data } = await api.get("/api/stop_webcam");
  return data;
}

export { BACKEND_URL };

