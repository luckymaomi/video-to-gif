const elements = {
  fileInput: document.querySelector("#fileInput"),
  dropZone: document.querySelector("#dropZone"),
  videoStage: document.querySelector("#videoStage"),
  videoPreview: document.querySelector("#videoPreview"),
  fileName: document.querySelector("#fileName"),
  fileMeta: document.querySelector("#fileMeta"),
  replaceButton: document.querySelector("#replaceButton"),
  trimPanel: document.querySelector("#trimPanel"),
  startRange: document.querySelector("#startRange"),
  endRange: document.querySelector("#endRange"),
  startOutput: document.querySelector("#startOutput"),
  endOutput: document.querySelector("#endOutput"),
  clipDuration: document.querySelector("#clipDuration"),
  widthSelect: document.querySelector("#widthSelect"),
  fpsControl: document.querySelector("#fpsControl"),
  convertButton: document.querySelector("#convertButton"),
  progressPanel: document.querySelector("#progressPanel"),
  progressLabel: document.querySelector("#progressLabel"),
  progressValue: document.querySelector("#progressValue"),
  progressBar: document.querySelector("#progressBar"),
  resultPanel: document.querySelector("#resultPanel"),
  resultMeta: document.querySelector("#resultMeta"),
  gifPreview: document.querySelector("#gifPreview"),
  downloadButton: document.querySelector("#downloadButton"),
  regenerateButton: document.querySelector("#regenerateButton"),
  newVideoButton: document.querySelector("#newVideoButton"),
  errorBanner: document.querySelector("#errorBanner"),
  errorText: document.querySelector("#errorText"),
  dismissError: document.querySelector("#dismissError"),
};

const state = { file: null, objectUrl: null, duration: 0, fps: 12, busy: false, jobId: null };
const allowedExtensions = ["mp4", "mov", "webm", "mkv", "avi", "m4v", "mpeg", "mpg"];

function formatBytes(bytes) {
  if (!Number.isFinite(bytes) || bytes <= 0) return "0 B";
  const units = ["B", "KB", "MB", "GB"];
  const index = Math.min(Math.floor(Math.log(bytes) / Math.log(1024)), units.length - 1);
  return `${(bytes / (1024 ** index)).toFixed(index === 0 ? 0 : 1)} ${units[index]}`;
}

function formatTime(seconds) {
  const safe = Math.max(0, Number(seconds) || 0);
  const minutes = Math.floor(safe / 60).toString().padStart(2, "0");
  const remainder = (safe % 60).toFixed(1).padStart(4, "0");
  return `${minutes}:${remainder}`;
}

function showError(message) {
  elements.errorText.textContent = message;
  elements.errorBanner.hidden = false;
  elements.errorBanner.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

function clearError() {
  elements.errorBanner.hidden = true;
  elements.errorText.textContent = "";
}

function setBusy(busy, label = "生成 GIF") {
  state.busy = busy;
  elements.convertButton.disabled = busy || !state.file;
  elements.convertButton.querySelector("span").textContent = label;
  elements.fileInput.disabled = busy;
  elements.replaceButton.disabled = busy;
  elements.regenerateButton.disabled = busy;
  elements.newVideoButton.disabled = busy;
  elements.widthSelect.disabled = busy;
  elements.startRange.disabled = busy;
  elements.endRange.disabled = busy;
  elements.fpsControl.querySelectorAll("button").forEach((button) => { button.disabled = busy; });
  document.querySelectorAll('input[name="quality"]').forEach((input) => { input.disabled = busy; });
}

function updateTrim(changed) {
  let start = Number(elements.startRange.value);
  let end = Number(elements.endRange.value);
  if (end - start < 0.1) {
    if (changed === "start") start = Math.max(0, end - 0.1);
    else end = Math.min(state.duration, start + 0.1);
  }
  elements.startRange.value = start.toFixed(1);
  elements.endRange.value = end.toFixed(1);
  elements.startOutput.textContent = formatTime(start);
  elements.endOutput.textContent = formatTime(end);
  elements.clipDuration.textContent = `${(end - start).toFixed(1)} 秒`;
  elements.videoPreview.currentTime = changed === "start" ? start : Math.max(start, end - 0.1);
}

function resetResult() {
  elements.resultPanel.hidden = true;
  elements.gifPreview.removeAttribute("src");
  elements.downloadButton.href = "#";
  state.jobId = null;
}

function selectFile(file) {
  clearError();
  if (!file) return;
  const extension = file.name.split(".").pop().toLowerCase();
  if (!allowedExtensions.includes(extension)) {
    showError("请选择 MP4、MOV、WebM、MKV、AVI、M4V、MPEG 或 MPG 视频。");
    return;
  }
  if (state.objectUrl) URL.revokeObjectURL(state.objectUrl);
  state.file = file;
  state.objectUrl = URL.createObjectURL(file);
  elements.videoPreview.src = state.objectUrl;
  elements.fileName.textContent = file.name;
  elements.fileMeta.textContent = `${formatBytes(file.size)} · 正在读取视频信息`;
  elements.dropZone.hidden = true;
  elements.videoStage.hidden = false;
  elements.trimPanel.hidden = true;
  elements.progressPanel.hidden = true;
  elements.convertButton.hidden = false;
  resetResult();
  setBusy(false);
}

function clearWorkspace() {
  if (state.objectUrl) URL.revokeObjectURL(state.objectUrl);
  state.file = null;
  state.objectUrl = null;
  state.duration = 0;
  elements.fileInput.value = "";
  elements.videoPreview.removeAttribute("src");
  elements.videoPreview.load();
  elements.fileName.textContent = "";
  elements.fileMeta.textContent = "";
  elements.videoStage.hidden = true;
  elements.trimPanel.hidden = true;
  elements.dropZone.hidden = false;
  elements.progressPanel.hidden = true;
  elements.progressBar.style.width = "0";
  elements.convertButton.hidden = false;
  resetResult();
  setBusy(false);
  clearError();
}

function chooseNewVideo() {
  if (state.busy) return;
  clearWorkspace();
  elements.fileInput.click();
}

elements.videoPreview.addEventListener("loadedmetadata", () => {
  state.duration = elements.videoPreview.duration;
  if (!Number.isFinite(state.duration) || state.duration <= 0) {
    showError("浏览器无法读取该视频，仍可尝试由转换器处理。");
    state.duration = 5;
  }
  const initialEnd = Math.min(state.duration, 5);
  elements.startRange.max = state.duration.toFixed(1);
  elements.endRange.max = state.duration.toFixed(1);
  elements.startRange.value = "0";
  elements.endRange.value = initialEnd.toFixed(1);
  elements.fileMeta.textContent = `${formatBytes(state.file.size)} · ${formatTime(state.duration)} · ${elements.videoPreview.videoWidth}×${elements.videoPreview.videoHeight}`;
  elements.trimPanel.hidden = false;
  updateTrim("end");
});

elements.fileInput.addEventListener("change", (event) => selectFile(event.target.files[0]));
elements.dropZone.addEventListener("click", () => elements.fileInput.click());
elements.replaceButton.addEventListener("click", chooseNewVideo);
elements.dismissError.addEventListener("click", clearError);

["dragenter", "dragover"].forEach((name) => {
  elements.dropZone.addEventListener(name, (event) => {
    event.preventDefault();
    elements.dropZone.classList.add("drag-over");
  });
});
["dragleave", "drop"].forEach((name) => {
  elements.dropZone.addEventListener(name, (event) => {
    event.preventDefault();
    elements.dropZone.classList.remove("drag-over");
  });
});
elements.dropZone.addEventListener("drop", (event) => selectFile(event.dataTransfer.files[0]));
elements.startRange.addEventListener("input", () => updateTrim("start"));
elements.endRange.addEventListener("input", () => updateTrim("end"));

elements.fpsControl.addEventListener("click", (event) => {
  const button = event.target.closest("button[data-fps]");
  if (!button || state.busy) return;
  elements.fpsControl.querySelectorAll("button").forEach((item) => item.classList.remove("active"));
  button.classList.add("active");
  state.fps = Number(button.dataset.fps);
});

async function jsonRequest(url, options) {
  const response = await fetch(url, options);
  let payload = {};
  try { payload = await response.json(); } catch (_error) { /* HTTP status handles empty responses. */ }
  if (!response.ok) throw new Error(payload.error || `请求失败（${response.status}）`);
  return payload;
}

function updateProgress(progress, label = "正在转换") {
  const safe = Math.min(100, Math.max(0, progress || 0));
  elements.progressPanel.hidden = false;
  elements.progressLabel.textContent = label;
  elements.progressValue.textContent = `${safe}%`;
  elements.progressBar.style.width = `${safe}%`;
}

function finishJob(job) {
  updateProgress(100, "转换完成");
  setBusy(false);
  elements.convertButton.hidden = true;
  elements.resultPanel.hidden = false;
  elements.resultMeta.textContent = `${formatBytes(job.output_size)} · ${state.fps} FPS`;
  elements.downloadButton.href = job.download_url;
  elements.gifPreview.src = `${job.download_url}?preview=1&t=${Date.now()}`;
}

async function pollJob(jobId) {
  for (;;) {
    await new Promise((resolve) => setTimeout(resolve, 450));
    const payload = await jsonRequest(`/api/jobs/${jobId}`);
    const job = payload.job;
    if (job.status === "complete") return finishJob(job);
    if (job.status === "failed") throw new Error(job.error || "转换失败。");
    updateProgress(job.progress, "正在生成帧与调色板");
  }
}

async function runConversion() {
  if (!state.file || state.busy) return;
  clearError();
  resetResult();
  setBusy(true, "正在上传");
  updateProgress(1, "正在读取视频");
  try {
    const formData = new FormData();
    formData.append("video", state.file);
    const upload = await jsonRequest("/api/uploads", { method: "POST", body: formData });
    state.jobId = upload.job.id;
    updateProgress(2, "正在准备转换");
    setBusy(true, "正在转换");
    await jsonRequest(`/api/jobs/${state.jobId}/convert`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        start: Number(elements.startRange.value),
        end: Number(elements.endRange.value),
        width: Number(elements.widthSelect.value),
        fps: state.fps,
        quality: document.querySelector('input[name="quality"]:checked').value,
      }),
    });
    await pollJob(state.jobId);
  } catch (error) {
    elements.progressPanel.hidden = true;
    elements.convertButton.hidden = false;
    setBusy(false);
    showError(error.message || "转换失败，请重试。");
  }
}

elements.convertButton.addEventListener("click", runConversion);
elements.regenerateButton.addEventListener("click", runConversion);
elements.newVideoButton.addEventListener("click", chooseNewVideo);

lucide.createIcons({ attrs: { "aria-hidden": "true", "stroke-width": 1.8 } });
