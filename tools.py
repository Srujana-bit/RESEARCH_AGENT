import requests
from bs4 import BeautifulSoup
from ddgs import DDGS


def web_search(query: str) -> str:
    """Search the web and return the top results (title, url, snippet)."""
    try:
        results = DDGS().text(query, max_results=5)
    except Exception as e:
        return f"Search failed: {e}"
    if not results:
        return "No results found. Try different keywords."
    return "\n\n".join(f"{r['title']}\n{r['href']}\n{r['body']}" for r in results)


def read_page(url: str) -> str:
    """Fetch a web page and return its readable text (first 4000 characters)."""
    try:
        r = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
    except Exception as e:
        return f"Could not read page: {e}"
    soup = BeautifulSoup(r.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    text = " ".join(soup.get_text(" ").split())
    return text[:4000] or "The page had no readable text."