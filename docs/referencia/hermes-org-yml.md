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
  ref: hermes/v0.31.0
registry: ghcr.io/acme
runner: ubuntu-latest
aprovadores_padrao: [acme*plataforma]
administradores: [acme*plataforma]   # opcional (desde a v0.28.0): quem vê as políticas no portal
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
  modo_dev_no_repo: false       # true: cada repo pode ligar o próprio modo_dev
  # modo_dev:
  #   expira: 2026-12-31
  #   motivo: validação inicial do sandbox com uma única pessoa
identidade:                     # opcional (desde a v0.22.0)
  nome: ACME
  icone: https://acme.example.com/marca/hermes.png
  documentacao: https://docs.acme.example.com/hermes/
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
| `administradores` | lista | não | `[]` (ninguém) | Administradores do Hermes: usuários ou `<org>*<time>`. Só eles veem o menu **Políticas** no portal; para os outros, as páginas respondem 404 (desde a `hermes/v0.28.0`). Veja [Auditar as políticas da organização](../guias/politicas-da-org.md#ver-no-portal) |
| `seguranca.nivel_minimo` | nível | não | `wood` | Piso do nível: repos podem subir, nunca descer |
| `seguranca.modo_minimo` | modo | não | `observe` | Piso do modo |
| `waivers.max_dias` | 1–365 | não | `90` | Validade máxima de um waiver |
| `waivers.nunca_dispensaveis` | lista | não | `[secrets, critical-vuln]` | Regras que nunca aceitam waiver |
| `governanca.repositorios` | lista | não | `[]` | Repos governados (só o nome). Repos vazios são pulados |
| `governanca.aprovacoes_minimas` | 0–6 | não | `1` | Aprovações exigidas pelo ruleset |
| `governanca.code_owners` | bool | não | `true` | Exige revisão de code owners (quando há aprovações) |
| `governanca.fila_de_merge` | bool | não | `false` | Liga a fila de merge: squash, um PR por vez, e as regras de PR reavaliadas contra a `main` atual (desde a v0.24.0) |
| `governanca.modo_dev` | objeto ou nulo | não | `null` | [Modo desenvolvimento](../guias/modo-dev.md) da org inteira. Ativo, vale antes do `modo_dev` de qualquer repositório |
| `governanca.modo_dev.expira` | data | sim (no bloco) | — | Depois desta data o modo é ignorado (máx. 90 dias) |
| `governanca.modo_dev.motivo` | texto 10–200 | sim (no bloco) | — | Por que o modo está ligado |
| `governanca.modo_dev.autoaprovacao` | bool | não | `true` | Etiqueta `hermes:aprovado` conta como aprovação |
| `governanca.modo_dev_no_repo` | bool | não | `false` | Deixa cada repositório ligar o próprio [modo desenvolvimento](../guias/modo-dev.md) com o bloco `modo_dev` no `hermes.yml`. Com `false`, esse bloco é ignorado com o aviso `DEV004` (desde a `hermes/v0.27.0`) |
| `identidade.nome` | texto 1–60 | não | nome da org no GitHub | Nome da organização no cabeçalho e no rodapé dos textos do Hermes |
| `identidade.icone` | URL `https://` | não | ícone do engine | Ícone (PNG ou SVG, quadrado) do cabeçalho e do rodapé |
| `identidade.documentacao` | URL `https://` | não | sem link | Documentação do Hermes para os devs, linkada no rodapé |

## O que `hermes setup org` aplica

| Item | Valor |
|---|---|
| Arquivo | `<org>/.github:hermes-org.yml` igual ao local |
| Variables da org (visibilidade `all`) | `HERMES_ENGINE_REPO`, `HERMES_ENGINE_REF`, `HERMES_REGISTRY`, `HERMES_RUNNER` |
| Secret da org | Só confere se `HERMES_PAT` existe e mostra o comando para criá-lo |
| Por repositório: merge | Só squash (desliga merge commit e rebase, desde a v0.21.0), com o título e o corpo do PR como mensagem do commit (`squash_merge_commit_title=PR_TITLE` e `squash_merge_commit_message=PR_BODY`, desde a v0.23.0), auto-merge e apagar branch depois do merge |
| Por repositório: ruleset `hermes-main` | No branch padrão: sem deleção, sem force push, histórico linear, PR com `aprovacoes_minimas`, descarta aprovações antigas a cada push, `Hermes CI` exigido, sem bypass; merge queue se `fila_de_merge` |
| Por repositório: environments | Um GitHub Environment por ambiente do `hermes.yml` |

Repositórios inexistentes ou vazios são pulados. Sem `hermes.yml`, os environments ficam para a
próxima execução.

!!! warning "Atualizando para a v0.23.0"
    O squash com título e corpo do PR só vale depois de rodar `hermes setup org --apply` de novo.
    Até lá, o GitHub continua montando a mensagem do squash do jeito antigo.

## Identidade: como o Hermes se apresenta

Desde a v0.22.0, todo texto que o Hermes escreve no GitHub (PRs de promoção, candidata,
produção e rollback, o aviso de PR substituído, o resumo do job e o comentário do relatório)
tem o mesmo visual ([ADR 0017](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0017-identidade-visual-nos-prs.md)):

- **cabeçalho:** ícone, "Hermes · <título>" e, logo abaixo, o nome da organização;
- **alertas do GitHub** (`[!NOTE]`, `[!TIP]`, `[!IMPORTANT]`, `[!WARNING]`, `[!CAUTION]`) para o
  que você precisa fazer;
- **tabelas** curtas e **detalhes recolhidos** para o que é técnico;
- **rodapé:** versão do engine, organização, link da execução e da documentação.

O bloco `identidade` muda só o nome, o ícone e o link da documentação. Sem o bloco, o nome é o da
org no GitHub (por exemplo, `acme`), o ícone é o do engine (servido da tag da versão em uso) e o
rodapé fica sem o link da documentação. As duas URLs precisam começar com `https://`.
