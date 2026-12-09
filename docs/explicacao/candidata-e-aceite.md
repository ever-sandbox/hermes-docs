# Candidata e aceite

Antes da produção, o Hermes faz duas coisas: **congela** o que vai subir (a **candidata**, também
chamada de `rc`) e espera alguém **aceitar** (o UAT, teste de aceitação do usuário). Esta página
explica por quê e como. Para a visão completa, com exemplos do que entra e do que não entra em
prod, veja [do commit à produção](o-que-vai-para-producao.md).

## O problema

Sem candidata, a promoção ia direto de homolog para prod. Dois problemas:

- **O conjunto podia mudar até o merge.** Se outro build chegasse a homolog no meio do caminho,
  prod receberia algo que ninguém validou.
- **Não havia registro de quem aceitou o quê.**

## Uma analogia

Pense num pedido de compra. Antes de pagar, você **fecha o carrinho** (candidata): a lista não
muda mais. Alguém confere e **assina o pedido** (aceite). Só então o **caixa** libera (aprovação de
produção). Se alguém quiser outro item, abre-se um carrinho novo.

## O caminho até produção

São **dois PRs humanos** depois de homolog: o aceite e a aprovação de produção.

```mermaid
sequenceDiagram
    autonumber
    participant H as Hermes
    participant Main as main
    participant UAT as Quem aceita
    participant Apr as Aprovador de prod
    Note over Main: promoção de homolog entrou e o smoke passou
    H->>Main: PR "hermes: candidata 7 para prod (sha7)"
    Note over H: cria infra/releases/candidata-7.yaml
    H->>H: grava rc.7 e vX.Y.Z-rc.7 nas imagens
    Note over Main: ACE001 bloqueia até o aceite
    UAT->>Main: aprova (Approve) e faz o merge
    H->>Main: PR "hermes: promover prod com a candidata 7 (sha7)"
    Note over H: overlays de prod, aceite-candidata-7.yaml, hermes-origem com candidata 7
    Note over Main: PRD001 e REL002 conferem
    Apr->>Main: aprova e faz o merge
    H->>H: liberação (tag Git, tag vX.Y.Z, Release)
```

## A candidata

O PR da candidata cria `infra/releases/candidata-<N>.yaml`:

```yaml title="infra/releases/candidata-7.yaml"
# Candidata gerada pelo Hermes. Imutável depois do merge (REL001).
alvos:
  loja-api:
    digest: sha256:8ca4...
    imagem: ghcr.io/acme/loja-api
    versao: 1.3.0
candidata: 7
commit: 3aa8884...
de: homolog
para: prod
```

- **O que entra:** cada target cujo digest em homolog é diferente do digest em prod, com a versão.
  Se nada difere, não há candidata.
- **Numeração:** sequencial (1, 2, 3...).
- **Etiqueta no registry:** depois de abrir o PR, o Hermes grava `vX.Y.Z-rc.N` em cada imagem,
  **no mesmo digest** (target sem versão ganha só `rc.N`). É só um rótulo: o deploy segue por
  digest. Até a v0.38, todo target ganhava também `rc.N`. Se gravar a etiqueta falhar, a candidata continua valendo e a falha aparece no
  relatório.

### Candidata substituída

Se uma candidata nova chega enquanto a anterior ainda está aberta (porque outro PR de homolog
entrou), a nova **substitui** a anterior:

```mermaid
sequenceDiagram
    participant H as Hermes
    participant A as PR candidata 7 (antigo)
    participant B as PR candidata 7 (novo)
    H->>A: abre, v1.3.0-rc.7 aponta para as imagens de então
    Note over A: esperando aceite
    Note over H: outro PR de homolog entrou
    H->>B: abre com o conteúdo atual de homolog
    H->>A: fecha com o comentário e a etiqueta hermes:substituido
    H->>H: v1.3.0-rc.7 passa a apontar para as imagens novas
```

- A candidata nova **leva os targets** da que substitui e os do PR de produção aberto (desde a v0.33.0).
  O que não vale mais (por exemplo, digest em quarentena) aparece em **Fora deste PR**, com o motivo. Se
  a aberta já tem o mesmo conjunto, é mantida.
- O PR antigo recebe o comentário "Candidata substituída pela candidata N por #PR." e a etiqueta
  **`hermes:substituido`**.
- Antes do merge, a substituta **reaproveita o número** e as etiquetas `vX.Y.Z-rc.N` acompanham
  as imagens novas.
- Depois do merge, o número **nunca mais é usado**.
- Candidata fechada **sem** `hermes:substituido` foi **reprovada** por uma pessoa.

### Os estados de uma candidata

O [portal](portal.md) mostra cada candidata num destes estados:

```mermaid
stateDiagram-v2
    state "Aguardando aceite" as Aguardando
    state "Aceita" as Aceita
    state "Em prod" as EmProd
    state "Liberada" as Liberada
    state "Substituída" as Substituida
    state "Reprovada" as Reprovada
    [*] --> Aguardando: PR da candidata aberto
    Aguardando --> Aceita: aprovada e mergeada
    Aguardando --> Substituida: candidata nova (hermes substituido)
    Aguardando --> Reprovada: PR fechado sem a etiqueta
    Aceita --> EmProd: PR de prod mergeado
    EmProd --> Liberada: tags e Release gravados
    Substituida --> [*]
    Reprovada --> [*]
    Liberada --> [*]
```

## O aceite (UAT)

O PR da candidata fica vermelho pela regra **`ACE001`** até alguém autorizado aprovar. Quem pode
aceitar:

1. quem está em `aceite` do ambiente de produção no `hermes.yml`;
2. se `aceite` está vazio, quem está em `aprovadores`;
3. se `aprovadores` também está vazio, os `aprovadores_padrao` do `hermes-org.yml`.

**O autor do PR não conta**, nem quem participou da mudança
([quatro olhos](../guias/aprovar-producao.md#quatro-olhos-quem-conta), desde a v0.33.0). O CI escuta as revisões e reavalia sozinho quando alguém aprova.

| Ação no PR da candidata | Significado |
|---|---|
| Approve + merge | Candidata **aceita**. O Hermes abre o PR de produção |
| Fechar sem merge | Candidata **reprovada** |
| O Hermes fecha com `hermes:substituido` | Candidata **substituída** por uma mais nova |

!!! tip "Sandbox com uma pessoa só"
    No [modo desenvolvimento](../guias/modo-dev.md), a etiqueta `hermes:aprovado` colocada por um
    aprovador, inclusive o próprio autor, também vale como aceite e como aprovação de produção.

## O PR de produção

O merge da candidata abre `hermes: promover prod com a candidata N (<sha7>)`, que leva:

- os overlays de prod com **os digests do manifesto** (não o que estiver em homolog agora);
- o registro `infra/releases/aceite-candidata-N.yaml`, com o hash do manifesto, o número do PR e
  quem aceitou;
- o `hermes-origem.yaml` de cada target com `candidata: N`.

```yaml title="infra/releases/aceite-candidata-7.yaml"
aceita_por:
  - maria
candidata: 7
manifesto_sha256: 34a9...
pr: 103
resultado: aceita
```

Desde a v0.33.0, o PR de produção que substitui outro leva também os targets dele, cada um pela sua
candidata aceita, com um registro de aceite por candidata.

Esse PR ainda exige a aprovação de produção (`PRD001`): APPROVED de um aprovador que não seja o
autor nem tenha participado da mudança. Veja [aprovar uma produção](../guias/aprovar-producao.md).

!!! note "Versão já liberada (REL003)"
    A candidata e o PR de produção têm uma caixa **"Versão já liberada (REL003)"** quando um
    target leva uma imagem nova com uma versão que **já foi liberada** (a tag `<alvo>/vX.Y.Z`
    existe em outro commit). Desde a v0.40.0, o Hermes compara o conteúdo do target:

    - **mesmo conteúdo** (a imagem só foi reconstruída): uma linha diz que ele "vai para produção
      como imagem reconstruída da versão X, com o mesmo conteúdo": sem tag nem Release novos. Não
      é aviso;
    - **outro conteúdo**: aviso `REL003`. Na liberação, ele recebe a **próxima versão livre**,
      com tag e Release próprios.

    Nenhum dos dois bloqueia. Veja [SemVer por target](semver-por-target.md#a-versao-ja-existe-o-aviso-rel003).

!!! note "Produção congelada"
    Se prod está em `ciclo.entrega.pausar`, o Hermes não abre candidata nova. E, desde a
    v0.21.0, o merge de uma candidata aberta antes do congelamento também não abre o PR de
    produção (o log diz `candidata N: prod congelado (entrega.pausar); produção não aberta`).
    Depois de descongelar, o que faltava entra na próxima candidata. Desde a v0.23.0, o próprio
    PR da candidata (ou de produção) que estava aberto reprova com `ENV001` na próxima execução
    do CI, por exemplo quando alguém o aprova.

## Ninguém dá a volta (anti-bypass)

| Regra | O que garante |
|---|---|
| `ACE001` | O PR da candidata só passa com o aceite de quem pode aceitar |
| `REL002` | Todo digest novo num overlay de prod está numa candidata aceita. O CI confere o hash do manifesto na base e reconfere o aceite na API (PR mergeado, com o manifesto e aprovação válida) |
| `REL001` | Nada que já está em `infra/releases/` muda ou some |
| `PRD001` | O PR que muda prod (pelo overlay ou pelo render) tem a aprovação de um aprovador que não é o autor nem participou da mudança |
| `QUA001` | Digest que um rollback rejeitou não entra em candidata nem em prod |

Por causa do `REL002`, até um PR escrito à mão que mude o overlay de prod fica vermelho se o
digest não veio de uma candidata aceita. E um rollback em prod só pode voltar para um digest que
já esteve numa candidata aceita.

## Consequências

- São dois PRs humanos até produção (aceite e aprovação), ambos registrados no Git.
- O que vai para prod é exatamente o que foi aceito.
- O histórico de candidatas e aceites fica em `infra/releases/`, para sempre.

## Leia também

- [Do commit à produção: imagens, rc e o que vai para prod](o-que-vai-para-producao.md)
- [Promoção por PR](promocao-por-pr.md)
- [SemVer por target](semver-por-target.md)
- ADR: [0012](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0012-candidata-e-aceite.md)
