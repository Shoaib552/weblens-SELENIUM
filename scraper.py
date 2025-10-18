import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

def scrape_website(url):
    """Scrape website details using Selenium"""
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)

    try:
        driver.get(url)
        time.sleep(3)  # Wait for content to load

        # Extract basic info
        title = driver.title or "No Title Found"

        try:
            meta_desc = driver.find_element("xpath", "//meta[@name='description']").get_attribute("content")
        except:
            meta_desc = "No Meta Description Found"

        # Extract all headings
        headings = []
        for tag in ["h1", "h2", "h3"]:
            elements = driver.find_elements("tag name", tag)
            for el in elements:
                if el.text.strip():
                    headings.append({tag: el.text.strip()})

        # Extract all links
        links = [a.get_attribute("href") for a in driver.find_elements("tag name", "a") if a.get_attribute("href")]

        return {
            "url": url,
            "title": title,
            "meta_description": meta_desc,
            "headings": headings[:10],  # limit to top 10
            "links": links[:10]         # limit to top 10
        }

    except Exception as e:
        return {"error": str(e)}

    finally:
        driver.quit()
