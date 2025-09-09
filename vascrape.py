import os
import re
import time
import requests
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import markdownify

# Base URL for VA website
VA_BASE_URL = "https://www.va.gov"

# Input Markdown file path
input_markdown_file = "VASources/about_gi_bill_benefits___veterans_affairs.md"

# Output directory for scraped Markdown files
output_dir = "VASources2"
os.makedirs(output_dir, exist_ok=True)  # Ensure the directory exists

# Track visited URLs to avoid duplicates
visited_urls = set()


def extract_links_from_markdown(file_path):
    """
    Extracts all unique links from the given Markdown file.
    Converts relative URLs to absolute URLs based on the VA_BASE_URL.
    """
    links = set()
    with open(file_path, "r", encoding="utf-8") as file:
        content = file.read()
        # Find all markdown links
        markdown_links = re.findall(r'\[.*?\]\((.*?)\)', content)
        for link in markdown_links:
            # Convert relative URLs to absolute URLs
            if link.startswith('/'):
                full_url = urljoin(VA_BASE_URL, link)
                links.add(full_url)
            elif link.startswith('http'):
                links.add(link)
    return links


def save_markdown(content, url):
    """
    Saves the given content to a Markdown file named based on the URL path inside VASources2/.
    """
    # Parse the URL to create a valid filename
    parsed_url = urlparse(url)
    path = parsed_url.path.strip('/')
    if not path:
        path = 'index'
    filename = f"{path.replace('/', '_')}.md"
    file_path = os.path.join(output_dir, filename)
    
    with open(file_path, "w", encoding="utf-8") as file:
        file.write(content)
    print(f"✅ Saved content from {url} to {file_path}")


def scrape_page(url):
    """
    Scrapes the content of the given URL and saves it as a Markdown file inside VASources2/.
    """
    if url in visited_urls:
        print(f"🔹 Already visited {url}, skipping.")
        return
    visited_urls.add(url)
    
    print(f"📥 Scraping {url}...")
    try:
        response = requests.get(url)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"❌ Failed to retrieve {url}: {e}")
        return
    
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # Find the main content area; adjust the selector as needed
    main_content = soup.find('main')
    if not main_content:
        print(f"⚠️ No main content found for {url}, skipping.")
        return
    
    # Convert the HTML content to Markdown
    markdown_content = markdownify.markdownify(str(main_content), heading_style="ATX")
    
    # Add the source URL at the end of the Markdown content
    markdown_content += f"\n\n[🔗 Source]({url})"
    
    # Save the Markdown content to a file inside VASources2/
    save_markdown(markdown_content, url)
    
    # Extract and process links within this page
    page_links = {a['href'] for a in main_content.find_all('a', href=True)}
    for link in page_links:
        # Convert relative URLs to absolute URLs
        if link.startswith('/'):
            full_url = urljoin(VA_BASE_URL, link)
            if VA_BASE_URL in full_url:
                scrape_page(full_url)
        elif link.startswith('http') and VA_BASE_URL in link:
            scrape_page(link)


if __name__ == "__main__":
    # Extract links from the initial Markdown file
    initial_links = extract_links_from_markdown(input_markdown_file)
    print(f"🔍 Found {len(initial_links)} unique links to scrape.")

    # Scrape each link
    for link in initial_links:
        scrape_page(link)

    print("🎉 Scraping complete. All Markdown files saved in VASources2/")
