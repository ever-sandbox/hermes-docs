# Seu primeiro dia

Nesta página você faz uma mudança pequena e acompanha o caminho dela até o ambiente `dev`. Sem
pular etapas.

O exemplo usa o repositório `acme/loja` e o serviço `loja-api`. Troque pelos seus nomes.

**Tempo:** cerca de 15 minutos, mais o tempo do CI.

!!! note "O que você precisa"
    - Acesso de escrita ao repositório no GitHub.
    - `git` instalado e configurado.
    - Opcional: o [`gh`](https://cli.github.com/), o CLI do GitHub. Tudo o que ele faz aqui
      também dá para fazer pelo site.
    - Opcional: o CLI `hermes`, para os comandos `hermes ...` desta página. Sem ele, tudo aparece
      no PR. Para instalar: `uv tool install git+https://github.com/acme/hermes-engine@hermes/vX.Y.Z`
      (a mesma versão do `engine.ref` do `hermes.yml`).

!!! warning "Antes de começar: o repositório já usa o Hermes?"
    Confira se existem, na raiz do repositório, o arquivo `hermes.yml` **e** o workflow
    `.github/workflows/hermes.yml`. Se algum faltar, o Hermes ainda não roda ali: siga antes
    [Adotar um repositório](../guias/adotar-repositorio.md) (ou peça à plataforma).
    Ainda não tem repositório? [Crie um pelo portal](../guias/criar-repositorio.md).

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
    H-->>GH: comentário do Hermes no PR (resultado e como corrigir)
    Rev->>GH: revisa o código (se o time exigir)
    Dev->>GH: merge (squash)
    GH->>H: avisa que a main mudou
    H->>H: constrói a imagem (ou reaproveita)
    H->>GH: abre o PR "hermes: promover dev"
    H-->>GH: check Hermes CI do PR de dev
    GH->>GH: auto-merge do PR de dev
    H->>H: smoke em dev, se ligado (o serviço subiu?)
    H->>GH: abre o PR "hermes: promover homolog"
    H-->>GH: atualiza o comentário "Caminho até produção" no seu PR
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
    `feat` sobe a versão do meio (1.**4**.0), `fix` sobe a última (1.4.**1**) e `!` ou
    `BREAKING CHANGE` sobe a primeira (**2**.0.0). Desde a v0.40.0, os outros tipos
    (`chore`, `refactor`...) sobem a última quando mudam arquivo do serviço. Só mexer na
    documentação do serviço não sobe a versão.

    De onde o Hermes tira o tipo:

    - **No PR**, a previsão de versão do comentário do Hermes usa o **título do PR** (nas versões
      novas do Hermes; nas antigas, usava a mensagem dos commits).
    - **No merge**, o squash usa o título do PR como mensagem do commit na `main`, e a versão de
      verdade sai desse commit. Isso vale **desde que o setup da org esteja aplicado** no
      repositório (só squash, com o título do PR). Sem ele, o merge pode usar a mensagem dos
      commits e a versão sai diferente do previsto.
    - **Se a versão calculada já existe** (já tem tag), a liberação daquele serviço é pulada: não
      sai tag nem Release nova.

## 4. Abra o PR

```bash
git push -u origin feat/frete-gratis
gh pr create --fill
```

Ou, pelo site: o GitHub mostra o botão **Compare & pull request** logo depois do push.

**O título do PR precisa seguir o mesmo padrão** (`feat(loja-api): frete grátis acima de 200
reais`). No merge, o título vira a primeira linha do commit na `main`, e a **descrição do PR**
vira o resto da mensagem. É daí que sai a versão. Com um commit só, o `gh pr create --fill` já
usa a mensagem dele como título.

Na descrição, conte o que muda e por quê. Se precisar de um rodapé como `Versao:` ou
`BREAKING CHANGE:`, escreva-o **na descrição do PR**: os commits da branch não chegam à `main`.
Veja [os padrões](padroes.md#o-titulo-do-pr-importa).

!!! warning "Título fora do padrão bloqueia (`CMT001`)"
    Desde a v0.21.0, o `Hermes CI` reprova o PR cujo título não segue Conventional Commits,
    com o achado `CMT001`. Para corrigir, **edite o título do PR** no GitHub (ou
    `gh pr edit <número> --title "feat(loja-api): frete grátis"`). O check roda de novo sozinho,
    sem push. As mensagens dos commits da branch não são cobradas nem mudam a versão.

    Se o seu `gh` for antigo, o `gh pr edit` pode falhar com um erro sobre *Projects (classic)*.
    Atualize o `gh` ou use a API direto:
    `gh api -X PATCH repos/<org>/<repo>/pulls/<número> -f title='feat(loja-api): frete grátis'`.

## 5. Leia o check `Hermes CI` e o comentário do Hermes

Em poucos minutos o check **`Hermes CI`** aparece no PR, e o Hermes deixa um **comentário** no
PR com o resultado. A cada push, ele atualiza o mesmo comentário (não enche o PR de mensagens).

```mermaid
flowchart TD
    A["Check Hermes CI"] --> B{"Cor?"}
    B -- "amarelo (rodando)" --> W["Espere terminar"]
    B -- "amarelo (aguardando aprovação)" --> AP["Peça a aprovação:<br/>nada a corrigir"]
    B -- "verde" --> OK["Pode fazer o merge"]
    B -- "vermelho" --> R["Leia o comentário do Hermes<br/>no PR"]
    R --> S["Tabela de bloqueios:<br/>o que falhou e como corrigir"]
    S --> F["Corrija na mesma branch<br/>e faça push"]
    F --> A
```

No GitHub, o comentário aparece mais ou menos assim (com cores e ícones):

```text
[ícone] Hermes · ✅ CI aprovado
ACME · commit a1b2c3d · nível bronze · modo block

  💡 Tudo certo. O PR pode seguir para revisão e merge.

Gates
  Gate              Exigência   Resultado
  Conformidade      bloqueia    ✅ aprovado
  Segredos          bloqueia    ✅ aprovado
  Build e testes    bloqueia    ✅ aprovado

▶ 🧭 Plano: 1 de 4 target(s)                (clique para abrir)
▶ 🏷️ Versões que este código vai gerar      (clique para abrir)
─────────────────────────────────────────────
Hermes v0.40.0 · ACME · execução · documentação
```

O que cada parte diz:

- **Veredito** (a caixa logo no começo): verde, pode seguir; vermelho, quantos bloqueios
  impedem o merge. Quando há bloqueio, logo abaixo vem a tabela **⛔ Bloqueios**, com o
  **como corrigir** de cada um.
- **Gates:** as verificações (testes, segredos no código, segurança...).
- **Plano** (recolhido): quais serviços a sua mudança afeta. Mudou só o `docs/` da raiz do
  repositório? Nenhum serviço roda.
- **Versões** (recolhido): a versão prevista de cada serviço. É só informação, nunca reprova.
- **Rodapé:** o link **execução** leva ao log completo (o mesmo que o **Details** do check).

O mesmo conteúdo está no resumo do check (clique em **Details**). Os detalhes estão em
[como ler o comentário do Hermes](../guias/diagnosticar-hermes-ci.md#como-ler-o-comentario-do-hermes-no-seu-pr).

Desde a v0.40.0, cada gate também aparece como um check próprio na lista do PR (`hermes / Política`,
`hermes / Segredos`, `hermes / Build e testes`...). O que falhou fica com ❌, e a descrição do
`Hermes CI` já diz qual gate e qual regra, por exemplo `1 gate falhou: Segredos (SEC001)`.

Ficou vermelho? Comece por [Entendendo o vermelho do Hermes](../guias/entender-o-vermelho.md): ele
mostra onde clicar e como saber se o problema é do seu código, da infraestrutura ou só espera de
alguém. A lista completa de códigos está em
[Diagnosticar o Hermes CI vermelho](../guias/diagnosticar-hermes-ci.md).

!!! tip "Não precisa abrir outro PR"
    Para corrigir, faça um novo commit na mesma branch e dê push. O check roda de novo
    sozinho.

## 6. Faça o merge

Com o `Hermes CI` verde (e a revisão, se o seu time exige), clique em **Squash and merge**.

O repositório só aceita squash. Isso mantém a `main` com um commit por PR, fácil de ler. A
mensagem do commit já vem pronta: o título e a descrição do PR. Não precisa editar nada na tela
de merge.

## 7. Veja a sua mudança chegar em dev

A partir daqui você só observa. O Hermes:

1. **Constrói a imagem** do serviço que mudou. Se o conteúdo é igual a um build anterior, ele
   reaproveita a imagem pronta.
2. **Abre o PR** `hermes: promover dev (<sha7>) · etapa 2/5 · loja-api 1.4.0 → 1.5.0`. O
   `<sha7>` são os 7 primeiros caracteres do commit, por exemplo `a1b2c3d`. `etapa 2/5` diz que
   este é o segundo dos 5 PRs até produção (o primeiro é o seu). `1.4.0 → 1.5.0` é a versão que
   `dev` tem hoje e a que vai entrar. A descrição desse PR tem o cabeçalho do Hermes, um aviso
   dizendo se ele entra sozinho, o caminho, o ambiente, a origem, a tabela de imagens e o que
   acontece depois (veja o exemplo abaixo).
3. Esse PR também passa pelo `Hermes CI` e **entra sozinho** (auto-merge), porque `dev` é um
   ambiente automático.
4. Depois do merge, se `dev` tem `smoke: true` no `hermes.yml`, o Hermes faz o **smoke**:
   chama o endereço de saúde do serviço (por exemplo, `/health`) e confere se ele responde.
5. Smoke ok (ou desligado): abre o próximo PR,
   `hermes: promover homolog (<sha7>) · etapa 3/5 · ...`. Sua mudança está em `dev`.
6. **Atualiza o comentário Caminho até produção no seu PR.** Desde a v0.40.0, o seu PR (já
   mergeado) ganha um comentário que mostra onde a mudança está, por exemplo
   `código ✅ → dev ✅ → homolog ⏳ → candidata ○ → prod ○`, e o próximo passo, com o número do
   PR e quem precisa agir. Ele muda sozinho a cada etapa, até **Chegou a produção.** ✅. Veja
   [o comentário no ciclo](o-ciclo.md#o-comentario-caminho-ate-producao).

O PR de dev aparece mais ou menos assim:

```text
[ícone] Hermes · Promoção para dev
ACME · mesma imagem do build, sem reconstruir

  ℹ️ Auto-merge pedido. Entra sozinho quando o Hermes CI passar.

  Caminho (etapa 2/5): código ✅ → dev ⏳ → homolog ○ → candidata ○ → prod ○

  Ambiente   Origem       Commit
  dev        build novo   a1b2c3d

Imagens
  Target     Versão           Digest
  loja-api   1.4.0 → 1.5.0    e6209169297c

▶ Referências completas (imagem@digest)

O que acontece
  Quem aprova         ninguém: entra sozinho com o Hermes CI verde
  Depois do merge     dev passa a usar estes digests, o smoke roda e o
                      Hermes abre a próxima etapa (homolog)
  Para voltar atrás   rode o workflow hermes-rollback para dev (volta
                      ao digest anterior)
─────────────────────────────────────────────
Hermes v0.40.0 · ACME · execução · documentação · aberto automaticamente:
não edite os arquivos deste PR à mão
```

Onde olhar no GitHub:

| O que você quer ver | Onde |
|---|---|
| O build e a promoção rodando | Aba **Actions**, na execução do commit do seu merge |
| O PR de dev | Aba **Pull requests**, título começando com `hermes: promover dev` |
| Onde a sua mudança está agora | O comentário **Caminho até produção** no seu PR, ou `hermes ambientes` no terminal |
| Qual imagem está em dev | `infra/kubernetes/kustomize/loja-api/overlays/dev/hermes-origem.yaml` |
| Tudo junto, com histórico | O portal do Hermes da sua org: o endereço vem da plataforma (pergunte no canal do time de plataforma). Como ler: [Ler o portal](../guias/ler-portal.md) |

!!! warning "O PR de dev não entrou sozinho?"
    - **Hermes CI vermelho no PR de dev:** leia o comentário do Hermes, como no passo 5.
    - **Esperando revisão:** se a org exige aprovações em todo PR, o auto-merge também espera
      uma revisão. Peça para alguém do time aprovar.
    - **Verde e parado, sem pedir revisão:** o auto-merge está desligado no repositório
      (**Settings → General → Allow auto-merge**). É sinal de que o setup da org não foi aplicado
      neste repositório. Faça o merge manual e avise o time da plataforma para incluir o
      repositório em `governanca.repositorios` e rodar `hermes setup org --apply`.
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
