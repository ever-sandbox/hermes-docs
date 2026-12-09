# Promoção por PR

Esta página explica **como uma versão anda de um ambiente para o outro** no Hermes e por que
cada passo é um pull request. Se você quer a visão geral de imagens, rc e produção, comece por
[do commit à produção](o-que-vai-para-producao.md).

## O problema

Muitos pipelines fazem uma destas coisas:

- **recompilam** o código para cada ambiente;
- usam **etiquetas móveis**, como `latest` ou `prod`;
- **aplicam direto no cluster**, sem deixar registro revisável.

Nos dois primeiros casos, o que roda em produção pode não ser exatamente o que foi testado. No
terceiro, ninguém sabe depois quem mudou o quê, nem por quê.

## A ideia: um ambiente é um ponteiro no Git

Para o Hermes, um ambiente é **um arquivo no repositório que aponta para um digest** (a impressão
digital da imagem):

```
infra/kubernetes/kustomize/<alvo>/overlays/<ambiente>/kustomization.yaml
```

```yaml title="infra/kubernetes/kustomize/loja-api/overlays/dev/kustomization.yaml"
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - ../../base
images:
  - name: ghcr.io/acme/loja/loja-api
    digest: sha256:8ca4...        # é isto que "está em dev"
```

Ao lado dele fica o `hermes-origem.yaml`, a "certidão de nascimento" do digest: commit e execução
do build, se a imagem foi assinada, a versão e, em produção, a candidata que a trouxe.

A consequência é simples:

- **Mudar um ambiente = mudar esse arquivo.**
- **Mudar um arquivo na `main` = abrir um PR.**
- Logo, **toda promoção é um PR**, com registro: quem abriu, quem aprovou, quem fez o merge e qual
  build.

Quem aplica o arquivo no cluster é o Argo CD (ou outro reconciliador GitOps), depois do merge. O
Hermes nunca toca no cluster.

## A cadeia de PRs

O Hermes abre os PRs em sequência. Cada merge dispara o próximo:

```mermaid
sequenceDiagram
    autonumber
    participant Dev as Você
    participant Main as main
    participant H as Hermes
    Dev->>Main: merge de "feat: cupom" (commit 51b5688)
    H->>H: build único da imagem
    H->>Main: abre "hermes: promover dev (51b5688)"
    Note over Main: dev é automático, entra sozinho com o CI verde
    H->>Main: abre "hermes: promover homolog (0d6e9bb)"
    Dev->>Main: merge humano
    H->>H: smoke em homolog
    H->>Main: abre "hermes: candidata 6 para prod (3aa8884)"
    Note over Main: aceite (UAT), veja Candidata e aceite
    H->>Main: abre "hermes: promover prod com a candidata 6 (7a32013)"
    Note over Main: aprovação de outra pessoa (PRD001)
```

O código entre parênteses no título é o commit que disparou aquele PR. O PR de homolog cita o
merge do PR de dev, e assim por diante.

Desde a v0.40.0 ([ADR 0034]({hermes_github}/hermes-engine/blob/main/docs/adr/0034-promocao-legivel.md)),
o título ganha um fim com a etapa e as versões. O começo não muda:

```text
hermes: promover homolog (0d6e9bb) · etapa 3/5 · loja-api 1.3.2 → 1.4.0
```

`etapa 3/5` é a posição no caminho `código → dev → homolog → candidata → prod`. `1.3.2 → 1.4.0` é
a versão que o ambiente tem hoje e a que vai entrar. Com mais de dois targets, aparecem os dois
primeiros e `+N`.

No histórico da `main`, a cadeia fica assim:

```mermaid
gitGraph
    commit id: "feat: cupom (51b5688)"
    branch promover-dev
    commit id: "overlay dev"
    checkout main
    merge promover-dev id: "promover dev (0d6e9bb)"
    branch promover-homolog
    commit id: "overlay homolog"
    checkout main
    merge promover-homolog id: "promover homolog (3aa8884)"
    branch candidata-prod
    commit id: "candidata-6.yaml"
    checkout main
    merge candidata-prod id: "candidata 6 (7a32013)"
    branch promover-prod
    commit id: "overlay prod + aceite"
    checkout main
    merge promover-prod id: "promover prod" tag: "loja-api/v1.3.0"
```

(No GitHub, as branches se chamam `hermes/promover-dev-<sha7>`, `hermes/candidata-prod-<sha7>` e
assim por diante. O merge é squash.)

### As regras da cadeia

| Situação | O que o Hermes faz |
|---|---|
| Push na `main` com imagem nova | Abre o PR do **primeiro** ambiente, só com os digests que ainda não estão nele |
| Build reaproveitou tudo (mesmo digest) | Não abre PR: "nada a promover" |
| Merge de uma promoção para X | Abre o PR do ambiente seguinte com o **mesmo digest** de X |
| O ambiente seguinte é produção | Abre a [candidata](candidata-e-aceite.md) em vez da promoção |
| Ambiente com `automatico: true` | O PR nasce com auto-merge |
| Ambiente em `ciclo.entrega.pausar` (congelado) | Não abre promoção, candidata nem PR de produção para ele, nem para uma candidata aberta antes do congelamento (desde a v0.21.0). A cadeia para ali: não pula para o seguinte. Um PR que já estava aberto e muda o ambiente reprova no CI com `ENV001` (desde a v0.23.0); o rollback do Hermes passa |
| Produção | Exige APPROVED de um aprovador, exceto quem abriu o PR ou tenha [participado da mudança](../guias/aprovar-producao.md#quatro-olhos-quem-conta) (`PRD001`), reavaliado a cada revisão |
| Um push anterior falhou ou não chegou ao primeiro ambiente | O próximo push (até o merge de uma promoção) leva também esses targets (desde a v0.33.0) |
| A execução é de um commit antigo | Só entrega o que ainda é o atual. Nunca fecha o PR de um commit mais novo (desde a v0.33.0) |
| A execução morreu entre a tag Git e o Release da produção | O push seguinte termina a liberação: o que marca "liberado" é o **Release**, não a tag (desde a v0.34.0) |
| X é o último ambiente | Fim do ciclo e [liberação](semver-por-target.md) |

### Como o PR de promoção aparece

Desde a v0.22.0, todo PR do Hermes tem a mesma identidade visual
([ADR 0017]({hermes_github}/hermes-engine/blob/main/docs/adr/0017-identidade-visual-nos-prs.md)):
cabeçalho com ícone, "Hermes · <título>" e a organização; um alerta do GitHub com o que se
espera de você; tabelas; detalhes recolhidos; e um rodapé com a versão do Hermes, o link da
execução e da documentação. O PR de promoção traz:

| Parte | Conteúdo |
|---|---|
| Título | `hermes: promover homolog (<sha7>)`, a etapa e as versões (desde a v0.40.0) |
| Cabeçalho | "Hermes · Promoção para homolog" e, abaixo, "ACME · mesma imagem do build, sem reconstruir" |
| Alerta | `NOTE` "Auto-merge pedido" (ambiente automático), `NOTE` "Promoção manual. Faça o merge para promover." ou, em produção, `IMPORTANT` com a exigência de aprovação |
| Caminho | **Caminho (etapa 3/5):** `código ✅ → dev ✅ → homolog ⏳ → candidata ○ → prod ○` (desde a v0.40.0) |
| Resumo | Ambiente, origem (`build novo` ou `promoção de dev`) e commit |
| Imagens | Target, versão e digest curto; as referências `imagem@digest` completas ficam recolhidas. Desde a v0.40.0, a versão mostra a de antes e a de agora: `1.3.2 → 1.4.0` |
| O que acontece | Desde a v0.40.0: quem aprova, o que acontece depois do merge e como voltar atrás (workflow `hermes-rollback`; na candidata, fechar o PR) |
| Rodapé | Versão do Hermes, organização, execução, documentação e o lembrete "aberto automaticamente: não edite os arquivos deste PR à mão" |

O nome da organização, o ícone e o link da documentação vêm do bloco
[`identidade`](../referencia/hermes-org-yml.md#identidade-como-o-hermes-se-apresenta) do
`hermes-org.yml`.

A tabela **O que acontece** muda conforme o ambiente:

| Ambiente | Quem aprova | Depois do merge |
|---|---|---|
| Automático (`dev`) | ninguém: entra sozinho com o `Hermes CI` verde | o ambiente passa a usar os digests, o smoke roda (se ligado) e o Hermes abre a próxima etapa |
| Manual (`homolog`) | qualquer pessoa com acesso de escrita faz o merge | o mesmo; antes da produção, a próxima etapa é a candidata |
| Candidata | quem está em `aceite`, exceto quem abriu o PR | o Hermes abre a promoção para produção, que pede a aprovação de produção |
| Produção | os aprovadores, exceto quem abriu o PR | o Hermes grava a tag de versão e o Release de cada target |

Para voltar atrás: nas promoções e na produção, o workflow **hermes-rollback** para aquele
ambiente; na candidata, feche o PR para reprovar (nada muda em produção).

### O caminho no PR de código

Desde a v0.40.0, o dev não precisa abrir os PRs do Hermes para saber onde a mudança dele está. A
entrega mantém um comentário **Caminho até produção** no PR de código, com as etapas
(`código ✅ → dev ✅ → homolog ⏳ → candidata ○ → prod ○`), a versão de cada target e o próximo
passo: o número do PR e quem precisa agir. Veja um
[exemplo no ciclo](../comece-aqui/o-ciclo.md#o-comentario-caminho-ate-producao).

Como o Hermes sabe onde a mudança está? Só pelo Git. Um ambiente tem a mudança quando a origem
(`hermes-origem.yaml`) de cada target que o PR mudou é o commit do PR ou um mais novo.

- A cada push na `main`, a entrega olha os 30 commits mais recentes e só escreve nos PRs que
  mudaram de etapa naquele push.
- Só entram PRs que entraram por squash com `(#N)` no fim do título do commit e que mudaram um
  target com imagem.
- Falha ao escrever vira um aviso no log. O comentário **nunca** para a entrega.

O mesmo cálculo está no comando [`hermes ambientes`](../referencia/cli.md#hermes-ambientes): a
matriz de targets por ambiente e, com token, os PRs que esperam alguém.

### Um commit por PR

Desde a v0.34.0, abrir ou atualizar um PR do Hermes (promoção, candidata, produção, rollback) grava
**um commit só**, com todos os arquivos juntos. Antes era um commit por arquivo.

- Com muitos targets, o histórico do PR fica curto e legível, e a checagem de
  [quatro olhos](../guias/aprovar-producao.md#quatro-olhos-quem-conta) não se perde no excesso de
  commits.
- Se a execução cai no meio, a branch não fica pela metade.
- Se nada mudou, nenhum commit novo é criado, e a aprovação que já existe continua valendo.
- Se outra pessoa empurrou um commit na branch no meio, o Hermes falha em vez de apagá-lo.

!!! note "Por que um token próprio"
    PRs abertos com o `GITHUB_TOKEN` do Actions não disparam outros workflows, e o PR de promoção
    nunca ficaria verde. Por isso o Hermes abre os PRs com o token do App Hermes Entrega ou, como
    reserva, com o secret `HERMES_PAT`.

## PRs concorrentes: o mais novo vence, sem perder nada

O que acontece se dois builds chegam perto um do outro? O Hermes **nunca acumula PRs de promoção
para o mesmo ambiente**. Quando abre um novo, fecha o anterior que ainda está aberto, com a
etiqueta `hermes:substituido` e um comentário "Hermes · PR substituído", com o mesmo visual dos
PRs, que diz "Substituído por #N. Nada a fazer aqui: acompanhe o PR mais novo." (na candidata:
"Candidata substituída pela candidata N por #M."):

```mermaid
sequenceDiagram
    participant H as Hermes
    participant P1 as PR 120 promover dev
    participant P2 as PR 122 promover dev
    H->>P1: abre (build do commit A)
    Note over P1: ainda esperando o CI
    H->>P2: abre (build do commit B, mais novo)
    H->>P1: fecha com hermes:substituido
    Note over P2: leva o digest mais novo e os outros targets do PR 120
```

Desde a v0.33.0, o PR novo **leva os targets do que ele substitui**, com os digests vindos da `main` ou
do build (nunca da branch do PR antigo). O que não vale mais aparece no PR novo em **Fora deste PR**, com
o motivo. Se o PR aberto já faz a mesma mudança, é mantido e não perde aprovação. Quem pediu o PR antigo
continua contando como quem pediu o novo.

Vale para promoção, candidata e PR de produção. Não é preciso limpar nada à mão. Um PR do Hermes
fechado **sem** `hermes:substituido` foi fechado por uma pessoa.

### Branches que sobram

Todo PR do Hermes tem uma branch `hermes/...`. Quando o PR é **mergeado**, o GitHub apaga a branch
(o `hermes setup org` liga essa opção). Quando o PR é **fechado sem merge**, o GitHub não apaga:
quem apaga é o Hermes, ao substituir o PR.

Mesmo assim, sobravam branches: PR fechado à mão por uma pessoa, fechado por uma versão antiga do
Hermes, ou repositório sem o "apagar branch depois do merge". Desde a v0.36.0, no fim de cada entrega,
o Hermes faz uma faxina na família daquele PR (a promoção, a candidata ou o PR de produção de um
ambiente):

| Branch `hermes/...` | O que o Hermes faz |
|---|---|
| De um PR já mergeado ou fechado | Apaga |
| Do PR que está aberto (inclusive o desta execução) | **Nunca** apaga |
| Ainda sem PR (uma execução no meio do caminho) | Deixa: o PR ainda pode ser aberto |
| Já apagada por outra pessoa | Segue sem erro |

O log do job de entrega mostra o que saiu, numa linha `branches de PRs fechados apagadas: ...`. Só
as branches com o prefixo `hermes/` entram na faxina: as suas branches nunca são tocadas.

## Smoke: o teste depois de cada promoção

Validar que o target sobe e poder voltar em minutos faz parte do padrão. Quando uma promoção entra
num ambiente com `smoke: true`, o Hermes chama o health do target (`alvos.smoke` no `hermes.yml`):

- **com `urls` para o ambiente:** chama o ambiente real. Ligue a
  [confirmação da implantação](#como-o-hermes-sabe-que-o-cluster-aplicou) (desde a v0.35.0): sem
  ela, o smoke pode chamar o ambiente antes de o cluster aplicar e testar a versão anterior;
- **sem `urls`:** sobe a imagem promovida (pelo digest) num contêiner e chama o health dela. Isso
  valida a imagem, não o ambiente.

```mermaid
stateDiagram-v2
    direction LR
    state "Promoção entrou" as Entrou
    state "Smoke" as Smoke
    state "Próximo PR (promoção ou candidata)" as Proximo
    state "PR de rollback do ambiente" as Rollback
    [*] --> Entrou
    Entrou --> Smoke: ambiente com smoke
    Entrou --> Proximo: sem smoke
    Smoke --> Proximo: passou
    Smoke --> Rollback: falhou
```

Se o smoke não consegue rodar por um problema de infraestrutura, o Hermes não abre nem o rollback
nem o próximo PR, e o job falha para alguém olhar.

### Quem é testado (desde a v0.34.0)

Cada target responde pelo que mudou:

- São testados os targets que **esta promoção mudou**, mais os de promoções anteriores cuja entrega
  não terminou (falhou, foi cancelada ou ainda roda).
- Os outros targets do ambiente ficam de fora. Um target alheio instável **não é revertido**, não
  entra em quarentena e não segura os outros.
- O target com rollback aberto no ambiente não segue para o próximo; os outros seguem.
- São **três tentativas** antes de reprovar. O health é sempre refeito, sem cache.
- **Infraestrutura ou app?** A imagem não baixou, ou o nome da URL do ambiente não resolve:
  infraestrutura, nada volta. O serviço morre, não abre a porta em 180 s ou não responde: falha do
  app, o target volta.

!!! note "Primeira promoção depois de subir para a v0.34.0"
    O que ainda espera o próximo ambiente é testado uma vez a mais: os commits de engines anteriores
    não têm a marca de "entrega concluída".

## Como o Hermes sabe que o cluster aplicou

Desde a v0.35.0. O merge do PR de promoção só muda o Git. Quem aplica no cluster é o CD (Argo CD,
Flux ou um script), que lê o Git no ritmo dele: o Argo CD, por exemplo, olha a cada minuto ou mais.
O Hermes roda segundos depois do merge. Sem um aviso, ele não sabe se a versão nova já está no ar,
e duas coisas podem dar errado:

- com `urls` no smoke, o Hermes chama o ambiente real **antes** da troca: a versão **anterior**
  responde 200, e a cadeia segue sem a nova ter sido testada;
- em produção, a tag e a Release saem no merge, mesmo se o pod nunca subiu.

A solução é o CD **avisar no próprio repositório**, com um
[GitHub Deployment](../referencia/glossario.md#github-deployment): "apliquei o commit `a1b2c3d` em
`dev`". Com `implantacao.confirmar: true` no [`hermes.yml`](../referencia/hermes-yml.md#cicloimplantacao)
(ou na org), o Hermes espera esse aviso antes de seguir.

```mermaid
sequenceDiagram
    autonumber
    participant GH as GitHub
    participant H as Hermes (job entrega)
    participant CD as CD (Argo CD)
    GH->>H: merge do PR "promover dev"
    H->>GH: há um Deployment "success" de dev? (a cada 15 s, até o prazo)
    CD->>GH: lê a main e aplica no cluster
    CD->>GH: Deployment dev/loja-api, commit a1b2c3d, "success"
    H->>GH: smoke, depois o PR "promover homolog"
```

O que conta como confirmação:

- um Deployment com estado `success` do commit promovido **ou de um commit mais novo da `main`**
  (o CD aplica a ponta, e ela ainda leva o que este commit trouxe);
- com `environment` igual ao nome do ambiente (`dev`) ou ao ambiente e o target (`dev/loja-api`),
  para **cada** target cujo arquivo do ambiente o merge mudou. Se só o `hermes-origem.yaml` mudou,
  nada vai ao cluster e não há espera;
- Deployment de um commit mais antigo, ou de fora da `main`, não conta.

O que acontece em cada caso:

| O CD disse | O que o Hermes faz |
|---|---|
| `success` | Segue: smoke, próximo passo e, em produção, tag e Release |
| `failure` ou `error` (e nenhum `success`) | Para com [`DPL001`](../referencia/regras.md#entrega-e-producao) |
| Nada, até o fim de `prazo_minutos` (padrão 15, máximo 30, contado do merge) | Para com `DPL001` |

Com `DPL001`, **nada segue** (sem smoke, sem próximo PR, sem Release), o Hermes avisa no Teams
(evento `falha`) e comenta no PR do merge, e o `Hermes CI` do commit fica vermelho. **Não há rollback
automático**: um aviso que não chegou não prova que o app está ruim (pode ser o CD parado ou a
notificação mal configurada). Conserte a causa; o próximo push na `main` reavalia e, como o prazo
conta do merge, consulta uma vez sem esperar de novo. Vale também depois do merge de um rollback.

!!! note "Um sinal para ver, não uma tranca"
    Quem tem escrita no repositório consegue postar um Deployment. Por isso o aviso serve para o
    Hermes saber o que está no ar, não para controlar quem entrega: os controles de produção
    continuam sendo a candidata, o aceite e a aprovação. De bônus, a aba **Deployments** do
    repositório mostra o que foi aplicado em cada ambiente e quando.

Para ligar com o Argo CD, veja
[Avisar o Hermes que a promoção foi implantada](../guias/cluster-local.md#avisar-o-hermes-que-a-promocao-foi-implantada).
A recomendação é ligar `implantacao.confirmar` assim que o CD postar os Deployments (antes disso,
toda promoção para com `DPL001`).

## Rollback: voltar também é um PR

O rollback devolve o overlay ao **último digest não rejeitado** (ou a um que você escolhe), tirado do
histórico Git do próprio overlay.
Ele chega de dois jeitos:

- **automático:** o smoke falhou;
- **manual:** alguém rodou o workflow `hermes-rollback` (veja o [guia](../guias/rollback.md)). Sem
  `target`, voltam os targets da **última promoção** do ambiente; `*` volta todos (desde a v0.34.0).

Em ambos, o Hermes abre `hermes: rollback <ambiente> (<sha7>)`. Em ambiente automático, ele ganha
auto-merge. Em produção, continua exigindo aprovação (`PRD001`), e o digest de destino precisa ter
estado numa candidata aceita (`REL002`). A descrição do PR começa com um alerta `WARNING`
"Rollback de <ambiente>", traz o motivo e a lista dos arquivos restaurados.

O rollback do Hermes é a única mudança que passa num ambiente **congelado**
(`ciclo.entrega.pausar`): devolver uma versão que já rodou é a correção de emergência que se quer
justamente ali. Para isso, o PR precisa ter as duas marcas do Hermes, o título `hermes: rollback`
e a branch `hermes/rollback-` (regra `ENV001`, desde a v0.23.0).

```mermaid
gitGraph
    commit id: "promover prod (digest A)"
    commit id: "promover prod (digest B)"
    branch rollback-prod
    commit id: "overlay volta para A"
    checkout main
    merge rollback-prod id: "rollback prod" type: REVERSE
    commit id: "fix: corrige o erro"
    commit id: "promover dev (digest C)"
```

Depois do merge de um rollback:

- **o digest que saiu fica em quarentena** naquele ambiente (desde a v0.33.0): só volta com
  [liberação por PR](../guias/liberar-quarentena.md);
- **o smoke roda nos targets que voltaram**, se o ambiente tem `smoke: true`. Se falhar, o Hermes avisa e
  para: não há rollback em cascata;
- **a cadeia para naquele ambiente.** O Hermes não promove o digest antigo para o ambiente
  seguinte;
- ela volta a andar quando uma promoção mais nova entra (de um build novo). A correção segue o
  caminho normal: PR, build, dev, homolog, candidata, prod.

### Rollback e promoções ao mesmo tempo

| Situação | O que o Hermes faz |
|---|---|
| Um rollback entra e existe uma promoção aberta para o mesmo ambiente | Refaz a promoção sobre a `main`, só com o que ainda vale (digest rejeitado ou código velho sai, com o motivo). Sem isso, ela ficaria em conflito e o CI não rodaria |
| Uma promoção entra e existe um rollback aberto para o mesmo ambiente | Os targets promovidos saem do rollback (ou ele fecha, se não sobra nenhum). Um rollback velho não pode desfazer um build mais novo. Os outros targets continuam |

!!! info "Promoção com digest antigo não é rollback (desde a v0.20.6)"
    Com o [cache por conteúdo](cache-por-conteudo.md), uma promoção pode levar um digest que o
    ambiente já usou. Exemplo: você reverteu um commit, e o conteúdo voltou a ser idêntico ao de
    antes. O Hermes reconhece o PR de promoção pelo título e **segue a cadeia normalmente**. Só
    um commit que não é do Hermes e volta o overlay para um digest já usado é tratado como
    rollback (e, desde a v0.33.0, põe em quarentena o digest que saiu).

## Consequências

- Toda mudança de ambiente é um PR, registrado no Git.
- O mesmo digest atravessa todos os ambientes. Nada é reconstruído no caminho.
- O `hermes-origem.yaml` acompanha o digest na promoção e no rollback, então sempre se sabe de que
  build veio o que está rodando.
- Os PRs precisam do [App Hermes Entrega](../guias/configurar-apps.md) ou do `HERMES_PAT` (reserva).

## Leia também

- [Do commit à produção: imagens, rc e o que vai para prod](o-que-vai-para-producao.md)
- [Candidata e aceite](candidata-e-aceite.md)
- [O ciclo do Hermes](../comece-aqui/o-ciclo.md)
- ADRs: [0028]({hermes_github}/hermes-engine/blob/main/docs/adr/0028-entrega-reconciliada.md), [0007]({hermes_github}/hermes-engine/blob/main/docs/adr/0007-promocao-por-pr.md),
  [0010]({hermes_github}/hermes-engine/blob/main/docs/adr/0010-smoke-e-rollback.md),
  [0016]({hermes_github}/hermes-engine/blob/main/docs/adr/0016-squash-congelamento-e-docs.md)
  e [0017]({hermes_github}/hermes-engine/blob/main/docs/adr/0017-identidade-visual-nos-prs.md)
