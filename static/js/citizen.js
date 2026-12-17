let recordedAudioBase64 = null;
let photoEvidenceBase64 = null;
let gpsData = { latitude: null, longitude: null, address: '' };
let isRecording = false;

document.addEventListener('DOMContentLoaded', () => {
  const user = checkAuth('citizen');
  if (!user) return;

  loadMyComplaints();

  // GPS Auto-detect button
  const gpsBtn = document.getElementById('gps-btn');
  if (gpsBtn) {
    gpsBtn.addEventListener('click', async () => {
      gpsBtn.disabled = true;
      gpsBtn.innerText = 'Detecting...';
      try {
        gpsData = await window.mediaHandler.detectLocation();
        document.getElementById('location-input').value = gpsData.address;
        showToast("GPS Location auto-detected successfully!", "success");
      } catch (err) {
        showToast(err, "error");
      } finally {
        gpsBtn.disabled = false;
        gpsBtn.innerText = '📍 Auto-detect GPS';
      }
    });
  }

  // Microphone Record button
  const micBtn = document.getElementById('mic-btn');
  const audioPreview = document.getElementById('audio-preview');
  if (micBtn) {
    micBtn.addEventListener('click', async () => {
      if (!isRecording) {
        const success = await window.mediaHandler.startRecording(
          null,
          (base64, blob) => {
            recordedAudioBase64 = base64;
            audioPreview.src = URL.createObjectURL(blob);
            audioPreview.style.display = 'block';
            showToast("Audio recorded & attached successfully!", "success");
          }
        );
        if (success) {
          isRecording = true;
          micBtn.classList.add('recording');
          micBtn.innerText = '⏹ Stop Recording';
        }
      } else {
        window.mediaHandler.stopRecording();
        isRecording = false;
        micBtn.classList.remove('recording');
        micBtn.innerText = '🎤 Record Audio';
      }
    });
  }

  // Camera & Photo attachment
  const camBtn = document.getElementById('cam-btn');
  const snapBtn = document.getElementById('snap-btn');
  const videoEl = document.getElementById('camera-stream');
  const canvasEl = document.getElementById('camera-canvas');
  const photoPreview = document.getElementById('photo-preview');
  const photoFileInput = document.getElementById('photo-file');

  if (camBtn) {
    camBtn.addEventListener('click', async () => {
      const active = await window.mediaHandler.startCamera(videoEl);
      if (active && snapBtn) {
        snapBtn.style.display = 'inline-flex';
      }
    });
  }

  if (snapBtn) {
    snapBtn.addEventListener('click', () => {
      photoEvidenceBase64 = window.mediaHandler.snapPhoto(videoEl, canvasEl);
      if (photoEvidenceBase64) {
        photoPreview.src = photoEvidenceBase64;
        photoPreview.style.display = 'block';
        snapBtn.style.display = 'none';
        showToast("Photo evidence captured!", "success");
      }
    });
  }

  if (photoFileInput) {
    photoFileInput.addEventListener('change', async (e) => {
      const file = e.target.files[0];
      if (file) {
        photoEvidenceBase64 = await window.mediaHandler.fileToBase64(file);
        photoPreview.src = photoEvidenceBase64;
        photoPreview.style.display = 'block';
        showToast("Photo evidence uploaded!", "success");
      }
    });
  }

  // Submission Form Handling
  const form = document.getElementById('complaint-form');
  if (form) {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const submitBtn = document.getElementById('submit-btn');
      const category = document.getElementById('category-select').value;
      const description = document.getElementById('description-input').value.trim();
      const address = document.getElementById('location-input').value.trim() || gpsData.address;

      if (!description && !recordedAudioBase64) {
        showToast("Please enter a description or record voice audio.", "error");
        return;
      }

      submitBtn.disabled = true;
      submitBtn.innerHTML = `
        <span class="spinner-border spinner-border-sm" role="status"></span>
        AI Processing & Registering...
      `;

      try {
        const payload = {
          category,
          description,
          audio: recordedAudioBase64,
          photo_evidence: photoEvidenceBase64,
          latitude: gpsData.latitude,
          longitude: gpsData.longitude,
          address
        };

        const result = await apiFetch('/api/complaints/submit/', {
          method: 'POST',
          body: JSON.stringify(payload)
        });

        showToast("Grievance registered and AI processed!", "success");
        displaySubmissionReceipt(result.complaint);
        form.reset();
        recordedAudioBase64 = null;
        photoEvidenceBase64 = null;
        if (audioPreview) audioPreview.style.display = 'none';
        if (photoPreview) photoPreview.style.display = 'none';
        loadMyComplaints();
      } catch (err) {
        showToast(err.message, "error");
      } finally {
        submitBtn.disabled = false;
        submitBtn.innerText = "🚀 Submit Grievance to JanSetu";
      }
    });
  }
});

async function loadMyComplaints() {
  const container = document.getElementById('complaints-list');
  if (!container) return;

  try {
    const data = await apiFetch('/api/complaints/my/');
    const list = data.complaints || [];

    if (list.length === 0) {
      container.innerHTML = `<div class="text-muted p-4 text-center">No grievances submitted yet. Fill the intake form to file a new report.</div>`;
      return;
    }

    container.innerHTML = list.map(c => `
      <div class="glass-card mb-3" style="padding: 1.2rem;">
        <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 8px;">
          <div>
            <h4 style="color: var(--primary); font-weight: 700;">${c.complaint_id} <span class="badge badge-${c.status.toLowerCase().replace(' ', '-')}">${c.status}</span></h4>
            <p style="font-size: 0.85rem; color: var(--text-muted); margin-top: 4px;">Submitted on: ${new Date(c.created_at).toLocaleString()}</p>
          </div>
          <div>
            <span class="urgency-badge ${c.urgency_score >= 8 ? 'urgency-high' : c.urgency_score >= 5 ? 'urgency-med' : 'urgency-low'}">
              Urgency: ${c.urgency_score}/10
            </span>
          </div>
        </div>

        <div style="margin: 0.8rem 0;">
          <p><strong>Category:</strong> ${c.category}</p>
          <p><strong>AI Summary:</strong> ${c.summary || c.description}</p>
          <p style="font-size: 0.85rem; color: var(--text-muted);"><strong>Location:</strong> 📍 ${c.address}</p>
        </div>

        <div style="background: var(--bg-body); padding: 0.6rem 0.9rem; border-radius: 8px; font-size: 0.8rem; font-family: monospace; border: 1px solid var(--border-color); margin-bottom: 0.8rem;">
          <div><strong>Tracking PIN:</strong> <span style="letter-spacing: 2px; font-weight: bold; color: var(--secondary);">${c.complaint_pin}</span></div>
          <div style="word-break: break-all;"><strong>SHA-256 Hash:</strong> ${c.sha256_hash}</div>
        </div>

        <button class="btn btn-outline btn-sm" onclick="showComplaintDetails('${c.complaint_id}')">👁 View Full Timeline & Details</button>
      </div>
    `).join('');

    // Store in window cache for quick modal details view
    window.myComplaintsCache = list;
  } catch (err) {
    container.innerHTML = `<div class="text-danger p-3">Failed to load grievances: ${err.message}</div>`;
  }
}

function displaySubmissionReceipt(complaint) {
  const receiptBox = document.getElementById('submission-receipt');
  if (!receiptBox) return;

  receiptBox.innerHTML = `
    <div class="glass-card mb-4" style="border-left: 5px solid var(--success);">
      <h3 style="color: var(--success); display: flex; align-items: center; gap: 8px;">
        🎉 Grievance Registered & Processed by AI
      </h3>
      <p style="margin-top: 6px;">Your report has been analyzed, sanitized, and queued for validator review.</p>
      
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; margin-top: 1rem;">
        <div>
          <small class="text-muted">Grievance ID</small>
          <div style="font-size: 1.2rem; font-weight: bold; color: var(--primary);">${complaint.complaint_id}</div>
        </div>
        <div>
          <small class="text-muted">6-Digit Tracking PIN</small>
          <div style="font-size: 1.2rem; font-weight: bold; color: var(--secondary); font-family: monospace;">${complaint.complaint_pin}</div>
        </div>
        <div>
          <small class="text-muted">Assigned Urgency</small>
          <div>
            <span class="urgency-badge ${complaint.urgency_score >= 8 ? 'urgency-high' : complaint.urgency_score >= 5 ? 'urgency-med' : 'urgency-low'}">
              ${complaint.urgency_score} / 10
            </span>
          </div>
        </div>
      </div>

      <div style="margin-top: 1rem; padding: 0.8rem; background: var(--bg-body); border-radius: 8px; font-size: 0.82rem; font-family: monospace;">
        <strong>Cryptographic SHA-256 Hash:</strong><br>
        <span style="word-break: break-all; color: var(--text-muted);">${complaint.sha256_hash}</span>
      </div>
    </div>
  `;
  receiptBox.scrollIntoView({ behavior: 'smooth' });
}

function showComplaintDetails(cid) {
  const list = window.myComplaintsCache || [];
  const c = list.find(item => item.complaint_id === cid);
  if (!c) return;

  const modal = document.getElementById('details-modal');
  const body = document.getElementById('modal-body');
  if (!modal || !body) return;

  body.innerHTML = `
    <h3 style="color: var(--primary);">${c.complaint_id}</h3>
    <p><span class="badge badge-${c.status.toLowerCase().replace(' ', '-')}">${c.status}</span></p>

    <hr style="margin: 1rem 0; border: 0; border-top: 1px solid var(--border-color);">

    <p><strong>Category:</strong> ${c.category}</p>
    <p><strong>Original Submitted Description:</strong> ${c.original_description || c.description}</p>
    <p><strong>AI Sanitized Description (PII Removed):</strong> ${c.description}</p>
    <p><strong>AI Transcript:</strong> <em>${c.transcript || 'N/A'}</em></p>

    ${c.photo_evidence ? `<div style="margin: 1rem 0;"><p><strong>Photo Evidence:</strong></p><img src="${c.photo_evidence}" class="preview-img" style="max-height: 250px;"></div>` : ''}
    ${c.audio ? `<div style="margin: 1rem 0;"><p><strong>Audio Recording:</strong></p><audio controls src="${c.audio}" style="width: 100%;"></audio></div>` : ''}

    <div class="timeline">
      <div class="timeline-item">
        <div class="timeline-dot"></div>
        <div class="timeline-content">
          <strong>Intake & AI Processing</strong> - ${new Date(c.created_at).toLocaleString()}
          <p style="font-size: 0.85rem; color: var(--text-muted);">Complaint registered, PII removed, urgency scored as ${c.urgency_score}/10.</p>
        </div>
      </div>

      ${c.validator_remarks ? `
      <div class="timeline-item">
        <div class="timeline-dot" style="background: var(--info);"></div>
        <div class="timeline-content">
          <strong>Validator Action: ${c.status}</strong> (${c.validator_name || 'Validator'})
          <p style="font-size: 0.85rem;">Remarks: ${c.validator_remarks}</p>
        </div>
      </div>` : ''}

      ${c.official_remarks ? `
      <div class="timeline-item">
        <div class="timeline-dot" style="background: var(--success);"></div>
        <div class="timeline-content">
          <strong>Official Action: ${c.status}</strong> (${c.official_name || 'Official'})
          <p style="font-size: 0.85rem;">Remarks: ${c.official_remarks}</p>
        </div>
      </div>` : ''}
    </div>
  `;

  modal.classList.add('active');
}

function closeModal() {
  const modal = document.getElementById('details-modal');
  if (modal) modal.classList.remove('active');
}
