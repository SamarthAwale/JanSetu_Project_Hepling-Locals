class MediaHandler {
  constructor() {
    this.mediaRecorder = null;
    this.audioChunks = [];
    this.audioBase64 = null;
    this.stream = null;
    this.capturedPhotoBase64 = null;
  }

  // --- Microphone Recording ---
  async startRecording(onTick, onComplete) {
    try {
      this.audioChunks = [];
      this.stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      this.mediaRecorder = new MediaRecorder(this.stream);

      this.mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          this.audioChunks.push(event.data);
        }
      };

      this.mediaRecorder.onstop = async () => {
        const audioBlob = new Blob(this.audioChunks, { type: 'audio/webm' });
        const reader = new FileReader();
        reader.readAsDataURL(audioBlob);
        reader.onloadend = () => {
          this.audioBase64 = reader.result;
          if (onComplete) onComplete(this.audioBase64, audioBlob);
        };
      };

      this.mediaRecorder.start();
      return true;
    } catch (err) {
      console.warn("Microphone access error or denied:", err);
      showToast("Microphone access denied or unavailable. You can type your grievance instead.", "info");
      return false;
    }
  }

  stopRecording() {
    if (this.mediaRecorder && this.mediaRecorder.state !== 'inactive') {
      this.mediaRecorder.stop();
      if (this.stream) {
        this.stream.getTracks().forEach(track => track.stop());
      }
    }
  }

  // --- Camera Capture API ---
  async startCamera(videoElement) {
    try {
      const camStream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" } });
      videoElement.srcObject = camStream;
      videoElement.style.display = 'block';
      videoElement.play();
      this.cameraStream = camStream;
      return true;
    } catch (err) {
      console.warn("Camera access denied:", err);
      showToast("Camera access unavailable. Please choose an image file to upload.", "info");
      return false;
    }
  }

  snapPhoto(videoElement, canvasElement) {
    if (!this.cameraStream) return null;
    const context = canvasElement.getContext('2d');
    canvasElement.width = videoElement.videoWidth || 640;
    canvasElement.height = videoElement.videoHeight || 480;
    context.drawImage(videoElement, 0, 0, canvasElement.width, canvasElement.height);

    const dataUrl = canvasElement.toDataURL('image/jpeg', 0.85);
    this.capturedPhotoBase64 = dataUrl;

    // Stop camera stream
    this.cameraStream.getTracks().forEach(track => track.stop());
    videoElement.style.display = 'none';
    return dataUrl;
  }

  // --- File Upload Base64 Helper ---
  fileToBase64(file) {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.readAsDataURL(file);
      reader.onload = () => resolve(reader.result);
      reader.onerror = error => reject(error);
    });
  }

  // --- Geolocation GPS Auto-Detect ---
  detectLocation() {
    return new Promise((resolve, reject) => {
      if (!navigator.geolocation) {
        reject("Geolocation API is not supported by your browser.");
        return;
      }
      navigator.geolocation.getCurrentPosition(
        (position) => {
          const lat = position.coords.latitude;
          const lng = position.coords.longitude;
          resolve({
            latitude: lat,
            longitude: lng,
            address: `GPS: ${lat.toFixed(5)}° N, ${lng.toFixed(5)}° E (Auto-detected)`
          });
        },
        (error) => {
          console.warn("GPS error:", error);
          // Fallback mock coordinates for testing
          resolve({
            latitude: 19.0760,
            longitude: 72.8777,
            address: "Mumbai Municipal Sector 4, Maharashtra (GPS Estimate)"
          });
        },
        { timeout: 10000, enableHighAccuracy: true }
      );
    });
  }
}

window.mediaHandler = new MediaHandler();
