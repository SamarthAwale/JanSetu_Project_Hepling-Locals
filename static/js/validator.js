document.addEventListener('DOMContentLoaded', () => {
  const user = checkAuth('validator');
  if (!user) return;

  loadPendingQueue();
});

async function loadPendingQueue() {
  const container = document.getElementById('pending-queue');
  if (!container) return;

  try {
    const data = await apiFetch('/api/complaints/pending/');
    const list = data.complaints || [];

    document.getElementById('pending-count').innerText = list.length;

    if (list.length === 0) {
      container.innerHTML = `
        <div class="glass-card text-center p-5">
          <div style="font-size: 3rem; margin-bottom: 1rem;">✅</div>
          <h3>All Pending Grievances Validated</h3>
          <p class="text-muted">There are currently no new complaints requiring verification.</p>
        </div>
      `;
      return;
    }

    container.innerHTML = list.map(c => `
      <div class="glass-card mb-4" style="border-left: 4px solid var(--accent);">
        <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 10px;">
          <div>
            <h3 style="color: var(--primary); font-weight: 700;">${c.complaint_id}</h3>
            <p style="font-size: 0.85rem; color: var(--text-muted);">Filed by: ${c.citizen_name} (${c.citizen_email}) | Submitted: ${new Date(c.created_at).toLocaleString()}</p>
          </div>
          <div>
            <span class="urgency-badge ${c.urgency_score >= 8 ? 'urgency-high' : c.urgency_score >= 5 ? 'urgency-med' : 'urgency-low'}">
              AI Urgency: ${c.urgency_score}/10
            </span>
          </div>
        </div>

        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 1.5rem; margin: 1.2rem 0;">
          <div>
            <h5 style="color: var(--secondary); margin-bottom: 6px;">📋 Grievance Summary & AI Inspection</h5>
            <p><strong>Category:</strong> <span class="badge badge-verified">${c.category}</span></p>
            <p style="margin-top: 6px;"><strong>AI Summary:</strong> ${c.summary}</p>
            <p style="margin-top: 6px;"><strong>Sanitized Description:</strong> ${c.description}</p>
            <p style="margin-top: 6px; font-size: 0.88rem; color: var(--text-muted);">📍 <strong>Location:</strong> ${c.address}</p>
          </div>

          <div>
            <h5 style="color: var(--secondary); margin-bottom: 6px;">🎙 Audio & Evidence Inspection</h5>
            ${c.transcript ? `<div style="background: var(--bg-body); padding: 0.8rem; border-radius: 8px; font-size: 0.85rem; border: 1px solid var(--border-color); margin-bottom: 8px;"><strong>Transcript:</strong> <em>${c.transcript}</em></div>` : '<p class="text-muted" style="font-size: 0.85rem;">No audio transcript attached.</p>'}
            ${c.audio ? `<audio controls src="${c.audio}" style="width: 100%; margin-bottom: 8px;"></audio>` : ''}
            ${c.photo_evidence ? `<img src="${c.photo_evidence}" class="preview-img" style="max-height: 180px; width: 100%; object-fit: cover;">` : ''}
          </div>
        </div>

        <div style="background: var(--bg-body); padding: 1rem; border-radius: 10px; border: 1px solid var(--border-color); display: flex; flex-direction: column; gap: 8px;">
          <label style="font-weight: 600; font-size: 0.88rem;">Validator Remarks / Observations:</label>
          <input type="text" id="remarks-${c.complaint_id}" class="form-control" placeholder="Enter verification notes or rejection reasoning...">

          <div style="display: flex; gap: 10px; margin-top: 6px; justify-content: flex-end;">
            <button class="btn btn-danger" onclick="submitValidation('${c.complaint_id}', 'reject')">✕ Reject Grievance</button>
            <button class="btn btn-success" onclick="submitValidation('${c.complaint_id}', 'verify')">✓ Verify & Forward to Official</button>
          </div>
        </div>
      </div>
    `).join('');
  } catch (err) {
    container.innerHTML = `<div class="text-danger p-3">Failed to load pending queue: ${err.message}</div>`;
  }
}

async function submitValidation(cid, action) {
  const remarksInput = document.getElementById(`remarks-${cid}`);
  const remarks = remarksInput ? remarksInput.value.trim() : '';

  if (action === 'reject' && !remarks) {
    showToast("Please enter a remark explaining why this complaint is being rejected.", "error");
    return;
  }

  try {
    const result = await apiFetch(`/api/complaints/${cid}/validate/`, {
      method: 'POST',
      body: JSON.stringify({
        action,
        validator_remarks: remarks || (action === 'verify' ? 'Verified as authentic grievance by Validator.' : 'Rejected.')
      })
    });

    showToast(result.message, "success");
    loadPendingQueue();
  } catch (err) {
    showToast(err.message, "error");
  }
}
