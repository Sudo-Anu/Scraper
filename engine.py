from googlesearch import search
from newspaper import Article
from weasyprint import HTML
import time
import hashlib

def get_google_results(query, num=100):
    """Search Google and return up to num URLs."""
    print(f"[+] Searching Google for top {num} results on '{query}'...")
    urls = []
    try:
        for url in search(query, num_results=num):
            urls.append(url)
    except Exception as e:
        print(f"[-] Google search error: {e}")
    print(f"[+] Found {len(urls)} URLs.")
    return urls

def extract_article_text(url):
    """Extract main text content from URL using newspaper3k."""
    try:
        article = Article(url)
        article.download()
        article.parse()
        return article.text
    except Exception as e:
        print(f"[-] Failed to extract article from {url}: {e}")
        return ""

def remove_duplicates(texts):
    """Remove duplicate or very similar texts using hashing."""
    seen_hashes = set()
    unique_texts = []
    for text in texts:
        h = hashlib.md5(text.strip().encode()).hexdigest()
        if h not in seen_hashes and len(text.strip()) > 200:  # Filter tiny/empty
            seen_hashes.add(h)
            unique_texts.append(text)
    return unique_texts

def compile_pdf(texts, output_file="output.pdf"):
    """Combine texts into HTML and export as PDF using WeasyPrint."""
    print("[+] Compiling PDF...")
    html_content = "<h1>Compiled Articles</h1>"
    for i, text in enumerate(texts, 1):
        html_content += f"<h2>Article {i}</h2><p>{text.replace('\n', '<br>')}</p><hr>"

    HTML(string=html_content).write_pdf(output_file)
    print(f"[+] PDF saved as '{output_file}'")

def main():
    name = input("Enter name to search: ").strip()
    urls = get_google_results(name, 100)

    all_texts = []
    for i, url in enumerate(urls, 1):
        print(f"[{i}/{len(urls)}] Extracting from: {url}")
        text = extract_article_text(url)
        if text:
            all_texts.append(text)
        time.sleep(1)  # polite delay to avoid being blocked

    unique_texts = remove_duplicates(all_texts)
    print(f"[+] Reduced to {len(unique_texts)} unique articles after removing duplicates.")

    compile_pdf(unique_texts)

if __name__ == "__main__":
    main()

