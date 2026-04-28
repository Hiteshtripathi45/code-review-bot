import httpx
import re
from app.core.config import settings


def convert_to_raw_url(url: str) -> str:
    """Convert GitHub blob URL to raw content URL."""
    # Already raw
    if "raw.githubusercontent.com" in url:
        return url

    # Convert blob URL: github.com/user/repo/blob/branch/file
    # → raw.githubusercontent.com/user/repo/branch/file
    pattern = r"https://github\.com/([^/]+)/([^/]+)/blob/([^/]+)/(.+)"
    match = re.match(pattern, url)
    if match:
        user, repo, branch, path = match.groups()
        return f"https://raw.githubusercontent.com/{user}/{repo}/{branch}/{path}"

    raise ValueError(f"Cannot parse GitHub URL: {url}")


def extract_filename(url: str) -> str:
    """Extract filename from URL."""
    return url.split("/")[-1].split("?")[0]


async def fetch_code_from_github(url: str) -> tuple[str, str]:
    """
    Fetch code from GitHub URL.
    Returns (code_content, filename)
    """
    raw_url = convert_to_raw_url(url)
    filename = extract_filename(raw_url)

    headers = {"Accept": "text/plain"}
    if settings.GITHUB_TOKEN:
        headers["Authorization"] = f"token {settings.GITHUB_TOKEN}"

    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(raw_url, headers=headers, follow_redirects=True)
        response.raise_for_status()

    content = response.text
    if len(content) > 50_000:
        content = content[:50_000]  # limit to 50k chars

    return content, filename
