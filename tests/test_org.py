"""As páginas não citam a org: os endereços vêm do mkdocs.yml (hooks/org.py)."""

import re
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "hooks"))

import org  # noqa: E402

EXTRA = {"hermes_github": "https://github.com/minha-org/", "hermes_site": "https://docs.example/h"}


def _extra() -> dict[str, str]:
    """``extra`` do mkdocs.yml, sem depender do PyYAML (o arquivo tem tags do MkDocs)."""
    texto = (RAIZ / "mkdocs.yml").read_text(encoding="utf-8")
    return dict(re.findall(r"^  (hermes_\w+): (\S+)$", texto, re.MULTILINE))


class Org(unittest.TestCase):
    def test_marcadores_viram_os_enderecos_do_mkdocs(self) -> None:
        texto = "[ADR]({hermes_github}/hermes-engine/x) e [site]({hermes_site}/dev/)"
        self.assertEqual(
            org.expand(texto, EXTRA),
            "[ADR](https://github.com/minha-org/hermes-engine/x) e [site](https://docs.example/h/dev/)",
        )

    def test_endereco_ausente_falha(self) -> None:
        with self.assertRaises(ValueError):
            org.expand("x", {"hermes_github": "https://github.com/minha-org"})

    def test_paginas_nao_fixam_o_endereco_da_org(self) -> None:
        extra = _extra()
        self.assertEqual(set(extra), set(org.KEYS))
        dono = extra["hermes_github"].rstrip("/")
        site = extra["hermes_site"].rstrip("/")
        for pagina in sorted([*RAIZ.glob("docs/**/*.md"), *RAIZ.glob("dev/**/*.md")]):
            texto = pagina.read_text(encoding="utf-8")
            for fixo in (dono + "/", site + "/"):
                self.assertNotIn(fixo, texto, f"{pagina.relative_to(RAIZ)}: use o marcador")


if __name__ == "__main__":
    unittest.main()
