// Toast notification system
function showToast(message, type = 'info') {
  let container = document.getElementById('toast-container');
  if (!container) {
    container = document.createElement('div');
    container.id = 'toast-container';
    document.body.appendChild(container);
  }

  const toast = document.createElement('div');
  toast.className = `toast toast-${type}`;
  toast.innerHTML = `
    <span>${type === 'success' ? '✓' : type === 'error' ? '✕' : 'ℹ'}</span>
    <div>${message}</div>
  `;

  container.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(100%)';
    setTimeout(() => toast.remove(), 300);
  }, 4000);
}

// API Helper
async function apiFetch(endpoint, options = {}) {
  const token = localStorage.getItem('jansetu_token');
  const headers = options.headers || {};
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  if (!(options.body instanceof FormData)) {
    headers['Content-Type'] = 'application/json';
  }
  options.headers = headers;

  try {
    const response = await fetch(endpoint, options);
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || 'Server error occurred.');
    }
    return data;
  } catch (err) {
    console.error(`[API Error] ${endpoint}:`, err);
    throw err;
  }
}

// Auth State Helper
function getCurrentUser() {
  const userStr = localStorage.getItem('jansetu_user');
  if (!userStr) return null;
  try {
    return JSON.parse(userStr);
  } catch {
    return null;
  }
}

function checkAuth(requiredRole = null) {
  const user = getCurrentUser();
  const token = localStorage.getItem('jansetu_token');

  if (!token || !user) {
    window.location.href = '/login/';
    return false;
  }

  if (requiredRole && user.role !== requiredRole) {
    showToast(`Access Restricted. Redirecting to your ${user.role} portal.`, 'error');
    setTimeout(() => {
      window.location.href = `/${user.role}-dashboard/`;
    }, 1200);
    return false;
  }
  return user;
}

function logoutUser() {
  localStorage.removeItem('jansetu_token');
  localStorage.removeItem('jansetu_user');
  showToast('Logged out successfully.', 'info');
  setTimeout(() => {
    window.location.href = '/login/';
  }, 800);
}

// Theme Switcher
document.addEventListener('DOMContentLoaded', () => {
  const themeBtn = document.getElementById('theme-toggle');
  const savedTheme = localStorage.getItem('jansetu_theme') || 'light';
  document.documentElement.setAttribute('data-theme', savedTheme);

  if (themeBtn) {
    themeBtn.innerHTML = savedTheme === 'dark' ? '☀️' : '🌙';
    themeBtn.addEventListener('click', () => {
      const current = document.documentElement.getAttribute('data-theme');
      const target = current === 'dark' ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', target);
      localStorage.setItem('jansetu_theme', target);
      themeBtn.innerHTML = target === 'dark' ? '☀️' : '🌙';
    });
  }

  // Populate User Header info if logged in
  const user = getCurrentUser();
  const userGreeting = document.getElementById('nav-user-greeting');
  if (userGreeting && user) {
    userGreeting.innerHTML = `👤 <strong>${user.full_name}</strong> (${user.role.toUpperCase()})`;
  }
});
