const form = document.getElementById('scan-form');
const urlInput = document.getElementById('target-url');
const scanButton = document.getElementById('scan-button');
const statusMessage = document.getElementById('status-message');
const scoreValue = document.getElementById('score-value');
const scoreLabel = document.getElementById('score-label');
const checksContainer = document.getElementById('checks');
const responseStatus = document.getElementById('response-status');
const responseTime = document.getElementById('response-time');

function setStatusMessage(message, tone = 'warning') {
  statusMessage.textContent = message;
  statusMessage.classList.remove('hidden', 'border-amber-500/50', 'bg-amber-500/10', 'text-amber-200', 'border-rose-500/50', 'bg-rose-500/10', 'text-rose-200', 'border-emerald-500/50', 'bg-emerald-500/10', 'text-emerald-200');
  if (tone === 'error') {
    statusMessage.classList.add('border-rose-500/50', 'bg-rose-500/10', 'text-rose-200');
  } else if (tone === 'success') {
    statusMessage.classList.add('border-emerald-500/50', 'bg-emerald-500/10', 'text-emerald-200');
  } else {
    statusMessage.classList.add('border-amber-500/50', 'bg-amber-500/10', 'text-amber-200');
  }
  statusMessage.classList.remove('hidden');
}

function getStatusClass(status) {
  if (status === 'pass') return 'pass';
  if (status === 'warning') return 'warning';
  return 'fail';
}

function getStatusSymbol(status) {
  if (status === 'pass') return '✓';
  if (status === 'warning') return '⚠';
  return '✗';
}

function renderChecks(checks) {
  if (!checks || !checks.length) {
    checksContainer.innerHTML = '<p class="text-slate-400">No checks available yet.</p>';
    return;
  }

  checksContainer.innerHTML = checks.map((check) => {
    const statusClass = getStatusClass(check.status);
    const iconClass = statusClass;
    const scoreText = typeof check.score === 'number' ? `${check.score} pts` : '';
    return `
      <div class="check-item">
        <div class="meta">
          <span class="icon ${iconClass}">${getStatusSymbol(check.status)}</span>
          <div>
            <div class="label">${check.label}</div>
            <span class="message">${check.message}</span>
          </div>
        </div>
        <div class="score">${scoreText}</div>
      </div>
    `;
  }).join('');
}

function renderSummary(score, status) {
  scoreValue.textContent = score;
  if (status === 'good') {
    scoreLabel.textContent = 'Good';
    scoreLabel.className = 'mt-4 inline-flex rounded-full border border-emerald-500/40 bg-emerald-500/10 px-3 py-1 text-sm font-medium text-emerald-300';
  } else if (status === 'needs_improvement') {
    scoreLabel.textContent = 'Needs Improvement';
    scoreLabel.className = 'mt-4 inline-flex rounded-full border border-amber-500/40 bg-amber-500/10 px-3 py-1 text-sm font-medium text-amber-300';
  } else {
    scoreLabel.textContent = 'Poor';
    scoreLabel.className = 'mt-4 inline-flex rounded-full border border-rose-500/40 bg-rose-500/10 px-3 py-1 text-sm font-medium text-rose-300';
  }
}

async function scanWebsite(event) {
  event.preventDefault();
  const url = urlInput.value.trim();
  if (!url) {
    setStatusMessage('Please enter a valid website URL.', 'error');
    return;
  }

  scanButton.disabled = true;
  scanButton.innerHTML = '<span class="spinner"></span> Scanning...';
  setStatusMessage('Scanning website. This is a passive, non-intrusive check.', 'warning');
  checksContainer.innerHTML = '<p class="text-slate-400">Running checks...</p>';

  try {
    const response = await fetch('/api/scan', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url })
    });

    const result = await response.json();
    if (!response.ok) {
      throw new Error(result.detail || 'Scan request failed.');
    }

    renderSummary(result.score, result.status);
    renderChecks(result.checks);
    responseStatus.textContent = `Status: ${result.status_code}`;
    responseTime.textContent = `Time: ${result.response_time_ms} ms`;
    setStatusMessage(`Scan complete. Score: ${result.score}/100 (${result.status.replace('_', ' ')}).`, 'success');
  } catch (error) {
    scoreValue.textContent = '--';
    scoreLabel.textContent = 'Scan failed';
    scoreLabel.className = 'mt-4 inline-flex rounded-full border border-rose-500/40 bg-rose-500/10 px-3 py-1 text-sm font-medium text-rose-300';
    checksContainer.innerHTML = '<p class="text-rose-300">Unable to scan this URL. Please ensure it is a public HTTP or HTTPS site and that you are authorized to test it.</p>';
    setStatusMessage(error.message, 'error');
  } finally {
    scanButton.disabled = false;
    scanButton.textContent = 'Scan Website';
  }
}

form.addEventListener('submit', scanWebsite);

renderSummary('--', 'waiting');
checksContainer.innerHTML = '<p class="text-slate-400">Enter a URL to begin a passive website security scan.</p>';
