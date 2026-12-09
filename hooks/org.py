"""Endereços da org nas páginas: trocar de org é mudar o mkdocs.yml, não as páginas.

As páginas escrevem ``{hermes_github}/hermes-engine/...`` (repositórios da plataforma no GitHub)
e ``{hermes_site}/...`` (o site publicado). Os valores vêm de ``extra`` no ``mkdocs.yml``.
"""

KEYS = ("hermes_github", "hermes_site")


def addresses(extra: dict) -> dict[str, str]:
    """``{chave}`` -> endereço sem a barra final; chave sem valor é erro (link quebrado)."""
    found = {key: str(extra.get(key) or "").rstrip("/") for key in KEYS}
    missing = [key for key, value in found.items() if not value]
    if missing:
        raise ValueError(f"mkdocs.yml: defina extra.{', extra.'.join(missing)}")
    return {"{" + key + "}": value for key, value in found.items()}


def expand(markdown: str, extra: dict) -> str:
    """Troca os marcadores pelos endereços da org."""
    for token, value in addresses(extra).items():
        markdown = markdown.replace(token, value)
    return markdown


def on_page_markdown(markdown, page, config, files):  # noqa: ARG001 (assinatura do MkDocs)
    return expand(markdown, config.extra)
