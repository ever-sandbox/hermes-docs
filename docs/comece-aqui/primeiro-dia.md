# Seu primeiro dia

Nesta página você faz uma mudança pequena e acompanha o caminho dela até o ambiente `dev`. Sem
pular etapas.

O exemplo usa o repositório `acme/loja` e o serviço `loja-api`. Troque pelos seus nomes.

!!! note "O que você precisa"
    - Acesso de escrita ao repositório no GitHub.
    - `git` instalado e configurado.
    - Opcional: o [`gh`](https://cli.github.com/), o CLI do GitHub. Tudo o que ele faz aqui
      também dá para fazer pelo site.

## Visão geral

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Você
    participant GH as GitHub
    participant H as Hermes
    actor Rev as Revisor

    Dev->>GH: push da branch e abre o PR
    GH->>H: avisa que há um PR novo
    H->>H: planeja, testa e verifica segurança
    H-->>GH: check Hermes CI (verde ou vermelho)
    Rev->>GH: revisa o código (se o time exigir)
    Dev->>GH: merge (squash)
    GH->>H: avisa que a main mudou
    H->>H: constrói a imagem (ou reaproveita)
    H->>GH: abre o PR "hermes: promover dev"
    H-->>GH: check Hermes CI do PR de dev
    GH->>GH: auto-merge do PR de dev
    H->>H: smoke em dev, se ligado (o serviço subiu?)
    H->>GH: abre o PR "hermes: promover homolog"
    Note over Dev,GH: Sua mudança está em dev
```

Os passos 1 a 6 são seus. Do 7 em diante, o Hermes faz sozinho.

## 1. Clone o repositório

```bash
git clone https://github.com/acme/loja.git
cd loja
```

Se você já tem o repositório, só atualize a `main`:

```bash
git switch main
git pull
```

## 2. Crie uma branch

Nunca trabalhe direto na `main`. Ela é protegida: o GitHub recusa push direto.

```bash
git switch -c feat/frete-gratis
```

O nome segue o padrão `<tipo>/<descrição-curta>`. O tipo é o mesmo do commit (próximo passo).
Os detalhes estão em [Os padrões da plataforma](padroes.md).

```mermaid
gitGraph
    commit id: "main atual"
    branch feat-frete-gratis
    checkout feat-frete-gratis
    commit id: "feat(loja-api): frete gratis"
    checkout main
    merge feat-frete-gratis id: "squash na main"
```

O desenho mostra o caminho da sua branch: ela sai da `main`, recebe seus commits e volta como
**um commit só** (squash) quando o PR é mergeado.

## 3. Faça a mudança e o commit

Edite o código. Se o repositório tiver o `Makefile` padrão, rode antes os mesmos testes que o CI
vai rodar:

```bash
make test    # testes dos serviços que a sua mudança afeta
make plan    # o que o CI vai rodar neste PR e por quê
```

Faça o commit no padrão **Conventional Commits**: `tipo(escopo): descrição`.

```bash
git add -A
git commit -m "feat(loja-api): frete grátis acima de 200 reais"
```

| Parte | No exemplo | O que significa |
|---|---|---|
| tipo | `feat` | Funcionalidade nova. Outros comuns: `fix` (correção), `chore`, `docs`, `refactor` |
| escopo | `loja-api` | O serviço que você mudou (o ID do target) |
| descrição | `frete grátis...` | O que muda, em uma frase |

!!! warning "O tipo decide a versão"
    O Hermes calcula a versão do serviço a partir dos commits. `feat` sobe a versão do meio
    (1.**4**.0), `fix` sobe a última (1.4.**1**) e `!` ou `BREAKING CHANGE` sobe a primeira
    (**2**.0.0). Os outros tipos não sobem a versão.

## 4. Abra o PR

```bash
git push -u origin feat/frete-gratis
gh pr create --fill
```

Ou, pelo site: o GitHub mostra o botão **Compare & pull request** logo depois do push.

**O título do PR precisa seguir o mesmo padrão** (`feat(loja-api): frete grátis acima de 200
reais`). No merge, o título vira a mensagem do commit na `main`, e é dela que sai a versão. Com
um commit só, o `gh pr create --fill` já usa a mensagem dele como título.

!!! warning "Título fora do padrão bloqueia (`CMT001`)"
    Desde a v0.21.0, o `Hermes CI` reprova o PR cujo título não segue Conventional Commits,
    com o achado `CMT001`. Para corrigir, **edite o título do PR** no GitHub (ou
    `gh pr edit --title "feat(loja-api): frete grátis"`). O check roda de novo sozinho, sem
    push. As mensagens dos outros commits da branch não são cobradas.

## 5. Leia o check `Hermes CI`

Em poucos minutos o check **`Hermes CI`** aparece no PR.

```mermaid
flowchart TD
    A["Check Hermes CI"] --> B{"Cor?"}
    B -- "amarelo (rodando)" --> W["Espere terminar"]
    B -- "verde" --> OK["Pode fazer o merge"]
    B -- "vermelho" --> R["Clique em Details"]
    R --> S["Leia o resumo:<br/>o que falhou e como corrigir"]
    S --> F["Corrija na mesma branch<br/>e faça push"]
    F --> A
```

No resumo do check (clique em **Details**) você encontra:

- **Plano:** quais serviços a sua mudança afeta. Mudou só o `docs/` da raiz do repositório?
  Nenhum serviço roda.
- **Gates:** as verificações (testes, segredos no código, segurança...). Cada falha vem com
  "como corrigir".
- **Versões:** a versão prevista de cada serviço. É só informação, nunca reprova.

Ficou vermelho? Siga [Diagnosticar o Hermes CI vermelho](../guias/diagnosticar-hermes-ci.md).

!!! tip "Não precisa abrir outro PR"
    Para corrigir, faça um novo commit na mesma branch e dê push. O check roda de novo
    sozinho.

## 6. Faça o merge

Com o `Hermes CI` verde (e a revisão, se o seu time exige), clique em **Squash and merge**.

O repositório só aceita squash. Isso mantém a `main` com um commit por PR, fácil de ler.

## 7. Veja a sua mudança chegar em dev

A partir daqui você só observa. O Hermes:

1. **Constrói a imagem** do serviço que mudou. Se o conteúdo é igual a um build anterior, ele
   reaproveita a imagem pronta.
2. **Abre o PR** `hermes: promover dev (<sha7>)`. O `<sha7>` são os 7 primeiros caracteres do
   commit, por exemplo `a1b2c3d`.
3. Esse PR também passa pelo `Hermes CI` e **entra sozinho** (auto-merge), porque `dev` é um
   ambiente automático.
4. Depois do merge, se `dev` tem `smoke: true` no `hermes.yml`, o Hermes faz o **smoke**:
   chama o endereço de saúde do serviço (por exemplo, `/health`) e confere se ele responde.
5. Smoke ok (ou desligado): abre o próximo PR, `hermes: promover homolog (<sha7>)`. Sua
   mudança está em `dev`.

Onde olhar no GitHub:

| O que você quer ver | Onde |
|---|---|
| O build e a promoção rodando | Aba **Actions**, na execução do commit do seu merge |
| O PR de dev | Aba **Pull requests**, título começando com `hermes: promover dev` |
| Qual imagem está em dev | `infra/kubernetes/kustomize/loja-api/overlays/dev/hermes-origem.yaml` |
| Tudo junto, com histórico | O [portal do Hermes](../guias/ler-portal.md) |

!!! warning "O PR de dev não entrou sozinho?"
    - **Hermes CI vermelho no PR de dev:** leia o resumo, como no passo 5.
    - **Esperando revisão:** se a org exige aprovações em todo PR, o auto-merge também espera
      uma revisão. Peça para alguém do time aprovar.
    - **Nenhum PR de dev apareceu:** a imagem pode ser igual à que já está em dev (por
      exemplo, você mudou só o `hermes.yml`, a `infra/` ou o `docs/` da raiz). Sem mudança,
      sem PR.

!!! info "E se o smoke falhar em dev?"
    O Hermes abre sozinho um PR `hermes: rollback dev (<sha7>)` que volta `dev` para a imagem
    anterior, e não segue para `homolog`. Corrija o problema num PR novo. Veja
    [O ciclo do Hermes](o-ciclo.md#quando-o-smoke-falha-rollback-automatico).

## Pronto

Você fez o ciclo básico: branch, commit, PR, check, merge e promoção automática.

Próximo passo: [O ciclo do Hermes](o-ciclo.md), para ver o que acontece de `homolog` até
produção e quem age em cada etapa.
