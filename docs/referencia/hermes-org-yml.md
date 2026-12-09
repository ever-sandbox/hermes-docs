# hermes-org.yml

A política da org: de onde vem o engine, o registry, os pisos de segurança, os limites de waiver e
a governança dos repositórios. Fica no repositório `<org>/.github` e é publicada por
`hermes setup org`. Nenhum nome de org fica no código do engine: tudo que é específico da org
mora aqui.

- Schema: [`schemas/hermes-org.schema.json`]({hermes_github}/hermes-engine/blob/main/schemas/hermes-org.schema.json)
- No CI, o engine lê `hermes-org.yml` do repositório `<org>/.github`. Localmente, passe `--org`.

## Exemplo

```yaml
version: 1
engine:
  repo: acme/hermes-engine
  ref: hermes/v0.46.3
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
  # permitir_pat: false         # só depois que todos os repos tiverem o App (desde a v0.32.0)
  # quatro_olhos: estrito       # estrito | cruzado | sem_autoria | desligado (desde a v0.33.0)
  # modo_dev_total_dias: 180    # total do modo dev de um repositório (desde a v0.33.0)
  # linhas_de_manutencao: true  # padrão da org para release/X.Y (desde a v0.31.0)
  # quebra_vidro:               # time de emergência (desde a v0.42.0). Veja abaixo
  #   time: hermes-emergencia
  # modo_dev:
  #   expira: 2026-12-31
  #   motivo: validação inicial do sandbox com uma única pessoa
identidade:                     # opcional (desde a v0.22.0)
  nome: ACME
  icone: https://acme.example.com/marca/hermes.png
  documentacao: https://docs.acme.example.com/hermes/
# notificacoes:                 # opcional: avisos no Teams. Nunca coloque URL aqui
#   teams:
#     canal: plataforma
#     eventos: [aprovacao_pendente, falha, hotfix, rollback]
# implantacao:                 # opcional (desde a v0.35.0): esperar o CD confirmar a promoção
#   confirmar: true
#   prazo_minutos: 15
# trunk:                       # opcional (desde a v0.41.0): garantias trunk-based. Veja abaixo
#   modo: warn                 # TBD001 e TBD002: warn | block | desligado
#   main_vermelha: warn        # TBD003: warn | block | desligado
# hermes:                      # opcional (desde a v0.42.0): saída do engine em anéis. Veja abaixo
#   aneis: {0: [loja]}
# banco:                       # opcional (desde a v0.42.0): migrações de banco. Veja abaixo
#   imagem_base: ghcr.io/acme/hermes-liquibase:0.45.0
```

## Campos

| Campo | Tipo | Obrigatório | Padrão | Descrição |
|---|---|---|---|---|
| `version` | `1` | sim | — | Versão do contrato |
| `engine.repo` | `<owner>/<nome>` | sim | — | Repositório do engine (workflows, CLI e identidade da assinatura) |
| `engine.ref` | `hermes/vX.Y.Z[-rc.N]` | sim | — | Versão padrão da org |
| `registry` | texto | sim | — | Raiz das imagens, ex.: `ghcr.io/<org>`. A imagem de cada target é `<registry>/<repositório>/<target>` ([abaixo](#registry-por-repositorio)) |
| `runner` | texto | não | `ubuntu-latest` | Runner dos jobs do Hermes |
| `aprovadores_padrao` | lista (mín. 1) | sim | — | Usuários ou `<org>*<time>`. Desde a v0.33.0, são eles que aprovam um PR que afrouxa o ciclo (`GOV010`) |
| `administradores` | lista | não | `[]` (ninguém) | Administradores do Hermes: usuários ou `<org>*<time>`. Só eles veem o menu **Políticas** no portal; para os outros, as páginas respondem 404 (desde a `hermes/v0.28.0`). Veja [Auditar as políticas da organização](../guias/politicas-da-org.md#ver-no-portal). Também são eles que aceitam (`/aprovar`) ou recusam um pedido de repositório novo, nunca o próprio (desde a `hermes/v0.43.0`; times só com a App Hermes Leitura). Veja [Criar um repositório](../guias/criar-repositorio.md) |
| `seguranca.nivel_minimo` | nível | não | `wood` | Piso do nível: repos podem subir, nunca descer |
| `seguranca.modo_minimo` | modo | não | `observe` | Piso do modo |
| `waivers.max_dias` | 1–365 | não | `90` | Validade máxima de um waiver |
| `waivers.nunca_dispensaveis` | lista | não | `[secrets, critical-vuln]` | Regras que nunca aceitam waiver |
| `governanca.repositorios` | lista | não | `[]` | Repos governados (só o nome). Repos vazios são pulados |
| `governanca.aprovacoes_minimas` | 0–6 | não | `1` | Aprovações exigidas pelo ruleset |
| `governanca.code_owners` | bool | não | `true` | Exige revisão de code owners (quando há aprovações) |
| `governanca.fila_de_merge` | bool | não | `false` | Liga a fila de merge: squash, um PR por vez, e as regras de PR reavaliadas contra a `main` atual (desde a v0.24.0). É o padrão: cada repositório pode escolher a sua com `fila_de_merge` no `hermes.yml` (desde a v0.45.0) |
| `governanca.fila_de_merge_no_repo` | bool | não | `true` | Repositórios escolhem a própria fila no `hermes.yml`. Com `false`, vale sempre a da org e o `fila_de_merge` do repositório é ignorado (o passo da governança avisa). Desde a v0.45.0, [ADR 0040]({hermes_github}/hermes-engine/blob/main/docs/adr/0040-fila-de-merge-por-repositorio.md) |
| `governanca.ruleset_org` | bool | não | `true` | Cria e mantém o ruleset `hermes-org` (PR obrigatório) na branch padrão do `.github`. Com `false`, a org protege o `.github` do jeito dela; ruleset de outro nome nunca é tocado. Só adicione o campo depois que todos os repositórios usarem a v0.46.0 ou mais nova. Veja [Configurar a org](../operacao/configurar-org.md#org-nova-que-ja-esta-em-uso) (desde a v0.46.0) |
| `governanca.modo_dev` | objeto ou nulo | não | `null` | [Modo desenvolvimento](../guias/modo-dev.md) da org inteira. Ativo, vale antes do `modo_dev` de qualquer repositório |
| `governanca.modo_dev.expira` | data | sim (no bloco) | — | Depois desta data o modo é ignorado (máx. 90 dias) |
| `governanca.modo_dev.motivo` | texto 10–200 | sim (no bloco) | — | Por que o modo está ligado |
| `governanca.modo_dev.autoaprovacao` | bool | não | `true` | Etiqueta `hermes:aprovado` conta como aprovação |
| `governanca.modo_dev_no_repo` | bool | não | `false` | Deixa cada repositório ligar o próprio [modo desenvolvimento](../guias/modo-dev.md) com o bloco `modo_dev` no `hermes.yml`. Com `false`, esse bloco é ignorado com o aviso `DEV004` (desde a `hermes/v0.27.0`) |
| `governanca.modo_dev_total_dias` | 1–730 | não | `180` | Total acumulado de dias do modo dev de um repositório. Renovar não reinicia; passou, `DEV005` (desde a v0.33.0) |
| `governanca.quatro_olhos` | `estrito`, `cruzado`, `sem_autoria`, `desligado` | não | `estrito` | Quem conta ao aprovar produção, aceite e hotfix. Veja [abaixo](#quatro-olhos) (desde a v0.33.0) |
| `governanca.permitir_pat` | bool | não | `true` | Aceita o PAT quando não há token de App. `false`: o Hermes só usa token de App. Só a org decide (desde a v0.32.0). Veja [Criar os GitHub Apps](../guias/configurar-apps.md#5-desligue-o-pat-opcional-recomendado) |
| `governanca.linhas_de_manutencao` | bool | não | `false` | Padrão da org para as [linhas de manutenção](../guias/linha-de-manutencao.md); o `hermes.yml` sobrescreve nos dois sentidos (desde a v0.31.0) |
| `notificacoes.teams.ligado` | bool | não | `true` | `false` desliga os avisos em **todos** os repositórios |
| `notificacoes.teams.canal` | identificador | não | `padrao` | Nome de um canal do secret `HERMES_TEAMS_CANAIS` |
| `notificacoes.teams.eventos` | lista | não | todos | `aprovacao_pendente`, `promovido`, `falha`, `hotfix`, `rollback`, `release`. Veja [Receber avisos no Teams](../guias/teams.md) |
| `identidade.nome` | texto 1–60 | não | nome da org no GitHub | Nome da organização no cabeçalho e no rodapé dos textos do Hermes |
| `identidade.icone` | URL `https://` | não | ícone do engine | Ícone (PNG ou SVG, quadrado) do cabeçalho e do rodapé |
| `identidade.documentacao` | URL `https://` | não | sem link | Documentação do Hermes para os devs (esta documentação), linkada no rodapé. Desde a `hermes/v0.43.0`, cada regra citada no comentário do PR também vira link para a sua seção: `<documentacao>/referencia/regras/#tbd001` |
| `implantacao.confirmar` | bool | não | `false` | Padrão da org para a [confirmação da implantação](hermes-yml.md#cicloimplantacao): antes do smoke, do próximo passo e da Release, esperar o GitHub Deployment `success` que o CD posta. O `hermes.yml` sobrescreve (`ciclo.implantacao` e cada ambiente) (desde a v0.35.0) |
| `implantacao.prazo_minutos` | 1–30 | não | `15` | Minutos, contados do merge, para a confirmação chegar. Esgotado: `DPL001` (desde a v0.35.0) |
| `trunk.modo` | `warn`, `block`, `desligado` | não | `warn` | `TBD001` (branch longa) e `TBD002` (PR grande). Veja [abaixo](#trunk) (desde a v0.41.0) |
| `trunk.branch_idade_max_dias` | 1–60 | não | `3` | `TBD001`: dias desde o commit mais antigo do PR (desde a v0.41.0) |
| `trunk.pr_linhas_max` | 50–10000 | não | `400` | `TBD002`: linhas acrescentadas + removidas (desde a v0.41.0) |
| `trunk.ignorar` | lista de globs | não | lockfiles (inclusive NuGet) e `**/generated/**` | Arquivos que não contam no tamanho do PR. **Substitui** a lista padrão (desde a v0.41.0) |
| `trunk.main_vermelha` | `warn`, `block`, `desligado` | não | `warn` | `TBD003`: PR que não é `fix`/`revert` com a `main` vermelha (desde a v0.41.0) |
| `governanca.quebra_vidro` | objeto ou nulo | não | `null` | Time de emergência com bypass no ruleset da `main`. Veja [abaixo](#governancaquebra_vidro) (desde a v0.42.0) |
| `hermes` | objeto | não | anel 2 para todos | Saída do engine em anéis (`aneis`, `anel_padrao`, `espera_dias_uteis`, `automerge`, `segurar`). Veja [abaixo](#hermes-saida-em-aneis) (desde a v0.42.0) |
| `banco` | objeto | não | `modo: plano`, `regras: warn` | Padrão da org para as migrações de banco. Veja [abaixo](#banco) (desde a v0.42.0) |

!!! warning "Campo novo? Primeiro os repositórios, depois a org"
    O arquivo é lido em modo estrito: um engine antigo **recusa** um campo que não conhece, e o CI
    daquele repositório para. Só publique `hermes`, `banco`, `governanca.quebra_vidro`, `trunk`, `implantacao`, `quatro_olhos`, `modo_dev_total_dias`, `permitir_pat`, `linhas_de_manutencao` ou `notificacoes`
    quando **todos** os repositórios usarem um engine que os conheça. Veja
    [Atualizar e voltar a versão do engine](../operacao/versao-do-engine.md).

!!! warning "O `.github` precisa ser legível pelos repositórios"
    Desde a v0.32.0, no Actions, se o `hermes-org.yml` não puder ser lido, o Hermes **para** com o
    código 4 (antes, seguia com os padrões). O `GITHUB_TOKEN` de um job não lê outro repositório
    privado. Duas saídas: deixe o `.github` legível (o arquivo não tem segredo nenhum) ou, desde a
    v0.34.0, configure o App Hermes Leitura: ele lê o arquivo em **todos** os jobs (plano, assinatura,
    entrega, promoção e rollback). Veja [`.github` privado](../guias/configurar-apps.md#github-privado).

## `hermes`: saída em anéis

Desde a v0.42.0 ([ADR 0036](../explicacao/adrs.md)).
Diz em que ordem uma versão nova do engine chega aos repositórios. O
[`hermes bump`](cli.md#hermes-bump-saida-em-aneis) abre o PR de versão em cada repositório
quando o anel dele chega.

| Campo | Valores | Padrão | O que faz |
|---|---|---|---|
| `hermes.aneis` | anel (`0` a `9`) → lista de repositórios | `{}` | Quem está em cada anel (só o nome do repositório). O anel 0 recebe no dia da Release |
| `hermes.anel_padrao` | 0 a 9 | `2` | Anel de quem não está listado |
| `hermes.espera_dias_uteis` | anel → 0 a 60 | `{1: 3, 2: 5}` | Dias úteis de espera **depois do anel anterior**. Dia útil é de segunda a sexta, sem feriados |
| `hermes.automerge` | bool | `false` | `true`: o PR de versão entra sozinho com o `Hermes CI` verde |
| `hermes.segurar` | bool | `false` | `true`: nenhum PR de versão sai. Uma issue aberta com a etiqueta `hermes-segurar-anel` faz o mesmo |

```yaml
hermes:
  aneis:
    0: [sandbox-a, sandbox-b]   # no dia da Release
    1: [loja-web, catalogo]     # times voluntários
  anel_padrao: 2
```

## `banco`

Desde a v0.42.0 ([ADR 0037](../explicacao/adrs.md)).
O padrão da org para as migrações de banco. Os campos são os mesmos do
[`banco` do `hermes.yml`](hermes-yml.md#banco) (menos `alvos`), e o `hermes.yml` sobrescreve
campo a campo.

| Campo | Valores | Padrão | O que faz |
|---|---|---|---|
| `banco.ferramenta` | `liquibase` | `liquibase` | Ferramenta de migração |
| `banco.imagem_base` | imagem OCI | — | Base da imagem de migração de cada target. Sem ela, `DB006` e nada de banco é construído |
| `banco.modo` | `aplicar`, `plano`, `desligado` | `plano` | O que o Job do Argo CD faz |
| `banco.regras` | `warn`, `block`, `desligado` | `warn` | Rigor de `DB001` a `DB005` |
| `banco.contextos` | ambiente → texto | todos | O `--contexts` do Liquibase por ambiente |
| `banco.timeout_min` | 1 a 240 | `15` | Limite do Job, em minutos |

```yaml
banco:
  imagem_base: ghcr.io/acme/hermes-liquibase:0.45.0   # ou um espelho que o cluster alcança
```

## `governanca.quebra_vidro`

Desde a v0.42.0. O time de emergência que pode entrar na `main` **sem PR** quando o próprio
Hermes está fora do ar. Cada uso abre uma issue de pós-mortem. Vazio: ninguém tem bypass. Passo a
passo em [Quebra-vidro](../guias/quebra-vidro.md).

| Campo | Valores | O que faz |
|---|---|---|
| `governanca.quebra_vidro.time` | slug de um time da org | O time com bypass no ruleset da `main` (ex.: `hermes-emergencia`). Crie o time antes; o `hermes setup org` só o põe no ruleset |

```yaml
governanca:
  quebra_vidro:
    time: hermes-emergencia
```

## `trunk`

As garantias trunk-based (desde a v0.41.0): branch curta (`TBD001`), PR pequeno (`TBD002`) e
`main` vermelha só aceita correção (`TBD003`). O que cada uma diz e como resolver está em
[Hermes CI vermelho](../guias/diagnosticar-hermes-ci.md#avisos-trunk-based-tbd001-tbd002-e-tbd003).

```yaml
trunk:
  modo: warn                    # TBD001 e TBD002
  branch_idade_max_dias: 3
  pr_linhas_max: 400
  main_vermelha: warn           # TBD003
  ignorar:                      # substitui a lista padrão: repita o que quiser manter
    - "**/*.lock"
    - "**/package-lock.json"
    - "**/pnpm-lock.yaml"
    - "**/packages.lock.json"   # NuGet
    - "**/go.sum"
    - "**/generated/**"
    - "**/openapi/*.json"       # exemplo: um arquivo gerado do seu projeto
```

| Campo | Valores | Padrão | O que faz |
|---|---|---|---|
| `modo` | `warn`, `block`, `desligado` | `warn` | Rigor do `TBD001` e do `TBD002`. `warn` mostra ⚠ no comentário do PR e não reprova; `block` reprova; `desligado` não avalia |
| `branch_idade_max_dias` | 1 a 60 | `3` | `TBD001` aparece quando o commit mais antigo do PR (data de autoria) tem **mais** dias que isto |
| `pr_linhas_max` | 50 a 10000 | `400` | `TBD002` aparece quando as linhas acrescentadas + removidas desde o ancestral comum com a `main` passam disto. Binários não contam |
| `ignorar` | lista de globs | `**/*.lock`, `**/package-lock.json`, `**/pnpm-lock.yaml`, `**/packages.lock.json`, `**/go.sum`, `**/generated/**` | Arquivos fora da conta de linhas. `**` atravessa pastas; `*` e `?` não. A lista **substitui** a padrão |
| `main_vermelha` | `warn`, `block`, `desligado` | `warn` | Rigor do `TBD003` |

**De onde vem o valor.** Campo a campo, do mais geral ao mais específico:

```mermaid
flowchart LR
    P["Padrão do engine<br/>warn, 3 dias, 400 linhas"] --> O["hermes-org.yml<br/>trunk"]
    O --> R["hermes.yml do repositório<br/>trunk"]
    R --> V["O que vale<br/>no PR"]
```

- O `trunk` do [`hermes.yml`](hermes-yml.md#trunk) sobrescreve só os campos que declara. O resto vem
  da org e, sem a org, do padrão.
- Vale o `hermes.yml` da **branch base** do PR: o PR não muda o próprio limite.
- **Afrouxar** no `hermes.yml` (de `block` para `warn`, de `warn` para `desligado`, aumentar os
  limites ou acrescentar globs em `ignorar`) pede, no próprio PR, a aprovação de alguém de
  `aprovadores_padrao` da org (`GOV010`). Endurecer não pede nada.
- As três regras valem só em PR para a branch padrão (PR empilhado é avaliado quando chega à
  `main`; PR para `release/*` fica de fora). Também ficam de fora os PRs do Hermes (`hermes/*`).
  Um PR `hotfix/*` fica fora só do `TBD001`.

**Quando ligar `block`.** Deixe em `warn` por uns 30 dias e olhe o "teriam bloqueado" das
[métricas](../guias/metricas.md#quando-a-org-liga-o-block). Com poucos PRs que teriam sido
barrados, ligar `block` não trava o time. Ligue numa mudança deste arquivo, como qualquer campo
novo: só depois que **todos** os repositórios usarem a v0.41.0 ou mais nova.

## Quatro olhos

`governanca.quatro_olhos` diz quem conta ao aprovar produção (`PRD001`), aceite (`ACE001`) e hotfix
(`HOT006`). O autor do PR nunca conta, e a aprovação vale só para o último commit, em todos os modos.

| Valor | Pediu à mão | Empurrou commit no PR | Escreveu o código entregue |
|---|---|---|---|
| `estrito` (padrão) | não conta | não conta | não conta |
| `cruzado` | não conta | não conta | conta, se **cada** commit entregue tiver a aprovação de alguém que não o escreveu |
| `sem_autoria` | não conta | não conta | conta |
| `desligado` | conta | conta | conta |

O modo desenvolvimento suspende a regra. O padrão vale mesmo sem escrever o campo. Detalhes em
[Aprovar uma produção](../guias/aprovar-producao.md#quatro-olhos-quem-conta) e na
[ADR 0030]({hermes_github}/hermes-engine/blob/main/docs/adr/0030-quem-pode-aprovar.md).

## Registry por repositório {#registry-por-repositorio}

Desde a v0.44.0, o nome da imagem já separa os repositórios: é `<registry>/<repositório>/<ID do
target>` (e `<registry>/<repositório>/<ID>-banco`, com banco), por exemplo
`ghcr.io/acme/loja/loja-api`. `<repositório>` é o nome do repositório no GitHub, em minúsculas.
Então o ID do target só precisa ser único **no repositório**: dois repositórios com um target
`loja-api` publicam em pacotes diferentes, e o `hermes novo` não recusa mais um ID que já existe
em outro repositório.

O `registry` (e a variable `HERMES_REGISTRY` da org, que o `hermes setup org` grava a partir dele)
é só a **raiz**. Não crie mais a variable `HERMES_REGISTRY` no repositório como prefixo próprio:
com ela no formato `ghcr.io/acme/loja-nova`, a imagem vira `ghcr.io/acme/loja-nova/loja-nova/<ID>`.
Se um repositório tem essa variable da v0.43, apague-a ao subir para a v0.44.0
(`gh variable delete HERMES_REGISTRY -R acme/loja-nova`): o nome que a base dele já usa
(`ghcr.io/acme/loja-nova/<ID>`) passa a ser exatamente o da v0.44.

!!! note "Um pacote por imagem no GHCR"
    O GHCR cria o pacote `<repositório>/<ID>` no primeiro push, privado e ligado ao repositório
    que publicou. Visibilidade e acesso valem **por pacote**: o *pull secret* do cluster (ou do
    Argo CD) precisa ler cada pacote novo, inclusive o `<repositório>/<ID>-banco`.

!!! note "Repositórios de antes da v0.44"
    A base do Kustomize deles usa `<registry>/<ID>`. Não precisa de PR: a próxima promoção mantém
    esse nome em `name` e grava a imagem nova em `newName`. Detalhes em
    [Tags de imagem e Git](tags.md#nome-da-imagem).

## O que `hermes setup org` aplica

| Item | Valor |
|---|---|
| Arquivo | `<org>/.github:hermes-org.yml` igual ao local |
| Variables da org (visibilidade `all`) | `HERMES_ENGINE_REPO`, `HERMES_ENGINE_REF`, `HERMES_REGISTRY`, `HERMES_RUNNER` |
| `<org>/.github`: workflow | `.github/workflows/hermes-governanca.yml`: roda o `setup org --apply` todo dia e a cada mudança no `hermes-org.yml` |
| `<org>/.github`: pedido de repositório | `.github/workflows/hermes-novo-repo.yml` e as etiquetas `hermes-novo-repo`, `aprovado`, `criando`, `pronto`, `recusado` e `invalido` (desde a v0.43.0). Veja [Criar um repositório](../guias/criar-repositorio.md) |
| `<org>/.github`: ruleset `hermes-org` | PR obrigatório na branch padrão, sem bypass (desde a v0.32.0). Com a branch protegida, as mudanças do `setup org` saem num PR (`hermes/governanca`) |
| Repositório do engine: ruleset `hermes-tags` | Tags `hermes/v*`: criar pode; mover e apagar, ninguém (desde a v0.32.0). Só se o engine é da mesma org |
| PAT | Mostra se `HERMES_PAT` existe (reserva, opcional). Com `permitir_pat: false`, lembra de apagá-lo |
| Por repositório: merge | Só squash (desliga merge commit e rebase, desde a v0.21.0), com o título e o corpo do PR como mensagem do commit (`squash_merge_commit_title=PR_TITLE` e `squash_merge_commit_message=PR_BODY`, desde a v0.23.0), auto-merge e apagar branch depois do merge |
| Por repositório: ruleset `hermes-main` | No branch padrão: sem deleção, sem force push, histórico linear, PR com `aprovacoes_minimas`, descarta aprovações antigas a cada push, `Hermes CI` exigido, sem bypass; merge queue se `fila_de_merge` (o do `hermes.yml` do repositório, se a org deixar; senão, o da org) |
| Por repositório: environments | Um GitHub Environment por ambiente do `hermes.yml`, sem revisores: quem aprova produção é o PR (`PRD001`) |
| Por repositório: segredos | Liga secret scanning e push protection |
| Por repositório: App Entrega | Environment `hermes-entrega` só para a branch padrão (e `release/*` com as linhas ligadas) e, quando a chave já está lá, a variable `HERMES_ENTREGA_AMBIENTE` (desde a v0.32.0). No `.github`, o mesmo com `hermes-governanca` |
| Por repositório: ruleset `hermes-linhas` | Protege `release/**`, só com as linhas ligadas. Desligar não o remove |

Repositórios inexistentes ou vazios são pulados. Sem `hermes.yml`, os environments ficam para a
próxima execução.

!!! warning "Atualizando para a v0.23.0"
    O squash com título e corpo do PR só vale depois de rodar `hermes setup org --apply` de novo.
    Até lá, o GitHub continua montando a mensagem do squash do jeito antigo.

## Identidade: como o Hermes se apresenta

Desde a v0.22.0, todo texto que o Hermes escreve no GitHub (PRs de promoção, candidata,
produção e rollback, o aviso de PR substituído, o resumo do job e o comentário do relatório)
tem o mesmo visual ([ADR 0017]({hermes_github}/hermes-engine/blob/main/docs/adr/0017-identidade-visual-nos-prs.md)):

- **cabeçalho:** ícone, "Hermes · <título>" e, logo abaixo, o nome da organização;
- **alertas do GitHub** (`[!NOTE]`, `[!TIP]`, `[!IMPORTANT]`, `[!WARNING]`, `[!CAUTION]`) para o
  que você precisa fazer;
- **tabelas** curtas e **detalhes recolhidos** para o que é técnico;
- **rodapé:** versão do engine, organização, link da execução e da documentação.

O bloco `identidade` muda só o nome, o ícone e o link da documentação. Sem o bloco, o nome é o da
org no GitHub (por exemplo, `acme`), o ícone é o do engine (servido da tag da versão em uso) e o
rodapé fica sem o link da documentação. As duas URLs precisam começar com `https://`.
