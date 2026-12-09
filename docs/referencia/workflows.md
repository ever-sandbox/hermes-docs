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
    types: [opened, synchronize, reopened, edited, labeled, unlabeled]   # edited: título e base
  pull_request_review:
    types: [submitted, edited, dismissed]   # aprovação dada ou retirada
  merge_group:
  push:
    branches: [main]   # com linhas de manutenção: [main, 'release/**']

permissions:
  contents: read
  statuses: write
  packages: write
  pull-requests: write   # comentário do relatório no PR
  id-token: write        # assinatura das imagens
  deployments: read      # confirmação da implantação pelo CD (desde a v0.35.0)

jobs:
  hermes:
    uses: acme/hermes-engine/.github/workflows/ci.yml@hermes/v0.46.3
    with:
      engine-ref: hermes/v0.46.3
    secrets:
      HERMES_ENTREGA_CHAVE: ${{ secrets.HERMES_ENTREGA_CHAVE }}   # App Hermes Entrega
      hermes-token: ${{ secrets.HERMES_PAT }}                     # PAT de reserva
      HERMES_LEITURA_CHAVE: ${{ secrets.HERMES_LEITURA_CHAVE }}   # aprovador por time e .github privado
      teams-webhook: ${{ secrets.HERMES_TEAMS_WEBHOOK }}          # opcional: avisos no Teams
      teams-canais: ${{ secrets.HERMES_TEAMS_CANAIS }}            # opcional: um canal por squad
```

Secret que não existe chega vazio: pode deixar todas as linhas. Os outros dois callers
(`hermes-rollback.yml` e `hermes-promover.yml`) repassam os mesmos secrets. Desde a v0.34.0, eles
também repassam o `HERMES_LEITURA_CHAVE`, usado só com o `.github` privado.

| Evento | Por quê |
|---|---|
| `pull_request` | Ciclo do PR |
| `pull_request` (`edited`) | Reavalia o `CMT001` quando o título do PR muda (desde a v0.21.0) |
| `pull_request` (`labeled`, `unlabeled`) | Reavalia a etiqueta `hermes:aprovado` no modo dev, posta ou tirada |
| `pull_request_review` | Reavalia `PRD001`/`ACE001` quando alguém aprova, muda ou retira a aprovação (`edited` e `dismissed`: desde a v0.32.0) |
| `merge_group` | Fila de merge, quando `fila_de_merge` está ligada. Desde a v0.24.0, roda de novo as regras de PR contra a `main` atual |
| `push` na `main` | Build, publicação, assinatura e promoção |

!!! warning "Subir de versão é mais que trocar o número"
    O `hermes init` **nunca sobrescreve** um caller que já existe. Compare o seu com o exemplo acima
    (ou gere um novo numa pasta vazia) e copie as linhas que faltam, no mesmo PR da versão nova.

    | Novidade | O que precisa estar no caller |
    |---|---|
    | v0.21.0: título do PR reavaliado | `edited` em `pull_request.types` |
    | v0.29.0 e v0.30.0: Teams | `teams-webhook` e `teams-canais`, nos três callers |
    | v0.31.0: linhas de manutenção | `'release/**'` em `push.branches`, só se for usá-las |
    | v0.32.0: comentário e Apps | `pull-requests: write` (sem ela o GitHub **recusa iniciar** o workflow), `HERMES_ENTREGA_CHAVE`, `HERMES_LEITURA_CHAVE` e o bloco `on:` novo |
    | v0.33.0: rollback por target e digest | `target` e `digest` no `hermes-rollback.yml` (opcional). No caller do CI, nada |
    | v0.34.0: `.github` privado | `HERMES_LEITURA_CHAVE` no `hermes-promover.yml` e no `hermes-rollback.yml`, só se o `.github` é privado. A descrição nova do `target` do rollback (vazio = os da última promoção; `*` = todos) é opcional |
    | v0.35.0: implantação confirmada | `deployments: read` em `permissions` do caller de CI (`hermes.yml`). **Obrigatória**: sem ela o GitHub **recusa iniciar** o workflow, mesmo com a confirmação desligada. Nos outros dois callers, nada |
    | v0.36.0: aviso `REL003`, faxina de branches e actions em Node 24 | Nada: só a versão |
    | v0.37.0: Release de reconstrução (`+build.N`, saiu na v0.40.0) | Nada: só a versão |
    | v0.40.0: um job por gate | Nada: só a versão |
    | v0.40.0: versão é conteúdo, menos etiquetas na imagem, sem `+build.N` | Nada: só a versão |
    | v0.40.0: caminho até produção no PR de código, etapa no título dos PRs, `hermes ambientes` | Nada: só a versão |
    | v0.41.0: garantias trunk-based (`TBD001`–`TBD003`) e job `métricas` | Nada: só a versão. A Política passa a usar `statuses: read` e o job novo `pull-requests: read` e `statuses: read`, que o caller já concede |
    | v0.42.0: migrações de banco, `hermes bump`, `hermes org simular` e quebra-vidro | Nada: só a versão. O quebra-vidro usa um caller **à parte**, `hermes-quebra-vidro.yml`, que o `hermes init` cria (veja [Quebra-vidro](../guias/quebra-vidro.md)) |
    | v0.43.0: `hermes novo` e pedido de repositório por issue | Nos repositórios, nada: só a versão. No `.github` da org, o caller **à parte** `hermes-novo-repo.yml`, que o `hermes setup org` instala (veja [Criar um repositório](../guias/criar-repositorio.md)). Na v0.43.1, troque a versão nele também |

    O `hermes doctor` confere a versão, as permissões e os secrets repassados. A ordem completa está
    em [Atualizar e voltar a versão do engine](../operacao/versao-do-engine.md).

## Workflow reutilizável `ci.yml` (engine)

Entrada: `engine-ref` (obrigatória, igual à tag do `uses:` e ao `engine.ref` do `hermes.yml`). Os
jobs rodam o engine do **commit do próprio workflow**; um `engine-ref` diferente da tag chamada é
recusado.

| Job | Nome do check | O que faz | Permissão especial |
|---|---|---|---|
| `politica` | `Política` | `hermes ci --execute --gate politica`: regras (título, governança, aprovações, congelamento, hotfix, linhas e, desde a v0.41.0, trunk-based), plano, versões e overlays. Termina em segundos e diz, na saída `gates`, quais jobs de gate rodam | Sem token de automação e sem assinatura. Desde a v0.41.0, `statuses: read`, para o `TBD003` ler o `Hermes CI` da `main` (o caller já concede) |
| `segredos`, `sast`, `vulnerabilidades`, `licencas`, `sbom`, `testes`, `assinatura` | `Segredos`, `Análise estática (SAST)`, `Vulnerabilidades`, `Licenças (SCA)`, `SBOM`, `Build e testes`, `Assinatura` | `hermes ci --execute --gate <gate>`: um gate cada, em paralelo, só os que o nível liga. Resumo, log inteiro (um grupo por target ou scanner) e anotações na linha só do gate | Nenhuma: sem token de automação e sem assinatura |
| `build` | `Build da imagem` | `hermes ci --execute --gate build`. No PR, constrói sem publicar e roda mesmo com outro gate vermelho. No push, publica só se nenhum gate falhou nem foi cancelado | `packages: write` |
| `relatorio` | `Relatório` | `hermes relatorio juntar`: junta as partes num `hermes-report.json` e reprova se um gate reprovou ou não entregou a parte (INF001). Não roda código do PR | Nenhuma |
| `comentario` | `comentário no PR` | `hermes comment`, só em PR. Nunca reprova | `pull-requests: write` |
| `assinar` | `assinatura` | `hermes assinar`: assina os digests do relatório. Só em push que entrega | `id-token: write` |
| `entrega` | `entrega` | `hermes promote`: abre os PRs, tags e Releases. Só em push que entrega. Desde a v0.33.0, lê também os status dos commits (`statuses: read`, que o caller já concede). Desde a v0.35.0, lê os GitHub Deployments do CD (`deployments: read`, com o `GITHUB_TOKEN`) | Environment `hermes-entrega` (App) ou PAT de reserva |
| `metricas` | `métricas` | `hermes metricas --saida hermes-metricas.json`: DORA e trunk-based, publicado no artefato `hermes-metricas` que o portal lê. Só em push na branch padrão, em paralelo à entrega e **fora do veredito**: falhar não reprova nada (desde a v0.41.0) | `pull-requests: read` e `statuses: read` |
| `hermes-ci` | `Hermes CI` | Roda sempre e publica o commit status `Hermes CI` com `hermes status` | `statuses: write` |

```mermaid
flowchart LR
    P["politica<br/>hermes ci --gate politica"] --> G["um job por gate<br/>em paralelo"]
    G --> B["build<br/>Build da imagem"]
    B --> R["relatorio<br/>hermes relatorio juntar"]
    R --> C["comentario<br/>só em PR"]
    R --> A["assinar<br/>só em push que entrega"]
    A --> E["entrega<br/>hermes promote"]
    R --> H["hermes-ci<br/>publica Hermes CI"]
    P -.-> MET["metricas<br/>só em push na main<br/>fora do veredito"]
    A --> H
    E --> H
```

O job `entrega` não tem `concurrency`, de propósito: o GitHub cancelaria a entrega do meio quando três
merges chegam juntos. Execuções sobrepostas se resolvem pela ordem dos commits na `main`.

Até a v0.31.0, tudo rodava num job só. A separação (v0.32.0) garante que o código do seu PR nunca
fica perto da chave que assina ou da chave que entrega.

Até a v0.37.0, o plano e todos os gates rodavam num job só, `plano e gates` (`plan`), e um vermelho
dizia só `plan: failure`. Desde a v0.40.0, cada gate tem o seu job (ADR 0032). Os jobs de gate
aparecem na lista de checks do PR com o nome do job do caller na frente, como `hermes / Segredos`,
mas o único check obrigatório continua o `Hermes CI`: o ruleset não depende desses nomes. O caller
não muda, só o `engine-ref`. Cada job sobe o próprio Dagger, então o consumo de minutos do Actions
cresce, mas o tempo total do PR quase não muda. Veja
[Hermes CI vermelho](../guias/diagnosticar-hermes-ci.md).

O relatório passa de um job para o outro com a impressão digital (SHA-256) conferida. Os artefatos
são `hermes-report` (o que o portal lê), `hermes-report-plano`, `hermes-report-assinado`,
`hermes-sbom` e, desde a v0.41.0, `hermes-metricas`. Desde a v0.40.0, cada job de gate sobe também a sua parte, `hermes-parte-<gate>`,
que o job `relatorio` junta; o SHA-256 conferido pelo `assinar` vem do `relatorio`. O runner vem da variable `HERMES_RUNNER` (padrão `ubuntu-latest`).

### O comentário no PR

- Aparece em `pull_request` e `pull_request_review`, mesmo quando o `hermes ci` reprovou.
- Desde a v0.32.0, usa o `GITHUB_TOKEN` do job: o autor é o `github-actions`. Não precisa de PAT.
- Se não conseguir comentar, só avisa no log. Num PR de fork, veja o resumo do job.

### De onde vem o token da entrega

1. Se o App Hermes Entrega está configurado, o job emite um token do App: só deste repositório,
   válido por no máximo uma hora e revogado no fim.
2. Se não está, ou se a emissão falha, vale o **PAT de reserva** (`HERMES_PAT`), com um aviso `⚠` no
   log e no relatório que diz qual dos dois aconteceu.
3. Com `governanca.permitir_pat: false` no `hermes-org.yml`, o PAT é recusado (código 3).

## Rollback

`.github/workflows/hermes-rollback.yml` (gerado por `hermes init`) é disparado à mão com as
entradas `ambiente`, `motivo` e, desde a v0.33.0, `target` e `digest` (opcionais), e chama o
`rollback.yml` do engine. Um caller antigo continua funcionando, sem as duas novas. `hermes-promover.yml` faz o mesmo
para a [promoção sob demanda](../guias/promover-sob-demanda.md), com `ambiente`, `target` e `motivo`.

!!! warning "Só a partir da branch padrão"
    Desde a v0.32.0, o disparo manual só vale na branch padrão. Escolher outra branch em **Run
    workflow** termina com `✗ rode a partir da branch padrão (main)` e código 3. Nada é aberto.

## Variables e secrets

| Nome | Tipo | Definido por | Uso |
|---|---|---|---|
| `HERMES_ENGINE_REPO` | variable da org | `hermes setup org` | De onde baixar o CLI |
| `HERMES_ENGINE_REF` | variable da org | `hermes setup org` | Versão padrão da org |
| `HERMES_REGISTRY` | variable da org | `hermes setup org` | Raiz das imagens: cada target publica em `<raiz>/<repositório>/<target>` |
| `HERMES_RUNNER` | variable da org | `hermes setup org` | Runner dos jobs |
| `HERMES_ENTREGA_AMBIENTE` | variable do repo | `hermes setup org`, com tudo pronto | Liga o environment `hermes-entrega` no workflow |
| `HERMES_ENTREGA_CHAVE` | secret do environment `hermes-entrega` | você | Chave do App Hermes Entrega. Nunca na org nem no repositório |
| `HERMES_ENTREGA_CLIENT_ID` | variable da org | você | Client ID do App |
| `HERMES_GOVERNANCA_CHAVE` | secret do environment `hermes-governanca` do `.github` | você | Chave do App Hermes Governança, usada pelo `hermes-governanca.yml` |
| `HERMES_GOVERNANCA_CLIENT_ID` | variable da org | você | Client ID do App |
| `HERMES_GOVERNANCA_AMBIENTE` | variable do `.github` | `hermes setup org`, com tudo pronto | Liga o environment `hermes-governanca` |
| `HERMES_LEITURA_CHAVE`, `HERMES_LEITURA_CLIENT_ID` | secret e variable da org | você (obrigatório com `.github` privado) | App Hermes Leitura: aprovadores por time e `hermes-org.yml` de um `.github` privado |
| `HERMES_PAT` | secret da org | você (reserva, opcional) | Token pessoal usado só sem token de App; chega ao engine como `hermes-token` |
| `HERMES_TEAMS_WEBHOOK`, `HERMES_TEAMS_CANAIS` | secrets da org ou do repo | você (opcional) | [Avisos no Teams](../guias/teams.md) |
| `HERMES_SEM_ORG` | variable da org ou do repo | você (raro) | `true` = usar o Hermes **sem** `hermes-org.yml` de propósito. Só vale se o arquivo não existe |

Secrets são passados explicitamente pelo caller, nunca com `secrets: inherit`.

## O check `Hermes CI`

É o **único** required check dos repositórios governados. O nome é sempre o mesmo, em todo
repositório, porque é um commit status publicado pelo engine e não o nome de um job do caller. Um
job pulado conta como aprovado no GitHub; por isso o job final roda sempre e decide explicitamente.
Se o status nunca for publicado, o merge fica bloqueado. Desde a v0.32.0, ele só é publicado em
eventos avaliados contra a branch padrão (ou uma linha de manutenção ligada): um PR empilhado sobre
outra branch roda os gates, mas só ganha o `Hermes CI` quando você muda a base para a `main`. Veja o
[ADR 0006]({hermes_github}/hermes-engine/blob/main/docs/adr/0006-status-hermes-ci.md).

Desde a v0.40.0, a descrição do status diz o gate e a regra que falharam:

| Estado | Descrição de exemplo | Quando |
|---|---|---|
| `failure` | `1 gate falhou: Segredos (SEC001)` | Um ou mais gates reprovaram |
| `failure` | `infraestrutura, rode de novo: 1 gate falhou: Vulnerabilidades (INF001)` | Uma ferramenta não conseguiu rodar; não é o código do PR |
| `pending` | `aguardando aprovação (PRD001); nada a corrigir` | O único motivo é esperar alguém (`PRD001`, `ACE001`, `HOT006`, `GOV010`). O merge continua bloqueado: o ruleset exige `success` |

Veja o [ADR 0032]({hermes_github}/hermes-engine/blob/main/docs/adr/0032-um-job-por-gate.md).
