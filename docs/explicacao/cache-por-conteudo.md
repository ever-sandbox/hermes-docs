# Cache por conteúdo

O Hermes **não reconstrói uma imagem cujo conteúdo já existe**. Ele calcula uma impressão digital
dos arquivos do target e, se já publicou uma imagem com essa impressão, usa a mesma imagem.

## O problema

Algumas mudanças fora dos targets selecionam **todos** os targets para verificação, por exemplo
trocar a versão do engine ou mexer no `hermes.yml` (um caminho fora de target conta para todos).
Se cada build publicasse uma imagem nova:

- o digest mudaria **sem nenhuma mudança de código**;
- a promoção levaria esse rebuild até produção, com a mesma versão;
- a tag `<alvo>/vX.Y.Z` já existiria, e a liberação daquele target seria pulada.

Ou seja: ruído em todos os ambientes, sem nada novo de verdade.

## Uma analogia

Pense numa receita de bolo. Se a receita (ingredientes e modo de preparo) é exatamente a mesma, o
bolo é o mesmo. Não faz sentido assar outro só porque você trocou a capa do caderno. O Hermes
compara a **receita** (os arquivos que entram na imagem), não a data do commit.

## Como funciona

```mermaid
flowchart TD
    A["Push na main"] --> B["Calcula o hash de conteúdo<br/>do target"]
    B --> C{"O registry já tem<br/>imagem:hash-40?"}
    C -->|sim| D["Reaproveita o digest<br/>sem build"]
    C -->|não| E["Constrói e publica<br/>com a etiqueta hash-40"]
    D --> F["Grava sha-12 e X.Y.Z-build.N.sha7<br/>no mesmo digest"]
    E --> F
    F --> G{"O digest é diferente<br/>do que está em dev?"}
    G -->|sim| H["Abre o PR promover dev"]
    G -->|não| I["Nada a promover"]
```

**1. O hash de conteúdo.** O plano calcula, para cada target, o sha256 dos pares (caminho, blob
do Git) **do target e das bibliotecas internas de que ele depende**. Mesmos arquivos = mesmo hash,
seja qual for o commit. O valor vai em `plan.targets[].content_hash`.

**2. O reaproveitamento.** No push da `main`:

- se o registry já tem `<imagem>:hash-<40>`, o Hermes usa esse digest **sem build**;
- senão, constrói e publica com essa etiqueta.

A imagem também recebe `sha-<12>` (o commit) e `X.Y.Z-build.N.sha7` (a versão legível). Uma
imagem reaproveitada ganha essas etiquetas do commit novo, então pode ter várias `sha-` no mesmo
digest. O resultado aparece em `plan.targets[].cache`: `reused` ou `executed`.

**3. A promoção.** O PR de dev leva só os digests que diferem dos que já estão em dev. Se nenhum
difere, não abre PR.

## O que fica fora do hash do target na raiz

Num monorepo, o hash de um target olha só a pasta dele e as das suas dependências. Já o target na
raiz do repositório (ID `root`) "vê" o repositório inteiro, então o Hermes tira do hash o que não
entra na imagem:

| Fica fora do hash | O que é | Desde |
|---|---|---|
| `infra/` | Overlays dos ambientes, candidatas e aceites | — |
| `.github/` | Workflows | — |
| `.hermes/` | Waivers e configuração do Hermes | — |
| `hermes.yml` | O contrato do repositório | — |
| `docs/` | Documentação (TechDocs) | v0.20.5 |
| `mkdocs.yml` | Configuração do TechDocs | v0.20.5 |
| `catalog-info.yaml` | Registro no catálogo do Backstage | v0.20.5 |

Os mesmos caminhos ficam de fora no cálculo da [versão](semver-por-target.md) do target na raiz.

```mermaid
sequenceDiagram
    participant Dev as Você
    participant H as Hermes
    participant R as Registry
    Dev->>H: merge de "docs: explica o cupom"
    H->>H: hash da loja-api = o mesmo de antes
    H->>R: existe loja-api com hash-3f2a...?
    R-->>H: sim, digest 8ca4...
    Note over H: sem build, mesmo digest
    H->>H: dev já está em 8ca4...
    Note over H: nada a promover, nenhum PR
```

## Revert e digest antigo

Com o cache, um build pode devolver **um digest que o ambiente já usou**. Exemplo: você reverte um
commit, e os arquivos voltam a ser idênticos aos de antes. O hash volta ao valor antigo, e o Hermes
reaproveita a imagem antiga.

O PR de dev leva esse digest antigo. **Desde a v0.20.6, isso é uma promoção normal, não um
rollback**: o Hermes reconhece o PR de promoção pelo título e segue a cadeia. Antes, o histórico do
overlay fazia o merge parecer um rollback e a cadeia parava. Veja
[promoção por PR](promocao-por-pr.md#rollback-e-promocoes-ao-mesmo-tempo).

## Seleção × cache: duas perguntas diferentes

| Pergunta | Quem responde | Onde ver |
|---|---|---|
| Este target precisa ser **verificado** neste PR? | O plano, pela classificação dos arquivos alterados | `plan.targets[].selected` e `reasons` (`hermes plan --why`) |
| A **imagem** deste conteúdo já existe? | O hash de conteúdo | `plan.targets[].cache` |

Um target pode ser selecionado (testes e scans rodam) e mesmo assim reaproveitar a imagem.

## Consequências

- Uma mudança só de configuração não reconstrói nem promove nada.
- Testes e scans continuam rodando para os targets selecionados. Só a imagem vem do cache.
- O build depende do `Dockerfile` do target e do que ele copia. Um `Dockerfile` que copia algo de
  fora do target e das dependências fica fora do hash. O [padrão de monorepo](../comece-aqui/padroes.md)
  não faz isso.

## Leia também

- [Do commit à produção: imagens, rc e o que vai para prod](o-que-vai-para-producao.md)
- [Referência de tags](../referencia/tags.md)
- ADR: [0014](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0014-cache-por-conteudo.md)
