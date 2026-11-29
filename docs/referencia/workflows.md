# Workflows e caller

O orquestrador do Hermes é o GitHub Actions, e ele é **fino**: cada `run:` é uma única chamada ao
CLI, sem `&&`, `|`, `;`, `if` ou script multilinha. O guard `workflows` do engine reprova o
contrário.

## Caller do repositório

Gerado por `hermes init` em `.github/workflows/hermes.yml`. Não coloque lógica aqui.

```yaml
name: hermes

on:
  pull_request:
    types: [opened, synchronize, reopened, edited, labeled]   # edited: título; labeled: modo dev
  pull_request_review:
    types: [submitted]   # reavalia a aprovação de produção
  merge_group:
  push:
    branches: [main]

permissions:
  contents: read
  statuses: write
  packages: write
  pull-requests: read
  id-token: write   # assinatura keyless das imagens (gate signature)

jobs:
  hermes:
    uses: acme/hermes-engine/.github/workflows/ci.yml@hermes/v0.21.0
    with:
      engine-ref: hermes/v0.21.0
    secrets:
      hermes-token: ${{ secrets.HERMES_PAT }}
```

| Evento | Por quê |
|---|---|
| `pull_request` | Ciclo do PR |
| `pull_request` (`edited`) | Reavalia o `CMT001` quando o título do PR muda (desde a v0.21.0) |
| `pull_request` (`labeled`) | Reavalia a etiqueta `hermes:aprovado` no modo dev |
| `pull_request_review` | Reavalia `PRD001`/`ACE001` quando alguém aprova |
| `merge_group` | Merge queue, quando `fila_de_merge` está ligada |
| `push` na `main` | Build, publicação, assinatura e promoção |

!!! warning "Atualizando para a v0.21.0"
    O `hermes init` nunca sobrescreve o caller. Num repositório adotado antes da v0.21.0,
    acrescente `edited` em `pull_request.types` à mão, junto com a troca de versão. Sem isso,
    corrigir o título do PR não reavalia o `CMT001`: seria preciso um push novo.

## Workflow reutilizável `ci.yml` (engine)

Entradas: `engine-ref` (obrigatória, igual ao `engine.ref` do `hermes.yml`). Secret:
`hermes-token` (opcional; sem ele não há promoção).

| Job | Nome do check | O que faz |
|---|---|---|
| `plan` | `plano e gates` | `hermes ci --execute --registry $HERMES_REGISTRY`; depois `hermes promote`; publica os artefatos `hermes-report` e `hermes-sbom` |
| `hermes-ci` | `Hermes CI` | Roda sempre (`if: always()`) e publica o commit status `Hermes CI` com `hermes status` |

O checkout usa `fetch-depth: 0`. O CLI é executado com
`uvx --from git+https://github.com/$HERMES_ENGINE_REPO@<engine-ref> hermes ...`. O runner vem da
variable `HERMES_RUNNER` (padrão `ubuntu-latest`).

## Rollback

`.github/workflows/hermes-rollback.yml` (gerado por `hermes init`) é disparado manualmente com as
entradas `ambiente` e `motivo` e chama `rollback.yml` do engine, que roda
`hermes rollback --ambiente <ambiente> --motivo <motivo>`.

## Variables e secrets

| Nome | Tipo | Definido por | Uso |
|---|---|---|---|
| `HERMES_ENGINE_REPO` | variable da org | `hermes setup org` | De onde baixar o CLI |
| `HERMES_ENGINE_REF` | variable da org | `hermes setup org` | Versão padrão da org |
| `HERMES_REGISTRY` | variable da org | `hermes setup org` | Prefixo das imagens |
| `HERMES_RUNNER` | variable da org | `hermes setup org` | Runner dos jobs |
| `HERMES_PAT` | secret da org | você (`gh secret set`) | Token de automação; chega ao engine como `hermes-token` / `HERMES_TOKEN` |

Secrets são passados explicitamente pelo caller, nunca com `secrets: inherit`.

## O check `Hermes CI`

É o **único** required check dos repositórios governados. O nome é sempre o mesmo, em todo
repositório, porque é um commit status publicado pelo engine e não o nome de um job do caller. Um
job pulado conta como aprovado no GitHub; por isso o job final roda sempre e decide explicitamente.
Se o status nunca for publicado, o merge fica bloqueado. Veja o
[ADR 0006](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0006-status-hermes-ci.md).
