# app.py
from flask import Flask, render_template, request, jsonify, send_from_directory
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import time
import requests
import os
from urllib.parse import urljoin, urlparse
from scraper import scrape_website  # 👈 Import the scraper logic
# from test_runner import run_test     # 👈 Import optional screenshot runner (used by /test)

app = Flask(__name__, static_folder="static", template_folder="templates")


# Helper: normalize URLs and ignore mailto/tel
def is_valid_link(href):
    if not href:
        return False
    parsed = urlparse(href)
    if parsed.scheme in ("mailto", "tel", "javascript", "") and not parsed.netloc:
        return False
    return True


@app.route('/')
def home():
    return render_template('index.html')


# 🧩 Original full-featured site tester (kept intact)
@app.route('/test-site', methods=['POST'])
def test_site():
    data = request.get_json()
    url = data.get("url")
    if not url:
        return jsonify({"error": "No URL provided"}), 400

    # Add scheme if missing
    if not urlparse(url).scheme:
        url = "http://" + url

    # Selenium options
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")  # headless
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1366,768")

    driver = webdriver.Chrome(
        service=webdriver.chrome.service.Service(ChromeDriverManager().install()),
        options=chrome_options
    )

    results = {"url": url}
    start = time.time()
    try:
        driver.get(url)
    except Exception as e:
        driver.quit()
        return jsonify({"error": f"Failed to load URL: {e}"}), 500

    load_time = round(time.time() - start, 3)
    results.update({
        "title": driver.title,
        "load_time_sec": load_time,
    })

    # collect links
    anchors = driver.find_elements(By.TAG_NAME, "a")
    links = []
    for a in anchors:
        href = a.get_attribute("href")
        if href and is_valid_link(href):
            links.append(href)

    # Deduplicate
    links = list(dict.fromkeys(links))
    results["total_links_found"] = len(links)

    broken = []
    checked = 0
    for link in links:
        try:
            # Use HEAD then fall back to GET if HEAD isn't allowed
            r = requests.head(link, allow_redirects=True, timeout=5)
            status = r.status_code
            if status >= 400:
                r = requests.get(link, allow_redirects=True, timeout=5)
                status = r.status_code
            if status >= 400:
                broken.append({"url": link, "status": status})
        except Exception:
            broken.append({"url": link, "status": "error"})
        checked += 1
        # optional: limit checks to first 100 links to keep it fast
        if checked >= 100:
            break

    results["broken_links"] = broken
    results["broken_count"] = len(broken)

    # screenshot
    os.makedirs("static", exist_ok=True)
    screenshot_path = os.path.join("static", "screenshot.png")
    try:
        driver.save_screenshot(screenshot_path)
        results["screenshot"] = "/" + screenshot_path.replace(os.path.sep, "/")
    except Exception:
        results["screenshot"] = None

    # quick checks: has forms, images, H1 count
    results["forms_count"] = len(driver.find_elements(By.TAG_NAME, "form"))
    results["images_count"] = len(driver.find_elements(By.TAG_NAME, "img"))
    results["h1_count"] = len(driver.find_elements(By.TAG_NAME, "h1"))

    driver.quit()
    return jsonify(results)


# 🧠 Optional lightweight test (uses test_runner.py)
@app.route('/test', methods=['POST'])
def test_website():
    url = request.form.get('url')
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    screenshot_path = run_test(url)
    if screenshot_path:
        return jsonify({'status': 'success', 'screenshot': '/' + screenshot_path})
    else:
        return jsonify({'status': 'error', 'message': 'Could not test website.'})


# 🧩 NEW Web Scraper route (uses scraper.py)
@app.route('/scrape', methods=['POST'])
def scrape():
    url = request.form.get('url')
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    data = scrape_website(url)
    return jsonify(data)


# Serve static screenshots (unchanged)
@app.route('/static/<path:filename>')
def static_files(filename):
    return send_from_directory('static', filename)


if __name__ == "__main__":
    os.makedirs('static/screenshots', exist_ok=True)
    app.run(debug=True, port=5000)
