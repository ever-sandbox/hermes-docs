"""Confere o vocabulário da documentação contra os termos oficiais (``tools/termos.json``).

- Fora de código (blocos e trechos entre crases) e do endereço dos links, nenhuma página usa uma
  variante proibida (``pós-morte``, ``wave``, ``alvo``...). O glossário, que cita as variantes
  para explicá-las, fica de fora (``citam_variantes``).
- As páginas HTML de ``docs/`` (o guia rápido) também: só o texto visível, sem tags nem código.
- Todo termo oficial aponta para uma seção que existe no glossário completo.
- Cada termo do glossário dos devs (``dev/glossario.md``) linka a seção dele no glossário completo.

    python tools/conferir_vocabulario.py
"""

import json
import re
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
TERMOS = RAIZ / "tools" / "termos.json"
GLOSSARIO = "docs/referencia/glossario.md"
GLOSSARIO_DEV = "dev/glossario.md"
_CERCA = re.compile(r"^([ \t]*)(`{3,}|~{3,}).*?^\1\2[ \t]*$", re.MULTILINE | re.DOTALL)


def prosa(texto: str) -> str:
    """O texto que a pessoa lê como frase: sem blocos de código, trechos em crases e URLs."""
    texto = _CERCA.sub(lambda m: "\n" * m.group(0).count("\n"), texto)
    texto = re.sub(r"`[^`\n]*`", "", texto)
    return re.sub(r"\]\([^)\n]*\)", "]", texto)


_HTML_FORA = re.compile(r"<(script|style|pre|code)\b.*?</\1>|<[^>]*>", re.DOTALL | re.IGNORECASE)


def prosa_html(texto: str) -> str:
    """O texto visível de uma página HTML (como ``docs/guia-rapido/``): sem tags, código, CSS e JS."""
    return _HTML_FORA.sub(lambda m: "\n" * m.group(0).count("\n"), texto)


def ancora(titulo: str) -> str:
    """O id que o MkDocs (toc) dá a um título, ou o ``{#id}`` explícito."""
    explicito = re.search(r"\{#([\w-]+)\}\s*$", titulo)
    if explicito:
        return explicito.group(1)
    texto = unicodedata.normalize("NFKD", titulo).encode("ascii", "ignore").decode()
    texto = re.sub(r"[^\w\s-]", "", texto).strip().lower()
    return re.sub(r"[-\s]+", "-", texto)


def ancoras(texto: str) -> set[str]:
    return {ancora(t) for t in re.findall(r"^#{1,6} (.+)$", prosa(texto), re.MULTILINE)}


def pendencias(raiz: Path = RAIZ) -> list[str]:
    termos = json.loads((raiz / "tools/termos.json").read_text(encoding="utf-8"))
    faltas: list[str] = []
    paginas = (
        sorted((raiz / "docs").rglob("*.md"))
        + sorted((raiz / "dev").glob("*.md"))
        + sorted((raiz / "docs").rglob("*.html"))
    )
    for regra in termos["proibidos"]:
        padrao = re.compile(regra["padrao"], re.IGNORECASE)
        for pagina in paginas:
            nome = pagina.relative_to(raiz).as_posix()
            if nome in termos.get("citam_variantes", []):
                continue
            ler = prosa_html if pagina.suffix == ".html" else prosa
            for n, linha in enumerate(ler(pagina.read_text(encoding="utf-8")).splitlines(), 1):
                for achado in padrao.finditer(linha):
                    faltas.append(f"{nome}:{n}: '{achado.group(0)}': use {regra['use']}")

    glossario = ancoras((raiz / GLOSSARIO).read_text(encoding="utf-8"))
    faltas += [
        f"termo oficial '{t['termo']}' aponta para #{t['ancora']}, que não existe em {GLOSSARIO}"
        for t in termos["termos"]
        if t["ancora"] not in glossario
    ]
    if "termos-oficiais" not in glossario:
        faltas.append(f"{GLOSSARIO} sem a seção 'Termos oficiais' {{#termos-oficiais}}")

    dev = (raiz / GLOSSARIO_DEV).read_text(encoding="utf-8")
    for termo, resto in re.findall(r"^\*\*([^*]+)\.\*\*(.*(?:\n(?!\*\*|\n).*)*)", dev, re.MULTILINE):
        link = re.search(r"/referencia/glossario/#([\w-]+)\)", resto)
        if not link:
            faltas.append(f"{GLOSSARIO_DEV}: '{termo}' sem link para o glossário completo")
        elif link.group(1) not in glossario:
            faltas.append(f"{GLOSSARIO_DEV}: '{termo}' linka #{link.group(1)}, que não existe")
    return faltas


def main() -> int:
    faltas = pendencias()
    if faltas:
        sys.stderr.write("✗ vocabulário\n" + "".join(f"  - {f}\n" for f in faltas))
        return 1
    sys.stdout.write("✓ vocabulário: só termos oficiais\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
