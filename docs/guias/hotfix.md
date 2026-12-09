# Corrigir produção com hotfix

Um **hotfix** é uma correção urgente que vai **direto para produção**, sem esperar `homolog`,
a candidata e o aceite (UAT). Desde a `hermes/v0.26.0`.

O caminho normal é longo de propósito. Quando a produção está quebrada, ele atrasa a correção.
O hotfix encurta o caminho, mas não tira a governança: a correção passa pelo `Hermes CI`, por
**duas pessoas além de quem declarou** e deixa um registro com prazo para o pós-mortem.

## Quando usar este guia

- A produção está com um problema sério e a correção não pode esperar o ciclo normal.
- Você já sabe qual é a correção (um PR pequeno, só `fix`).
- O time ligou o hotfix no `hermes.yml` (veja [O que você precisa antes](#o-que-voce-precisa-antes)).

!!! warning "Primeiro tire o problema do ar. Depois corrija."
    O hotfix leva **código novo** para produção. Se a versão anterior funcionava, o jeito mais
    rápido e seguro de parar o estrago é o [rollback](rollback.md): ele volta a imagem que já
    estava lá, sem build. Faça o rollback e, com a produção estável, decida entre o hotfix e o
    ciclo normal.

**Não use hotfix** para:

- funcionalidade nova (`feat`) ou mudança que quebra compatibilidade (`!`). O Hermes recusa
  (`HOT004`);
- uma correção que pode esperar o ciclo normal. Na dúvida, use o ciclo normal;
- corrigir só a versão que está em produção, sem levar o resto da `main`. Para isso existe a
  [linha de manutenção](linha-de-manutencao.md), desligada por padrão.

## O que você precisa antes

- [ ] O hotfix ligado no `hermes.yml` **da `main`** (veja abaixo). Ligar no próprio PR do
      hotfix não adianta: o Hermes lê as regras da branch base.
- [ ] Estar na lista `declarantes` (seu usuário ou um time seu, como `acme*plantao`).
- [ ] A chave do incidente, por exemplo `INC-123` (quando `exigir_incidente` está ligado).
- [ ] Alguém da lista `aprovadores` disponível, que **não** seja você nem tenha participado da
      mudança.
- [ ] O engine na `hermes/v0.26.0` ou mais nova.

### Ligar o hotfix no `hermes.yml`

Faça isso **antes** do incidente, num PR calmo: ligar o hotfix espera a aprovação de alguém de
`aprovadores_padrao` da org no próprio PR (`GOV010`, desde a v0.33.0). Duas coisas juntas:

```yaml title="hermes.yml"
ciclo:
  canais: [pull_request, merge_main, hotfix_pr]   # 1. o canal hotfix_pr
  ambientes:
    # ... dev, homolog e um ambiente com producao: true
  hotfix:                                          # 2. a política
    declarantes: [acme*plantao]     # quem pode abrir o PR hotfix/<nome>
    aprovadores: [acme*lideres]     # quem aprova o PR urgente
    posmortem_horas: 48             # prazo do pós-mortem depois do merge
    exigir_incidente: true          # título com a chave do incidente, ex.: [INC-123]
```

| Campo | O que é |
|---|---|
| `declarantes` | Quem pode **abrir** um hotfix. Usuário do GitHub ou time `<org>*<time>` |
| `aprovadores` | Quem pode **aprovar** o PR urgente. O autor desse PR, quem declarou o hotfix e quem participou da entrega não contam |
| `posmortem_horas` | Quantas horas depois do merge o pós-mortem vence (1 a 240; padrão 48) |
| `exigir_incidente` | Se o título do PR precisa trazer a chave do incidente (padrão `true`) |

Se escrever o bloco `hotfix` e esquecer o canal `hotfix_pr` (ou não houver ambiente de
produção), o hotfix fica desligado e o Hermes avisa com `HOT009`. Detalhes na
[referência do hermes.yml](../referencia/hermes-yml.md#ciclohotfix).

## Visão geral

São **dois PRs**: o seu, com a correção, e o PR urgente que o Hermes abre para produção.

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Você (declarante)
    participant GH as GitHub (PR)
    participant H as Hermes
    actor AP as Aprovador de hotfix
    participant A as Argo CD

    Dev->>GH: PR hotfix/login-quebrado<br/>fix(loja-api): corrige login [INC-123]
    GH->>H: Hermes CI (regras de sempre + HOT001 a HOT005)
    H-->>GH: check verde
    Dev->>GH: merge (pela fila de merge, se a org usa)
    GH->>H: push na main
    H->>H: build e assinatura da imagem
    H->>GH: abre "hermes: hotfix 1 para prod (sha7)"<br/>com .hermes/hotfix/1.yml
    H->>GH: fecha a candidata e o PR de prod abertos
    Note over GH: a cadeia normal (PR de dev) segue também
    AP->>GH: aprova (não pode ser o autor nem você)
    GH->>H: Hermes CI (HOT006, HOT008)
    AP->>GH: merge
    GH-->>A: overlay de prod mudou na main
    A->>A: aplica a imagem corrigida
    H->>GH: smoke (se ligado), tag e Release
    Note over Dev: até posmortem_ate: PR com o link do pós-mortem
```

## Passo a passo

### 1. Crie a branch `hotfix/<nome>`

A branch precisa começar com `hotfix/`. É assim que o Hermes sabe que é um hotfix.

```bash
git switch main && git pull
git switch -c hotfix/login-quebrado
# faça a correção, a menor possível
git commit -am "fix(loja-api): corrige login com senha expirada"
git push -u origin hotfix/login-quebrado
```

### 2. Abra o PR para a `main` com o título certo

O título segue Conventional Commits, é **`fix`**, **sem `!`** e traz a chave do incidente entre
colchetes:

```text
fix(loja-api): corrige login com senha expirada [INC-123]
```

```bash
gh pr create --base main --title "fix(loja-api): corrige login com senha expirada [INC-123]" \
  --body "Usuários com senha expirada recebem erro 500 no login."
```

O título vira o **motivo** do hotfix no registro e no PR urgente. Escreva algo que alguém de fora
entenda.

### 3. Espere o `Hermes CI` e faça o merge

O PR passa pelo `Hermes CI` de sempre (testes, segurança, build da imagem sem publicar) e mais
as regras de hotfix:

| Regra | O Hermes confere |
|---|---|
| `HOT001` | O hotfix está ligado no `hermes.yml` da `main` |
| `HOT002` | Você está em `declarantes` |
| `HOT003` | O título tem a chave do incidente (`[INC-123]`) |
| `HOT004` | O título é `fix` sem `!` |
| `HOT005` | Não há pós-mortem vencido de um hotfix anterior |

Com o check verde e a revisão que o time exige, faça o merge. Com a
[fila de merge](../referencia/glossario.md#fila-de-merge-merge-queue), as regras rodam de novo
contra a `main` atual antes de entrar.

### 4. O Hermes abre o PR urgente

Depois do merge, o build da `main` roda como sempre. Como o commit veio de uma branch
`hotfix/`, o Hermes também abre **um** PR a mais:

```text
hermes: hotfix 1 para prod (a1b2c3d)
```

Esse PR:

- aponta o overlay de **produção** para as imagens **deste build**, só dos targets que mudaram
  e que estão diferentes da produção;
- não leva target de **outro** push que ainda não tinha chegado a `dev` (desde a v0.33.0);
- cria o registro `.hermes/hotfix/1.yml` (veja [O registro do hotfix](#o-registro-do-hotfix));
- tem na descrição a caixa **CAUTION** "Hotfix para prod", o incidente, quem declarou, as
  imagens e o prazo do pós-mortem.

A cadeia normal **também** segue: o PR `hermes: promover dev` é aberto, como em qualquer merge.

!!! danger "Não edite o PR urgente à mão"
    O Hermes confere o PR urgente arquivo por arquivo (`HOT008`). Só valem o registro e, por target,
    o `kustomization.yaml` (mudando só a imagem) e o `hermes-origem.yaml`. Qualquer outra mudança o
    reprova. Se algo estiver errado, feche o PR e refaça o hotfix por uma branch `hotfix/` nova.

### 5. Peça a aprovação

Desde a v0.26.1, o Hermes já **pede a revisão** (*review request*) a quem está em
`ciclo.hotfix.aprovadores` e menciona essas pessoas na descrição do PR urgente. Elas recebem a
notificação e o e-mail do GitHub, e o PR aparece na lista **Review requested** delas. Um time
`org*time` vira um pedido de revisão para o time (`@org/time`). Num incidente, vale também
avisar no canal do time.

**Não contam** (e ficam de fora do pedido de revisão):

- o autor do PR urgente: o App Hermes Entrega ou, com o PAT de reserva, a pessoa **dona do token**
  (veja [autor dos PRs do Hermes](../referencia/glossario.md#autor-dos-prs-do-hermes));
- quem declarou o hotfix (você);
- desde a v0.33.0, quem empurrou commit no PR urgente e quem escreveu **qualquer** código do target que
  está indo, inclusive o que já estava na `main` e ainda não tinha chegado a produção
  ([quatro olhos](aprovar-producao.md#quatro-olhos-quem-conta)). A org pode mudar o rigor.

Enquanto falta a aprovação, o `Hermes CI` fica vermelho com `HOT006` (desde a v0.40.0, pendente,
com `aguardando aprovação (HOT006)`; o merge continua travado). Depois da revisão, ele é
reavaliado sozinho. Neste PR, a aprovação de hotfix **substitui** o `PRD001`: não é preciso
candidata nem aceite.

!!! note "Modo desenvolvimento"
    Com o [modo desenvolvimento](modo-dev.md) ligado (na org ou no repositório), a etiqueta
    `hermes:aprovado` vale como aprovação, igual ao `PRD001`. É para quem está sozinho; com uma
    segunda pessoa no time, saia do modo.

### 6. Faça o merge do PR urgente

Com o check verde, o aprovador (ou você) faz o merge. Depois disso valem as ações de produção
de sempre:

- o Argo CD aplica a imagem nova;
- o smoke roda, se o ambiente tem `smoke: true`;
- o Hermes cria a tag `<target>/vX.Y.Z` e a GitHub Release dos targets do hotfix.

### 7. Registre o pós-mortem no prazo

Veja [O pós-mortem](#o-pos-mortem).

## O registro do hotfix

Cada hotfix ganha um arquivo `.hermes/hotfix/<N>.yml`, com `N` sequencial no repositório. O
Hermes escreve; você só preenche o link do pós-mortem.

```yaml title=".hermes/hotfix/1.yml"
hotfix: 1
incidente: INC-123
declarante: maria-dev
pr: 87
motivo: "fix(loja-api): corrige login com senha expirada [INC-123]"
ambiente: prod
commit: a1b2c3d4e5f6...
criado_em: "2026-11-29T14:05:00Z"
posmortem_ate: "2026-12-01T14:05:00Z"   # merge + posmortem_horas
posmortem_url: ""                        # você preenche no PR do pós-mortem
alvos:
  loja-api:
    imagem: ghcr.io/acme/loja/loja-api
    digest: sha256:9f2c...
    versao: 1.4.1
```

O registro é **imutável**: num PR comum, ninguém pode criar, apagar ou mudar outro campo dele
(`HOT007`). A única mudança aceita é preencher o `posmortem_url`.

## O pós-mortem

O pós-mortem é o documento que explica o que aconteceu e como evitar que se repita. O Hermes não
escreve esse documento: ele só cobra o link.

1. Escreva o pós-mortem onde o time costuma escrever (wiki, documento, issue).
2. Abra um PR comum que **só** troca `posmortem_url: ""` pelo link `https://...` no arquivo
   `.hermes/hotfix/<N>.yml`:

    ```yaml
    posmortem_url: "https://wiki.example.com/postmortems/inc-123"
    ```

3. Título do PR, por exemplo: `docs: pós-mortem do hotfix 1 [INC-123]`.
4. Faça o merge como um PR qualquer.

!!! warning "Pós-mortem vencido trava o próximo hotfix"
    Passou do `posmortem_ate` sem link? O Hermes **bloqueia qualquer hotfix novo** (`HOT005`) e
    mostra um aviso em todos os outros PRs e pushes do repositório, até o link entrar.

## O que acontece com a candidata e o PR de produção abertos

Quando abre o PR urgente, o Hermes **fecha** a candidata e o PR de produção que estiverem
abertos, com o comentário "PR substituído pelo hotfix". Eles estavam levando uma versão sem a
correção.

Você não precisa reabrir nada. A cadeia normal volta sozinha: o próximo merge na `main` gera uma
candidata nova, já com a correção.

## Como saber que deu certo

- Existe o PR `hermes: hotfix <N> para prod (<sha7>)`, com o arquivo `.hermes/hotfix/<N>.yml`.
- Depois do merge dele, o [portal](ler-portal.md) mostra a versão nova na coluna de produção
  (entre no monorepo › **Ambientes**).
- A tag `<target>/vX.Y.Z` (uma versão PATCH) e a Release aparecem no GitHub.
- O pós-mortem foi registrado antes do prazo e o aviso `HOT005` não aparece nos PRs.

## Limitações

- **O hotfix sai da `main`.** Se a `main` já tem outra mudança ainda não liberada **no mesmo
  target**, ela vai junto para produção. Antes de declarar, confira o que entrou na `main` desde
  a última liberação daquele target.
  Se isso não serve, veja [Corrigir só a versão em produção](linha-de-manutencao.md).
- **Ambiente congelado continua barrando.** Se a produção está em `ciclo.entrega.pausar`, o PR
  urgente é aberto com um aviso, mas o `ENV001` o reprova. Descongele num PR próprio; depois
  alguém que **não** vai aprovar clica em **Update branch** no PR urgente.
- **Dois hotfixes ao mesmo tempo** ganham números diferentes e PRs separados.
- **Digest em quarentena** na produção não entra nem por hotfix (`QUA001`).
- **Execução antiga:** se a produção mudou depois do commit, reexecutar o run antigo não abre o PR
  urgente.

## Problemas comuns

| O que aparece | Por quê | O que fazer |
|---|---|---|
| `HOT001` `branch hotfix/ recusada: hotfix não está ligado neste repositório.` | Falta o bloco `ciclo.hotfix` ou o `hotfix_pr` em `ciclo.canais` na `main` (ou o `hermes.yml` da `main` é inválido) | Use uma branch comum (`fix/...`) agora. Ligue o hotfix num PR próprio, para a próxima vez |
| `HOT002` `@você não pode declarar hotfix (declarantes: ...)` | Você não está em `declarantes` | Peça a um declarante para abrir o PR, ou use o ciclo normal |
| `HOT003` `hotfix sem a chave do incidente no título.` | Falta `[INC-123]` no título | Edite o título do PR. O check roda de novo sozinho |
| `HOT004` `hotfix só corrige: o título precisa ser 'fix' sem '!'` | O título é `feat`, `chore`, `fix!`... | Troque para `fix(<target>): ...`. Funcionalidade nova vai pelo ciclo normal |
| `HOT005` `pós-mortem vencido` | Um hotfix anterior passou do prazo sem `posmortem_url` | Abra o PR que só preenche o `posmortem_url` daquele registro. Depois do merge, atualize a branch do hotfix |
| `HOT006` `hotfix aguardando aprovação de ...` | Ninguém da lista aprovou, ou quem aprovou não conta (a mensagem diz por quê) | Peça a revisão a outro aprovador de hotfix |
| `HOT007` `o registro do hotfix é gerado pelo Hermes` | Seu PR mexe em `.hermes/hotfix/` além do `posmortem_url` | Desfaça as outras mudanças |
| `HOT008` `PR de hotfix inválido: ...` | O PR urgente foi editado à mão ou não bate com o registro | Feche o PR urgente e refaça o hotfix por uma branch `hotfix/` nova |
| `GOV010` ao ligar o hotfix ou ampliar as listas | Afrouxar o ciclo espera um aprovador da org no próprio PR (desde a v0.33.0) | Peça a revisão a alguém de `aprovadores_padrao` |
| `HOT009` (aviso) `ciclo.hotfix está escrito, mas o hotfix está desligado` | Falta o canal `hotfix_pr` ou um ambiente de produção | Complete o `hermes.yml` ou remova o bloco `hotfix` |
| Mudei `declarantes` no próprio PR e o `HOT002` continua | As regras vêm do `hermes.yml` da `main` | Mude a lista num PR separado e faça o merge antes |
| O PR urgente não apareceu | A branch não começa com `hotfix/`, ou nenhum target do plano mudou em relação à produção | Confira o nome da branch e o log do job de promoção na aba **Actions** |
| `ENV001` no PR urgente | A produção está congelada | Descongele num PR próprio e atualize a branch do PR urgente |

Todas as regras estão na [referência de regras](../referencia/regras.md#hotfix).
