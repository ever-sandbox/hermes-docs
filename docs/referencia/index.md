# Referência

Descrições exatas de contratos, comandos, regras e convenções. As fontes canônicas ficam no
[`hermes-engine`](https://github.com/ever-sandbox/hermes-engine): os JSON Schemas em `schemas/` são
gerados dos modelos e conferidos no CI. Quando esta página e o schema discordarem, vale o schema.

## Contratos

| Arquivo | Onde vive | Schema | Página |
|---|---|---|---|
| `hermes.yml` v2 | Raiz de cada repositório | [`hermes.schema.json`](https://github.com/ever-sandbox/hermes-engine/blob/main/schemas/hermes.schema.json) | [hermes.yml](hermes-yml.md) |
| `hermes-org.yml` v1 | Repositório `<org>/.github` | [`hermes-org.schema.json`](https://github.com/ever-sandbox/hermes-engine/blob/main/schemas/hermes-org.schema.json) | [hermes-org.yml](hermes-org-yml.md) |
| `.hermes/waivers.yml` v1 | Cada repositório | [`hermes-waivers.schema.json`](https://github.com/ever-sandbox/hermes-engine/blob/main/schemas/hermes-waivers.schema.json) | [waivers.yml](waivers-yml.md) |
| `hermes-report.json` v1 | Artefato `hermes-report` de cada execução | [`hermes-report.schema.json`](https://github.com/ever-sandbox/hermes-engine/blob/main/schemas/hermes-report.schema.json) | [hermes-report.json](hermes-report.md) |
| `hermes-origem.yaml` | Ao lado de cada overlay | modelo `Origin` (`domain/promotion.py`) | [Arquivos de entrega](arquivos-de-entrega.md) |
| `infra/releases/*` | Repositório | `domain/release.py` | [Arquivos de entrega](arquivos-de-entrega.md) |
| Pedido de repositório | Issue no `<org>/.github` (o portal abre) | [`hermes-novo.schema.json`](https://github.com/ever-sandbox/hermes-engine/blob/main/schemas/hermes-novo.schema.json) | [Pedido de repositório](novo-repositorio.md) |

Todo YAML do Hermes é lido em **modo estrito**: sem âncoras e aliases, sem chaves duplicadas, sem
chaves desconhecidas e com limite de tamanho.

## Comandos e automação

- [CLI `hermes`](cli.md): comandos, flags e variáveis de ambiente.
- [Workflows e caller](workflows.md): o caller gerado, os workflows reutilizáveis, variables e
  secrets.
- [Códigos de saída](codigos-de-saida.md).

## Regras e convenções

- [Regras (IDs)](regras.md): todo achado que o Hermes pode emitir.
- [Níveis e gates](niveis-e-gates.md): wood → gold, observe/warn/block.
- [Tags de imagem e Git](tags.md): `hash-`, `sha-`, `build`, `rc`, `vX.Y.Z`.
- [Arquivos de entrega](arquivos-de-entrega.md): overlays, `hermes-origem.yaml`, candidatas e
  aceites.
- [Glossário](glossario.md).
