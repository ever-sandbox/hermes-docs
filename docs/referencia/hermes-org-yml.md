# hermes-org.yml

A política da org: de onde vem o engine, o registry, os pisos de segurança, os limites de waiver e
a governança dos repositórios. Fica no repositório `<org>/.github` e é publicada por
`hermes setup org`. Nenhum nome de org fica no código do engine: tudo que é específico da org
mora aqui.

- Schema: [`schemas/hermes-org.schema.json`](https://github.com/ever-sandbox/hermes-engine/blob/main/schemas/hermes-org.schema.json)
- No CI, o engine lê `hermes-org.yml` do repositório `<org>/.github`. Localmente, passe `--org`.

## Exemplo

```yaml
version: 1
engine:
  repo: acme/hermes-engine
  ref: hermes/v0.21.0
registry: ghcr.io/acme
runner: ubuntu-latest
aprovadores_padrao: [acme*plataforma]
seguranca:
  nivel_minimo: wood
  modo_minimo: observe
waivers:
  max_dias: 90
  nunca_dispensaveis: [secrets, critical-vuln]
governanca:
  repositorios: [loja, catalogo]
  aprovacoes_minimas: 1
  code_owners: true
  fila_de_merge: false
  # modo_dev:
  #   expira: 2026-12-31
  #   motivo: validação inicial do sandbox com uma única pessoa
```

## Campos

| Campo | Tipo | Obrigatório | Padrão | Descrição |
|---|---|---|---|---|
| `version` | `1` | sim | — | Versão do contrato |
| `engine.repo` | `<owner>/<nome>` | sim | — | Repositório do engine (workflows, CLI e identidade da assinatura) |
| `engine.ref` | `hermes/vX.Y.Z[-rc.N]` | sim | — | Versão padrão da org |
| `registry` | texto | sim | — | Prefixo das imagens, ex.: `ghcr.io/<org>` |
| `runner` | texto | não | `ubuntu-latest` | Runner dos jobs do Hermes |
| `aprovadores_padrao` | lista (mín. 1) | sim | — | Usuários ou `<org>*<time>` |
| `seguranca.nivel_minimo` | nível | não | `wood` | Piso do nível: repos podem subir, nunca descer |
| `seguranca.modo_minimo` | modo | não | `observe` | Piso do modo |
| `waivers.max_dias` | 1–365 | não | `90` | Validade máxima de um waiver |
| `waivers.nunca_dispensaveis` | lista | não | `[secrets, critical-vuln]` | Regras que nunca aceitam waiver |
| `governanca.repositorios` | lista | não | `[]` | Repos governados (só o nome). Repos vazios são pulados |
| `governanca.aprovacoes_minimas` | 0–6 | não | `1` | Aprovações exigidas pelo ruleset |
| `governanca.code_owners` | bool | não | `true` | Exige revisão de code owners (quando há aprovações) |
| `governanca.fila_de_merge` | bool | não | `false` | Liga a merge queue (squash, ALLGREEN) |
| `governanca.modo_dev` | objeto ou nulo | não | `null` | [Modo desenvolvimento](../guias/modo-dev.md) |
| `governanca.modo_dev.expira` | data | sim (no bloco) | — | Depois desta data o modo é ignorado (máx. 90 dias) |
| `governanca.modo_dev.motivo` | texto 10–200 | sim (no bloco) | — | Por que o modo está ligado |
| `governanca.modo_dev.autoaprovacao` | bool | não | `true` | Etiqueta `hermes:aprovado` conta como aprovação |

## O que `hermes setup org` aplica

| Item | Valor |
|---|---|
| Arquivo | `<org>/.github:hermes-org.yml` igual ao local |
| Variables da org (visibilidade `all`) | `HERMES_ENGINE_REPO`, `HERMES_ENGINE_REF`, `HERMES_REGISTRY`, `HERMES_RUNNER` |
| Secret da org | Só confere se `HERMES_PAT` existe e mostra o comando para criá-lo |
| Por repositório: merge | Só squash (desliga merge commit e rebase, desde a v0.21.0), auto-merge e apagar branch depois do merge |
| Por repositório: ruleset `hermes-main` | No branch padrão: sem deleção, sem force push, histórico linear, PR com `aprovacoes_minimas`, descarta aprovações antigas a cada push, `Hermes CI` exigido, sem bypass; merge queue se `fila_de_merge` |
| Por repositório: environments | Um GitHub Environment por ambiente do `hermes.yml` |

Repositórios inexistentes ou vazios são pulados. Sem `hermes.yml`, os environments ficam para a
próxima execução.
