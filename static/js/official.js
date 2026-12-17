document.addEventListener('DOMContentLoaded', () => {
  const user = checkAuth('official');
  if (!user) return;

  loadOfficialQueue();
  loadAnalytics();

  // Search & Filter listeners
  const searchInput = document.getElementById('search-input');
  const catFilter = document.getElementById('category-filter');
  const urgencyFilter = document.getElementById('urgency-filter');
  const statusFilter = document.getElementById('status-filter');

  const triggerFilter = () => loadOfficialQueue();

  if (searchInput) searchInput.addEventListener('input', triggerFilter);
  if (catFilter) catFilter.addEventListener('change', triggerFilter);
  if (urgencyFilter) urgencyFilter.addEventListener('change', triggerFilter);
  if (statusFilter) statusFilter.addEventListener('change', triggerFilter);
});

async function loadAnalytics() {
  try {
    const data = await apiFetch('/api/analytics/');
    if (document.getElementById('stat-total')) document.getElementById('stat-total').innerText = data.total_complaints;
    if (document.getElementById('stat-pending')) document.getElementById('stat-pending').innerText = data.status_counts['Pending Validation'] || 0;
    if (document.getElementById('stat-verified')) document.getElementById('stat-verified').innerText = data.status_counts['Verified'] || 0;
    if (document.getElementById('stat-resolved')) document.getElementById('stat-resolved').innerText = data.status_counts['Resolved'] || 0;
    if (document.getElementById('stat-avg-urgency')) document.getElementById('stat-avg-urgency').innerText = `${data.average_urgency_score} / 10`;
  } catch (err) {
    console.warn("Analytics error:", err);
  }
}

async function loadOfficialQueue() {
  const container = document.getElementById('official-queue');
  if (!container) return;

  const search = document.getElementById('search-input')?.value || '';
  const category = document.getElementById('category-filter')?.value || '';
  const minUrgency = document.getElementById('urgency-filter')?.value || '';
  const status = document.getElementById('status-filter')?.value || '';

  const params = new URLSearchParams();
  if (search) params.append('search', search);
  if (category && category !== 'All') params.append('category', category);
  if (minUrgency) params.append('min_urgency', minUrgency);
  if (status) params.append('status', status);

  try {
    const data = await apiFetch(`/api/complaints/verified/?${params.toString()}`);
    const list = data.complaints || [];

    if (list.length === 0) {
      container.innerHTML = `
        <div class="glass-card text-center p-5">
          <h3>No Complaints Match Your Criteria</h3>
          <p class="text-muted">Try adjusting search filters or selecting 'All Categories'.</p>
        </div>
      `;
      return;
    }

    container.innerHTML = list.map(c => `
      <div class="glass-card mb-4" style="border-left: 4px solid ${c.status === 'Resolved' ? 'var(--success)' : 'var(--primary)'};">
        <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 10px;">
          <div>
            <h3 style="color: var(--primary); font-weight: 700;">
              ${c.complaint_id} 
              <span class="badge badge-${c.status.toLowerCase().replace(' ', '-')}">${c.status}</span>
            </h3>
            <p style="font-size: 0.85rem; color: var(--text-muted);">
              Citizen: ${c.citizen_name} | Location: 📍 ${c.address} | Date: ${new Date(c.created_at).toLocaleDateString()}
            </p>
          </div>
          <div>
            <span class="urgency-badge ${c.urgency_score >= 8 ? 'urgency-high' : c.urgency_score >= 5 ? 'urgency-med' : 'urgency-low'}">
              Urgency: ${c.urgency_score}/10
            </span>
          </div>
        </div>

        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 1.5rem; margin: 1.2rem 0;">
          <div>
            <p><strong>Category:</strong> ${c.category}</p>
            <p style="margin-top: 4px;"><strong>AI Summary:</strong> ${c.summary}</p>
            <p style="margin-top: 4px;"><strong>Sanitized Description:</strong> ${c.description}</p>
            ${c.validator_remarks ? `<div style="margin-top: 8px; font-size: 0.85rem; background: var(--bg-body); padding: 0.5rem 0.8rem; border-radius: 6px;"><strong>Validator Remarks:</strong> ${c.validator_remarks} (${c.validator_name || 'Validator'})</div>` : ''}
          </div>

          <div>
            ${c.photo_evidence ? `<p><strong>Photo Evidence:</strong></p><img src="${c.photo_evidence}" class="preview-img" style="max-height: 160px; object-fit: cover;">` : '<p class="text-muted" style="font-size: 0.85rem;">No photo evidence attached.</p>'}
            ${c.audio ? `<p style="margin-top: 6px;"><strong>Audio File:</strong></p><audio controls src="${c.audio}" style="width: 100%;"></audio>` : ''}
          </div>
        </div>

        ${c.status === 'Resolved' ? `
          <div style="background: rgba(16, 185, 129, 0.1); border: 1px solid var(--success); padding: 0.9rem; border-radius: 8px;">
            <strong style="color: var(--success);">✓ Resolved by Official (${c.official_name || 'Official'})</strong>
            <p style="font-size: 0.9rem; margin-top: 4px;"><strong>Action Taken & Remarks:</strong> ${c.official_remarks}</p>
            <p style="font-size: 0.78rem; color: var(--text-muted); margin-top: 4px;">Resolved at: ${new Date(c.updated_at).toLocaleString()}</p>
          </div>
        ` : `
          <div style="background: var(--bg-body); padding: 1rem; border-radius: 10px; border: 1px solid var(--border-color); display: flex; flex-direction: column; gap: 8px;">
            <label style="font-weight: 600; font-size: 0.88rem;">Official Action & Resolution Remarks:</label>
            <input type="text" id="official-remarks-${c.complaint_id}" class="form-control" placeholder="Enter resolution details e.g. Inspection completed, repair crew dispatched...">

            <div style="display: flex; gap: 10px; margin-top: 6px; justify-content: flex-end;">
              <button class="btn btn-success" onclick="resolveGrievance('${c.complaint_id}')">✓ Mark Grievance as Resolved</button>
            </div>
          </div>
        `}
      </div>
    `).join('');
  } catch (err) {
    container.innerHTML = `<div class="text-danger p-3">Failed to load verified queue: ${err.message}</div>`;
  }
}

async function resolveGrievance(cid) {
  const remarksInput = document.getElementById(`official-remarks-${cid}`);
  const remarks = remarksInput ? remarksInput.value.trim() : '';

  if (!remarks) {
    showToast("Please enter official resolution remarks before marking as resolved.", "error");
    return;
  }

  try {
    const result = await apiFetch(`/api/complaints/${cid}/resolve/`, {
      method: 'POST',
      body: JSON.stringify({ official_remarks: remarks })
    });

    showToast(result.message, "success");
    loadOfficialQueue();
    loadAnalytics();
  } catch (err) {
    showToast(err.message, "error");
  }
}
