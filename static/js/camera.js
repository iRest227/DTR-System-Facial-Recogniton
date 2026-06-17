const start = document.getElementById("startCamera");
const capture = document.getElementById("capture");
const video = document.getElementById("camera");
const canvas = document.getElementById("snapshot");

if (start && video) {
  start.addEventListener("click", async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
      video.srcObject = stream;
    } catch (error) {
      alert("Camera could not be opened. You can still upload an image or use demo seed mode.");
    }
  });
}

if (capture && video && canvas) {
  capture.addEventListener("click", () => {
    canvas.hidden = false;
    canvas.width = video.videoWidth || 640;
    canvas.height = video.videoHeight || 480;
    const ctx = canvas.getContext("2d");
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
  });
}
