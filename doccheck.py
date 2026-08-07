import os
import re
import sys
import argparse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests

# Regular expression to extract Markdown links: [text](url)
MARKDOWN_LINK_REGEX = re.compile(r'\[([^\]]+)\]\(((https?://[^\s)]+))\)')

def extract_links_from_file(file_path):
    """Extracts all external HTTP/HTTPS links from a file."""
    links = []
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line_num, line in enumerate(f, 1):
                matches = MARKDOWN_LINK_REGEX.findall(line)
                for match in matches:
                    # match is a tuple: (link_text, url)
                    url = match[1]
                    links.append({'file': file_path, 'line': line_num, 'url': url})
    except Exception as e:
        print(f" Could not read file {file_path}: {e}")
    return links

def check_single_url(link_item):
    """Pings a single URL to verify if it is alive."""
    url = link_item['url']
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
    
    try:
        # Use HEAD request first because it's faster, fallback to GET if HEAD fails
        response = requests.head(url, headers=headers, timeout=5, allow_redirects=True)
        if response.status_code >= 400:
            response = requests.get(url, headers=headers, timeout=5, allow_redirects=True)
            
        if response.status_code >= 400:
            link_item['status'] = 'BROKEN'
            link_item['code'] = response.status_code
            return link_item
    except requests.RequestException:
        link_item['status'] = 'DEAD'
        link_item['code'] = 'No Response/Timeout'
        return link_item
        
    return None  # Link is working perfectly

def main():
    parser = argparse.ArgumentParser(description="Scan Markdown documentation for dead or broken links.")
    parser.add_argument("dir", nargs="?", default=".", help="Directory containing Markdown files (default: current directory)")
    parser.add_argument("-w", "--workers", type=int, default=10, help="Number of concurrent threads to use (default: 10)")
    
    args = parser.parse_args()
    target_dir = Path(args.dir)

    if not target_dir.is_dir():
        print(f"Error: {target_dir} is not a valid directory.")
        sys.exit(1)

    print(f"🔍 Scanning for Markdown files in: {target_dir.resolve()}")
    
    # 1. Find all Markdown files
    md_files = list(target_dir.glob('**/*.md'))
    if not md_files:
        print(" No Markdown (.md) files found.")
        sys.exit(0)

    # 2. Extract links
    all_links = []
    for md_file in md_files:
        all_links.extend(extract_links_from_file(md_file))

    if not all_links:
        print(" No external links found in documentation.")
        sys.exit(0)

    print(f"🔗 Found {len(all_links)} links. Validating statuses simultaneously...")

    # 3. Check links using multi-threading for speed
    broken_links = []
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        results = executor.map(check_single_url, all_links)
        for result in results:
            if result:
                broken_links.append(result)

    # 4. Report results
    print("\nScan Report:")
    if broken_links:
        print(f" Found {len(broken_links)} broken link(s):\n")
        for bl in broken_links:
            relative_path = os.path.relpath(bl['file'], start=target_dir)
            print(f"    File: {relative_path} (Line {bl['line']})")
            print(f"      URL:  {bl['url']}")
            print(f"      Issue: Status [{bl['code']}]\n")
        sys.exit(1)  # Exit code 1 indicates a failure (perfect for CI/CD pipelines)
    else:
        print("Success! All links are alive and healthy.")
        sys.exit(0)

if __name__ == "__main__":
    main()