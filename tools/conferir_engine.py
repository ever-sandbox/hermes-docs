"""Confere se a documentação acompanha o engine (regras, ADRs, comandos, campos e versão).

Duas etapas, para o CI não depender da rede:

- ``verificar``: compara as páginas com o inventário ``tools/engine.json`` (sem rede).
- ``inventario --engine DIR``: lê um checkout do engine e grava o inventário. Com ``--conferir``,
  não grava: falha se o inventário difere daquele checkout.

Para subir a versão documentada:

    git clone --depth 1 --branch hermes/vX.Y.Z <engine> /tmp/engine
    python tools/conferir_engine.py inventario --engine /tmp/engine --ref hermes/vX.Y.Z
    python tools/conferir_engine.py verificar    # mostra o que falta escrever
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parent.parent
INVENTARIO = RAIZ / "tools" / "engine.json"
SCHEMAS = {
    "hermes.schema.json": "hermes-yml.md",
    "hermes-org.schema.json": "hermes-org-yml.md",
    "hermes-waivers.schema.json": "waivers-yml.md",
}
_VERSAO_EM_USO = re.compile(
    r"(?:@|\bref: |engine-ref: |hermes-engine@|hermes-engine/)(hermes/v\d+\.\d+\.\d+)"
)


def _propriedades(no: Any) -> set[str]:
    """Nomes de propriedades de um JSON Schema, em qualquer nível."""
    nomes: set[str] = set()
    if isinstance(no, dict):
        for chave, valor in no.items():
            if chave == "properties" and isinstance(valor, dict):
                nomes |= set(valor)
            nomes |= _propriedades(valor)
    elif isinstance(no, list):
        for item in no:
            nomes |= _propriedades(item)
    return nomes


def inventario(engine: Path, ref: str) -> dict[str, Any]:
    """O que a documentação precisa cobrir, lido de um checkout do engine."""
    regras = (engine / "docs/referencia/regras.md").read_text(encoding="utf-8")
    cli = (engine / "docs/referencia/cli.md").read_text(encoding="utf-8")
    return {
        "ref": ref,
        "regras": sorted(set(re.findall(r"^\| ([A-Z]{2,4}\d{3}) \|", regras, re.MULTILINE))),
        "adrs": sorted(p.stem for p in (engine / "docs/adr").glob("[0-9]*.md")),
        "comandos": sorted(
            set(re.findall(r"^\| `(hermes-schemas|hermes(?: [a-z][a-z-]*)+)", cli, re.MULTILINE))
        ),
        "campos": {
            pagina: sorted(
                _propriedades(json.loads((engine / "schemas" / nome).read_text(encoding="utf-8")))
            )
            for nome, pagina in SCHEMAS.items()
        },
    }


def pendencias(docs: Path, esperado: dict[str, Any]) -> list[str]:
    """O que o inventário tem e as páginas não."""

    def ler(caminho: str) -> str:
        return (docs / caminho).read_text(encoding="utf-8")

    faltas: list[str] = []
    # Cada regra tem a sua seção, com a âncora #<id em minúsculas>: o PR e o portal linkam para ela.
    secoes = re.findall(
        r"^### `([A-Z]{2,4}\d{3})`[^\n]*?(?:\{#([a-z0-9-]+)\})?$",
        ler("referencia/regras.md"),
        re.MULTILINE,
    )
    linhas = {regra for regra, _ in secoes}
    esperadas = set(esperado["regras"])
    faltas += [f"regra {r} sem seção em referencia/regras.md" for r in sorted(esperadas - linhas)]
    faltas += [
        f"regra {r} sem a âncora {{#{r.lower()}}} em referencia/regras.md"
        for r, ancora in secoes
        if ancora != r.lower()
    ]
    faltas += [
        f"regra {r} está em referencia/regras.md e não existe no engine"
        for r in sorted(linhas - esperadas)
    ]
    adrs = ler("explicacao/adrs.md")
    # A linha da tabela começa pelo link do arquivo: citar o número no texto não basta.
    faltas += [
        f"ADR {a} sem linha em explicacao/adrs.md"
        for a in esperado["adrs"]
        if not re.search(rf"^\| \[{a[:4]}\]\([^)]*/{a}\.md\) \|", adrs, re.MULTILINE)
    ]
    cli = ler("referencia/cli.md")
    faltas += [
        f"comando '{c}' sem linha em referencia/cli.md"
        for c in esperado["comandos"]
        if not re.search(rf"^\| `{re.escape(c)}[` ]", cli, re.MULTILINE)
    ]
    for pagina, campos in esperado["campos"].items():
        codigo = " ".join(re.findall(r"`[^`\n]+`", ler(f"referencia/{pagina}")))
        faltas += [
            f"campo '{c}' não aparece em referencia/{pagina}"
            for c in campos
            if not re.search(rf"(?<![\w-]){re.escape(c)}(?![\w-])", codigo)
        ]
    return faltas + versoes(docs, esperado["ref"])


def versoes(pasta: Path, ref: str) -> list[str]:
    """Exemplos que citam outra versão do engine (``docs/`` e o site dos devs, ``dev/``)."""
    faltas: list[str] = []
    for arquivo in sorted(pasta.rglob("*.md")):
        usadas = set(_VERSAO_EM_USO.findall(arquivo.read_text(encoding="utf-8")))
        faltas += [
            f"{arquivo.relative_to(pasta.parent)}: exemplo na {v}, a documentação descreve a {ref}"
            for v in sorted(usadas - {ref})
        ]
    return faltas


def _mostrar(titulo: str, faltas: list[str]) -> int:
    if faltas:
        sys.stderr.write(f"✗ {titulo}\n" + "".join(f"  - {f}\n" for f in faltas))
        return 1
    sys.stdout.write(f"✓ {titulo}: nada pendente\n")
    return 0


def _diferencas(atual: dict[str, Any], gravado: dict[str, Any]) -> list[str]:
    def itens(inv: dict[str, Any]) -> set[str]:
        listas = {k: inv[k] for k in ("regras", "adrs", "comandos")} | inv["campos"]
        return {f"{grupo}: {item}" for grupo, lista in listas.items() for item in lista}

    novos, velhos = itens(atual), itens(gravado)
    return [f"no engine e fora do inventário: {i}" for i in sorted(novos - velhos)] + [
        f"no inventário e fora do engine: {i}" for i in sorted(velhos - novos)
    ]


def main(argv: list[str] | None = None) -> int:
    """Linha de comando; 0 = em dia, 1 = falta algo."""
    parser = argparse.ArgumentParser(description="A documentação acompanha o engine?")
    sub = parser.add_subparsers(dest="acao", required=True)
    sub.add_parser("verificar", help="páginas x inventário (sem rede)")
    sub.add_parser("ref", help="versão documentada, como saída do passo do Actions")
    inv = sub.add_parser("inventario", help="lê um checkout do engine")
    inv.add_argument("--engine", type=Path, required=True)
    inv.add_argument("--ref", help="versão documentada; padrão: a do inventário")
    inv.add_argument("--conferir", action="store_true", help="só compara, não grava")
    inv.add_argument("--aviso", action="store_true", help="diferença vira aviso do Actions")
    args = parser.parse_args(argv)

    gravado = json.loads(INVENTARIO.read_text(encoding="utf-8")) if INVENTARIO.exists() else {}
    if args.acao == "verificar":
        return _mostrar(
            f"documentação x engine {gravado['ref']}",
            pendencias(RAIZ / "docs", gravado) + versoes(RAIZ / "dev", gravado["ref"]),
        )
    if args.acao == "ref":
        saida = os.environ.get("GITHUB_OUTPUT")
        with open(saida, "a", encoding="utf-8") if saida else sys.stdout as destino:
            destino.write(f"ref={gravado['ref']}\n")
        return 0
    atual = inventario(args.engine, args.ref or gravado["ref"])
    if not args.conferir:
        INVENTARIO.write_text(
            json.dumps(atual, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        return 0
    diferencas = _diferencas(atual, gravado)
    if args.aviso:
        for d in diferencas:
            sys.stdout.write(f"::warning title=Engine mais novo que a documentação::{d}\n")
        return 0
    return _mostrar(f"inventário x engine {gravado['ref']}", diferencas)


if __name__ == "__main__":
    sys.exit(main())
