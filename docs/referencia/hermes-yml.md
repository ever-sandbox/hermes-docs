# hermes.yml v2

O contrato de cada repositório. Fica na raiz e descreve o ciclo de entrega, o nível de segurança e
a versão do engine. Os targets **não** são listados: o Hermes os descobre pelos arquivos.

- Schema: [`schemas/hermes.schema.json`]({hermes_github}/hermes-engine/blob/main/schemas/hermes.schema.json)
- Gerado por `hermes init`; validado por `hermes validate`.
- Em PRs, é lido da **branch base** (veja [governança lida da base](../explicacao/governanca-da-base.md)).
  Isso vale também para os aprovadores de produção, o aceite e a política de hotfix: um PR não
  consegue mudar a lista de quem o aprova (desde a v0.26.0).

## Exemplo completo

```yaml
version: 2
produto: loja

ciclo:
  canais: [pull_request, merge_main, hotfix_pr, rollback_pr]
  ambientes:
    - nome: dev
      automatico: true
    - nome: homolog
      promove_de: dev
      smoke: true
    - nome: prod
      promove_de: homolog
      producao: true
      aprovadores: [acme*leads]
      aceite: [acme*qa]
  hotfix:
    declarantes: [acme*plantao]
    aprovadores: [acme*lideres]
    posmortem_horas: 48
    exigir_incidente: true
  entrega:
    pausar: []

seguranca:
  nivel: bronze
  modo: observe

alvos:
  overrides:
    - path: apps/legado/legado-api
      testes: false
  smoke:
    loja-api:
      porta: 8080
      caminho: /health

engine:
  ref: hermes/v0.46.0

modo_dev:                     # opcional; só vale se a org permitir
  expira: 2027-02-28
  motivo: projeto novo em adoção do Hermes
```

## Raiz

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `version` | `2` | sim | Versão do contrato |
| `produto` | identificador | sim | Nome de exibição do repositório/monorepo. Minúsculas, números e `-` |
| `ciclo` | objeto | sim | Canais e cadeia de ambientes |
| `seguranca` | objeto | sim | Nível e modo de adoção |
| `alvos` | objeto | não | Ajustes de targets e smoke |
| `engine` | objeto | sim | Versão fixa do engine |
| `notificacoes` | objeto ou nulo | não | Avisos no Teams deste repositório. Veja [abaixo](#notificacoesteams) |
| `modo_dev` | objeto ou nulo | não | [Modo desenvolvimento](../guias/modo-dev.md) só deste repositório. Veja [abaixo](#modo_dev) (desde a `hermes/v0.27.0`) |
| `fila_de_merge` | bool | não | Fila de merge deste repositório no ruleset `hermes-main`: `true` liga, `false` desliga. Ausente: a da org (`governanca.fila_de_merge`). Vale na próxima governança da org (todo dia, ou o workflow `hermes-governanca` do `.github` à mão), se a org deixar (`governanca.fila_de_merge_no_repo`). Desde a v0.45.0, [ADR 0040]({hermes_github}/hermes-engine/blob/main/docs/adr/0040-fila-de-merge-por-repositorio.md) |
| `trunk` | objeto ou nulo | não | Garantias trunk-based deste repositório (`TBD001` a `TBD003`). Veja [abaixo](#trunk) (desde a v0.41.0) |
| `banco` | objeto ou nulo | não | Migrações de banco (Liquibase) deste repositório. Veja [abaixo](#banco) (desde a v0.42.0) |

## `ciclo`

| Campo | Tipo | Padrão | Descrição |
|---|---|---|---|
| `canais` | lista | `[pull_request, merge_main]` | Eventos aceitos: `pull_request`, `merge_main`, `hotfix_pr`, `rollback_pr`. `hotfix_pr` liga o [hotfix](#ciclohotfix) |
| `ambientes` | lista (mín. 1) | — | Cadeia linear de ambientes, na ordem de promoção |
| `entrega.pausar` | lista de nomes | `[]` | Ambientes congelados. Veja [abaixo](#cicloentregapausar) |
| `linhas_de_manutencao` | bool ou nulo | `null` | Liga as [linhas de manutenção](../guias/linha-de-manutencao.md) `release/<alvo>/X.Y`. Vazio herda a org; exige o hotfix ligado (desde a v0.31.0) |
| `hotfix` | objeto ou nulo | `null` | Quem declara e aprova hotfix, e o prazo do pós-mortem. Veja [abaixo](#ciclohotfix) |
| `implantacao` | objeto ou nulo | `null` (herda a org) | Esperar o cluster confirmar a promoção antes de seguir, em todos os ambientes. Veja [abaixo](#cicloimplantacao) (desde a v0.35.0) |

### `ciclo.ambientes[]`

| Campo | Tipo | Padrão | Descrição |
|---|---|---|---|
| `nome` | identificador | — | Nome do ambiente; também o nome do overlay e do GitHub Environment |
| `promove_de` | identificador | `null` | Ambiente anterior na cadeia |
| `automatico` | bool | `false` | O PR de promoção ganha auto-merge (sem aprovação humana) |
| `smoke` | bool | `false` | Roda o smoke depois que a promoção entra |
| `producao` | bool | `false` | Exige candidata aceita (`ACE001`, `REL002`) e aprovação (`PRD001`) |
| `aprovadores` | lista (máx. 50) | `[]` | Quem aprova produção. Usuário do GitHub ou `<org>*<time>` |
| `aceite` | lista (máx. 50) | `[]` | Produção: quem aceita a candidata (UAT). Vazio usa `aprovadores` |
| `implantacao` | objeto ou nulo | `null` (herda o ciclo) | A [confirmação da implantação](#cicloimplantacao) só deste ambiente (desde a v0.35.0) |

!!! note "`aprovadores` vazio"
    Em ambiente de produção, a lista vazia herda os `aprovadores_padrao` da org (desde a v0.20.2).

!!! warning "Aprovadores e aceite vêm da base"
    Desde a v0.26.0, o `PRD001` e o `ACE001` leem `aprovadores` e `aceite` do `hermes.yml` da
    **branch base**, nunca do PR. Um PR que se coloca na lista não consegue se aprovar: a lista
    nova só vale depois do merge. Exceção: na adoção (a base ainda não tem `hermes.yml`), vale o
    do PR.

### `ciclo.entrega.pausar`

Lista de ambientes **congelados**. Cada nome precisa existir em `ciclo.ambientes`
(`entrega.pausar: ambientes inexistentes ...`, senão). Para um ambiente congelado, o Hermes não
abre:

- PR de promoção para ele;
- candidata para ele (quando é produção);
- PR de produção, nem para uma candidata aberta antes do congelamento e aceita (mergeada)
  durante ele (desde a v0.21.0).

Um PR de promoção ou de produção que já estava aberto antes de congelar não é fechado. Desde a
v0.23.0, porém, o CI do PR reprova com **`ENV001`** qualquer PR que altere o overlay, a candidata
ou o aceite de um ambiente congelado no `hermes.yml` da branch base. A exceção é o PR de rollback
do Hermes (título `hermes: rollback` e branch `hermes/rollback-`). Veja a
[regra](regras.md#env001-ambiente-congelado).

!!! warning "O `ENV001` precisa de uma execução nova do CI"
    A regra só reprova quando o CI do PR roda depois do congelamento (push, edição do título,
    revisão ou atualização da branch). O PR de produção sempre passa por isso, porque a
    aprovação dispara o CI. Com a [fila de merge](glossario.md#fila-de-merge-merge-queue) ligada
    (desde a v0.24.0), a fila roda o `ENV001` de novo antes de qualquer merge. Sem a fila, um PR
    de ambiente não produtivo com o check verde de antes do congelamento ainda pode ser
    mergeado: não faça o merge dele enquanto o ambiente estiver congelado.

A cadeia **para** no ambiente congelado: o Hermes não pula para o ambiente seguinte. Os
ambientes anteriores continuam recebendo promoções. O log do job diz, por exemplo,
`ambiente prod congelado (entrega.pausar): sem candidata`.

Tirar o ambiente da lista não destrava nada sozinho: a cadeia anda por eventos (o merge de um
build ou de uma promoção). A próxima promoção acontece no próximo merge que mover a cadeia.

### `ciclo.hotfix`

Política do **hotfix**: a correção urgente que vai direto para produção, sem candidata (desde a
v0.26.0). Passo a passo em [Corrigir produção com hotfix](../guias/hotfix.md).

| Campo | Tipo | Padrão | Descrição |
|---|---|---|---|
| `declarantes` | lista (mín. 1) | — | Quem pode abrir o PR da branch `hotfix/<nome>` (`HOT002`). Usuário ou `<org>*<time>` |
| `aprovadores` | lista (mín. 1) | — | Quem aprova o PR urgente `hermes: hotfix <N> para <prod>` (`HOT006`). O autor desse PR, o declarante e quem participou da entrega não contam |
| `exigir_incidente` | bool | `true` | Exige a chave do incidente no título, como `[INC-123]` (`HOT003`) |
| `posmortem_horas` | inteiro 1–240 | `48` | Prazo do pós-mortem, contado do merge do PR do hotfix. Vencido, bloqueia hotfix novo (`HOT005`) |

O hotfix só liga com as **duas** coisas: este bloco e `hotfix_pr` em `ciclo.canais`. Também é
preciso um ambiente com `producao: true`. Faltando algo, o `hermes validate`, o `hermes doctor`
e o CI avisam com `HOT009`.

```yaml
ciclo:
  canais: [pull_request, merge_main, hotfix_pr]
  hotfix:
    declarantes: [acme*plantao]
    aprovadores: [acme*lideres]
    posmortem_horas: 48
    exigir_incidente: true
```

!!! warning "Ligue antes do incidente"
    A política é lida do `hermes.yml` da branch base. Ligar o hotfix (ou entrar em
    `declarantes`) no próprio PR do hotfix não adianta: faça o merge dessa mudança antes, num PR
    separado.

O hotfix sai da `main`. Para corrigir **só** a versão que está em produção, existe a
[linha de manutenção](../guias/linha-de-manutencao.md) (`linhas_de_manutencao`, desligada por
padrão, desde a v0.31.0).

### `ciclo.implantacao`

Desde a v0.35.0. O merge de uma promoção só muda o Git; quem aplica no cluster é o CD (Argo CD,
Flux, um script), no ritmo dele. Com `confirmar: true`, o Hermes **espera o CD avisar** que aplicou
antes de rodar o smoke, abrir o próximo passo ou criar a Release. Como funciona em
[Como o Hermes sabe que o cluster aplicou](../explicacao/promocao-por-pr.md#como-o-hermes-sabe-que-o-cluster-aplicou).

| Campo | Tipo | Padrão | Descrição |
|---|---|---|---|
| `confirmar` | bool ou nulo | `false` | Espera um GitHub Deployment `success` do commit, com `environment` igual ao nome do ambiente (`dev`) ou ao ambiente e o target (`dev/loja-api`) |
| `prazo_minutos` | inteiro 1–30 ou nulo | `15` | Minutos, contados do merge, para a confirmação chegar. Esgotado: [`DPL001`](regras.md#entrega-e-producao) |

O valor vem do mais específico, **campo a campo**: o ambiente (`ciclo.ambientes[].implantacao`),
depois o ciclo (`ciclo.implantacao`), depois a org (`implantacao` no
[`hermes-org.yml`](hermes-org-yml.md)). Sem nenhum, fica desligado.

```yaml
ciclo:
  implantacao: {confirmar: true, prazo_minutos: 15}   # todos os ambientes
  ambientes:
    - nome: dev
      automatico: true
      implantacao: {confirmar: false}                  # dev não espera
    - nome: homolog
      promove_de: dev
      smoke: true
```

!!! warning "Só ligue com o CD avisando"
    Sem ninguém postando o GitHub Deployment, toda promoção para no prazo com `DPL001`. Configure o
    CD primeiro: veja [Avisar o Hermes com o Argo CD](../guias/cluster-local.md#avisar-o-hermes-que-a-promocao-foi-implantada).
    Desligar a confirmação num ambiente que a tinha afrouxa o ciclo e pede um aprovador da org
    (`GOV010`).

## `seguranca`

| Campo | Tipo | Padrão | Descrição |
|---|---|---|---|
| `nivel` | `wood` \| `bronze` \| `silver` \| `gold` | — | Quais gates rodam e bloqueiam. Veja [níveis e gates](niveis-e-gates.md) |
| `modo` | `observe` \| `warn` \| `block` | `block` | Fora de `block`, gates bloqueantes não travam o merge: em `observe` só informam, em `warn` avisam. `compliance` e `secrets` travam sempre |

O valor efetivo nunca fica abaixo do piso da org (`POL001`). Um PR não pode afrouxar estes campos
em relação à base (`GOV009`).

## `alvos`

| Campo | Tipo | Descrição |
|---|---|---|
| `overrides[].path` | caminho relativo | Diretório do target |
| `overrides[].testes` | bool ou nulo | `false` desliga os testes do target |
| `smoke.<id>` | objeto | Smoke do target com esse ID |

### `alvos.smoke.<id>`

| Campo | Tipo | Padrão | Descrição |
|---|---|---|---|
| `porta` | inteiro 1–65535 | — | Porta do health |
| `caminho` | caminho | `/health` | Caminho HTTP |
| `contem` | texto | `null` | Texto esperado na resposta |
| `urls` | mapa ambiente → URL | `{}` | URL base por ambiente. Sem URL, o Hermes sobe a imagem por digest num contêiner. Com URL, ligue a [confirmação da implantação](#cicloimplantacao): sem ela, o smoke pode testar a versão anterior |

O smoke só roda em ambientes com `smoke: true` e para targets listados aqui. Ligar `smoke` num
ambiente sem listar nenhum target não testa nada: o Hermes avisa com `CFG014` (desde a v0.32.0).

## `engine`

| Campo | Tipo | Descrição |
|---|---|---|
| `ref` | `hermes/vX.Y.Z` ou `hermes/vX.Y.Z-rc.N` | Versão fixa do engine. Refs móveis não são aceitas. Deve ser igual ao `engine-ref` do caller |

## `notificacoes.teams`

Quem recebe os avisos do Teams. Passo a passo em [Receber avisos no Teams](../guias/teams.md).

| Campo | Tipo | Padrão | Descrição |
|---|---|---|---|
| `ligado` | bool | herda da org | `false` desliga os avisos deste repositório |
| `canal` | identificador | herda da org | Nome do canal no secret `HERMES_TEAMS_CANAIS`. Nunca uma URL |
| `eventos` | lista | herda da org | `aprovacao_pendente`, `promovido`, `falha`, `hotfix`, `rollback`, `release` |
| `targets.<chave>` | `ligado`, `canal`, `eventos` | herda do repositório | A chave é o ID de um target ou um contexto (o começo do ID, antes de um `-`). Chave que não existe: `CFG013` |

## `modo_dev`

O [modo desenvolvimento](../guias/modo-dev.md) **só deste repositório** (desde a
`hermes/v0.27.0`): enquanto ativo, o autor pode aprovar a própria ida para produção (e o aceite
e o hotfix) com a etiqueta `hermes:aprovado`. Serve para um projeto novo com uma pessoa só.

| Campo | Tipo | Obrigatório | Padrão | Descrição |
|---|---|---|---|---|
| `expira` | data `AAAA-MM-DD` | sim (no bloco) | — | Último dia do modo. No máximo 90 dias à frente (`DEV003`, senão). Depois dela, o modo é ignorado (`DEV002`). O total somado tem limite (padrão 180 dias, `DEV005`, desde a v0.33.0) |
| `motivo` | texto 10–200 | sim (no bloco) | — | Por que o modo está ligado |
| `autoaprovacao` | bool | não | `true` | A etiqueta `hermes:aprovado` conta como aprovação |

```yaml
modo_dev:
  expira: 2027-02-28
  motivo: projeto novo em adoção do Hermes
```

- **Só vale se a org permitir**, com `governanca.modo_dev_no_repo: true` no
  [`hermes-org.yml`](hermes-org-yml.md). Sem a permissão, o bloco é ignorado com o aviso `DEV004`.
- É lido do `hermes.yml` confiável: o da **branch base** no PR e na fila de merge, o da `main`
  na entrega. Um PR que liga o modo não se aprova sozinho: vale depois do merge.
- Desde a v0.33.0, ligar ou renovar num repositório que já usa o Hermes espera um aprovador da org no
  próprio PR (`GOV010`).
- Ativo, mostra o aviso `DEV001` em toda execução.
- Se o modo da org (`governanca.modo_dev`) também estiver ativo, vale o da org.
- O `hermes init` gera o bloco com `expira` daqui a 90 dias. `--dias-modo-dev N` (1 a 90) muda o
  prazo; `--sem-modo-dev` não gera o bloco.
- Para sair do modo, apague o bloco num PR. Depois do merge, produção volta a exigir a aprovação
  de outra pessoa.

## `trunk`

As garantias trunk-based **deste repositório** (desde a v0.41.0). Os campos são os mesmos do
[`trunk` do `hermes-org.yml`](hermes-org-yml.md#trunk) e sobrescrevem a org **campo a campo**: o
que você não declara vem da org e, sem ela, do padrão.

| Campo | Valores | Padrão | O que faz |
|---|---|---|---|
| `modo` | `warn`, `block`, `desligado` | herda da org (`warn`) | Rigor do `TBD001` (branch longa) e do `TBD002` (PR grande) |
| `branch_idade_max_dias` | 1 a 60 | herda da org (`3`) | Limite do `TBD001` |
| `pr_linhas_max` | 50 a 10000 | herda da org (`400`) | Limite do `TBD002` |
| `ignorar` | lista de globs | herda da org (lockfiles, inclusive NuGet, e `**/generated/**`) | Arquivos fora da conta de linhas. **Substitui** a lista herdada: repita o que quiser manter |
| `main_vermelha` | `warn`, `block`, `desligado` | herda da org (`warn`) | Rigor do `TBD003` |

```yaml
trunk:
  modo: block                 # este time já quer bloquear
  pr_linhas_max: 300          # e com um limite menor que o da org
```

- **Endurecer é livre.** Ligar `block` ou baixar um limite entra num PR comum.
- **Afrouxar pede a org.** Baixar o rigor, aumentar um limite ou acrescentar um glob em `ignorar`
  espera, no próprio PR, a aprovação de alguém de `aprovadores_padrao` da org (`GOV010`). Veja
  [o que é afrouxar](../explicacao/governanca-da-base.md#afrouxar-o-ciclo-pede-a-org).
- Como o resto da governança, vale o `trunk` da **branch base**: a mudança passa a valer nos PRs
  seguintes.

## `banco`

As migrações de banco (Liquibase) **deste repositório** (desde a v0.42.0,
[ADR 0037](../explicacao/adrs.md)).
Um target com a pasta `infra/database/liquibase/<target>/` entra sozinho: este bloco só ajusta. Os
campos de cima sobrescrevem o [`banco` do `hermes-org.yml`](hermes-org-yml.md#banco) **campo a
campo**, e `alvos` ajusta um target. Passo a passo em
[Migrações de banco](../guias/migracoes-de-banco.md).

| Campo | Valores | Padrão | O que faz |
|---|---|---|---|
| `ferramenta` | `liquibase` | `liquibase` | Ferramenta de migração. Só o Liquibase, por enquanto |
| `imagem_base` | imagem OCI | herda da org (sem ela, `DB006`) | O `FROM` da imagem de migração de cada target, `<registry>/<repositório>/<target>-banco`. Ex.: `ghcr.io/acme/hermes-liquibase:0.45.0` |
| `modo` | `aplicar`, `plano`, `desligado` | `plano` | `aplicar`: o Job do Argo CD roda o `liquibase update` antes da aplicação. `plano`: só mostra no log o SQL que rodaria, sem tocar no banco. `desligado`: sem Job e sem imagem de migração |
| `regras` | `warn`, `block`, `desligado` | herda da org (`warn`) | Rigor de [`DB001` a `DB005`](regras.md#banco-de-dados) no PR |
| `contextos` | ambiente → texto | todos | O `--contexts` do Liquibase em cada ambiente (ex.: `{dev: dev, prod: prod}`) |
| `timeout_min` | 1 a 240 | `15` | Limite do Job, em minutos |
| `alvos.<id>` | objeto | — | Ajustes de um target: `modo`, `contextos`, `timeout_min`, `changelog` e `segredo` |
| `alvos.<id>.changelog` | caminho | `infra/database/liquibase/<target>/changelog-master.xml` | O changelog mestre, relativo à raiz do repositório |
| `alvos.<id>.segredo` | nome de Secret | `<target>-banco` | O Secret do cluster com a URL, o usuário e a senha de migração. Nunca no git nem no Actions |

```yaml
banco:
  modo: aplicar               # este repositório já aplica as migrações
  contextos: {dev: dev, homolog: homolog, prod: prod}
  alvos:
    relatorios-api:
      modo: plano             # este target ainda só mostra o SQL
```

- **Endurecer é livre.** Ligar `block` em `regras` entra num PR comum.
- **Afrouxar pede a org.** Baixar o rigor de `regras` espera a aprovação de alguém de
  `aprovadores_padrao` da org no próprio PR (`GOV010`).

## Identificadores e aprovadores

- **Identificador:** `^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$` (ex.: `loja-api`).
- **Aprovador/dono:** usuário do GitHub (`maria-ops`) ou time no formato `<org>*<time>`
  (`acme*leads`).
