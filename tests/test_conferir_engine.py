"""Cada conferência precisa falhar quando a página perde o que o engine tem."""

import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "tools"))

import conferir_engine  # noqa: E402

INV = json.loads(conferir_engine.INVENTARIO.read_text(encoding="utf-8"))


class Conferencia(unittest.TestCase):
    def setUp(self) -> None:
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.docs = Path(pasta.name) / "docs"
        shutil.copytree(RAIZ / "docs", self.docs)

    def mudar(self, pagina: str, padrao: str, novo: str = "") -> None:
        caminho = self.docs / pagina
        texto, trocas = re.subn(padrao, novo, caminho.read_text(encoding="utf-8"), flags=re.M)
        self.assertTrue(trocas, f"{padrao} não achou nada em {pagina}")
        caminho.write_text(texto, encoding="utf-8")

    def faltas(self) -> list[str]:
        return conferir_engine.pendencias(self.docs, INV)

    def test_documentacao_em_dia(self) -> None:
        self.assertEqual(self.faltas(), [])

    def test_cada_regra_removida_e_acusada(self) -> None:
        original = (self.docs / "referencia/regras.md").read_text(encoding="utf-8")
        for regra in INV["regras"]:
            with self.subTest(regra):
                self.mudar("referencia/regras.md", rf"^### `{regra}`.*\n")
                self.assertEqual(self.faltas(), [f"regra {regra} sem seção em referencia/regras.md"])
                (self.docs / "referencia/regras.md").write_text(original, encoding="utf-8")

    def test_cada_adr_removida_e_acusada(self) -> None:
        original = (self.docs / "explicacao/adrs.md").read_text(encoding="utf-8")
        for adr in INV["adrs"]:
            with self.subTest(adr):
                self.mudar("explicacao/adrs.md", rf"^\| \[{adr[:4]}\].*\n")
                self.assertEqual(self.faltas(), [f"ADR {adr} sem linha em explicacao/adrs.md"])
                (self.docs / "explicacao/adrs.md").write_text(original, encoding="utf-8")

    def test_regra_que_nao_existe_no_engine(self) -> None:
        self.mudar("referencia/regras.md", r"^### `CFG001`", "### `XYZ999` · x {#xyz999}\n\n### `CFG001`")
        self.assertIn("XYZ999", "".join(self.faltas()))

    def test_regra_sem_ancora_e_acusada(self) -> None:
        self.mudar("referencia/regras.md", r"^(### `DB003` .*) \{#db003\}$", r"\1")
        self.assertEqual(self.faltas(), ["regra DB003 sem a âncora {#db003} em referencia/regras.md"])

    def test_inventario_le_ids_de_duas_letras(self) -> None:
        with tempfile.TemporaryDirectory() as pasta:
            engine = Path(pasta)
            (engine / "docs/referencia").mkdir(parents=True)
            (engine / "docs/adr").mkdir()
            (engine / "schemas").mkdir()
            (engine / "docs/referencia/regras.md").write_text(
                "| DB001 | warn | sim | x |\n| TBD001 | warn | sim | x |\n", encoding="utf-8"
            )
            (engine / "docs/referencia/cli.md").write_text(
                "| `hermes quebra-vidro [--repo DIR]` | x |\n", encoding="utf-8"
            )
            for nome in conferir_engine.SCHEMAS:
                (engine / "schemas" / nome).write_text("{}", encoding="utf-8")
            inv = conferir_engine.inventario(engine, "hermes/v0.0.0")
        self.assertEqual(inv["regras"], ["DB001", "TBD001"])
        self.assertEqual(inv["comandos"], ["hermes quebra-vidro"])

    def test_comando_campo_e_versao(self) -> None:
        self.mudar("referencia/cli.md", r"^\| `hermes assinar.*\n")
        self.mudar("referencia/hermes-org-yml.md", "permitir_pat", "outro")
        self.mudar("referencia/hermes-yml.md", re.escape(INV["ref"]), "hermes/v0.1.0")
        texto = "\n".join(self.faltas())
        for trecho in ("hermes assinar", "permitir_pat", "hermes/v0.1.0"):
            self.assertIn(trecho, texto)

    def test_versao_na_url_de_um_arquivo_do_engine(self) -> None:
        (self.docs / "exemplo.md").write_text(
            "![](https://raw.githubusercontent.com/acme/hermes-engine/hermes/v0.1.0/x.png)\n",
            encoding="utf-8",
        )
        self.assertIn("hermes/v0.1.0", "\n".join(self.faltas()))

    def test_engine_novo_aparece_nas_diferencas(self) -> None:
        novo = json.loads(json.dumps(INV))
        novo["regras"].append("ZZZ001")
        self.assertEqual(
            conferir_engine._diferencas(novo, INV),
            ["no engine e fora do inventário: regras: ZZZ001"],
        )


if __name__ == "__main__":
    unittest.main()
