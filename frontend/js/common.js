/**
 * Shared UI helpers - sidebar, badges, date formatting.
 */

function renderSidebar(activePage) {
  const user = getUser();
  if (!user) return;

  const nav = document.getElementById('sidebar-nav');
  if (!nav) return;

  const pages = [
    { href: '/dashboard.html', label: 'Dashboard', id: 'dashboard' },
    { href: '/customers.html', label: 'Customers', id: 'customers' },
    { href: '/tickets.html', label: 'Tickets', id: 'tickets' },
    { href: '/chatbot.html', label: 'AI Chatbot', id: 'chatbot' },
  ];

  nav.innerHTML = pages
    .map(
      (p) =>
        `<a href="${p.href}" class="${activePage === p.id ? 'active' : ''}">${p.label}</a>`
    )
    .join('');

  const badge = document.getElementById('role-badge');
  if (badge) badge.textContent = user.role;

  const logoutBtn = document.getElementById('logout-btn');
  if (logoutBtn) logoutBtn.onclick = logout;
}

function formatDate(iso) {
  if (!iso) return '-';
  const d = new Date(iso);
  return d.toLocaleDateString() + ' ' + d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

function statusBadge(status) {
  const s = (status || '').replace(' ', '_');
  return `<span class="badge badge-${s}">${status}</span>`;
}

function priorityBadge(priority) {
  return `<span class="badge badge-${priority}">${priority}</span>`;
}

function sentimentBadge(sentiment) {
  return `<span class="badge badge-${sentiment}">${sentiment}</span>`;
}

function showAlert(containerId, message, type = 'error') {
  const el = document.getElementById(containerId);
  if (!el) return;
  el.innerHTML = `<div class="alert alert-${type}">${message}</div>`;
  setTimeout(() => { el.innerHTML = ''; }, 5000);
}
