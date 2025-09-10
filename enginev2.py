from googlesearch import search
from newspaper import Article
from weasyprint import HTML
import time
import hashlib
import os
import requests

def get_google_results(query, num=100):
    """Search Google and return up to num URLs."""
    print(f"[+] Searching Google for top {num} results on '{query}'...")
    urls = []
    try:
        for url in search(query, num_results=num, lang="en"):
            urls.append(url)
    except Exception as e:
        print(f"[-] Google search error: {e}")
    print(f"[+] Found {len(urls)} URLs.")
    return urls

def download_image(url, folder="images"):
    """Download image locally and return file path."""
    if not url:
        return None
    try:
        os.makedirs(folder, exist_ok=True)
        filename = os.path.join(folder, hashlib.md5(url.encode()).hexdigest() + ".jpg")
        r = requests.get(url, timeout=10)
        if r.status_code == 200:
            with open(filename, "wb") as f:
                f.write(r.content)
            return filename
    except Exception as e:
        print(f"[-] Failed to download image: {e}")
    return None

def extract_article(url):
    """Extract article text and top image."""
    try:
        article = Article(url)
        article.download()
        article.parse()
        img_path = None
        if article.top_image:
            img_path = download_image(article.top_image)
        return {
            "text": article.text,
            "top_image": img_path
        }
    except Exception as e:
        print(f"[-] Failed to extract article from {url}: {e}")
        return {"text": "", "top_image": None}

def remove_duplicates(articles):
    """Remove duplicate or very short articles using hashing."""
    seen_hashes = set()
    unique_articles = []
    for art in articles:
        h = hashlib.md5(art["text"].strip().encode()).hexdigest()
        if h not in seen_hashes and len(art["text"].strip()) > 200:
            seen_hashes.add(h)
            unique_articles.append(art)
    return unique_articles

def compile_pdf(articles, output_file="output.pdf"):
    """Combine articles into HTML and export as PDF with images."""
    print("[+] Compiling PDF...")
    html_content = "<h1>Compiled Articles</h1>"
    for i, art in enumerate(articles, 1):
        html_content += f"<h2>Article {i}</h2>"
        if art["top_image"]:
            html_content += f'<img src="{art["top_image"]}" style="max-width:100%;"><br>'
        html_content += f"<p>{art['text'].replace('\n', '<br>')}</p><hr>"

    HTML(string=html_content, base_url=".").write_pdf(output_file)
    print(f"[+] PDF saved as '{output_file}'")

def main():
    query = input("Enter name to search: ").strip()
    urls = get_google_results(query, 100)

    all_articles = []
    for i, url in enumerate(urls, 1):
        print(f"[{i}/{len(urls)}] Extracting from: {url}")
        art = extract_article(url)
        if art["text"]:
            all_articles.append(art)
        time.sleep(1)  # polite delay

    unique_articles = remove_duplicates(all_articles)
    print(f"[+] Reduced to {len(unique_articles)} unique articles after removing duplicates.")

    compile_pdf(unique_articles)

if __name__ == "__main__":
    main()

