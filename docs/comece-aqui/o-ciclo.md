# O ciclo do Hermes

Esta é a página central. Ela mostra cada etapa do caminho do seu código, do PR até a versão
liberada em produção. Para cada etapa você vê:

- **o que acontece;**
- **quem age** (você, o Hermes, um revisor, o QA ou um aprovador);
- **o que aparece no GitHub.**

Os exemplos usam o serviço `loja-api` e os ambientes padrão `dev`, `homolog` e `prod`.

## O ciclo em uma imagem

```mermaid
flowchart TD
    S1["1. Você abre o PR"] --> S2["2. Hermes CI verifica<br/>(testes e build sem publicar)"]
    S2 --> S3["3. Merge na main"]
    S3 --> S4["4. Build único da imagem"]
    S4 --> S5["5. PR promover dev<br/>(entra sozinho)"]
    S5 --> S6["6. Smoke em dev"]
    S6 --> S7["7. PR promover homolog<br/>(merge humano)"]
    S7 --> S8["8. Smoke em homolog"]
    S8 --> S9["9. PR da candidata<br/>(aceite do QA)"]
    S9 --> S10["10. PR promover prod<br/>(aprovação de outra pessoa)"]
    S10 --> S11["11. Liberação<br/>(tag e GitHub Release)"]

    classDef voce fill:#dbeafe,stroke:#1d4ed8,color:#0b1b3a
    classDef hermes fill:#dcfce7,stroke:#15803d,color:#052e16
    classDef humano fill:#fef3c7,stroke:#b45309,color:#3b1d02
    class S1,S3 voce
    class S2,S4,S5,S6,S8,S11 hermes
    class S7,S9,S10 humano
```

Azul: você. Verde: o Hermes, sozinho. Amarelo: precisa de uma pessoa.

## Quem age em cada passo

O diagrama abaixo mostra o ciclo completo, com cada participante.

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Você (dev)
    participant GH as GitHub
    participant H as Hermes
    actor Rev as Revisor
    actor QA as QA (aceite)
    actor Apr as Aprovador de prod

    Dev->>GH: abre o PR
    H-->>GH: check Hermes CI
    Rev->>GH: revisa o código
    Dev->>GH: merge na main (squash, pela fila de merge)
    H->>H: build único da imagem (ou reaproveita)
    H->>GH: abre "hermes: promover dev (sha7)"
    GH->>GH: auto-merge quando o Hermes CI passa
    H->>H: smoke em dev
    H->>GH: abre "hermes: promover homolog (sha7)"
    Rev->>GH: merge do PR de homolog
    H->>H: smoke em homolog
    H->>GH: abre "hermes: candidata N para prod (sha7)"
    H->>H: etiqueta as imagens com vX.Y.Z-rc.N
    QA->>GH: testa em homolog e aprova o PR da candidata
    QA->>GH: merge da candidata
    H->>GH: abre "hermes: promover prod com a candidata N (sha7)"
    Apr->>GH: aprova (não pode ser o autor)
    Apr->>GH: merge do PR de prod
    H->>GH: tag loja-api/vX.Y.Z e GitHub Release
    Note over Dev,Apr: Versão liberada em produção
```

!!! note "Os nomes dos papéis variam"
    "QA" é quem o time colocou no campo `aceite` do ambiente de produção, no `hermes.yml`.
    "Aprovador" é quem está em `aprovadores` (ou, se vazio, os aprovadores padrão da org).
    Pode ser a mesma pessoa nos dois papéis. O que nunca vale é aprovar o próprio PR.

## Onde está a minha mudança?

Desde a v0.40.0. Do seu PR até produção são **5 PRs**, sempre na mesma ordem. Cada PR é uma
**etapa**:

```mermaid
flowchart LR
    E1["1/5 código<br/>o seu PR"] --> E2["2/5 dev<br/>entra sozinho"]
    E2 --> E3["3/5 homolog<br/>merge de alguém do time"]
    E3 --> E4["4/5 candidata<br/>aceite do QA"]
    E4 --> E5["5/5 prod<br/>aprovação de outra pessoa"]
```

| Etapa | PR | Quem age |
|---|---|---|
| 1/5 código | o seu PR | você e quem revisa |
| 2/5 dev | `hermes: promover dev (...)` | ninguém: entra sozinho |
| 3/5 homolog | `hermes: promover homolog (...)` | qualquer pessoa com acesso de escrita faz o merge |
| 4/5 candidata | `hermes: candidata N para prod (...)` | o QA (quem está em `aceite`) aprova |
| 5/5 prod | `hermes: promover prod com a candidata N (...)` | um aprovador que não é o autor |

São 5 no ciclo padrão (`dev`, `homolog` e `prod`). Com outros ambientes no `hermes.yml`, o número
muda, mas a ideia é a mesma.

### O comentário "Caminho até produção"

Você não precisa abrir os PRs do Hermes para saber onde a sua mudança está. O Hermes deixa um
comentário **Caminho até produção** no **seu** PR, depois do merge, e o atualiza a cada etapa. No
GitHub, ele aparece mais ou menos assim:

```text
[ícone] Hermes · Caminho até produção
ACME · PR #210 · commit a1b2c3d

  código ✅ → dev ✅ → homolog ⏳ → candidata ○ → prod ○

  Target     Versão
  loja-api   1.4.0

  Próximo passo: merge manual do PR #212 (qualquer pessoa com acesso
  de escrita).
─────────────────────────────────────────────
Hermes v0.40.0 · ACME · execução · documentação · atualizado pelo
Hermes a cada etapa da entrega
```

Como ler:

- **✅** a etapa já tem a sua mudança; **⏳** a etapa que espera alguém agora; **○** ainda não
  chegou lá.
- **Versão:** a versão de cada serviço que você mudou, no ambiente mais adiantado que já tem a
  mudança. `—` quer dizer que ela ainda não chegou a nenhum ambiente.
- **Próximo passo:** o número do PR e quem precisa agir.

| O "Próximo passo" diz | O que quer dizer |
|---|---|
| o PR #211 entra sozinho quando o `Hermes CI` passar | `dev`: ninguém precisa fazer nada |
| merge manual do PR #212 (qualquer pessoa com acesso de escrita) | `homolog`: alguém do time faz o merge |
| aceite (UAT) no PR #213: @acme/qa | a candidata espera o aceite do QA |
| aprovação de produção no PR #214: @ana | produção espera a aprovação de um aprovador |
| a promoção para homolog abre quando a etapa anterior recebe a mudança | o PR dessa etapa ainda não existe: espere a etapa anterior |
| **Chegou a produção.** ✅ | Fim do caminho |

O comentário só aparece quando:

- o seu PR entrou por **squash** com `(#N)` no fim do título do commit (o GitHub põe isso
  sozinho no squash);
- o seu PR mudou um serviço **com imagem** (que tem `Dockerfile`). Uma mudança só de
  documentação ou de configuração não gera imagem, então não tem caminho.

O comentário nunca segura a entrega. Se o Hermes não consegue escrevê-lo, ele só deixa um aviso
no log.

### O título dos PRs do Hermes

O título de cada PR de promoção diz a etapa e as versões:

```text
hermes: promover homolog (a1b2c3d) · etapa 3/5 · loja-api 1.3.2 → 1.4.0
```

| Parte | O que diz |
|---|---|
| `hermes: promover homolog (a1b2c3d)` | O que o PR faz e o commit que o disparou. Este começo não muda |
| `etapa 3/5` | Em que ponto do caminho ele está |
| `loja-api 1.3.2 → 1.4.0` | A versão que o ambiente tem hoje e a que vai entrar. Com mais de dois serviços, aparecem os dois primeiros e `+N` |

A candidata e a produção seguem o mesmo jeito:

```text
hermes: candidata 3 para prod (a1b2c3d) · etapa 4/5 · loja-api 1.3.2 → 1.4.0
hermes: promover prod com a candidata 3 (a1b2c3d) · etapa 5/5 · loja-api 1.3.2 → 1.4.0
```

### Pelo terminal: `hermes ambientes`

Quer ver tudo de uma vez? Na `main` atualizada, rode:

```bash
hermes ambientes
```

```text
| Target | dev | homolog | prod |
|---|---|---|---|
| `loja-api` | 1.4.0 · `e6209169297c` | 1.3.2 · `9b1f0c2d4e5a` | 1.3.2 · `9b1f0c2d4e5a` |

Esperando alguém:

- **homolog**: merge manual do PR #212 (qualquer pessoa com acesso de escrita)
```

Cada célula é a versão e o começo do digest que roda naquele ambiente. A lista **Esperando
alguém** só aparece com um token do GitHub (`GITHUB_TOKEN` ou `HERMES_TOKEN`). Veja
[`hermes ambientes`](../referencia/cli.md#hermes-ambientes).

## A imagem: construída uma vez, etiquetada a cada etapa

Este é o ponto mais importante do ciclo. Leia com calma.

**A imagem do seu serviço é construída uma única vez**, logo depois do merge na `main`. Depois
disso, **ninguém a reconstrói**. A mesma imagem, com o mesmo digest (a "impressão digital"),
passa por `dev`, `homolog` e `prod`.

O que muda a cada etapa são as **etiquetas** (tags) que a imagem ganha. Etiqueta é só um nome
a mais para a mesma caixa. Ela não muda o conteúdo.

```mermaid
flowchart LR
    IMG(["Imagem loja-api<br/>digest sha256:3f2a..."])
    B["Build na main<br/>hash-... e sha-...<br/>(internas)"] --> IMG
    C["Candidata 3<br/>v1.4.0-rc.3"] --> IMG
    L["Liberação em prod<br/>v1.4.0"] --> IMG
```

| Momento | Etiquetas que a imagem ganha | O que significam |
|---|---|---|
| Build na `main` | `hash-...` e `sha-...` | Conteúdo e commit. São internas: o Hermes as usa para achar a imagem e reaproveitá-la |
| PR da candidata aberto | `v1.4.0-rc.3` | "Esta imagem é a candidata 3 a ir para produção, com a versão 1.4.0" |
| Merge do PR de prod | `v1.4.0` | "Esta é a versão 1.4.0, liberada em produção" |

Para uma pessoa, só duas etiquetas importam: `v1.4.0-rc.3` (candidata) e `v1.4.0` (liberada).
Desde a v0.40.0, o Hermes não grava mais `1.4.0-build...` nem `rc.3` sozinho.

Três regras resumem tudo:

1. **A mesma imagem, sem rebuild.** O que você testou em `homolog` é, byte a byte, o que vai
   para `prod`.
2. **A candidata é uma foto congelada do que está em `homolog`.** Ela lista as imagens (por
   digest) que podem ir para produção. Depois do merge, ninguém mexe nela.
3. **Só vai para produção o que está na candidata aceita.** O Hermes bloqueia qualquer imagem
   de produção que não esteja numa candidata aceita (regra `REL002`).

!!! info "O que é um rc?"
    `rc` vem de *release candidate*, "candidata a versão". `v1.4.0-rc.3` quer dizer "versão
    1.4.0, candidata número 3". É uma etiqueta na imagem, no registry, não uma tag do Git. A tag do Git
    (`loja-api/v1.4.0`) só nasce quando a candidata chega em produção.

Quer o passo a passo detalhado de como a imagem nasce, quando o rc aparece e o que entra em
produção? Veja [Do commit à produção: imagens e rc](../explicacao/o-que-vai-para-producao.md).

## As etapas, uma a uma

### 1. Você abre o PR

- **Quem age:** você.
- **O que acontece:** você sobe a sua branch e abre o PR para a `main`.
- **O que você vê:** o PR aberto, com o check `Hermes CI` começando a rodar.

Como fazer: [Seu primeiro dia](primeiro-dia.md).

### 2. O Hermes CI verifica

- **Quem age:** o Hermes, sozinho.
- **O que acontece:** o Hermes descobre quais serviços a sua mudança afeta, roda os testes
  deles e as verificações de segurança do nível do repositório. Depois **constrói a imagem**
  de cada serviço afetado que tem `Dockerfile`, **sem publicar**: nada vai para o registry. É só
  para ter certeza de que o `Dockerfile` funciona antes do merge. Também confere se o **título
  do PR** segue Conventional Commits (regra `CMT001`) e calcula a versão prevista de cada
  serviço.
- **O que você vê:** o check **`Hermes CI`** verde ou vermelho e um **comentário do Hermes**
  no PR, atualizado a cada push, com o veredito, cada bloqueio com o **como corrigir**, os
  gates e a versão prevista. O mesmo conteúdo está no resumo do job (botão **Details**). Veja
  [como ler o comentário](../guias/diagnosticar-hermes-ci.md#como-ler-o-comentario-do-hermes-no-seu-pr).
  Desde a v0.40.0, cada gate roda no seu próprio job, visível na lista de checks do PR
  (`hermes / Segredos`, por exemplo), com o log inteiro dele. Veja
  [Entendendo o vermelho do Hermes](../guias/entender-o-vermelho.md).
- **O que me bloqueia:** check vermelho. Veja
  [Diagnosticar o Hermes CI vermelho](../guias/diagnosticar-hermes-ci.md). Se for o `CMT001`,
  basta editar o título do PR: o check roda de novo sozinho. Se for o `BLD001`, o build da
  imagem quebrou: veja [como reproduzir](../guias/diagnosticar-hermes-ci.md#bld001-o-build-da-imagem-falhou).

!!! note "Build sem publicar (desde a v0.26.0)"
    No comentário do Hermes, o gate aparece como **Build da imagem (sem publicar)**. Ele usa o
    mesmo `Dockerfile` e os mesmos parâmetros do build da `main`. A diferença: no PR a imagem é
    descartada; na `main` ela é publicada, etiquetada e assinada. O PR fica um pouco mais lento
    (de 1 a 5 minutos por onda com imagem), mas um `Dockerfile` quebrado não chega mais à `main`.

!!! tip "O PR não consegue afrouxar a própria regra"
    As regras (o `hermes.yml`, as exceções, a política da org) são lidas da `main`, não do
    seu PR. Se você mudar o `hermes.yml` no PR, a mudança só vale depois do merge.

### 3. Merge na main

- **Quem age:** você (depois da revisão, se o time exige).
- **Fila de merge:** quando a org liga a fila (`fila_de_merge`), o botão vira **Merge when
  ready**. O PR entra numa fila e o `Hermes CI` roda de novo, agora contra a `main` de agora
  (que pode ter mudado desde que o seu PR ficou verde). Se passar, entra; se não, o PR sai da
  fila com o motivo no check. Veja [Fila de merge](../referencia/glossario.md#fila-de-merge-merge-queue).
- **O que acontece:** o PR entra na `main` como um commit só (squash). A mensagem desse
  commit é o **título do PR** seguido da **descrição do PR**, e é dela que sai a versão. Os
  commits intermediários da branch não entram.
- **O que você vê:** o PR como **Merged** e uma execução nova na aba **Actions**. Desde a
  v0.40.0, se o PR mudou um serviço com imagem, aparece nele o comentário
  [Caminho até produção](#o-comentario-caminho-ate-producao), atualizado a cada etapa.

### 4. Build único da imagem

- **Quem age:** o Hermes, sozinho.
- **O que acontece:** o Hermes roda os testes de novo e constrói a imagem de cada serviço
  afetado. A imagem é assinada, para provar que saiu do pipeline oficial.
- **Cache por conteúdo:** antes de construir, o Hermes calcula uma "impressão digital" dos
  arquivos do serviço. Se já existe uma imagem com esse mesmo conteúdo, ele **reaproveita** a
  imagem pronta. Por isso, uma mudança só de configuração (`hermes.yml`, `infra/`,
  `.github/`) ou só de documentação (o `docs/`, o `mkdocs.yml` e o `catalog-info.yaml`, na
  raiz ou no topo da pasta de qualquer serviço) não gera imagem nova nem versão nova.
- **O que você vê:** a execução na aba **Actions**, com o resumo do build.

Saiba mais: [Cache por conteúdo](../explicacao/cache-por-conteudo.md).

### 5. PR "promover dev" (entra sozinho)

- **Quem age:** o Hermes abre. O GitHub faz o merge sozinho (auto-merge).
- **O que acontece:** o Hermes abre o PR
  `hermes: promover dev (a1b2c3d) · etapa 2/5 · loja-api 1.3.2 → 1.4.0`. Ele muda o arquivo
  do ambiente `dev` para apontar para o digest novo. O PR também passa pelo `Hermes CI` e entra
  sozinho quando fica verde.
- **O que você vê:** um PR aberto pelo Hermes, que logo vira **Merged**.
- **O que me bloqueia:** se a org exige aprovações em todo PR, o auto-merge espera uma revisão.
  Peça a alguém do time.

!!! note "Sem mudança, sem PR"
    O PR de dev só leva as imagens que são diferentes das que já estão em `dev`. Se nada mudou,
    nenhum PR é aberto.

Depois do merge, a ferramenta de deploy do cluster (por exemplo, Argo CD) aplica a mudança. O
Hermes só muda o arquivo no Git.

!!! tip "Esperar o cluster aplicar (desde a v0.35.0)"
    Com `implantacao.confirmar: true` no `hermes.yml`, o Hermes espera o Argo CD avisar que aplicou
    (um GitHub Deployment `success`) antes do smoke e do próximo PR. Sem o aviso no prazo, ele para
    com `DPL001`. Veja [Como o Hermes sabe que o cluster aplicou](../explicacao/promocao-por-pr.md#como-o-hermes-sabe-que-o-cluster-aplicou).

### 6. Smoke em dev

- **Quem age:** o Hermes, sozinho (se o ambiente tem `smoke: true`).
- **O que acontece:** o Hermes chama o endereço de saúde do serviço (por exemplo, `/health`) e
  confere a resposta. É um teste rápido: "o serviço subiu?".
- **Passou:** o Hermes abre o próximo PR.
- **Falhou:** o Hermes abre um PR de rollback. Veja
  [Quando o smoke falha](#quando-o-smoke-falha-rollback-automatico).

!!! note "Onde o smoke roda"
    Se o `hermes.yml` informa a URL do ambiente, o smoke testa o ambiente real. Se não, o
    Hermes sobe a imagem num contêiner e testa ali. Nesse caso ele valida a imagem, não o
    ambiente.

### 7. PR "promover homolog" (merge humano)

- **Quem age:** o Hermes abre. Uma pessoa do time revisa e faz o merge.
- **O que acontece:** o PR
  `hermes: promover homolog (a1b2c3d) · etapa 3/5 · loja-api 1.3.2 → 1.4.0` leva para `homolog`
  **o mesmo digest** que está em `dev`. Nada é reconstruído.
- **O que você vê:** o PR esperando merge. A descrição do PR tem o cabeçalho do Hermes, o
  aviso **Promoção manual. Faça o merge para promover.**, a linha
  **Caminho (etapa 3/5):** `código ✅ → dev ✅ → homolog ⏳ → candidata ○ → prod ○`, o
  ambiente, a origem (`promoção de dev`) e a tabela de serviços, versões (`1.3.2 → 1.4.0`) e
  digests. No fim, a seção **O que acontece** diz quem aprova, o que vem depois do merge e como
  voltar atrás:

| | |
|---|---|
| Quem aprova | qualquer pessoa com acesso de escrita faz o merge |
| Depois do merge | `homolog` passa a usar estes digests, o smoke roda e o Hermes abre a próxima etapa (**candidata**) |
| Para voltar atrás | rode o workflow **hermes-rollback** para `homolog` (volta ao digest anterior) |

### 8. Smoke em homolog

Igual ao passo 6, agora em `homolog`. Passou: o Hermes prepara a candidata. Falhou: rollback
de `homolog`.

### 9. PR da candidata (aceite do QA)

- **Quem age:** o Hermes abre. O **QA** (quem está em `aceite`) testa e aprova.
- **O que acontece:** como o próximo ambiente é produção, o Hermes **não** abre a promoção
  direto. Ele tira a foto congelada do que está em `homolog` e abre o PR
  `hermes: candidata 3 para prod (a1b2c3d) · etapa 4/5 · loja-api 1.3.2 → 1.4.0`, com o arquivo
  `infra/releases/candidata-3.yaml`.
  - A candidata só lista os serviços cuja imagem é diferente da que está em `prod`.
  - As imagens ganham a etiqueta `v1.4.0-rc.3`.
- **O que me bloqueia:** o achado `ACE001` deixa o `Hermes CI` vermelho até alguém que pode
  aceitar aprovar o PR (desde a v0.40.0, pendente, amarelo, com `aguardando aprovação`: nada a
  corrigir, mas o merge continua travado). **O autor do PR não conta**, nem quem
  [participou da mudança](../guias/aprovar-producao.md#quatro-olhos-quem-conta).
- **Como avançar:** o QA valida em `homolog`, clica em **Approve** na revisão e faz o merge.
- **Uma caixa que pode aparecer:** **"Versão já liberada (REL003)"**. Quer dizer que a versão do
  serviço já tem tag em outro commit. Desde a v0.40.0, o Hermes compara o conteúdo. Se é o
  **mesmo** (a imagem só foi reconstruída), a caixa diz que ele vai como imagem reconstruída da
  mesma versão, sem tag nem Release novos. Se é **outro**, vem o aviso `REL003`: na liberação, o
  serviço recebe a **próxima versão livre** (por exemplo `1.4.1`). Nenhum dos dois bloqueia
  ([o que fazer](../guias/diagnosticar-hermes-ci.md#rel003-a-versao-ja-foi-liberada)).

A descrição do PR da candidata diz tudo o que o QA precisa: em que etapa ela está, o caminho
entre os ambientes, as etiquetas, como dar o aceite, as imagens (com a versão de `prod` hoje e a
que vai entrar) e, no fim, **O que acontece**: quem aceita, o que vem depois do merge e como
reprovar. No Markdown, ela fica assim (no GitHub, aparece formatada):

```markdown
<h3><img src="https://raw.githubusercontent.com/acme/hermes-engine/hermes/v0.40.0/assets/hermes-icon.png" width="26" height="26" align="top" alt="Hermes"> Hermes · Candidata 3 para prod</h3>
<sub><b>ACME</b> · foto congelada do que vai para produção</sub>

> [!IMPORTANT]
> **Aceite (UAT) necessário.** Só o que está aqui vai para prod.

**Caminho (etapa 4/5):** código ✅ → dev ✅ → homolog ✅ → candidata ⏳ → prod ○

| Candidata | Caminho | Etiqueta | Commit |
|---|---|---|---|
| **3** | `homolog` → `prod` | `vX.Y.Z-rc.3` (o deploy segue por digest) | `a1b2c3d` |

#### Como dar o aceite

1. Valide as imagens abaixo em **homolog**.
2. Aprove este PR para dar o aceite (acme*qa; o autor não conta).
3. Para reprovar, feche o PR.
4. Depois do merge, o Hermes abre a promoção para **prod**.

#### Imagens

| Target | Versão | Digest |
|---|---|---|
| `loja-api` | 1.3.2 → 1.4.0 | `e6209169297c` |

<details>
<summary>Referências completas (imagem@digest)</summary>

ghcr.io/acme/loja-api@sha256:e6209169297c7e74f184bab25c881fa46f381f244199499b30454c9ccf3a6c13

</details>

#### O que acontece

| | |
|---|---|
| Quem aprova | @acme/qa (o autor não conta) |
| Depois do merge | o Hermes abre a promoção para `prod`, que pede a aprovação de produção |
| Para voltar atrás | feche o PR para reprovar: nada muda em `prod` |

---
<sub><img src="https://raw.githubusercontent.com/acme/hermes-engine/hermes/v0.40.0/assets/hermes-icon.png" width="14" height="14" align="top" alt="Hermes"> Hermes v0.40.0 · ACME · <a href="https://github.com/acme/loja/actions/runs/123456789">execução</a> · <a href="https://docs.acme.example.com/hermes/">documentação</a> · aberto automaticamente: não edite os arquivos deste PR à mão</sub>
```

O cabeçalho mostra que é o Hermes e de qual organização. A caixa **IMPORTANT** diz o que se
espera de você. O rodapé leva à execução que abriu o PR e lembra que os arquivos do PR não são
editados à mão. Todo PR do Hermes (promoção, candidata, produção e rollback) segue esse mesmo
visual.

| Situação | O que significa |
|---|---|
| Aprovado e mergeado | Candidata **aceita**. O Hermes abre o PR de produção |
| Fechado sem merge | Candidata **reprovada** |
| Fechado com a etiqueta `hermes:substituido` | Chegou uma candidata mais nova antes do merge. A nova ocupa o lugar da antiga |

Saiba mais: [Candidata e aceite](../explicacao/candidata-e-aceite.md).

### 10. PR "promover prod" (aprovação de outra pessoa)

- **Quem age:** o Hermes abre. Um **aprovador** que não é o autor aprova. Alguém faz o merge.
- **O que acontece:** o merge da candidata abre o PR
  `hermes: promover prod com a candidata 3 (a1b2c3d) · etapa 5/5 · loja-api 1.3.2 → 1.4.0`. Ele
  leva:
  - os arquivos de `prod` com os digests da candidata;
  - o registro do aceite (`infra/releases/aceite-candidata-3.yaml`): quem aceitou e em qual PR.
- **O que me bloqueia:** dois achados deixam o check vermelho até tudo estar certo:

| Regra | O que exige |
|---|---|
| `PRD001` | Aprovação de um aprovador permitido que não seja o autor |
| `REL002` | Toda imagem nova em `prod` precisa estar numa candidata aceita |

- **Como avançar:** peça a aprovação. O `Hermes CI` é reavaliado sozinho depois da revisão.
  Verde, faça o merge.
- **O que você vê:** a descrição do PR traz a caixa **IMPORTANT** "Produção. O `Hermes CI` só
  passa com a aprovação de um aprovador permitido que não seja o autor", a linha
  **Caminho (etapa 5/5)**, uma linha com o ambiente, a candidata e quem deu o aceite (em qual
  PR), a tabela de imagens e a seção **O que acontece**: quem aprova (nunca o autor do PR), que
  depois do merge o Hermes grava a tag de versão e o Release, e que para voltar atrás é o
  workflow **hermes-rollback** para `prod`.

Como aprovar: [Aprovar uma produção](../guias/aprovar-producao.md).

!!! warning "Sandbox com uma pessoa só"
    O GitHub não deixa o autor aprovar o próprio PR. Para quem está sozinho existe o **modo
    desenvolvimento**, temporário e com prazo: na org inteira (sandbox) ou só no repositório de
    um projeto novo. Nele, a etiqueta `hermes:aprovado`, colocada por um aprovador, conta como
    aprovação. Toda execução mostra o aviso `DEV001`. Quando o time tiver uma segunda pessoa,
    saia do modo. Veja [Modo desenvolvimento](../guias/modo-dev.md).

### 11. Liberação (tag e GitHub Release)

- **Quem age:** o Hermes, sozinho, logo depois do merge do PR de prod.
- **O que acontece:** para cada serviço da candidata, o Hermes grava:
  - a tag Git `loja-api/v1.4.0`, no commit do build (num repositório com um serviço só na
    raiz, a tag é `v1.4.0`);
  - a etiqueta `v1.4.0` na imagem, no mesmo digest;
  - um **GitHub Release** `loja-api v1.4.0`, com as notas desde a versão anterior, separadas em
    quebras, novidades e correções.
- **O que você vê:** a versão nova na página **Releases** do repositório. Desde a v0.40.0, um
  serviço que chegou com o aviso `REL003` (outro conteúdo com a mesma versão) ganha a **próxima
  versão livre**, por exemplo `loja-api/v1.4.1`, e as notas dizem que a `1.4.0` já era de outro
  conteúdo. Uma imagem só reconstruída, com o mesmo conteúdo, não ganha tag nem Release novos:
  a versão continua a mesma.

!!! note "De onde vem o número da versão"
    O Hermes calcula a versão a partir das mensagens dos commits da `main`, que são os títulos
    e as descrições dos PRs: `feat` sobe a versão do meio, `fix` sobe a última, `!` ou `BREAKING CHANGE` sobe a
    primeira. Desde a v0.40.0, qualquer outro commit que muda arquivo do serviço (um `chore:`, por
    exemplo) também sobe a última. Por isso o título do PR segue o padrão (e o `CMT001` cobra). Veja [SemVer por target](../explicacao/semver-por-target.md).

## Os estados de uma imagem

O diagrama mostra por onde uma imagem passa, do build até a liberação, e os desvios possíveis.

```mermaid
stateDiagram-v2
    state "Construída" as Construida
    state "Em dev" as EmDev
    state "Em homolog" as EmHomolog
    state "Candidata (vX.Y.Z-rc.N)" as Candidata
    state "Aceita" as Aceita
    state "Em prod" as EmProd
    state "Liberada (vX.Y.Z)" as Liberada
    state "Reprovada" as Reprovada
    state "Substituída" as Substituida
    state "Voltou (rollback)" as Rollback

    [*] --> Construida: merge na main
    Construida --> EmDev: PR promover dev, auto-merge
    EmDev --> EmHomolog: smoke ok, PR promover homolog
    EmDev --> Rollback: smoke falhou
    EmHomolog --> Candidata: smoke ok, PR da candidata
    EmHomolog --> Rollback: smoke falhou
    Candidata --> Aceita: QA aprova e faz merge
    Candidata --> Reprovada: PR fechado
    Candidata --> Substituida: chegou candidata nova
    Aceita --> EmProd: aprovador aprova e faz merge
    EmProd --> Liberada: tag e Release
    Liberada --> Rollback: rollback manual
    Rollback --> [*]
    Reprovada --> [*]
    Substituida --> [*]
    Liberada --> [*]
```

## Quando o smoke falha: rollback automático

Se o smoke falha depois de uma promoção, o Hermes desfaz sozinho. Você não precisa fazer nada
para o ambiente voltar.

```mermaid
sequenceDiagram
    autonumber
    participant GH as GitHub
    participant H as Hermes
    actor Dev as Você

    GH->>H: merge de "hermes: promover homolog (a1b2c3d)"
    H->>H: smoke em homolog
    H-->>H: falhou (o /health não respondeu)
    H->>GH: abre "hermes: rollback homolog (a1b2c3d)"
    Note over H,GH: Não abre a candidata
    GH->>GH: merge do rollback (auto-merge em ambiente automático)
    Note over GH: homolog volta para a imagem anterior
    Dev->>GH: corrige num PR novo
    Note over Dev,GH: A correção segue o ciclo normal desde o passo 1
```

O que o Hermes faz:

1. Abre o PR `hermes: rollback <ambiente> (<sha7>)`. Ele devolve o arquivo do ambiente para o
   **último digest não rejeitado**, tirado do histórico do próprio arquivo no Git. Nada é reconstruído.
2. **Não** abre a etapa seguinte para o que falhou. A imagem quebrada para ali.

Desde a v0.34.0, só entra no smoke (e no rollback) o que **a promoção mudou**. Se outro target do
ambiente está instável por outro motivo, ele não é revertido junto.

Quem faz o merge do rollback:

- **Ambiente automático** (como `dev`): o PR entra sozinho.
- **Outros ambientes:** uma pessoa revisa e faz o merge.
- **Produção:** precisa da aprovação de outra pessoa, como qualquer PR de prod.

Depois do merge de um rollback, a cadeia **fica parada até o próximo build**. A correção vem
num PR novo e segue o ciclo desde o começo. Desde a v0.33.0, a imagem que saiu fica em
[quarentena](../guias/liberar-quarentena.md) naquele ambiente, e o smoke confere os targets que
voltaram.

!!! tip "Rollback antigo não atropela versão nova"
    Se uma promoção mais nova entra no ambiente enquanto um PR de rollback ainda está aberto, o
    Hermes tira dele os targets promovidos (e o fecha, se não sobra nenhum). Assim, um rollback velho não leva o ambiente de
    volta depois de uma correção.

## Rollback manual

Às vezes o smoke passa, mas o problema aparece depois (um erro de negócio, lentidão). Nesse
caso, peça o rollback manual:

1. No GitHub, vá em **Actions → hermes-rollback → Run workflow**.
2. Informe o ambiente (por exemplo, `prod`) e o motivo. `target` e `digest` são opcionais: sem
   `target`, voltam os targets da **última promoção** do ambiente; `*` volta todos (desde a v0.34.0).
3. O Hermes abre o PR `hermes: rollback prod (<sha7>)`, com o motivo no corpo.
4. Revise e faça o merge. Em `prod`, a aprovação de outra pessoa (não quem pediu) continua obrigatória, e a
   imagem de destino precisa ter estado numa candidata aceita.

Pelo terminal:

```bash
gh workflow run hermes-rollback -f ambiente=prod -f motivo="erro 500 no checkout"
```

Passo a passo completo: [Fazer rollback](../guias/rollback.md).

## Correção urgente: hotfix

Desde a `hermes/v0.26.0`, uma correção urgente pode pular `homolog`, a candidata e o aceite.
Primeiro, tire o problema do ar com o rollback. Depois, se a correção não pode esperar:

1. Um declarante abre um PR da branch `hotfix/<nome>`, com título
   `fix(loja-api): ... [INC-123]`.
2. Depois do merge, o Hermes abre o PR urgente `hermes: hotfix <N> para prod (<sha7>)`.
3. Um aprovador de hotfix (que não seja o declarante) aprova e faz o merge.
4. O time registra o pós-mortem no prazo.

O time precisa ter ligado o hotfix no `hermes.yml` antes. Passo a passo completo:
[Corrigir produção com hotfix](../guias/hotfix.md).

## O que é automático e o que exige uma pessoa

| Etapa | Automático | Exige uma pessoa |
|---|---|---|
| Testes, verificações e build sem publicar do PR | Sim | Corrigir, se falhar |
| Revisão de código do seu PR | — | Revisor (se o time exige) |
| Merge do seu PR | — | Você |
| Build da imagem | Sim | — |
| PR e merge de `dev` | Sim (auto-merge) | Revisão, se a org exige aprovações em todo PR |
| Smoke | Sim | — |
| PR de `homolog` | Abertura | Merge |
| PR da candidata | Abertura e etiqueta `vX.Y.Z-rc.N` | Aceite do QA e merge |
| PR de `prod` | Abertura | Aprovação de outra pessoa e merge |
| Liberação (tag, Release) | Sim | — |
| Rollback depois de smoke falho | Abertura (e merge em ambiente automático) | Merge nos outros ambientes |
| Rollback manual | Abertura do PR | Disparar o workflow e fazer o merge |
| Hotfix | Abertura do PR urgente, registro e liberação | Declarar (PR `hotfix/`), aprovar e fazer o merge, pós-mortem |

## Quanto tempo, quem e o que eu vejo no GitHub

Os tempos dependem do tamanho dos testes do seu serviço e da agenda das pessoas. A tabela dá
uma ideia da ordem de grandeza.

| Etapa | Quanto tempo | Quem | O que eu vejo no GitHub |
|---|---|---|---|
| Hermes CI no PR | Minutos | Hermes | Check `Hermes CI` e o comentário do Hermes no seu PR |
| Merge | Quando você quiser | Você | PR **Merged** |
| Build | Minutos (menos, se reaproveitar a imagem) | Hermes | Execução na aba **Actions** |
| Promover dev | Minutos, sem ninguém | Hermes | PR `hermes: promover dev (<sha7>) · etapa 2/5 · ...` que entra sozinho |
| Smoke | Segundos a poucos minutos | Hermes | Resultado no resumo da execução |
| Promover homolog | Até alguém fazer o merge | Revisor | PR `hermes: promover homolog (<sha7>) · etapa 3/5 · ...` aberto |
| Candidata | Até o QA terminar o teste | QA | PR `hermes: candidata N para prod (<sha7>) · etapa 4/5 · ...` com `ACE001` |
| Promover prod | Até o aprovador aprovar | Aprovador | PR `hermes: promover prod com a candidata N (<sha7>) · etapa 5/5 · ...` com `PRD001` |
| Liberação | Minutos depois do merge de prod | Hermes | Tag `loja-api/vX.Y.Z` e página **Releases** |
| Rollback | Minutos depois do merge do PR | Hermes + quem faz o merge | PR `hermes: rollback <ambiente> (<sha7>)` |
| Hotfix | Minutos depois do merge do PR `hotfix/` | Hermes + aprovador de hotfix | PR `hermes: hotfix <N> para prod (<sha7>)` com `HOT006` |

!!! tip "Filtre os PRs do Hermes"
    Na aba **Pull requests**, busque por `hermes:` no título para ver só os PRs de entrega. O
    [portal do Hermes](../guias/ler-portal.md) mostra o mesmo, organizado por ambiente. No
    terminal, o [`hermes ambientes`](#pelo-terminal-hermes-ambientes) mostra o que roda em cada
    ambiente e quem precisa agir.

## Por que tudo é PR?

Você deve ter notado: promoção, candidata, produção e rollback são todos PRs. Isso é de
propósito.

Cada ambiente é um arquivo no repositório que diz qual imagem roda ali. Mudar o ambiente é
mudar esse arquivo. E, na `main`, nada muda sem PR. Por isso:

- **Fica tudo registrado.** Quem pediu, quem aprovou, quando, e qual imagem entrou. É o mesmo
  histórico que você já usa para o código.
- **Dá para auditar.** Para saber "o que estava em produção na terça?", basta olhar o histórico
  do arquivo de `prod`.
- **Dá para voltar.** Voltar uma versão é só apontar o arquivo para a imagem anterior, em outro
  PR.
- **As mesmas regras valem para todos.** O PR do Hermes passa pelo mesmo `Hermes CI` e pelas
  mesmas proteções que o seu. Ninguém tem atalho, nem o próprio Hermes.
- **Você não precisa de acesso ao servidor.** Quem entrega é o Git. Ninguém "sobe" nada à mão.

```mermaid
gitGraph
    commit id: "feat(loja-api): frete (#40)"
    commit id: "hermes: promover dev (#41)"
    commit id: "hermes: promover homolog (#42)"
    commit id: "hermes: candidata 3 para prod (#43)"
    commit id: "promover prod com a candidata 3 (#44)"
    commit id: "hermes: rollback prod (#45)"
    commit id: "fix(loja-api): arredonda (#46)"
```

Cada commit da `main` conta um passo da entrega: o seu código, cada promoção, a candidata, a
produção e até o rollback. Lendo o histórico, você vê a história completa da versão.

## Situações comuns

| Situação | O que acontece | O que eu faço |
|---|---|---|
| Dois merges seguidos na `main` | Cada build abre o seu PR de dev. O PR mais novo substitui o anterior ainda aberto e leva os targets dele | Nada |
| O push anterior falhou e não chegou a dev | O próximo push leva também o que faltou (desde a v0.33.0) | Nada, ou reexecute o run |
| `QUA001` | O digest foi rejeitado por um rollback | Corrija num build novo ou [libere o digest](../guias/liberar-quarentena.md) |
| Candidata nova enquanto a anterior está aberta | A anterior é fechada com `hermes:substituido` e um comentário "Hermes · PR substituído" que aponta o PR novo | O QA testa a nova |
| O QA encontrou um problema na candidata | Feche o PR da candidata (é a reprovação) | Corrija num PR novo |
| Ambiente congelado (`entrega.pausar` no `hermes.yml`) | O Hermes não abre promoção, candidata nem PR de prod para esse ambiente, nem para uma candidata aberta antes do congelamento. A cadeia para ali: não pula para o ambiente seguinte. Desde a v0.23.0, um PR já aberto que muda o ambiente reprova com `ENV001`; só o rollback do Hermes passa | Espere o time descongelar |
| `CMT001` no seu PR | O título do PR não segue Conventional Commits | Edite o título; o check roda de novo |
| `BLD001` no seu PR | O build da imagem (sem publicar) quebrou: `Dockerfile` errado, arquivo que não existe, imagem base errada | Rode `docker build -f <target>/Dockerfile .` na raiz do repo, corrija e faça push |
| Produção quebrada e a correção não pode esperar | O ciclo normal leva horas ou dias até `prod` | Rollback primeiro; depois, se preciso, [hotfix](../guias/hotfix.md) |
| Smoke falhou | PR de rollback aberto, cadeia parada | Corrija num PR novo |
| `DPL001` depois de um merge de promoção | Com a confirmação da implantação ligada, o cluster não avisou que aplicou (ou avisou que falhou). Nada segue e nada volta sozinho (desde a v0.35.0) | Veja [Diagnosticar o Hermes CI](../guias/diagnosticar-hermes-ci.md#dpl001-a-implantacao-nao-foi-confirmada) |

## Próximos passos

- [Os padrões da plataforma](padroes.md): branch, commit e PR no padrão.
- [Do commit à produção: imagens e rc](../explicacao/o-que-vai-para-producao.md): a imagem e o
  rc em detalhe.
- [Tutorial: do zero à produção](../tutoriais/do-zero-ao-prod.md): o ciclo inteiro na prática,
  num sandbox.
- [Promoção por PR](../explicacao/promocao-por-pr.md): o porquê técnico do modelo.
