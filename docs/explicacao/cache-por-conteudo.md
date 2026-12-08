# Cache por conteúdo

O Hermes **não reconstrói uma imagem cujo conteúdo já existe**. Ele calcula uma impressão digital
dos arquivos do target e, se já publicou uma imagem com essa impressão **e consegue provar isso**, usa a
mesma imagem.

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
    C -->|sim| P{"Há prova de que a main<br/>a construiu?"}
    P -->|não| E
    P -->|sim| D["Reaproveita o digest<br/>sem build"]
    C -->|não| E["Constrói e publica<br/>com a etiqueta hash-40"]
    D --> F["Grava sha-12<br/>no mesmo digest"]
    E --> F
    F --> G{"O digest é diferente<br/>do que está em dev?"}
    G -->|sim| H["Abre o PR promover dev"]
    G -->|não| I["Nada a promover"]
```

**1. O hash de conteúdo.** O plano calcula, para cada target, o sha256 dos pares (caminho, blob
do Git) **do target e das bibliotecas internas de que ele depende**. Mesmos arquivos = mesmo hash,
seja qual for o commit. O valor vai em `plan.targets[].content_hash`.

**2. O reaproveitamento.** No push da `main`:

- se há imagem desse conteúdo **com prova** ([abaixo](#a-prova)), o Hermes usa esse digest **sem build**;
- senão, constrói e publica com a etiqueta `hash-<40>`.

A imagem também recebe `sha-<12>` (o commit). Uma imagem reaproveitada ganha essa etiqueta do
commit novo, então pode ter várias `sha-` no mesmo digest. Até a v0.38, ela ganhava também
`X.Y.Z-build.N.sha7`; desde a v0.39.0, não mais: a versão aparece no relatório e no
`hermes-origem.yaml`, e a imagem é o digest. O resultado aparece em `plan.targets[].cache`: `reused` ou `executed`.

**3. A promoção.** O PR de dev leva só os digests que diferem dos que já estão em dev. Se nenhum
difere, não abre PR.

!!! info "Conteúdo e versão andam juntos (desde a v0.39.0)"
    A versão segue a mesma ideia do hash: **uma versão é um conteúdo só**. Se um arquivo do
    target mudou (fora a documentação), a versão sobe pelo menos PATCH, mesmo num commit `chore:`.
    E se a imagem foi reconstruída sem mudar o conteúdo (por exemplo, sem prova, abaixo), ela
    chega a produção com a **mesma versão**, sem tag nem Release novos. Veja
    [SemVer por target](semver-por-target.md#a-versao-ja-existe-o-aviso-rel003).

## A prova

Etiqueta é só um nome: quem escreve no registry pode gravar `hash-...` em qualquer imagem. Por isso,
desde a v0.33.0, ela só **sugere** um digest. Para reaproveitar, o Hermes exige prova:

| Gate `signature` | O que prova |
|---|---|
| Bloqueia (silver e gold em `block`) | A assinatura feita na `main`, que diz o target e o hash de conteúdo |
| Ligado sem bloquear (`warn`, `observe`) | A assinatura **ou** o registro no Git |
| Desligado (wood e bronze) | O registro no Git: o `hermes-origem.yaml` da `main`, com o mesmo target, imagem, digest e hash, batendo com o overlay ao lado |

Sem prova, a imagem é reconstruída e o relatório mostra `CAC001` (só informação). Registry fora do ar é
`INF001`, e não falta de prova. Imagem reaproveitada **nunca é assinada de novo**. Imagem de linha de
manutenção não vale como prova para a `main`.

Ao subir para a v0.33.0, cada target é reconstruído **uma vez**: as imagens antigas não têm a prova.

## O que fica fora do hash

### Documentação, em todos os targets

A documentação não entra na imagem. Por isso, desde a v0.23.0, no **topo da pasta de qualquer
target** (e das bibliotecas de que ele depende), estes arquivos ficam fora do hash:

| Fica fora do hash | O que é |
|---|---|
| `docs/` | Documentação (TechDocs) |
| `mkdocs.yml` | Configuração do TechDocs |
| `catalog-info.yaml` | Registro no catálogo do Backstage |

Desde a v0.32.0, o hash também inclui o que é **compartilhado** pelo build e fica acima do target:
`global.json`, `Directory.Build.props`, `Directory.Build.targets`, `Directory.Packages.props`,
`nuget.config`, `package-lock.json` e os arquivos da raiz do bounded context. Ao subir para a
v0.32.0, quem tem algum deles reconstrói as imagens uma vez.

Antes da v0.23.0, isso valia só para o target na raiz (desde a v0.20.5). Num monorepo, mudar o
`docs/` de `apps/backend/loja-api/` reconstruía a imagem da `loja-api` e gerava versão nova.
Agora não:

```mermaid
flowchart LR
    M["PR muda só<br/>apps/backend/loja-api/docs/"] --> S["Plano seleciona a loja-api<br/>testes e scans rodam"]
    S --> H["Hash da loja-api<br/>igual ao de antes"]
    H --> C["Imagem vem do cache<br/>mesmo digest"]
    C --> V["Versão não sobe<br/>nenhum PR de promoção"]
```

Vale só para o **topo** da pasta do target. Um `docs/` dentro de `src/` (ou de outra subpasta) e
o `README.md` continuam no hash: mudar um deles gera imagem nova.

### Configuração do repositório, no target na raiz

Num monorepo, o hash de um target olha só a pasta dele e as das suas dependências. Já o target na
raiz do repositório (ID `root`) "vê" o repositório inteiro, então o Hermes também tira do hash o
que é configuração do repositório:

| Fica fora do hash | O que é |
|---|---|
| `infra/` | Overlays dos ambientes, candidatas e aceites |
| `.github/` | Workflows |
| `.hermes/` | Waivers e configuração do Hermes |
| `hermes.yml` | O contrato do repositório |

Os mesmos caminhos (a documentação, em todos os targets, e a configuração, no da raiz) ficam de
fora no cálculo da [versão](semver-por-target.md): um commit que só muda esses arquivos não sobe
a versão do target.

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

- Build que muda de digest a cada vez (não reprodutível) é refeito só até a imagem ganhar a primeira
  prova: a assinatura ou, sem ela, a primeira entrada num ambiente.
- Uma mudança só de configuração ou só da documentação do target (`docs/`, `mkdocs.yml`,
  `catalog-info.yaml`) não reconstrói, não promove e não sobe a versão.
- Testes e scans continuam rodando para os targets selecionados. Só a imagem vem do cache.
- O build depende do `Dockerfile` do target e do que ele copia. Um `Dockerfile` que copia algo de
  fora do target e das dependências fica fora do hash. O [padrão de monorepo](../comece-aqui/padroes.md)
  não faz isso.

## Leia também

- [Do commit à produção: imagens, rc e o que vai para prod](o-que-vai-para-producao.md)
- [Referência de tags](../referencia/tags.md)
- ADRs: [0014](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0014-cache-por-conteudo.md),
  [0016](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0016-squash-congelamento-e-docs.md) e [0029](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0029-cache-e-producao-conferidos.md)
