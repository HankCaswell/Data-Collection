from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import markdownify
import time
import re
import os 

# Base URL of the website
BASE_URL = "https://theveteranpro.com"

# Set to track visited URLs (to avoid duplicates)
visited_urls = set()

def get_all_links(driver):
    """Extracts all internal links from the current page."""
    links = set()
    elements = driver.find_elements(By.TAG_NAME, "a")  # Find all <a> tags
    
    for elem in elements:
        href = elem.get_attribute("href")
        if href and BASE_URL in href:  # Ensure it's an internal link
            links.add(href)
    
    return links

def scrape_page(driver, url):
    """Scrapes a given page and saves it as Markdown."""
    if url in visited_urls:
        return  # Skip if already visited
    visited_urls.add(url)
    
    print(f"📥 Scraping {url}...")

    driver.get(url)
    time.sleep(10)  # Allow JavaScript content to load

    # Extract page title
    title = driver.title.strip()
    
    # Extract main content
    try:
        content_element = driver.find_element(By.TAG_NAME, "main")  # Adjust if needed
    except:
        content_element = driver.find_element(By.TAG_NAME, "body")  # Fallback
    
    content_html = content_element.get_attribute("outerHTML")

    # Convert HTML to Markdown
    markdown_text = markdownify.markdownify(content_html, heading_style="ATX")

    # Generate a filename
    safe_title = re.sub(r'[^a-zA-Z0-9]', '_', title.lower())[:50]  # Limit filename length
    filename = os.path.join("data",f"{safe_title}.md")
    
    # Save to a Markdown file
    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"# {title}\n\n{markdown_text}\n\n[🔗 Source]({url})")

    print(f"✅ Saved {title} as {filename}")

def crawl_website(start_url):
    """Crawls the entire website starting from a base URL."""
    options = Options()
    options.add_argument("--headless")  # Run in background
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)

    # Start at the base page
    driver.get(start_url)
    time.sleep(5)  # Allow initial page load

    # Get all internal links
    all_links = get_all_links(driver)
    print(f"🔍 Found {len(all_links)} pages to scrape.")

    # Visit and scrape each link
    for link in all_links:
        scrape_page(driver, link)

    driver.quit()
    print("🎉 Completed scraping the website!")

# Run the crawler


crawl_website('https://www.theveteranpro.com')
