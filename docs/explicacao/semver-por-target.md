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
nível pedido**:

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

```text title="Exemplo de commit em monorepo"
feat(loja-api): desconto por cupom

Versao: catalogo-kit=nenhuma
```

Aqui `loja-api` sobe MINOR e `catalogo-kit`, mesmo tocado, não sobe.

Num squash do GitHub com a lista de mensagens no corpo, cada linha `* tipo(escopo): ...` conta
como um commit. Na tela de merge, apague do corpo as linhas que não devem contar para a versão.

## O título do PR é a mensagem que conta

Como a `main` só aceita squash, cada PR vira um commit, e a primeira linha da mensagem é o
**título do PR**. Um título fora do padrão gerava versão errada em silêncio. Por isso, desde a
v0.21.0:

- o `Hermes CI` reprova o PR cujo título não segue Conventional Commits (regra `CMT001`,
  bloqueante e não dispensável). Os PRs do próprio Hermes (branches `hermes/`) ficam de fora;
- editar o título reavalia o check (o caller escuta `pull_request: edited`);
- o `hermes setup org` deixa só o squash ligado nos repositórios (sem merge commit nem rebase),
  para que todo commit da `main` tenha passado por essa conferência.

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
| A tag já existe em **outro** commit | O target é pulado, sem gravar nada. Acontece num rebuild sem mudança versionável: a versão só sobe com `feat`, `fix` ou quebra |
| O digest não tem versão na origem | O target vai para prod, mas sem tag |

## Consequências

- O checkout precisa do histórico completo (`fetch-depth: 0`). O workflow do engine já faz isso.
- Escreva bons títulos de PR: eles viram a versão e as notas.
- Ainda não existe a linha de manutenção `release/X.Y` (só patch).

## Leia também

- [Os padrões da plataforma](../comece-aqui/padroes.md) (Conventional Commits)
- [Candidata e aceite](candidata-e-aceite.md)
- [Referência de tags](../referencia/tags.md)
- ADR: [0013](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0013-semver-por-target.md)
