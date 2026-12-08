# SemVer por target

O Hermes dá a cada target uma **versão legível**, como `1.3.0`, **calculada a partir das mensagens
de commit**. Ninguém escreve a versão à mão.

## O problema

Só o digest (`sha256:8ca4...`) identificava o que estava em cada ambiente. Ele é preciso, mas
ninguém lembra de um digest. Times, suporte e auditoria precisam de algo como "a `loja-api` 1.3.0
está em prod".

## SemVer em 30 segundos

Uma versão `MAJOR.MINOR.PATCH` (por exemplo `1.3.0`) diz que tipo de mudança aconteceu:

| Parte | Sobe quando | Exemplo |
|---|---|---|
| **MAJOR** | Algo quebrou a compatibilidade | `1.3.0` → `2.0.0` |
| **MINOR** | Algo novo, compatível | `1.3.0` → `1.4.0` |
| **PATCH** | Uma correção | `1.3.0` → `1.3.1` |

Quando uma parte sobe, as da direita voltam a zero.

## A versão vem dos commits

O Hermes lê as mensagens no formato [Conventional Commits](https://www.conventionalcommits.org/pt-br/)
(`tipo(escopo): descrição`):

```mermaid
flowchart LR
    T["Última tag estável<br/>loja-api/v1.2.1"] --> C["Commits desde a tag<br/>que tocam o target"]
    C --> N{"Maior nível<br/>pedido"}
    N -->|"algum ! ou BREAKING CHANGE"| MA["MAJOR<br/>2.0.0"]
    N -->|"algum feat"| MI["MINOR<br/>1.3.0"]
    N -->|"algum fix, ou só chore, ci..."| PA["PATCH<br/>1.2.2"]
```

**1. A base.** A última tag estável do target:

- num monorepo, `<alvo>/vX.Y.Z` (por exemplo `loja-api/v1.2.1`);
- para o target na raiz do repositório (ID `root`), só `vX.Y.Z`.

Pré-releases (`-rc...`) e as tags antigas de reconstrução (`+build...`) não contam.

**2. O nível.** Entre os commits desde a base que tocam o caminho do target, vale **o maior
nível pedido**. Um commit que só muda a documentação do target (`docs/`, `mkdocs.yml` ou
`catalog-info.yaml` no topo da pasta dele) não conta como "tocar o target" (desde a v0.23.0; no
target na raiz, desde a v0.20.5):

| Commit | Efeito |
|---|---|
| `feat: ...` | MINOR |
| `fix: ...` | PATCH |
| `!` depois do tipo (`feat!: ...`) ou `BREAKING CHANGE` no corpo | MAJOR |
| outros tipos (`chore`, `build`, `ci`, `refactor`, `test`...) | PATCH, desde a v0.39.0 |

!!! info "Mudou arquivo do target, a versão sobe (desde a v0.39.0)"
    **Uma versão é um conteúdo só.** Se algum arquivo do target mudou, a versão sobe **pelo menos
    PATCH**, seja qual for o tipo do commit. Um `chore:` que troca a imagem base no `Dockerfile`
    muda a imagem, então gera versão nova. `feat:` continua subindo MINOR, e `!` ou
    `BREAKING CHANGE` continuam subindo MAJOR. Só a documentação do target fica de fora (a mesma
    lista do parágrafo acima). Até a v0.38, `chore:`, `ci:` e parecidos não subiam nada. Veja o
    [ADR 0033](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0033-versao-e-conteudo.md).

**3. Sem tag nenhuma.** O target parte de `0.0.0` e nunca fica abaixo de `0.1.0`. Um repositório
sem tags tem todos os targets em `0.1.0`.

### Exemplo

```text
loja-api/v1.2.1   ← última tag estável
  fix(loja-api): arredonda o total        → PATCH
  chore(loja-api): atualiza o Dockerfile   → PATCH (mudou arquivo do target)
  feat(loja-api): desconto por cupom       → MINOR
                                            = maior nível: MINOR → 1.3.0
```

## Um commit que toca vários targets

Num monorepo, um commit pode mexer em mais de um target. Cada target decide o próprio nível,
nesta ordem:

1. **Rodapé `Versao:`.** `Versao: <alvo>=<major|minor|patch|nenhuma>` manda. Desde a v0.21.0,
   `Versão:` (com acento) também vale. Desde a v0.39.0, `nenhuma` não segura mais a versão de um
   target cujo arquivo mudou: ele sobe pelo menos PATCH.
2. **Escopo que nomeia o target.** Em `feat(loja-api,catalogo-kit): ...`, os dois sobem MINOR.
3. **Sem escopo, ou escopo que não é target** (como `fix(deps): ...`): o tipo vale para todos.
4. **Target tocado, mas fora dos escopos:** recebe PATCH.

```text title="Exemplo de PR em monorepo: título e descrição"
feat(loja-api): desconto por cupom

Versao: catalogo-kit=nenhuma
```

Aqui `loja-api` sobe MINOR. Até a v0.38, `catalogo-kit`, mesmo tocado, não subia. Desde a
v0.39.0 ele sobe PATCH, porque um arquivo dele mudou. O rodapé ainda serve para pedir **mais**
que o título (por exemplo `Versao: catalogo-kit=major`). A primeira linha é o título
do PR; o rodapé `Versao:` vai na **descrição do PR**, que vira o corpo do commit do squash.

Uma linha `* tipo(escopo): ...` no corpo ainda conta como um commit. Isso existe para ler o
histórico antigo (antes da v0.23.0, o GitHub colocava no corpo a lista dos commits da branch) e
para quem escreve a descrição assim de propósito. Se você não quer que uma linha conte, não a
comece com `* feat:` ou `* fix:`.

## O título do PR é a mensagem que conta

Como a `main` só aceita squash, cada PR vira um commit, e a primeira linha da mensagem é o
**título do PR**. Um título fora do padrão gerava versão errada em silêncio. Por isso, desde a
v0.21.0:

- o `Hermes CI` reprova o PR cujo título não segue Conventional Commits (regra `CMT001`,
  bloqueante e não dispensável). Os PRs do próprio Hermes (branches `hermes/`) ficam de fora;
- editar o título reavalia o check (o caller escuta `pull_request: edited`);
- o `hermes setup org` deixa só o squash ligado nos repositórios (sem merge commit nem rebase),
  para que todo commit da `main` tenha passado por essa conferência.

Desde a v0.23.0, o `hermes setup org` também configura o squash para usar o **título e a
descrição do PR** (`PR_TITLE` e `PR_BODY`). Antes, o GitHub montava a mensagem de outro jeito:

| | Antes da v0.23.0 | Desde a v0.23.0 |
|---|---|---|
| Primeira linha | O título do PR; num PR de um commit só, a mensagem do commit | Sempre o título do PR |
| Corpo | A lista dos commits da branch (`* feat: ...`) | A descrição do PR |
| Commits intermediários | Mudavam a versão | Não entram |
| Rodapé `Versao:` / `BREAKING CHANGE:` | Precisava aparecer no corpo, na tela de merge | Na descrição do PR |

Assim, a versão depende só do que foi revisado no PR: o título e a descrição. Repositórios
configurados antes da v0.23.0 precisam rodar `hermes setup org --apply` de novo.

O `CMT001` confere o formato, não o conteúdo: escolher `feat` ou `fix` e o escopo certo
continua sendo trabalho de quem escreve e de quem revisa.

## Onde a versão aparece

A versão é calculada no build e acompanha o digest até a liberação:

```mermaid
timeline
    title A versao 1.3.0 da loja-api ao longo do ciclo
    PR : versao prevista no resumo (nunca reprova)
    Build na main : versao no relatorio, imagem com sha-96783b6f3e17
    Promocao : versao no hermes-origem.yaml
    Candidata 7 : versao no manifesto e tag v1.3.0-rc.7
    Merge do PR de prod : tag Git loja-api/v1.3.0
                        : tag v1.3.0 na imagem
                        : GitHub Release loja-api v1.3.0
```

| Momento | Onde |
|---|---|
| PR | `versions` no relatório e "Versões" no resumo: a versão **prevista**. Só informa, nunca reprova |
| Build na `main` | `version` no artefato do relatório. A imagem ganha só as etiquetas internas `sha-<12>` e `hash-<40>` (desde a v0.39.0; antes havia também `X.Y.Z-build.<execução>.<sha7>`) |
| Promoção | Campo `versao` no `hermes-origem.yaml` |
| Candidata | `alvos.<alvo>.versao` no manifesto e a tag `vX.Y.Z-rc.N` na imagem |
| Merge do PR de produção | Tag Git `<alvo>/vX.Y.Z`, tag `vX.Y.Z` na imagem e GitHub Release `<alvo> vX.Y.Z`. A versão pode subir aqui, se outro conteúdo já levou a da candidata (veja abaixo) |

## A liberação

Quando o PR de produção entra, o Hermes libera cada target da candidata que tem versão:

1. cria a **tag Git** `<alvo>/vX.Y.Z` (ou `vX.Y.Z` na raiz) **no commit do build**, não no commit
   da promoção;
2. grava a tag **`vX.Y.Z` na imagem**, no mesmo digest;
3. publica o **GitHub Release** `<alvo> vX.Y.Z` com as notas.

```mermaid
gitGraph
    commit id: "v1.2.1" tag: "loja-api/v1.2.1"
    commit id: "fix: arredonda total"
    commit id: "feat: cupom (build)" tag: "loja-api/v1.3.0"
    commit id: "promover dev"
    commit id: "promover homolog"
    commit id: "candidata 7"
    commit id: "promover prod com a candidata 7"
```

Se o ambiente de produção tem `smoke: true` e o smoke falha, o Hermes abre o rollback em vez de
liberar.

### As notas da versão (o CHANGELOG)

As notas do Release reúnem os commits versionáveis desde a versão anterior, agrupados em:

- **Quebras de compatibilidade**
- **Novidades**
- **Correções**

No rodapé vão a candidata, a imagem com o digest e o commit. O CHANGELOG **são essas notas**, não
um arquivo no target: commitar um arquivo dentro do target mudaria o
[hash de conteúdo](cache-por-conteudo.md) e reconstruiria a imagem.

### Reexecutar é seguro

| Situação | O que acontece |
|---|---|
| A tag já existe no mesmo commit | Segue (a tag "já existia") |
| A tag já existe em **outro** commit, com o **mesmo conteúdo** | A imagem só foi reconstruída (imagem base nova, cache perdido). Nada de tag, etiqueta ou Release novos: a versão continua a mesma e o digest novo fica no `hermes-origem.yaml` do ambiente (desde a v0.39.0) |
| A tag já existe em **outro** commit, com **outro conteúdo** | O target recebe a **próxima versão livre**, com tag, etiqueta e Release próprios. As notas dizem qual versão já era de outro conteúdo. A candidata e o PR de produção avisam antes (`REL003`, veja abaixo). Desde a v0.39.0 |
| A tag já existe em outro commit, mas o Hermes **não consegue comparar** | O commit da tag não está no clone. O target vai para prod sem tag nem Release, com um aviso `⚠` no log |
| O digest não tem versão na origem | O target vai para prod, mas sem tag |

### "A versão já existe": o aviso REL003

Imagine a `loja-api` já liberada como `1.4.0`. Duas coisas podem levar uma imagem nova com a
mesma versão até a porta de produção.

**1. A imagem foi só reconstruída.** Ninguém mudou arquivo da `loja-api`, mas a imagem foi
construída de novo (por exemplo, o cache se perdeu ou a imagem base ganhou correções). O
**conteúdo** do target é o mesmo da `1.4.0`, só o digest mudou. Desde a v0.39.0, isso **não é
aviso**: a versão continua `1.4.0`, sem tag, etiqueta nem Release novos. O digest novo fica no
`hermes-origem.yaml` do ambiente. A descrição do PR diz isso numa linha:

```text
loja-api vai para produção como imagem reconstruída da versão 1.4.0, com o mesmo conteúdo (a tag
loja-api/v1.4.0 já é do commit 3f2a9c1; esta imagem é do 9c1e7a2): sem tag nem Release novos.
```

**2. O conteúdo é outro.** Por exemplo: dois PRs `fix:` entram na `main` antes da liberação, e os
dois calculam `1.4.1`. O primeiro vai para produção e leva a `1.4.1`. Quando o segundo chega, a
versão `1.4.1` já é de outro conteúdo. Esse é o caso do aviso **`REL003`**:

```text
loja-api leva conteúdo novo com a versão 1.4.1, que já foi liberada (a tag loja-api/v1.4.1 já é
do commit 3f2a9c1; esta imagem é do 9c1e7a2): na liberação ele recebe a próxima versão livre.
```

Na liberação, depois do merge em produção, o target recebe a **próxima versão livre**: o nível
dos commits desde a maior versão liberada, nunca menos que PATCH. No exemplo, `1.4.2`. Ele ganha
tag, etiqueta e Release próprios, e as notas dizem que a `1.4.1` já era de outro conteúdo.

```mermaid
flowchart TD
    A["A tag loja-api/v1.4.1<br/>já existe em outro commit"] --> B{"O conteúdo do target<br/>é o mesmo?"}
    B -->|"sim: só reconstruída"| C["Fica 1.4.1<br/>sem tag nem Release novos<br/>(uma linha no PR)"]
    B -->|"não: conteúdo novo"| D["Aviso REL003<br/>na liberação vira 1.4.2<br/>com tag e Release"]
    B -->|"não dá para comparar"| E["Sem tag nem Release<br/>aviso no log"]
```

As duas linhas aparecem na descrição da candidata e do PR de produção, numa caixa
**"Versão já liberada (REL003)"**. O aviso no `Hermes CI` só aparece no caso 2. Ele **nunca
bloqueia**: a versão final aparece no Release depois de produção. Passo a passo em
[Diagnosticar o Hermes CI](../guias/diagnosticar-hermes-ci.md#rel003-a-versao-ja-foi-liberada).

!!! note "Como era antes da v0.39.0"
    Até a v0.38, um `chore:` mudava a imagem sem subir a versão. Da v0.37.0 à v0.38, essa
    entrega virava uma **reconstrução** da mesma versão: tag `loja-api/v1.4.0+build.2`, etiqueta
    `v1.4.0_build.2` na imagem e Release próprio. O Hermes não cria mais essas tags. As que já
    existem ficam no Git e no registry e nunca contaram no cálculo da próxima versão.

## Consequências

- O checkout precisa do histórico completo (`fetch-depth: 0`). O workflow do engine já faz isso.
- Escreva bons títulos de PR: eles viram a versão e as notas.
- Com a [linha de manutenção](../guias/linha-de-manutencao.md) ligada (desligada por padrão, desde
  a v0.31.0), a correção em `release/<alvo>/X.Y` sobe só o PATCH daquela série. Na `main`, uma série
  que tem linha não recebe mais PATCH: o `fix` vira o MINOR seguinte.

## Leia também

- [Os padrões da plataforma](../comece-aqui/padroes.md) (Conventional Commits)
- [Candidata e aceite](candidata-e-aceite.md)
- [Referência de tags](../referencia/tags.md)
- ADR: [0013](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0013-semver-por-target.md)
