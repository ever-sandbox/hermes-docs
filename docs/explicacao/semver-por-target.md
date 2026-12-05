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
    N -->|"algum fix"| PA["PATCH<br/>1.2.2"]
    N -->|"só docs, chore, ci..."| NA["Nenhum<br/>continua 1.2.1"]
```

**1. A base.** A última tag estável do target:

- num monorepo, `<alvo>/vX.Y.Z` (por exemplo `loja-api/v1.2.1`);
- para o target na raiz do repositório (ID `root`), só `vX.Y.Z`.

Pré-releases (`-rc...`, `-build...`) não contam.

**2. O nível.** Entre os commits desde a base que tocam o caminho do target, vale **o maior
nível pedido**. Um commit que só muda a documentação do target (`docs/`, `mkdocs.yml` ou
`catalog-info.yaml` no topo da pasta dele) não conta como "tocar o target" (desde a v0.23.0; no
target na raiz, desde a v0.20.5):

| Commit | Efeito |
|---|---|
| `feat: ...` | MINOR |
| `fix: ...` | PATCH |
| `!` depois do tipo (`feat!: ...`) ou `BREAKING CHANGE` no corpo | MAJOR |
| outros tipos (`docs`, `chore`, `ci`, `refactor`, `test`...) | nenhum |

**3. Sem tag nenhuma.** O target parte de `0.0.0` e nunca fica abaixo de `0.1.0`. Um repositório
sem tags tem todos os targets em `0.1.0`.

### Exemplo

```text
loja-api/v1.2.1   ← última tag estável
  fix(loja-api): arredonda o total        → PATCH
  docs: atualiza o README                  → nenhum
  feat(loja-api): desconto por cupom       → MINOR
                                            = maior nível: MINOR → 1.3.0
```

## Um commit que toca vários targets

Num monorepo, um commit pode mexer em mais de um target. Cada target decide o próprio nível,
nesta ordem:

1. **Rodapé `Versao:`.** `Versao: <alvo>=<major|minor|patch|nenhuma>` manda. Desde a v0.21.0,
   `Versão:` (com acento) também vale.
2. **Escopo que nomeia o target.** Em `feat(loja-api,catalogo-kit): ...`, os dois sobem MINOR.
3. **Sem escopo, ou escopo que não é target** (como `fix(deps): ...`): o tipo vale para todos.
4. **Target tocado, mas fora dos escopos:** recebe PATCH, se o commit é versionável.

```text title="Exemplo de PR em monorepo: título e descrição"
feat(loja-api): desconto por cupom

Versao: catalogo-kit=nenhuma
```

Aqui `loja-api` sobe MINOR e `catalogo-kit`, mesmo tocado, não sobe. A primeira linha é o título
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
    Build na main : tag 1.3.0-build.42.96783b6 na imagem
    Promocao : versao no hermes-origem.yaml
    Candidata 7 : versao no manifesto e tag v1.3.0-rc.7
    Merge do PR de prod : tag Git loja-api/v1.3.0
                        : tag v1.3.0 na imagem
                        : GitHub Release loja-api v1.3.0
```

| Momento | Onde |
|---|---|
| PR | `versions` no relatório e "Versões" no resumo: a versão **prevista**. Só informa, nunca reprova |
| Build na `main` | Tag `X.Y.Z-build.<execução>.<sha7>` na imagem e `version` no artefato |
| Promoção | Campo `versao` no `hermes-origem.yaml` |
| Candidata | `alvos.<alvo>.versao` no manifesto e a tag `vX.Y.Z-rc.N` na imagem |
| Merge do PR de produção | Tag Git `<alvo>/vX.Y.Z`, tag `vX.Y.Z` na imagem e GitHub Release `<alvo> vX.Y.Z` |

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
| A tag já existe em **outro** commit | Desde a v0.37.0, vira uma **reconstrução**: tag `<alvo>/vX.Y.Z+build.N`, etiqueta `vX.Y.Z_build.N` na imagem e Release próprio. Acontece num rebuild sem mudança versionável: a versão só sobe com `feat`, `fix` ou quebra. A candidata e o PR de produção avisam antes (`REL003`, veja abaixo). Antes da v0.37.0, o target era pulado sem gravar nada |
| O digest não tem versão na origem | O target vai para prod, mas sem tag |

### "A versão não subiu": o aviso REL003

Desde a v0.36.0. Imagine a `loja-api` já liberada como `1.4.0`. Depois disso, entra na `main` um PR
`chore(loja-api): atualiza a imagem base`. O código do target mudou, então a imagem é reconstruída
e ganha um **digest novo**. Mas `chore:` não sobe a versão: ela continua `1.4.0`, e a tag
`loja-api/v1.4.0` já existe, apontando para o commit antigo.

Essa imagem nova pode ir para produção normalmente. Só que o Hermes não grava a mesma tag duas
vezes. Desde a v0.37.0, ela entra como uma **reconstrução** da mesma versão:

- tag Git `loja-api/v1.4.0+build.2` (a liberação original conta como a 1; a próxima seria a 3);
- etiqueta `v1.4.0_build.2` na imagem (etiqueta de imagem não aceita `+`);
- Release `loja-api v1.4.0+build.2`, com as notas desde a liberação anterior.

A tag `loja-api/v1.4.0` original não muda, e as tags `+build` não contam no cálculo da próxima
versão: o próximo `fix:` gera `1.4.1`. Antes da v0.37.0, a imagem entrava sem tag nem Release.

A candidata e o PR de produção avisam antes, com um alerta **"Versão já liberada (REL003)"** na
descrição e o mesmo aviso no `Hermes CI`:

```text
loja-api vai para produção como reconstrução 1.4.0+build.2 (tag loja-api/v1.4.0+build.2 e
Release próprio): a versão 1.4.0 já foi liberada com outro conteúdo (tag loja-api/v1.4.0 em outro
commit; esta imagem é do commit 9c1e7a2). Para gerar versão nova, use no próximo PR um título
fix: (patch) ou feat: (minor); chore:, docs: e ci: não sobem a versão.
```

O aviso **nunca bloqueia**. Se a mudança era só manutenção, pode aceitar e aprovar. Se você quer
uma versão nova (`1.4.1` ou `1.5.0`) com Release e notas, faça o próximo PR que toca o target com
título `fix:` ou `feat:`. Passo a passo em
[Diagnosticar o Hermes CI](../guias/diagnosticar-hermes-ci.md#rel003-a-versao-ja-foi-liberada).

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
