// ── Domain categories (mirrors parser.py) ─────────────────────────────────
const DOMAIN_CATEGORIES = {
  "facebook.com":"Social Media","instagram.com":"Social Media","twitter.com":"Social Media",
  "x.com":"Social Media","tiktok.com":"Social Media","linkedin.com":"Professional / Networking",
  "reddit.com":"Social Media","pinterest.com":"Social Media","whatsapp.com":"Messaging",
  "telegram.org":"Messaging","google.com":"Search & Productivity","bing.com":"Search & Productivity",
  "duckduckgo.com":"Search & Productivity","gmail.com":"Email & Productivity",
  "outlook.com":"Email & Productivity","docs.google.com":"Email & Productivity",
  "notion.so":"Email & Productivity","youtube.com":"Entertainment","netflix.com":"Entertainment",
  "spotify.com":"Entertainment","twitch.tv":"Entertainment","amazon.com":"Shopping",
  "ebay.com":"Shopping","jumia.co.ke":"Shopping","aliexpress.com":"Shopping",
  "paypal.com":"Finance & Banking","binance.com":"Finance & Crypto",
  "coursera.org":"Education","udemy.com":"Education","stackoverflow.com":"Technology & Dev",
  "github.com":"Technology & Dev","medium.com":"Education","wikipedia.org":"Education",
  "webmd.com":"Health","healthline.com":"Health",
  "doubleclick.net":"Tracker / Ad Network","googleadservices.com":"Tracker / Ad Network",
  "hotjar.com":"Tracker / Ad Network","facebook.net":"Tracker / Ad Network",
  "mixpanel.com":"Tracker / Analytics","segment.com":"Tracker / Analytics",
  "criteo.com":"Tracker / Ad Network","taboola.com":"Tracker / Ad Network",
  "bbc.com":"News & Media","cnn.com":"News & Media","aljazeera.com":"News & Media",
  "nation.africa":"News & Media","reuters.com":"News & Media",
};

const TRACKER_CATS = new Set(["Tracker / Ad Network","Tracker / Analytics","Tracker / CRM"]);
const SENSITIVE_CATS = new Set(["Health","Finance & Banking","Finance & Crypto","Tracker / Ad Network","Tracker / Analytics"]);

// ── Drag & Drop ───────────────────────────────────────────────────────────
const dropZone = document.getElementById('drop-zone');
const fileInput = document.getElementById('file-input');

dropZone.addEventListener('dragover', e => { e.preventDefault(); dropZone.classList.add('drag-over'); });
dropZone.addEventListener('dragleave', () => dropZone.classList.remove('drag-over'));
dropZone.addEventListener('drop', e => {
  e.preventDefault();
  dropZone.classList.remove('drag-over');
  const file = e.dataTransfer.files[0];
  if (file) uploadFile(file);
});
fileInput.addEventListener('change', e => {
  if (e.target.files[0]) uploadFile(e.target.files[0]);
});

// ── Upload to Flask backend ───────────────────────────────────────────────
function uploadFile(file) {
  showStatus(`Uploading ${file.name}...`);
  hideError();
  hideResults();

  const formData = new FormData();
  formData.append('file', file);

  fetch('/parse', { method: 'POST', body: formData })
    .then(res => res.json())
    .then(data => {
      if (data.error) { showError(data.error); return; }
      showResults(data, file.name);
    })
    .catch(err => showError('Could not connect to server: ' + err.message));
}

// ── Demo data ─────────────────────────────────────────────────────────────
function loadDemo() {
  const demoData = { "Browser History": [
    ...Array(80).fill(0).map((_,i) => ({ url: "https://youtube.com/watch?v="+i, title: "YouTube Video "+i, time_usec: 0 })),
    ...Array(40).fill(0).map((_,i) => ({ url: "https://instagram.com/p/"+i, title: "Instagram Post", time_usec: 0 })),
    ...Array(30).fill(0).map((_,i) => ({ url: "https://github.com/repo"+i, title: "GitHub Repo", time_usec: 0 })),
    ...Array(25).fill(0).map((_,i) => ({ url: "https://stackoverflow.com/q/"+i, title: "Stack Overflow", time_usec: 0 })),
    ...Array(20).fill(0).map((_,i) => ({ url: "https://netflix.com/watch/"+i, title: "Netflix", time_usec: 0 })),
    ...Array(15).fill(0).map((_,i) => ({ url: "https://doubleclick.net/pixel/"+i, title: "", time_usec: 0 })),
    ...Array(12).fill(0).map((_,i) => ({ url: "https://hotjar.com/track/"+i, title: "", time_usec: 0 })),
    ...Array(10).fill(0).map((_,i) => ({ url: "https://webmd.com/article/"+i, title: "WebMD Article", time_usec: 0 })),
    ...Array(8).fill(0).map((_,i) => ({ url: "https://binance.com/trade/"+i, title: "Binance", time_usec: 0 })),
    ...Array(18).fill(0).map((_,i) => ({ url: "https://reddit.com/r/"+i, title: "Reddit", time_usec: 0 })),
    ...Array(22).fill(0).map((_,i) => ({ url: "https://google.com/search?q="+i, title: "Google Search", time_usec: 0 })),
    ...Array(14).fill(0).map((_,i) => ({ url: "https://coursera.org/learn/"+i, title: "Coursera", time_usec: 0 })),
    ...Array(7).fill(0).map((_,i) => ({ url: "https://jumia.co.ke/product/"+i, title: "Jumia", time_usec: 0 })),
  ]};

  const blob = new Blob([JSON.stringify(demoData)], { type: 'application/json' });
  const file = new File([blob], 'demo_BrowserHistory.json', { type: 'application/json' });
  uploadFile(file);
}

// ── Helpers ───────────────────────────────────────────────────────────────
function catClass(cat) {
  if (cat && cat.includes('Tracker')) return 'cat-tracker';
  if (cat && (cat.includes('Social') || cat.includes('Messaging'))) return 'cat-social';
  return 'cat-default';
}

function showStatus(msg) {
  document.getElementById('status-bar').classList.add('visible');
  document.getElementById('status-text').textContent = msg;
}
function hideStatus() { document.getElementById('status-bar').classList.remove('visible'); }
function showError(msg) {
  hideStatus();
  const el = document.getElementById('error-box');
  el.textContent = '⚠ ' + msg;
  el.classList.add('visible');
}
function hideError() { document.getElementById('error-box').classList.remove('visible'); }
function hideResults() { document.getElementById('results').classList.remove('visible'); }

// ── Render results ────────────────────────────────────────────────────────
let catChartInstance = null;
let scoreChartInstance = null;

function showResults(data, filename) {
  hideStatus();
  document.getElementById('results').classList.add('visible');
  document.getElementById('results-meta').textContent = `${filename} · ${data.format_detected}`;

  // Score
  const score = data.scoring?.score ?? 0;
  const risk = data.scoring?.risk_level ?? '';
  const summary = data.scoring?.summary ?? '';

  document.getElementById('score-value').textContent = score;
  document.getElementById('score-summary').textContent = summary;

  const riskEl = document.getElementById('score-risk');
  riskEl.textContent = risk;
  riskEl.className = 'score-risk';
  if (risk === 'High Risk') riskEl.classList.add('risk-high');
  else if (risk === 'Medium Risk') riskEl.classList.add('risk-medium');
  else riskEl.classList.add('risk-low');

  // Score donut chart
  if (scoreChartInstance) scoreChartInstance.destroy();
  const sCtx = document.getElementById('scoreChart').getContext('2d');
  scoreChartInstance = new Chart(sCtx, {
    type: 'doughnut',
    data: {
      datasets: [{
        data: [score, 100 - score],
        backgroundColor: [score >= 70 ? '#ff3366' : score >= 40 ? '#ffb400' : '#00ff88', '#1a1a25'],
        borderWidth: 0,
      }]
    },
    options: {
      cutout: '78%',
      plugins: { legend: { display: false }, tooltip: { enabled: false } },
      animation: { animateRotate: true, duration: 1200 }
    }
  });

  // Stats
  document.getElementById('stat-visits').textContent = data.total_visits.toLocaleString();
  document.getElementById('stat-domains').textContent = data.unique_domains.toLocaleString();
  document.getElementById('stat-trackers').textContent = data.tracker_count.toLocaleString();
  document.getElementById('stat-sensitive').textContent = data.sensitive_count.toLocaleString();

  // Category bars
  const catContainer = document.getElementById('category-bars');
  catContainer.innerHTML = '';
  const cats = Object.entries(data.category_counts).sort((a,b) => b[1]-a[1]).slice(0,8);
  const maxCat = cats[0]?.[1] || 1;
  cats.forEach(([cat, count]) => {
    const pct = Math.round((count / maxCat) * 100);
    const fillClass = cat.includes('Tracker') ? 'tracker' : (cat.includes('Social') || cat.includes('Messaging')) ? 'social' : '';
    catContainer.innerHTML += `
      <div class="cat-bar-row">
        <div class="cat-bar-label">${cat}</div>
        <div class="cat-bar-track">
          <div class="cat-bar-fill ${fillClass}" data-pct="${pct}" style="width:0%"></div>
        </div>
        <div class="cat-bar-count">${count}</div>
      </div>`;
  });
  setTimeout(() => {
    document.querySelectorAll('.cat-bar-fill').forEach(el => {
      el.style.width = el.dataset.pct + '%';
    });
  }, 100);

  // Pie chart
  if (catChartInstance) catChartInstance.destroy();
  const cCtx = document.getElementById('catChart').getContext('2d');
  catChartInstance = new Chart(cCtx, {
    type: 'doughnut',
    data: {
      labels: cats.map(([k]) => k),
      datasets: [{
        data: cats.map(([,v]) => v),
        backgroundColor: ['#00ff88','#ff3366','#3366ff','#ffcc00','#aa44ff','#ff8800','#00ccff','#ff44aa'],
        borderWidth: 0,
      }]
    },
    options: {
      responsive: true,
      plugins: {
        legend: { position: 'bottom', labels: { color: '#6b6b80', font: { size: 11 }, boxWidth: 12 } }
      }
    }
  });

  // Top domains
  const domainList = document.getElementById('domain-list');
  domainList.innerHTML = `<div class="domain-row header"><span>Domain</span><span>Category</span><span>Visits</span></div>`;
  Object.entries(data.top_domains).forEach(([domain, count]) => {
    const cat = DOMAIN_CATEGORIES[domain] || 'Uncategorized';
    domainList.innerHTML += `
      <div class="domain-row">
        <span class="domain-name">${domain}</span>
        <span class="domain-cat ${catClass(cat)}">${cat}</span>
        <span class="domain-count">${count}</span>
      </div>`;
  });

  // Records
  const recordsTable = document.getElementById('records-table');
  recordsTable.innerHTML = `<div class="records-row header"><span>Title</span><span>URL</span><span>Category</span></div>`;
  data.records.slice(0, 50).forEach(r => {
    recordsTable.innerHTML += `
      <div class="records-row">
        <span class="record-title">${r.title || '—'}</span>
        <span class="record-url">${r.url}</span>
        <span class="domain-cat ${catClass(r.category)}">${r.category}</span>
      </div>`;
  });

// Show AI profile
  if (data.ai_profile) {
    document.getElementById('profile-box').style.display = 'block';
    document.getElementById('profile-loading').style.display = 'none';
    document.getElementById('profile-text').textContent = data.ai_profile;
  }
}

// ── Download Report ───────────────────────────────────────────────────────
function downloadReport() {
  const score = document.getElementById('score-value').textContent;
  const risk = document.getElementById('score-risk').textContent;
  const summary = document.getElementById('score-summary').textContent;
  const profile = document.getElementById('profile-text').textContent;
  const visits = document.getElementById('stat-visits').textContent;
  const domains = document.getElementById('stat-domains').textContent;
  const trackers = document.getElementById('stat-trackers').textContent;
  const sensitive = document.getElementById('stat-sensitive').textContent;

  const report = `
DIGITAL PAPER TRAIL — PRIVACY AUDIT REPORT
===========================================
Generated: ${new Date().toLocaleString()}

PRIVACY RISK SCORE: ${score}/100
RISK LEVEL: ${risk}

SUMMARY
-------
${summary}

STATISTICS
----------
Total Visits:     ${visits}
Unique Domains:   ${domains}
Tracker Hits:     ${trackers}
Sensitive Visits: ${sensitive}

DATA BROKER PROFILE
-------------------
${profile}

===========================================
Digital Paper Trail | No data was stored or transmitted.
  `.trim();

  const blob = new Blob([report], { type: 'text/plain' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'privacy_audit_report.txt';
  a.click();
  URL.revokeObjectURL(url);
}