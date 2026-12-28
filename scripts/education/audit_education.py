"""Auditoria somente leitura do inventário público educacional.
Não instala dependências nem executa código dos repositórios auditados.
"""
import argparse
import ast
import json
import re
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import unquote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from urllib.error import HTTPError, URLError

OWNER = "Videirafoo"
REPOS = (
    "Videirafoo", "Lista-01-segundo-periodo", "Lista-02-segundo-periodo",
    "Lista-03-segundo-periodo", "Lista-04-segundo-periodo",
    "Lista-05-revisao-segundo-periodo", "Jogo_primeiro_periodo", "Landing-page",
    "algoritmos_dicionarios", "algoritmo_cavalo_tabuleiro",
    "Algoritmo-caca-ao-tesouro", "trabalho_de_implementacao_segundo_periodo",
    "fork-commit-merge",
)
HOSTS = {"github.com", "raw.githubusercontent.com", "img.shields.io",
         "github-student-dashboard-videirafoo.onrender.com", "skillicons.dev",
         "komarev.com", "readme-typing-svg.demolab.com"}
LINK = re.compile(r'!?\[[^\]\n]*\]\(\s*<?([^\s)>]+)>?[^\n)]*\)|(?:href|src|srcset)="([^"]+)"')
HEAD = re.compile(r"^#{1,6}\s+(.+?)\s*#*\s*$", re.M)


def anchors(text):
    counts = {}
    result = set()
    for title in HEAD.findall(text):
        slug = re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")
        n = counts.get(slug, 0)
        result.add(f"{slug}-{n}" if n else slug)
        counts[slug] = n + 1
    return result


def refs(text):
    text = re.sub(r"(?ms)^\s*```.*?^\s*```[^\n]*", "", text)
    return sorted({a or b for a, b in LINK.findall(text)})


def local_check(root, readme, url):
    parts = urlsplit(url)
    if parts.scheme or parts.netloc:
        return "external"
    path = unquote(parts.path)
    dest = ((root / path.lstrip("/")) if path.startswith("/") else
            (readme.parent / path if path else readme)).resolve()
    if not dest.is_relative_to(root.resolve()):
        return "outside"
    if not dest.exists():
        return "missing"
    if parts.fragment and dest.is_file() and dest.suffix.lower() == ".md":
        if unquote(parts.fragment) not in anchors(dest.read_text(encoding="utf-8", errors="replace")):
            return "anchor_review"
    elif parts.fragment:
        return "anchor_unverified"
    return "ok"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def external_check(url):
    parts = urlsplit(url)
    if (parts.scheme != "https" or parts.hostname not in HOSTS or
            parts.username or parts.password or parts.port not in (None, 443)):
        return "not_checked"
    try:
        with build_opener(NoRedirect()).open(Request(url, method="HEAD",
                headers={"User-Agent": "Videirafoo-Educational-Audit/1.0"}), timeout=5) as response:
            return f"http_{response.status}"
    except HTTPError as error:
        return f"http_{error.code}"
    except (URLError, TimeoutError, OSError, ValueError):
        return "unavailable"


def audit_repo(root, network=False, budget=None):
    readme = root / "README.md"
    data = {"readme": readme.is_file(), "links": [], "python_parsed": 0,
            "python_errors": [], "tests": "not_run"}
    if readme.is_file():
        for url in refs(readme.read_text(encoding="utf-8", errors="replace")):
            try:
                status = local_check(root, readme, url)
                if status == "external" and network and budget is not None and budget[0] > 0:
                    budget[0] -= 1
                    status = external_check(url)
            except (ValueError, OSError):
                status = "review"
            data["links"].append({"url": url, "status": status})
    for path in root.rglob("*.py"):
        if ".git" in path.parts or path.is_symlink() or not path.is_file():
            continue
        try:
            if path.stat().st_size > 2_000_000:
                data["python_errors"].append({"path": str(path.relative_to(root)), "reason": "size_limit"})
                continue
            ast.parse(path.read_bytes(), filename=str(path))
            data["python_parsed"] += 1
        except (SyntaxError, ValueError, OSError) as error:
            data["python_errors"].append({"path": str(path.relative_to(root)), "reason": type(error).__name__})
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--external", action="store_true")
    parser.add_argument("--output", type=Path, default=Path("educational-audit.json"))
    args = parser.parse_args()
    rows = []
    budget = [60]
    with tempfile.TemporaryDirectory() as tmp:
        for name in REPOS:
            root = args.root if name == "Videirafoo" else Path(tmp) / name
            try:
                if name != "Videirafoo":
                    subprocess.run(["git", "-c", "protocol.file.allow=never", "clone",
                        "--quiet", "--depth", "1", "--branch", "main",
                        f"https://github.com/{OWNER}/{name}.git", str(root)],
                        check=True, timeout=90, capture_output=True)
                sha = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"],
                                              text=True, timeout=10).strip()
                row = {"repo": name, "sha": sha, **audit_repo(root, args.external, budget)}
            except (subprocess.SubprocessError, OSError) as error:
                row = {"repo": name, "status": "unavailable", "reason": type(error).__name__}
            rows.append(row)
            print(name, row.get("status", "read"), "README:", row.get("readme"),
                  "Python parsed:", row.get("python_parsed"), flush=True)
    args.output.write_text(json.dumps({"owner": OWNER, "repos": rows,
        "limitations": ["README root only; Markdown parsing is heuristic",
                        "HEAD does not verify redirects/content; external budget 60",
                        "Python AST syntax only; tests not executed"]},
        ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
