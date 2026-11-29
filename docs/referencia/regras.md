# Regras (IDs)

Todo achado do Hermes tem um ID no formato `ABC123`, uma severidade, uma mensagem e um **como
corrigir**. Este catálogo espelha o
[catálogo canônico do engine](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/referencia/regras.md).

- **Severidade:** `block` bloqueia (respeitando o modo do gate), `warn` avisa, `info` informa.
  `block/warn` depende do modo (`seguranca.modo`).
- **Dispensável:** se um waiver pode cobrir o achado.

## Configuração

| Regra | Severidade | Dispensável | Quando |
|---|---|---|---|
| `CFG001` | block | não | Contrato inválido (campo, tipo, chave desconhecida) |
| `CFG002` | block | não | `hermes.yml` ausente |
| `CFG010` | block | não | Overlay alterado não renderiza (`kustomize build`) ou falha no `kubeconform -strict` |
| `CFG011` | block | não | Imagem de overlay sem `digest: sha256:...` ou com tag |
| `CFG012` | block | não | Target do plano com `Dockerfile` sem `infra/kubernetes/kustomize/<alvo>/base/kustomization.yaml` |

## Política e governança

| Regra | Severidade | Dispensável | Quando |
|---|---|---|---|
| `POL001` | block | não | `seguranca` abaixo do piso da org |
| `CMT001` | block | não | Título do PR fora de Conventional Commits (desde a v0.21.0). O título vira a mensagem do squash e a versão. PRs do próprio Hermes (branch `hermes/`) ficam de fora |
| `GOV001` | info | — | Adoção: a base não tem `hermes.yml`, então vale o do head |
| `GOV008` | block | não | O PR adiciona waiver junto com outras mudanças |
| `GOV009` | block | não | O PR afrouxa `seguranca` em relação à base |
| `WAI001` | warn | não | Waiver expirado |
| `WAI002` | block | não | Validade do waiver acima de `waivers.max_dias` da org |
| `WAI003` | block | não | Waiver para regra que nunca pode ser dispensada |

## Entrega e produção

| Regra | Severidade | Dispensável | Quando |
|---|---|---|---|
| `ACE001` | block | não | PR da candidata sem aceite (UAT) de quem pode aceitar (o autor não conta) |
| `REL001` | block | não | O PR altera ou remove arquivo já liberado em `infra/releases/` |
| `REL002` | block | não | Digest novo em overlay de produção fora de uma candidata aceita |
| `PRD001` | block | não | PR de promoção para produção sem APPROVED de aprovador permitido (o autor não conta) |

## Gates

| Regra | Gate | Severidade | Dispensável | Quando |
|---|---|---|---|---|
| `TST001` | `test` | block/warn | sim | Build ou testes de um target falharam |
| `SEC001` | `secrets` | block | não | gitleaks encontrou segredo |
| `SAS001` | `sast` | block/warn | sim | Semgrep encontrou achado |
| `VUL001` | `vulnerability` | block/warn | sim | Trivy: dependência com CVE HIGH/CRITICAL corrigível |
| `SCA001` | `sca` | block/warn | sim | Trivy: licença proibida/restrita em dependência |
| `SBM001` | `sbom` | block/warn | sim | Syft não gerou o SBOM |
| `SIG001` | `signature` | block/warn | não | cosign não assinou a imagem publicada (sem `id-token: write`, por exemplo); bloqueante: a imagem não é promovida. Nenhum waiver dispensa |
| `SIG002` | `signature` | block/warn | não | PR de overlay com digest sem assinatura do workflow do engine para este repo. Nenhum waiver dispensa |

## Engine e modo desenvolvimento

| Regra | Severidade | Quando |
|---|---|---|
| `ENG001` | info | Gates do nível ainda não executados por esta versão do engine |
| `DEV001` | warn | Modo desenvolvimento ativo: o autor pode aprovar a própria promoção via `hermes:aprovado` |
| `DEV002` | warn | Modo desenvolvimento expirado: ignorado |
| `DEV003` | warn | Modo desenvolvimento com validade acima de 90 dias: ignorado |

## `CMT001`: o título do PR

O título precisa casar com `<tipo>(<escopo>)!: <descrição>`:

- `tipo` em minúsculas, um de `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`,
  `build`, `ci`, `chore`, `revert`;
- `(<escopo>)` opcional: letras, números, `.`, `_`, `/`, `,` e `-`, sem espaços (vários
  targets separados por vírgula: `feat(loja-api,web-portal): ...`);
- `!` opcional, para quebra de compatibilidade;
- `: ` (dois-pontos e espaço) e uma descrição que não começa com espaço.

O achado aparece em PRs (eventos `pull_request` e `pull_request_review`). Para corrigir, edite o
título: o caller escuta `pull_request: edited` e o `Hermes CI` é reavaliado. Faz parte do gate
`compliance`, então bloqueia em qualquer nível e modo.

## Como um waiver dispensa um achado

O waiver ativo (`.hermes/waivers.yml` da branch base) tem `regra` igual ao nome de um gate
executado (`test`, `sast`, `vulnerability`, `sca`, `sbom`) e `alvo` igual ao caminho de um
target, ou nenhum `alvo` para valer no repositório inteiro. O achado continua no relatório, como
`info`, com "dispensado por waiver de <dono> até <data>", e o gate fica `waived`. Achados não
dispensáveis (coluna acima, incluindo os de `signature`) e vulnerabilidades CRITICAL nunca são
dispensados.
