import re
from collections import deque
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
import trafilatura
from bs4 import BeautifulSoup


DOCUMENTATION_URL = "https://www.quartz-scheduler.org/documentation/quartz-2.5.x/"
JAVADOC_URL = "https://www.quartz-scheduler.org/api/2.5.x/index.html"
DOMAIN = "www.quartz-scheduler.org"

USER_AGENT = (
    "Mozilla/5.0 "
    "(Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 "
    "(KHTML, like Gecko) "
    "Chrome/138.0 Safari/537.36"
)

# Arquivos que normalmente não possuem conteúdo útil em um JavaDoc
JAVADOC_IGNORE = {
    "allclasses-index.html",
    "allpackages-index.html",
    "deprecated-list.html",
    "help-doc.html",
    "index-all.html",
    "constant-values.html",
    "serialized-form.html",
    "overview-tree.html",
}

# Diretórios do projeto
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = PROJECT_ROOT / "docs"
DOCUMENTATION_DIR = DOCS_DIR / "documentation"
JAVADOC_DIR = DOCS_DIR / "javadoc"

session = requests.Session()
session.headers.update({"User-Agent": USER_AGENT})

# Garante que não vai várias páginas de forma recursiva
visited = set()

# Cria as pastas caso não existam
def configure_directories():
    DOCUMENTATION_DIR.mkdir(parents=True, exist_ok=True)
    JAVADOC_DIR.mkdir(parents=True, exist_ok=True)

# Normaliza a URL removendo conteúdos pós # e ?
def normalize_url(url: str) -> str:
    url = url.split("#")[0]
    url = url.split("?")[0]
    return url

# Sanitiza o nome da página para retornar o nome do arquivo
def sanitize_filename(url: str) -> str:
    parsed = urlparse(url)
    path = parsed.path.strip("/")

    if path.endswith(".html"):
        path = path[:-5]

    filename = re.sub(r"[^A-Za-z0-9._-]","_", path)
    return f"{filename}.txt"

# Valida se a página é do domínio do Quartz
def is_valid_domain(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.netloc == DOMAIN

# Verifica se a URL é um link para algum outro arquivo binário
def is_binary_file(url: str) -> bool:
    binary_extensions = (".pdf", ".zip", ".jar", ".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico", ".css", ".js", ".xml")
    return url.lower().endswith(binary_extensions)

# Verifica se deve ignorar a URL
def should_ignore_javadoc(url: str) -> bool:
    parsed = urlparse(url)
    filename = Path(parsed.path).name

    if filename in JAVADOC_IGNORE:
        return True

    if "/class-use/" in parsed.path:
        return True

    if "/legal/" in parsed.path:
        return True

    return False

# Baixa a página e retorna o HTML
def download_page(url: str) -> str | None:
    try:
        response = session.get(url, timeout=30)
        response.raise_for_status()
        return response.text
    except Exception as ex:
        print(f"[ERRO] {url}")
        print(ex)
        return None

# Extrai uma lista com os links que contém na página recebida por parâmetro
def extract_links(html: str, current_url: str) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")
    links = []

    for tag in soup.find_all("a", href=True):
        href = tag["href"]
        url = urljoin(current_url, href)
        url = normalize_url(url)

        if not is_valid_domain(url):
            continue

        if is_binary_file(url):
            continue

        links.append(url)

    print(len(links))
    return links

# Extrai o conteúdo textual da página HTML
def extract_content(html: str) -> str | None:
    try:
        text = trafilatura.extract(html, include_comments=False, include_tables=True, include_images=False, include_links=False, favor_precision=True)

        if text:
            text = text.strip()

        return text
    except Exception as ex:
        print(ex)
        return None

# Extrai o título da página
def extract_title(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")

    if soup.title:
        return soup.title.get_text(strip=True)

    return "Sem título"

# Saldo o conteúdo da página no arquivo .txt
def save_document(directory: Path, url: str, title: str, content: str):
    filename = sanitize_filename(url)
    file = directory / filename
    print(file)

    with open(file, "w", encoding="utf-8") as f:
        f.write(f"URL: {url}\n")
        f.write(f"TÍTULO: {title}\n")
        f.write("=" * 80)
        f.write("\n\n")
        f.write(content)

    print(f"[SALVO] {file.name}")

# Busca, sanitiza e cria os arquivos .txt da documentação e do JavaDoc do Quartz versão 2.5.X
def crawl(start_url: str, output_directory: Path, crawl_javadoc: bool = False):
    visited = set()
    queue = deque()
    queue.append(start_url)

    while queue:
        current_url = queue.popleft()
        current_url = normalize_url(
            current_url
        )

        if current_url in visited:
            continue

        visited.add(current_url)

        if crawl_javadoc:
            if should_ignore_javadoc(current_url):
                continue

        print(f"[LENDO] {current_url}")
        html = download_page(current_url)

        if html is None:
            continue

        content = extract_content(html)

        if content:
            title = extract_title(html)
            save_document(output_directory, current_url, title, content)

        links = extract_links(html, current_url)
        print(f"{len(links)} links encontrados")

        for link in links:
            if crawl_javadoc:
                if "/api/2.5.x/" not in link:
                    continue

            else:
                if not link.startswith(DOCUMENTATION_URL):
                    continue

            if link not in visited:
                queue.append(link)

# Busca para a documentação
def crawl_documentation():
    print("\n" + "=" * 70)
    print("CRAWLER - DOCUMENTAÇÃO")
    print("=" * 70)
    crawl(start_url=DOCUMENTATION_URL, output_directory=DOCUMENTATION_DIR, crawl_javadoc=False)

# Busca para o JavaDoc
def crawl_javadoc():
    print("\n" + "=" * 70)
    print("CRAWLER - JAVADOC")
    print("=" * 70)
    crawl(start_url=JAVADOC_URL, output_directory=JAVADOC_DIR, crawl_javadoc=True)

# Roda as rotinas de crawler da documentação e do JavaDoc
def run():
    print("=" * 70)
    print("Quartz Scheduler Documentation Crawler")
    print("=" * 70)
    configure_directories()
    crawl_documentation()
    crawl_javadoc()


if __name__ == "__main__":
    run()