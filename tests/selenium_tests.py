import os
import time
import glob
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

def clear_screenshots():
    """Delete all old screenshots before a new test"""
    os.makedirs('static/screenshots', exist_ok=True)
    for f in glob.glob('static/screenshots/*'):
        os.remove(f)

def run_test(url):
    """Run Selenium test and take a fresh screenshot"""
    clear_screenshots()

    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)

    try:
        driver.get(url)
        time.sleep(4)  # wait for the site to load
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)

        # unique filename (timestamp-based)
        filename = f"{int(time.time())}_{url.replace('https://', '').replace('http://', '').replace('/', '_')}.png"
        screenshot_path = f"static/screenshots/{filename}"

        driver.save_screenshot(screenshot_path)
        print(f"✅ Screenshot saved: {screenshot_path}")
        return screenshot_path
    except Exception as e:
        print(f"❌ Error testing {url}: {e}")
        return None
    finally:
        driver.quit()
