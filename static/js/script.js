// static/js/script.js
document.getElementById('runBtn').addEventListener('click', runTest);

async function runTest() {
  const url = document.getElementById('urlInput').value.trim();
  if (!url) return alert('Please enter a URL');

  const loader = document.getElementById('loader');
  const resultBox = document.getElementById('result');
  loader.classList.remove('hide');
  resultBox.classList.add('hide');
  loader.textContent = "🔄 Running tests... (this may take 5-20s)";

  try {
    const res = await fetch('/test-site', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url })
    });
    const data = await res.json();
    loader.classList.add('hide');

    if (res.status !== 200) {
      resultBox.innerHTML = `<div style="color:#ffbdbd">Error: ${data.error || JSON.stringify(data)}</div>`;
      resultBox.classList.remove('hide');
      return;
    }

    let html = `
      <div><strong>URL:</strong> ${data.url}</div>
      <div><strong>Title:</strong> ${data.title || '—'}</div>
      <div><strong>Load time:</strong> ${data.load_time_sec}s</div>
      <div><strong>Links found:</strong> ${data.total_links_found}</div>
      <div><strong>Broken links:</strong> ${data.broken_count}</div>
      <div class="badge">Forms: ${data.forms_count}</div>
      <div class="badge">Images: ${data.images_count}</div>
      <div class="badge">H1: ${data.h1_count}</div>
    `;

    if (data.broken_count && data.broken_links && data.broken_links.length) {
      html += `<div style="margin-top:10px"><strong>Broken links (sample):</strong><ul class="broken-list">`;
      data.broken_links.slice(0, 30).forEach(b => {
        html += `<li>${b.url} — ${b.status}</li>`;
      });
      html += `</ul></div>`;
    }

    if (data.screenshot) {
      html += `<div style="margin-top:10px"><strong>Screenshot:</strong><br><img src="${data.screenshot}" alt="screenshot"></div>`;
    }

    resultBox.innerHTML = html;
    resultBox.classList.remove('hide');
  } catch (err) {
    loader.classList.add('hide');
    resultBox.innerHTML = `<div style="color:#ffbdbd">Request failed: ${err}</div>`;
    resultBox.classList.remove('hide');
  }
}
