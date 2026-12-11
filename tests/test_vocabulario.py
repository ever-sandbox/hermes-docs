"""A conferência do vocabulário precisa falhar quando uma página foge dos termos oficiais."""

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "tools"))

import conferir_vocabulario  # noqa: E402


class Vocabulario(unittest.TestCase):
    def setUp(self) -> None:
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.raiz = Path(pasta.name)
        for item in ("docs", "dev", "tools"):
            shutil.copytree(RAIZ / item, self.raiz / item)

    def escrever(self, caminho: str, texto: str) -> None:
        (self.raiz / caminho).write_text(texto, encoding="utf-8")

    def faltas(self) -> list[str]:
        return conferir_vocabulario.pendencias(self.raiz)

    def test_documentacao_usa_so_termos_oficiais(self) -> None:
        self.assertEqual(self.faltas(), [])

    def test_variante_na_prosa_e_acusada(self) -> None:
        self.escrever("docs/x.md", "# X\n\nAbra a issue de pós-morte e veja a wave 2.\n")
        texto = "\n".join(self.faltas())
        self.assertIn("docs/x.md:3: 'pós-morte'", texto)
        self.assertIn("'wave'", texto)

    def test_codigo_e_endereco_de_link_ficam_de_fora(self) -> None:
        self.escrever(
            "docs/x.md",
            "# X\n\nO campo `waves` e `alvos`, e [o glossário](glossario.md#wave).\n\n"
            "```yaml\nalvos: [a]   # wave\n```\n",
        )
        self.assertEqual(self.faltas(), [])

    def test_pagina_html_e_conferida_so_no_texto_visivel(self) -> None:
        self.escrever(
            "docs/guia-rapido/index.html",
            '<style>/* trilha */</style>\n<p class="trilha">Siga a trilha.</p>\n'
            "<pre><code>alvos: [a]</code></pre>\n<script>const wave = 1</script>\n",
        )
        faltas = self.faltas()
        self.assertEqual(len(faltas), 1, faltas)
        self.assertIn("docs/guia-rapido/index.html:2: 'trilha'", faltas[0])

    def test_termo_oficial_sem_secao_no_glossario(self) -> None:
        glossario = self.raiz / conferir_vocabulario.GLOSSARIO
        texto = glossario.read_text(encoding="utf-8").replace("## Onda\n", "## Ondas\n")
        glossario.write_text(texto, encoding="utf-8")
        self.assertTrue(any("#onda" in f for f in self.faltas()))

    def test_termo_do_glossario_dos_devs_sem_link(self) -> None:
        with (self.raiz / conferir_vocabulario.GLOSSARIO_DEV).open("a", encoding="utf-8") as arq:
            arq.write("\n**Novo termo.** Sem link.\n")
        self.assertTrue(any("'Novo termo' sem link" in f for f in self.faltas()))

    def test_ancora_explicita_e_acentos(self) -> None:
        self.assertEqual(conferir_vocabulario.ancora("Termos oficiais {#termos-oficiais}"), "termos-oficiais")
        self.assertEqual(conferir_vocabulario.ancora("Caminho até produção"), "caminho-ate-producao")
        self.assertEqual(conferir_vocabulario.ancora("Pull request (PR)"), "pull-request-pr")


if __name__ == "__main__":
    unittest.main()
