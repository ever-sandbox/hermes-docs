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
    uses: acme/hermes-engine/.github/workflows/ci.yml@hermes/v0.26.0
    with:
      engine-ref: hermes/v0.26.0
    secrets:
      hermes-token: ${{ secrets.HERMES_PAT }}
```

| Evento | Por quê |
|---|---|
| `pull_request` | Ciclo do PR |
| `pull_request` (`edited`) | Reavalia o `CMT001` quando o título do PR muda (desde a v0.21.0) |
| `pull_request` (`labeled`) | Reavalia a etiqueta `hermes:aprovado` no modo dev |
| `pull_request_review` | Reavalia `PRD001`/`ACE001` quando alguém aprova |
| `merge_group` | Fila de merge, quando `fila_de_merge` está ligada. Desde a v0.24.0, roda de novo as regras de PR contra a `main` atual |
| `push` na `main` | Build, publicação, assinatura e promoção |

!!! warning "Atualizando para a v0.21.0"
    O `hermes init` nunca sobrescreve o caller. Num repositório adotado antes da v0.21.0,
    acrescente `edited` em `pull_request.types` à mão, junto com a troca de versão. Sem isso,
    corrigir o título do PR não reavalia o `CMT001`: seria preciso um push novo.

!!! note "Atualizando para a v0.22.0 ou a v0.23.0"
    O caller não muda: basta trocar a versão (`uses:` e `engine-ref`) junto com o `engine.ref`
    do `hermes.yml`. O passo do comentário mora no workflow reutilizável do engine. Para o
    squash com o título e a descrição do PR (v0.23.0), rode `hermes setup org --apply` de novo.

## Workflow reutilizável `ci.yml` (engine)

Entradas: `engine-ref` (obrigatória, igual ao `engine.ref` do `hermes.yml`). Secret:
`hermes-token` (opcional; sem ele não há promoção nem comentário no PR).

| Job | Nome do check | O que faz |
|---|---|---|
| `plan` | `plano e gates` | `hermes ci --execute --registry $HERMES_REGISTRY`; depois `hermes comment` (só em PR); depois `hermes promote`; publica os artefatos `hermes-report` e `hermes-sbom` |
| `hermes-ci` | `Hermes CI` | Roda sempre (`if: always()`) e publica o commit status `Hermes CI` com `hermes status` |

Os passos do job `plan`, em ordem:

```mermaid
flowchart LR
    CI["hermes ci<br/>plano, build e gates"] --> CO["hermes comment<br/>só em pull_request"]
    CO --> PR["hermes promote<br/>só em push na main"]
    PR --> AR["artefatos<br/>hermes-report e hermes-sbom"]
```

### O passo de comentário

Desde a v0.22.0, o job `plan` tem um passo só para o comentário do relatório no PR:

```yaml
- if: always() && (github.event_name == 'pull_request' || github.event_name == 'pull_request_review')
  run: uvx --from "git+https://github.com/${{ vars.HERMES_ENGINE_REPO }}@${{ inputs.engine-ref }}" hermes comment --report hermes-report.json
  env:
    HERMES_TOKEN: ${{ secrets.hermes-token }}
```

- **`always()`:** roda mesmo quando o `hermes ci` reprovou. É justamente aí que o comentário
  mais ajuda.
- **Em `pull_request` e `pull_request_review`:** uma aprovação também atualiza o comentário
  (desde a v0.24.0). Não comenta em push nem na fila de merge.
- **Exige o `HERMES_TOKEN`:** sem o secret `HERMES_PAT`, o passo só avisa no log.
- **Passo separado:** o token de escrita (`HERMES_TOKEN`) nunca fica no mesmo passo que roda o
  código do PR.
- **Nunca reprova:** se não conseguir comentar, o passo só avisa no log e sai com sucesso.
- **PR de fork não recebe comentário:** o GitHub não entrega secrets a PRs de fork. O resumo do
  job continua lá.
- O comentário aparece com o autor do token (a conta dona do `HERMES_PAT`).

O caller não muda: ele já passa o `hermes-token`. Basta trocar a versão do engine.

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
| `HERMES_PAT` | secret da org | você (`gh secret set`) | Token de automação (abre os PRs do Hermes e escreve o comentário do relatório); chega ao engine como `hermes-token` / `HERMES_TOKEN` |

Secrets são passados explicitamente pelo caller, nunca com `secrets: inherit`.

## O check `Hermes CI`

É o **único** required check dos repositórios governados. O nome é sempre o mesmo, em todo
repositório, porque é um commit status publicado pelo engine e não o nome de um job do caller. Um
job pulado conta como aprovado no GitHub; por isso o job final roda sempre e decide explicitamente.
Se o status nunca for publicado, o merge fica bloqueado. Veja o
[ADR 0006](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0006-status-hermes-ci.md).
