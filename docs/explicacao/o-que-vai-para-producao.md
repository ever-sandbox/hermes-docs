# Do commit à produção: imagens, rc e o que vai para prod

Esta página responde a três perguntas que todo dev faz:

1. **De onde vem a imagem** que roda em cada ambiente?
2. **O que é um rc** (a candidata) e quando ele aparece?
3. **O que exatamente vai para produção**, e quando?

Se você só tem um minuto, leia isto:

!!! abstract "Resumo em quatro frases"
    - A imagem é construída **uma única vez**, no merge do seu PR na `main`.
    - Depois disso ela **nunca é reconstruída**. Ela só ganha etiquetas novas e anda de
      ambiente em ambiente por PRs.
    - Antes da produção, o Hermes **congela** o que mudou num pacote chamado **candidata** (o
      `rc`). Alguém valida e aceita.
    - **Só vai para produção o que está numa candidata aceita.** Nada mais.

Os exemplos usam a org fictícia `acme`, o produto `loja` e o target `loja-api`. Termos novos
estão no [glossário](../referencia/glossario.md).

## 1. Como a imagem nasce

### Uma analogia

Pense numa caixa lacrada que sai da fábrica. A caixa vai para o depósito de testes (dev), depois
para a loja-piloto (homolog) e por fim para todas as lojas (prod). **Ninguém abre a caixa nem
fabrica outra no caminho.** A cada parada, alguém cola mais uma etiqueta do lado de fora.

No Hermes:

- a **caixa** é a imagem de contêiner;
- o **lacre** é o **digest** (`sha256:...`), a impressão digital da imagem. Se um único byte
  mudar, o digest muda;
- as **etiquetas** são as tags da imagem no registry. Elas são só nomes para achar a caixa. O
  deploy sempre usa o digest.

### O build acontece uma vez, no merge da `main`

No PR, o Hermes só **testa** (testes, scans, versão prevista). Nada é publicado. Quando o PR entra
na `main`, o workflow roda de novo, agora num push confiável, e publica a imagem de cada target
afetado em `<registry>/<repositório>/<alvo>`, por exemplo `ghcr.io/acme/loja/loja-api`.

### Hash de conteúdo: se nada mudou, reaproveita

Antes de construir, o Hermes calcula o **hash de conteúdo** do target: uma impressão digital dos
arquivos do target e das bibliotecas internas que ele usa. Depois pergunta ao registry: "já existe
uma imagem com a etiqueta `hash-<esse valor>`?"

- **Existe:** usa aquela imagem. Sem build. O digest é o mesmo de antes.
- **Não existe, ou não há [prova](cache-por-conteudo.md#a-prova) de que a `main` a construiu:** constrói, publica e grava a etiqueta `hash-<40>`.

Por isso, mexer só em `hermes.yml`, `infra/` ou na documentação **não gera imagem nova**. Desde
a v0.23.0, isso vale para a documentação de **qualquer** target: o `docs/`, o `mkdocs.yml` e o
`catalog-info.yaml` no topo da pasta dele ficam fora do hash, e a versão também não sobe. O resto
da pasta do target (código, `README.md`, um `docs/` dentro de `src/`) conta. Desde a v0.40.0,
mudar qualquer arquivo que conta sobe a versão pelo menos PATCH, mesmo num commit `chore:`. Os
detalhes estão em [cache por conteúdo](cache-por-conteudo.md) e em
[SemVer por target](semver-por-target.md).

### As etiquetas que a mesma imagem ganha ao longo da vida

A linha do tempo abaixo acompanha **uma única imagem** do `loja-api` (sempre o mesmo digest) da
fábrica até a produção:

```mermaid
timeline
    title Uma imagem, um digest, varias etiquetas
    section Merge na main
        Build unico : hash-3f2a9c... (identidade do conteudo)
                    : sha-96783b6f3e17 (commit do build)
    section Dev e homolog
        PRs de promocao : nenhuma etiqueta nova
                        : o overlay do ambiente aponta para o digest
    section Candidata 7
        PR da candidata aberto : v1.3.0-rc.7
    section Producao
        Merge do PR de prod : v1.3.0 na imagem
                            : tag Git loja-api/v1.3.0
                            : GitHub Release loja-api v1.3.0
```

Desde a v0.40.0, as pessoas só precisam olhar duas etiquetas: `vX.Y.Z-rc.N` (candidata) e
`vX.Y.Z` (liberada). `hash-` e `sha-` são internas do Hermes.

| Etiqueta | Exemplo | Quando aparece | Para quê |
|---|---|---|---|
| `hash-<40>` | `hash-3f2a9c...` | Build na `main` | Interna: achar a imagem pelo conteúdo e reaproveitar |
| `sha-<12>` | `sha-96783b6f3e17` | Build na `main` | Interna: saber de qual commit veio |
| `vX.Y.Z-rc.N` | `v1.3.0-rc.7` | Abertura do PR da candidata N | Achar as imagens da candidata (target sem versão ganha só `rc.N`) |
| `vX.Y.Z` | `v1.3.0` | Liberação, depois do merge do PR de produção | A versão liberada |

!!! note "Imagem reaproveitada também ganha etiquetas"
    Quando um build novo reaproveita a imagem pelo hash, a imagem antiga ganha mais um `sha-<12>`
    do commit novo. O digest continua o mesmo. Uma imagem pode ter várias etiquetas `sha-` ao
    mesmo tempo.

!!! info "Etiquetas que saíram na v0.40.0"
    Até a v0.38, a imagem também ganhava `X.Y.Z-build.<execução>.<sha7>` no build e `rc.N` na
    candidata, mesmo com versão. As antigas continuam no registry, mas o Hermes não cria mais.

Em push confiável, a imagem também é [assinada](assinatura.md). A lista completa das tags está na
[referência de tags](../referencia/tags.md).

## 2. O que é um rc (a candidata)

### Quando ela é aberta

A candidata aparece **depois do último ambiente antes da produção**. Na cadeia padrão
`dev → homolog → prod`, isso é homolog:

```mermaid
sequenceDiagram
    autonumber
    participant Dev as Você
    participant Main as main
    participant H as Hermes
    participant Rev as Quem aceita
    participant Apr as Aprovador de prod
    Dev->>Main: merge do seu PR
    H->>H: build único (ou reaproveita pelo hash)
    H->>Main: PR "promover dev" (auto-merge)
    H->>Main: PR "promover homolog"
    Dev->>Main: merge do PR de homolog
    H->>H: smoke em homolog
    H->>Main: PR "candidata 7 para prod"
    Note over H: grava v1.3.0-rc.7 nas imagens
    Rev->>Main: aprova (aceite) e faz merge
    H->>Main: PR "promover prod com a candidata 7"
    Apr->>Main: aprova e faz merge
    H->>H: liberação (tags e Release)
```

Se homolog tem `smoke: true`, a candidata só abre com o smoke verde. Se o smoke falha, o Hermes
abre um rollback de homolog em vez da candidata.

### O que ela congela

O PR da candidata cria o arquivo `infra/releases/candidata-<N>.yaml`. Ele lista **cada target
cujo digest em homolog é diferente do digest em prod**, com a imagem, o digest e a versão:

```yaml title="infra/releases/candidata-7.yaml"
# Candidata gerada pelo Hermes. Imutável depois do merge (REL001).
alvos:
  loja-api:
    digest: sha256:8ca4...
    imagem: ghcr.io/acme/loja/loja-api
    versao: 1.3.0
candidata: 7
commit: 3aa8884...
de: homolog
para: prod
```

Targets que já estão iguais em homolog e prod **não entram**. Se nenhum target difere, não há
candidata (o log do job diz "homolog e prod já têm os mesmos digests: nada a liberar").

Depois do merge, esse arquivo nunca mais muda nem some (regra `REL001`).

### A numeração N

- O número é sequencial: 1, 2, 3...
- Uma candidata nova que chega **antes do merge** da anterior **substitui** a anterior e
  **reaproveita o mesmo número**. As etiquetas `vX.Y.Z-rc.N` (quando a versão é a mesma) passam
  a apontar para as imagens novas.
- Depois do merge, aquele número **nunca mais é usado**, e as etiquetas dele param de mudar.

!!! warning "Confie no digest, não na etiqueta"
    `vX.Y.Z-rc.N` é um rótulo para humanos acharem as imagens. Antes do merge ele pode
    mudar de lugar. O que vale é o digest escrito no manifesto da candidata.

### Candidata substituída

Quando uma candidata nova substitui a anterior, o Hermes fecha o PR antigo com:

- o comentário "Candidata substituída pela candidata N por #PR.";
- a etiqueta **`hermes:substituido`**.

Um PR de candidata fechado **sem** essa etiqueta foi **reprovado** por alguém.

### Aceite (UAT)

O PR da candidata fica bloqueado pela regra **`ACE001`** até que alguém autorizado aprove:

1. quem está em `aceite` do ambiente de produção;
2. se `aceite` está vazio, quem está em `aprovadores`;
3. se `aprovadores` está vazio, os `aprovadores_padrao` da org.

**O autor do PR não conta**, nem quem participou da mudança
([quatro olhos](../guias/aprovar-producao.md#quatro-olhos-quem-conta)). Aprovar e fazer o merge = aceitar. Fechar o PR = reprovar.

### Por que prod só aceita candidata

A regra **`REL002`** confere todo PR que muda um overlay de produção: cada digest novo precisa
estar numa candidata aceita. O CI confere o manifesto e reconfere o aceite na API do GitHub (PR
mergeado, com o manifesto e com aprovação válida). Isso vale até para um PR escrito à mão. Não
existe atalho. Veja [candidata e aceite](candidata-e-aceite.md).

## 3. O que exatamente vai para produção?

!!! success "A regra"
    **Vai para prod exatamente o que está na candidata aceita.** Nem mais, nem menos. O que não
    está na candidata continua em prod como estava.

### Exemplo com três targets

O repositório `loja` tem três targets. Antes da candidata 7, os ambientes estão assim:

| Target | Em prod hoje | Em homolog | O que aconteceu |
|---|---|---|---|
| `loja-api` | `A1` (1.2.1) | `A2` (1.3.0) | Você fez um `feat` hoje. Imagem nova. |
| `catalogo-api` | `C1` (1.1.0) | `C1` (1.1.0) | Ninguém mexeu. O build reaproveitou a imagem pelo hash. |
| `web-portal` | `W1` (2.0.0) | `W2` (2.0.1) | Um `fix` da semana passada, que ainda não foi liberado. |

A candidata compara homolog com prod, target por target:

| Target | Entra na candidata 7? | Por quê | Depois do merge em prod |
|---|---|---|---|
| `loja-api` | ✅ sim | `A2` ≠ `A1` | `A2`, versão 1.3.0 liberada |
| `catalogo-api` | ❌ não | `C1` = `C1` | Continua `C1` |
| `web-portal` | ✅ sim | `W2` ≠ `W1` | `W2`, versão 2.0.1 liberada |

Repare: o `web-portal` entra junto, mesmo sem ninguém ter mexido nele hoje. A candidata leva
**tudo o que está em homolog e ainda não está em prod**. Quem aceita a candidata vê essa lista na
descrição do PR, com target, versão, imagem e digest.

### E se um commit novo entrar enquanto a candidata está aberta?

A candidata aberta **não muda**. Ela está congelada. O commit novo segue a cadeia normal:

```mermaid
sequenceDiagram
    participant H as Hermes
    participant C7 as PR candidata 7
    participant Main as main
    Note over C7: aberta, esperando aceite
    Main->>H: merge do commit novo
    H->>Main: PR "promover dev" e depois "promover homolog"
    alt você faz o merge de homolog antes do aceite
        H->>C7: fecha com a etiqueta hermes:substituido
        H->>Main: PR "candidata 7" de novo, com homolog atual
        Note over H: mesmo número 7, rc.7 move para as imagens novas
    else o aceite e o merge da candidata 7 vêm antes
        C7->>Main: merge (aceite)
        H->>Main: PR "promover prod com a candidata 7"
        Note over H: o commit novo vai na candidata 8, depois
    end
```

Resumo prático:

- Quer liberar o que já está na candidata? **Aceite e faça o merge dela antes** de fazer o merge
  do próximo PR de homolog.
- Fez o merge de homolog antes? Tudo bem. A candidata é refeita com o conteúdo atual de homolog,
  e quem aceita valida de novo.
- Se a candidata já entrou e o PR de prod ainda está aberto, a próxima candidata aceita gera um PR
  de prod novo, que substitui o antigo e leva também os targets dele.

## 4. Como configurar

### O ciclo, no `hermes.yml` do repositório

```yaml title="hermes.yml (trecho)"
ciclo:
  ambientes:                       # a ordem importa: é uma fila, do primeiro ao último
    - nome: dev                    # primeiro ambiente: não tem promove_de
      automatico: true             # o PR de promoção entra sozinho (auto-merge) com o CI verde
      smoke: true                  # depois da promoção, testa o health do target
    - nome: homolog
      promove_de: dev              # recebe o que está em dev; precisa ser o ambiente anterior
      smoke: true                  # smoke falhou: rollback de homolog e nada de candidata
    - nome: prod
      promove_de: homolog          # produção sempre recebe de alguém (build uma vez)
      producao: true               # exige candidata aceita (ACE001/REL002) e aprovação (PRD001)
      aprovadores: []              # quem aprova prod; vazio = aprovadores_padrao da org
      aceite: []                   # quem aceita a candidata (UAT); vazio = aprovadores
  entrega:
    pausar: []                     # ambientes congelados; ex.: [prod]

alvos:
  smoke:
    loja-api:                      # ID do target
      porta: 8080
      caminho: /health
      contem: ok                   # opcional: texto esperado na resposta
      # urls: {homolog: https://loja-api.homolog.acme.example}  # opcional: testa o ambiente real
```

Regras que o Hermes valida (o `hermes validate` acusa o erro):

| Regra | Mensagem se você errar |
|---|---|
| Cada `promove_de` é o ambiente imediatamente anterior | `promove_de deve ser ...` |
| Produção nunca é automática | `produção nunca é automática; remova 'automatico'.` |
| Produção precisa de `promove_de` | `produção precisa de 'promove_de' (build uma vez).` |
| `aceite` só em produção | `'aceite' só vale em ambiente de produção.` |
| `pausar` só cita ambientes que existem | `entrega.pausar: ambientes inexistentes ...` |

`aprovadores` e `aceite` aceitam usuário (`maria`) ou time (`acme*plataforma`, no formato
`<org>*<time>`).

!!! info "Mudanças no `hermes.yml` valem depois do merge"
    Num PR, o Hermes lê o `hermes.yml` da branch **base**, não o do PR. Mudou aprovadores ou
    `pausar`? Vale a partir do merge. Veja [governança lida da base](governanca-da-base.md).

### Os aprovadores padrão, no `hermes-org.yml` da org

```yaml title="hermes-org.yml (trecho)"
aprovadores_padrao: [acme*plataforma]   # obrigatório (ao menos um); vale para todo ambiente
                                        # de produção com aprovadores: []
```

### Exemplos

=== "Três ambientes (padrão)"

    ```yaml
    ciclo:
      ambientes:
        - {nome: dev, automatico: true}
        - {nome: homolog, promove_de: dev, smoke: true}
        - {nome: prod, promove_de: homolog, producao: true}
    ```

    A candidata abre depois de homolog.

=== "Dois ambientes"

    ```yaml
    ciclo:
      ambientes:
        - {nome: dev, automatico: true, smoke: true}
        - {nome: prod, promove_de: dev, producao: true, aprovadores: [acme*loja-lideres]}
    ```

    Sem homolog, a candidata abre logo depois que a promoção de dev entra (e o smoke passa).
    O UAT acontece em dev.

=== "Congelar a produção"

    ```yaml
    ciclo:
      ambientes:
        - {nome: dev, automatico: true}
        - {nome: homolog, promove_de: dev, smoke: true}
        - {nome: prod, promove_de: homolog, producao: true}
      entrega:
        pausar: [prod]
    ```

    dev e homolog continuam recebendo promoções. Enquanto `prod` estiver em `pausar`, o Hermes
    não abre candidata nova para prod e, desde a v0.21.0, também não abre o PR de prod de uma
    candidata que foi aberta antes do congelamento e aceita depois (o log diz
    `candidata N: prod congelado (entrega.pausar); produção não aberta`). Congelar um ambiente
    que não é produção faz o Hermes não abrir a promoção para ele. Em todos os casos, a cadeia
    para ali: nada pula para o ambiente seguinte.

    Desde a v0.23.0, um PR que **já estava aberto** e muda o ambiente congelado (overlay,
    candidata ou aceite) também reprova no CI, com a regra `ENV001`. A exceção é o rollback do
    Hermes (título `hermes: rollback` e branch `hermes/rollback-`), que é a correção de
    emergência.

!!! note "Tirar do `pausar` não destrava sozinho"
    A cadeia anda por eventos: o merge de um build novo ou de uma promoção. Depois de tirar o
    ambiente de `pausar`, a próxima promoção acontece no próximo merge que mover a cadeia, por
    exemplo um build com mudança de código. Uma candidata aceita durante o congelamento não
    volta sozinha: o que ela levaria entra na próxima candidata, que compara de novo homolog
    com prod.

## 5. Perguntas frequentes

??? question "Meu commit vai para prod quando?"
    Quando ele percorrer a cadeia inteira. Cada passo é um PR:

    1. Seu PR entra na `main` → build (ou reaproveita) → PR `promover dev`, que entra sozinho.
    2. PR `promover homolog` → **alguém faz o merge** → smoke.
    3. PR `candidata N para prod` → **alguém autorizado aceita** e faz o merge.
    4. PR `promover prod com a candidata N` → **um aprovador (não o autor) aprova** e faz o merge.

    São três merges humanos depois do seu. Se um deles demora, seu commit espera ali.

??? question "Por que minha mudança não está na candidata?"
    Confira, nesta ordem:

    - **Ela não muda a imagem.** Só documentação (o `docs/`, o `mkdocs.yml` e o
      `catalog-info.yaml`, na raiz ou no topo da pasta de um target), `hermes.yml`, `infra/`,
      `.github/`... O hash é o mesmo, não há imagem nova e não há nada para liberar.
    - **Ela ainda não chegou a homolog.** O PR de dev ou o de homolog ainda está aberto.
    - **A candidata foi aberta antes do seu merge em homolog.** Quando o seu PR de homolog entrar,
      a candidata é refeita (ou vem a próxima).
    - **O smoke falhou em homolog.** O Hermes abriu um rollback e não abriu candidata.
    - **Prod está congelado** (`ciclo.entrega.pausar`).

??? question "Como sei qual versão está em prod?"
    - No Git: `infra/kubernetes/kustomize/loja-api/overlays/prod/hermes-origem.yaml` tem a
      `versao`, a `candidata`, o `commit` do build e o `digest`.
    - Nas tags Git e nos Releases: `git tag --list 'loja-api/*'` e `gh release list`.
    - No [portal](../guias/ler-portal.md), que mostra cada ambiente e cada candidata.

??? question "Posso pular homolog?"
    Não para um commit específico: a cadeia é uma fila, e todo digest passa por todos os
    ambientes. Você pode **configurar** o repositório sem homolog (exemplo "Dois ambientes"
    acima). A produção nunca é o primeiro ambiente e nunca é automática.

??? question "Um rebuild sem mudança de código muda prod?"
    Não. O hash de conteúdo é o mesmo, o digest é o mesmo, e a promoção não abre PR quando o
    digest já está no ambiente. A exceção é a subida para a v0.33.0: cada target é reconstruído uma
    vez, e o digest pode mudar ([por quê](cache-por-conteudo.md#a-prova)). Se uma imagem
    reconstruída com o mesmo conteúdo chega a prod, a versão continua a mesma: sem tag nem Release
    novos, só o digest novo no `hermes-origem.yaml` (desde a v0.40.0).

??? question "E se a produção quebrar?"
    Faça um [rollback](../guias/rollback.md). Ele também é um PR, volta a um digest que já esteve lá e,
    em prod, exige aprovação. O digest que sai fica em quarentena. O destino precisa ter estado numa candidata aceita.

## Leia também

- [O ciclo do Hermes](../comece-aqui/o-ciclo.md)
- [Promoção por PR](promocao-por-pr.md)
- [Candidata e aceite](candidata-e-aceite.md)
- [SemVer por target](semver-por-target.md)
- [Cache por conteúdo](cache-por-conteudo.md)
