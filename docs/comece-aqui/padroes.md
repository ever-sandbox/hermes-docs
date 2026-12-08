# Os padrões da plataforma

O Hermes tem regras. Algumas parecem burocracia à primeira vista, mas cada uma existe para
resolver um problema real: um deploy que ninguém sabe de onde veio, uma versão escrita à mão
errada, uma senha que vazou no Git, alguém que aprovou o próprio código em produção.

Esta página junta **todos os padrões** num lugar só. Para cada um você vai ver:

- **O que é**, em poucas palavras;
- **Por que existe**, o problema que ele evita;
- **Exemplo** ✅ certo e ❌ errado;
- **Se eu não seguir**, o que acontece, qual regra (ID) aparece e como resolver.

!!! tip "Quem cobra cada padrão"
    Nem todo padrão é verificado por máquina. Em cada seção há uma linha **Quem cobra**:

    - **Hermes CI (bloqueia):** o check reprova e o merge fica travado.
    - **GitHub (ruleset):** o próprio GitHub não deixa fazer.
    - **Convenção:** ninguém bloqueia, mas algo deixa de funcionar direito (por exemplo, o
      escopo errado faz a versão subir no target errado). Siga mesmo assim.

Os IDs das regras (como `CFG011`) estão todos em [Regras (IDs)](../referencia/regras.md). As
palavras novas estão no [glossário](../referencia/glossario.md).

---

## 1. Mensagens de commit: Conventional Commits

**Quem cobra:** Hermes CI (desde a v0.21.0), no **título do PR**: título fora do padrão gera
o achado **`CMT001`**, que bloqueia o merge e não pode ser dispensado. O resto (escolher o tipo
certo, usar o ID do target no escopo) é convenção, mas a **versão do seu target sai dessa
mensagem**. Mensagem errada = versão errada.

!!! info "Só o título do PR é cobrado"
    No merge, o PR vira **um commit só** na `main` (squash). Desde a v0.23.0, a mensagem desse
    commit é o **título do PR** (primeira linha) seguido da **descrição do PR** (corpo). É daí
    que o Hermes tira a versão. Por isso o `CMT001` olha o título. As mensagens dos commits
    intermediários da sua branch não entram na `main` e não contam: `wip` ou `ajusta teste` não
    reprovam nada e não mudam a versão. Veja o cuidado com a descrição do PR
    [na seção 2](#o-titulo-do-pr-importa).

### O que é

O título do PR (e, por costume, cada commit) começa com um **tipo**, um **escopo** opcional
entre parênteses e uma descrição curta. O tipo fica em inglês, porque é o padrão do mercado. A
descrição você escreve em português.

```text
<tipo>(<escopo>): <descrição curta em português>

<corpo opcional: o porquê da mudança>

<rodapé opcional>
```

### Por que existe

O Hermes calcula sozinho a versão de cada target (por exemplo, `loja-api` 1.4.0 → 1.5.0) e
escreve as notas da versão. Para isso ele lê as mensagens dos commits da `main` (os títulos dos
PRs). Ninguém precisa lembrar de "subir a versão" à mão, e ninguém erra o número.

### Os tipos

| Tipo | Quando usar | Efeito na versão |
|---|---|---|
| `feat` | Funcionalidade nova para quem usa | sobe **MINOR** (1.4.0 → 1.5.0) |
| `fix` | Correção de defeito | sobe **PATCH** (1.4.0 → 1.4.1) |
| `refactor` | Mudou o código, não mudou o comportamento | **PATCH**, se mudou arquivo do target |
| `perf` | Melhoria de desempenho | **PATCH**, se mudou arquivo do target |
| `test` | Só testes | **PATCH**, se mudou arquivo do target |
| `docs` | Só documentação | nenhum, se mudou só a documentação do target |
| `build` | Build, dependências, Dockerfile | **PATCH**, se mudou arquivo do target |
| `ci` | Pipeline e workflows | **PATCH**, se mudou arquivo do target |
| `chore` | Tarefas de manutenção | **PATCH**, se mudou arquivo do target |
| `style` | Formatação, sem mudar lógica | **PATCH**, se mudou arquivo do target |
| `revert` | Desfaz um commit anterior | **PATCH**, se mudou arquivo do target |

!!! info "Mudou arquivo do target, a versão sobe (desde a v0.40.0)"
    **Uma versão é um conteúdo só.** Se um arquivo do target mudou, a versão sobe pelo menos
    PATCH, seja qual for o tipo. Um `chore(loja-api): atualiza a imagem base` muda a imagem, então
    gera a `1.4.1`. Só a documentação do target (`docs/`, `mkdocs.yml` e `catalog-info.yaml` no
    topo da pasta dele) fica de fora. Até a v0.38, esses tipos não subiam nada.

Qualquer tipo vira **MAJOR** (1.4.0 → 2.0.0) quando a mudança **quebra compatibilidade**. Há
duas formas de dizer isso:

- um `!` logo depois do tipo ou do escopo: `feat(loja-api)!: remove o endpoint /v1/saudacao`;
- um parágrafo `BREAKING CHANGE: ...` no corpo ou no rodapé (no PR, isso vai na **descrição**).

!!! warning "Quebra de compatibilidade é coisa séria"
    "Quebrar" significa que quem usa o seu serviço ou biblioteca vai precisar mudar algo do lado
    dele: um campo removido, uma rota que mudou, um formato novo de evento. Se você não sabe se
    quebra, pergunte no PR. É melhor discutir antes do que descobrir em produção.

### O escopo é o ID do target

No monorepo, o escopo diz **qual target** a mudança afeta. Use o
[ID do target](#3-estrutura-do-monorepo), não o nome da pasta.

```text
✅ feat(loja-api): desconto por cupom
✅ fix(catalogo-importador): ignora linhas vazias do arquivo
✅ feat(loja-api,web-portal): mostra o desconto no carrinho

❌ feat(backend): desconto por cupom           # "backend" não é target (CMT001 não pega)
❌ Ajustes no cupom                             # sem tipo: CMT001 bloqueia
❌ feat(catalogo/importador): ...               # use o ID: catalogo-importador
❌ FEAT - desconto                              # tipo em maiúsculas e sem ":": CMT001 bloqueia
❌ feat:desconto                                # falta o espaço depois de ":": CMT001 bloqueia
```

### Commit que mexe em vários targets

Quando um commit toca mais de um target, o Hermes decide **target por target**, nesta ordem:

1. Se existe o rodapé `Versao: <alvo>=<nivel>` para aquele target, ele vale. O nível é `major`,
   `minor`, `patch` ou `nenhuma`.
2. Se o escopo nomeia o target, vale o tipo do commit.
3. Se não há escopo (ou o escopo não é um target, como `fix(deps)`), o tipo vale para todos.
4. Um target tocado, mas fora dos escopos, ganha `patch`.

Desde a v0.40.0, um target cujo arquivo mudou sobe **pelo menos `patch`**, mesmo com
`Versao: <alvo>=nenhuma`. O rodapé serve para pedir **mais** que isso.

Exemplo: você criou o cupom na `loja-api` e, para isso, acrescentou uma função nova na
biblioteca `loja-core`. O título do PR e a última linha da descrição do PR ficam assim:

```text
feat(loja-api): desconto por cupom          ← título do PR

Cupom de desconto no carrinho.              ← descrição do PR
                                              (vira o corpo do commit)
Versao: loja-core=minor
```

Resultado: `loja-api` sobe MINOR e `loja-core` também sobe MINOR. Sem o rodapé, `loja-core`
subiria `patch` pela regra 4.

!!! note "`Versao:` ou `Versão:`"
    Desde a v0.21.0, o rodapé vale com ou sem acento: `Versao:` e `Versão:` funcionam igual.
    Antes disso, só `Versao:` (sem acento) era reconhecido.

!!! warning "O rodapé vai na descrição do PR"
    O rodapé vale na mensagem do commit da `main`, ou seja, no commit do squash, e desde a
    v0.23.0 o corpo desse commit **é a descrição do PR**. Escreva `Versao:` (e
    `BREAKING CHANGE:`, se for o caso) na descrição do PR, que todo mundo revisa. Num commit da
    branch, ele **não chega** à `main` e não vale.

```mermaid
flowchart LR
    T["Título do PR<br/>feat(loja-api): cupom"] --> SQ["Commit do squash<br/>na main"]
    D["Descrição do PR<br/>Versao: loja-core=minor"] --> SQ
    B["Commits da branch<br/>wip, ajusta teste"] -. "não entram" .-> X["descartados"]
    SQ --> H["Hermes calcula<br/>a versão"]
```

### Do commit até a versão

```mermaid
flowchart LR
    C["Commit na main<br/>feat(loja-api): cupom"] --> T{"Muda arquivo do target?<br/>fora a documentação"}
    T -- "não" --> N["Versão do target<br/>não muda"]
    T -- "sim" --> R{"Rodapé Versao:<br/>para o target?"}
    R -- "sim" --> L["Usa o nível<br/>do rodapé"]
    R -- "não" --> K{"Tipo do commit"}
    K -- "feat" --> MI["MINOR<br/>1.4.0 para 1.5.0"]
    K -- "fix" --> PA["PATCH<br/>1.4.0 para 1.4.1"]
    K -- "! ou BREAKING CHANGE" --> MA["MAJOR<br/>1.4.0 para 2.0.0"]
    K -- "chore, build, ci..." --> PA
    L --> V["Maior nível entre os commits<br/>desde a última versão"]
    MI --> V
    PA --> V
    MA --> V
    V --> P["Produção: tag loja-api/v1.5.0<br/>e notas da versão"]
```

Alguns detalhes que ajudam a entender o número:

- A versão parte da **última versão que foi para produção** daquele target (a tag
  `<alvo>/vX.Y.Z`). Vários `feat` desde então sobem MINOR **uma vez só**: vale o maior nível.
- Target sem nenhuma versão ainda começa em `0.1.0`.
- No PR, o Hermes mostra a **versão prevista** no resumo. Ela só informa, nunca reprova (quem
  reprova é o `CMT001`, quando o título está fora do padrão).
- O CHANGELOG são as notas do GitHub Release, montadas a partir das mensagens. Não existe
  arquivo `CHANGELOG.md` para editar.

### Se eu não seguir

O formato do título o Hermes confere. O conteúdo (tipo e escopo certos), não: aí é com você e
com quem revisa.

| Você escreveu (no título do PR) | O que acontece | Como resolver |
|---|---|---|
| `Ajustes no cupom` | **`CMT001`** bloqueia o merge | **Edite o título do PR** no GitHub. O check roda de novo sozinho, sem push |
| `feat(backend): ...` | Passa no `CMT001`, mas o escopo não é target, então o `feat` vale para **todos** os targets tocados | Use o ID do target no escopo |
| `fix: ...` para uma novidade | Passa no `CMT001`, mas sobe PATCH em vez de MINOR | Escolha o tipo certo antes do merge |
| Quebra sem `!` | Sobe MINOR em vez de MAJOR; quem usa é pego de surpresa | Use `!` ou `BREAKING CHANGE:` |

Mais detalhes em [SemVer por target](../explicacao/semver-por-target.md).

---

## 2. Branches e pull requests

**Quem cobra:** GitHub (ruleset `hermes-main` e configuração de merge) para PR obrigatório,
só squash, histórico linear e o check `Hermes CI`. Hermes CI para o título do PR (`CMT001`) e,
desde a v0.41.0, para as garantias trunk-based: branch curta (`TBD001`), PR pequeno (`TBD002`) e
`main` vermelha (`TBD003`). As três começam só **avisando**; a org decide quando passam a
bloquear. O nome da branch é convenção. Veja [as quatro promessas](#as-quatro-promessas-e-quem-cobra-cada-uma).

### O que é

O Hermes usa **trunk-based development**: só existe uma branch de vida longa, a `main`. Todo
trabalho nasce numa branch curta a partir da `main` atualizada, vira um PR pequeno e volta para
a `main` com **squash** (todos os commits do PR viram um só).

```mermaid
flowchart LR
    M1["main atualizada"] --> B["branch curta<br/>feat/cupom-desconto"]
    B --> PR["PR pequeno<br/>título no padrão"]
    PR --> CI{"Hermes CI<br/>verde?"}
    CI -- "não" --> B
    CI -- "sim" --> REV["Revisão de outra pessoa"]
    REV --> SQ["Squash: 1 commit<br/>na main"]
    SQ --> M2["main"]
```

### Por que existe

- **Branch curta, PR pequeno:** quanto menos tempo longe da `main`, menos conflito e mais fácil
  revisar. Um PR de 2.000 linhas ninguém revisa de verdade.
- **Squash e histórico linear:** a `main` fica uma linha reta, um commit por PR. Isso deixa a
  versão por target confiável e torna simples achar e desfazer uma mudança.
- **Só a `main` vive muito:** ambientes não são branches. Dev, homolog e prod são arquivos na
  `main` (veja a seção 7). Não existe branch `develop` nem `homolog`. A única
  exceção, desligada por padrão, é a [linha de manutenção](../guias/linha-de-manutencao.md)
  `release/X.Y`, que só recebe correções.

### As quatro promessas e quem cobra cada uma

Trunk-based é um acordo do time. Até a v0.40.0, só parte dele era conferida por máquina. Desde a
v0.41.0, cada promessa tem quem cobre e um número:

| Promessa | O que quer dizer | Quem cobra | Padrão |
|---|---|---|---|
| **Branch curta** | A branch volta para a `main` em poucos dias | **`TBD001`**: conta os dias desde o commit mais antigo do PR (a data de autoria, que o rebase não muda) | mais de **3 dias** avisa |
| **PR pequeno** | Dá para revisar de verdade | **`TBD002`**: soma as linhas acrescentadas e removidas, sem binários, lockfiles (inclusive o do NuGet) e `**/generated/**` | mais de **400 linhas** avisa |
| **`main` sempre liberável** | Qualquer commit da `main` pode ir para produção | O check **`Hermes CI`** obrigatório (nada entra vermelho), **squash e histórico linear** (cada PR é um commit, fácil de desfazer), **`CMT001`** (o título vira a versão) e, desde a v0.41.0, **`TBD003`**: com a `main` vermelha, só entra PR `fix:` ou `revert:` | `TBD003` avisa |
| **Integrar todo dia** | O trabalho de cada um chega na `main` pelo menos uma vez por dia | Ninguém bloqueia sozinho: o `TBD001` pega quem ficou muitos dias fora, e as [métricas](../guias/metricas.md) mostram a idade das branches e o tamanho dos PRs do time | — |

```mermaid
flowchart LR
    A["Semana 1 a 4<br/>TBD em warn<br/>⚠ no comentário do PR"] --> B["Relatório de 30 dias<br/>hermes metricas<br/>'teriam bloqueado'"]
    B --> C{"Poucos PRs<br/>teriam sido barrados?"}
    C -- "sim" --> D["A org liga<br/>trunk.modo: block"]
    C -- "não" --> E["Ajusta limites ou<br/>ajuda os times primeiro"]
    E --> B
```

- **Primeiro aviso, depois bloqueio.** Em `warn`, o achado aparece como ⚠ no comentário do PR,
  com a frase "aviso: ainda não reprova", e o `Hermes CI` fica verde. A org passa para `block`
  quando decidir, no `hermes-org.yml` (veja [`trunk`](../referencia/hermes-org-yml.md#trunk)).
  O critério sugerido é o relatório "teriam bloqueado" das [métricas](../guias/metricas.md).
- **Onde vale.** Só em PR para a `main` (a branch padrão). Um PR empilhado sobre outra branch é
  avaliado quando chega à `main`; PRs para uma linha `release/*` ficam de fora. Também ficam de
  fora os PRs do próprio Hermes (`hermes/*`). Um PR `hotfix/*` fica de fora só do `TBD001`.
- **Planejado e grande de propósito?** Uma migração grande, por exemplo. Peça um waiver
  `branch-longa`, `pr-grande` ou `main-vermelha` (veja [Pedir um waiver](../guias/waivers.md#garantias-trunk-based)).
- **Trabalho que ainda não está pronto** vai para a `main` escondido atrás de uma
  [feature flag](../guias/feature-flags.md). É isso que deixa integrar todo dia sem mostrar nada
  pela metade para o usuário.

O que cada aviso diz e como resolver está em
[Entendendo o vermelho do Hermes](../guias/entender-o-vermelho.md#avisos-trunk-based-tbd001-tbd002-e-tbd003).

### Nome da branch

Use `<tipo>/<descricao-curta>`, com o mesmo tipo do commit, em minúsculas e com hífens.

```text
✅ feat/cupom-desconto
✅ fix/importador-linhas-vazias
✅ docs/readme-loja-api

❌ minha-branch
❌ develop                    # não existem branches de vida longa além da main
❌ hermes/promover-dev-123    # prefixo hermes/ é reservado para o robô
```

!!! warning "Não use o prefixo `hermes/`"
    As branches `hermes/promover-...`, `hermes/candidata-...` e `hermes/rollback-...` são criadas
    pelo próprio Hermes. Ele fecha PRs antigos com esses prefixos quando abre um novo, junto com a
    branch deles. Desde a v0.36.0, também apaga as branches `hermes/promover-...` e
    `hermes/candidata-...` que sobraram de PRs já fechados. Uma branch sua com esse nome pode ser
    fechada ou apagada sem aviso.

### O título do PR importa

No squash, o **título do PR vira a mensagem do commit na `main`**, com o número do PR no fim
(por exemplo, `feat(loja-api): desconto por cupom (#42)`). É dessa mensagem que sai a versão.
Por isso o título segue o padrão da seção 1, e o `Hermes CI` cobra isso com o **`CMT001`**.

```text
✅ feat(loja-api): desconto por cupom
✅ fix(catalogo-importador)!: muda o formato do arquivo
❌ Cupom (WIP)                       # CMT001
❌ [LOJA-123] desconto por cupom     # CMT001: o título começa pelo tipo
```

- **Errou o título?** Edite no próprio PR. O caller escuta a edição do PR
  (`pull_request: edited`), então o `Hermes CI` roda de novo sozinho.
- **PRs do Hermes ficam de fora.** Os PRs de branches `hermes/` (promoção, candidata,
  rollback) têm título próprio, como `hermes: promover dev (a1b2c3d)`, e o `CMT001` não os
  confere.
- **Os commits da branch não são cobrados.** Pode commitar `wip` à vontade.

!!! warning "A descrição do PR é o corpo do commit"
    Desde a v0.23.0, o `hermes setup org` configura o squash com o **título** e a **descrição**
    do PR (`PR_TITLE` e `PR_BODY`). A lista dos commits da branch não entra mais na mensagem, e
    você não precisa mexer em nada na tela de merge: o que está na descrição do PR é o que vai
    para a `main`. Por isso, escreva na descrição só o que deve valer:

    - os rodapés `Versao: <alvo>=<nivel>` e `BREAKING CHANGE: ...` vão ali;
    - o Hermes ainda lê linhas no formato `* feat: ...` no corpo como se fossem commits. Uma
      linha `* feat: ...` colada na descrição sobe MINOR mesmo com o título `fix: ...`. Use
      outro formato para listar o que mudou (por exemplo, sem o tipo na frente).

Na descrição do PR, conte: o objetivo, os targets afetados, o risco, os testes que você rodou e,
se for o caso, como desfazer. Ela vira o corpo do commit na `main`, então vale caprichar.

Depois de cada execução do CI, o Hermes deixa (e atualiza) **um comentário** no seu PR com o
resultado: se pode fazer o merge, o que bloqueia e como corrigir, e a versão que cada target vai
ganhar. Veja [como ler o comentário](../guias/diagnosticar-hermes-ci.md#como-ler-o-comentario-do-hermes-no-seu-pr).

### Se eu não seguir

| Situação | O que acontece | Como resolver |
|---|---|---|
| `git push` direto na `main` | O GitHub recusa: o ruleset exige PR | Crie uma branch e abra um PR |
| Merge commit ou force push na `main` | O GitHub recusa: o `hermes setup org` deixa só o squash ligado, e o ruleset exige histórico linear e proíbe reescrever a `main` | Use squash |
| Título fora do padrão | **`CMT001`** deixa o `Hermes CI` vermelho | Edite o título do PR; o check roda de novo sozinho |
| Branch com mais de 3 dias | **`TBD001`**: aviso ⚠ (vermelho só se a org ligou `block`) | Integre em pedaços menores; o que não está pronto vai atrás de uma [feature flag](../guias/feature-flags.md) |
| PR com mais de 400 linhas | **`TBD002`**: aviso ⚠ (vermelho só em `block`) | Divida o PR: refatoração antes, comportamento depois |
| PR comum aberto com a `main` vermelha | **`TBD003`**: aviso ⚠ (vermelho só em `block`) | Primeiro a `main` volta ao verde com um PR `fix:` ou `revert:`; depois atualize a sua branch |

---

## 3. Estrutura do monorepo

**Quem cobra:** o Hermes descobre os targets pelos arquivos, e o `Hermes CI` bloqueia quando
falta peça obrigatória (`CFG012`). O resto da estrutura é convenção do padrão de monorepo.

### O que é

Um **monorepo** guarda vários serviços, sites e bibliotecas de um produto no mesmo repositório.
Cada pedaço que pode ser construído, testado ou implantado sozinho é um **target**. Você não
lista os targets em lugar nenhum: o Hermes **descobre** cada um pelo arquivo da stack.

| Stack | Arquivo que cria o target |
|---|---|
| .NET | `*.sln` (ou `*.csproj`, se não houver `.sln`) |
| Java | `pom.xml`, `build.gradle` ou `build.gradle.kts` |
| Angular | `angular.json` |

### Por que existe

- **Tudo junto, mas separado:** código, testes, contratos, infraestrutura e documentação de um
  serviço ficam perto. Quem chega (inclusive uma IA) entende o produto inteiro.
- **Um ID para tudo:** o mesmo nome identifica o target na pasta, na imagem, no Kubernetes, nos
  checks, nas tags e no catálogo. Sem tabela de "de-para".
- **Só constrói o que mudou:** como o Hermes sabe onde cada target mora, um PR que mexe só na
  `loja-api` não reconstrói o `web-portal`.

### Onde fica cada coisa

```text
demo-loja/
├── hermes.yml                         # o contrato com o Hermes (seção 4)
├── .hermes/waivers.yml                # exceções (seção 6)
├── apps/
│   ├── backend/
│   │   ├── loja-api/                  # target direto        → ID loja-api
│   │   └── catalogo/                  # bounded context (só agrupa)
│   │       ├── api/                   # subtarget            → ID catalogo-api
│   │       └── importador/            # subtarget            → ID catalogo-importador
│   └── frontend/
│       └── web-portal/                # target direto        → ID web-portal
├── shared/
│   └── libraries/
│       └── loja-core/                 # biblioteca           → ID loja-core
├── infra/
│   ├── kubernetes/kustomize/<target>/
│   │   ├── base/                      # o que é igual em todo ambiente
│   │   └── overlays/<ambiente>/       # dev, homolog, prod: o digest de cada um
│   ├── releases/                      # candidatas e aceites (o Hermes escreve)
│   └── database/liquibase/<banco>/    # migrations
├── observability/                     # dashboards, alertas, SLOs, runbooks
└── docs/adr/                          # decisões de arquitetura do produto
```

E dentro de cada target:

```text
apps/backend/loja-api/
├── loja-api.sln            # o arquivo da stack: é ele que faz disto um target
├── Dockerfile              # se existe, o target publica imagem e pode ir para um ambiente
├── src/
├── tests/                  # unit, integration, contract
├── api/v1/openapi.yaml     # contrato HTTP
├── catalog-info.yaml       # cadastro do serviço no catálogo (Backstage)
├── mkdocs.yml + docs/      # documentação do serviço (TechDocs)
└── README.md               # como rodar, testar e diagnosticar
```

### Como nasce o ID

| Onde está | ID | Exemplo |
|---|---|---|
| `apps/<categoria>/<target>/` | `<target>` | `apps/backend/loja-api/` → `loja-api` |
| `apps/<categoria>/<bc>/<sub>/` | `<bc>-<sub>` | `apps/backend/catalogo/api/` → `catalogo-api` |
| `shared/libraries/<lib>/` | `<lib>` | `shared/libraries/loja-core/` → `loja-core` |
| raiz do repositório | `root` | repositório com um só serviço |
| outro caminho | caminho com `-` | `servicos/legado/` → `servicos-legado` |

O ID se espalha por tudo:

```mermaid
flowchart LR
    ID["ID do target<br/>loja-api"] --> D["Pasta<br/>apps/backend/loja-api/"]
    ID --> I["Imagem<br/>ghcr.io/acme/loja-api"]
    ID --> K["Kubernetes<br/>infra/kubernetes/kustomize/loja-api/"]
    ID --> C["Escopo do commit<br/>feat(loja-api)"]
    ID --> T["Tag Git<br/>loja-api/v1.5.0"]
    ID --> S["Smoke<br/>alvos.smoke.loja-api"]
```

Regras práticas:

- Nomes em minúsculas, com hífen (`kebab-case`), sem acento e sem nome de ambiente
  (`loja-api`, nunca `loja-api-prod`).
- **IDs são únicos** no repositório. Duas pastas que gerariam o mesmo ID são erro explícito: o
  plano não roda até você renomear uma delas.
- Uma pasta só tem **uma stack**. `pom.xml` e `angular.json` na mesma pasta é erro.
- A **imagem** de um target é sempre `<registry>/<ID>`, por exemplo `ghcr.io/acme/loja-api`. O
  `registry` vem da configuração da org, não do repositório.
- Mudar só a configuração do repositório (`infra/`, `.github/`, `hermes.yml`) ou a
  documentação de fora dos targets (`docs/` da raiz, `observability/`) **não gera imagem nova**.
- Desde a v0.23.0, a **documentação no topo da pasta de qualquer target** (`docs/`, `mkdocs.yml`
  e `catalog-info.yaml`) também fica fora do
  [hash de conteúdo](../explicacao/cache-por-conteudo.md): mudar só esses arquivos pode testar o
  target de novo, mas a imagem vem do cache e a versão **não sobe**. O resto da pasta do target,
  inclusive o `README.md` e um `docs/` dentro de `src/`, continua contando: mudar um desses
  arquivos gera uma imagem nova e, desde a v0.40.0, sobe a versão pelo menos PATCH, mesmo num
  commit `docs`.

### Se eu não seguir

| Situação | O que acontece | Como resolver |
|---|---|---|
| Target com `Dockerfile` e sem `infra/kubernetes/kustomize/<ID>/base/kustomization.yaml` | **`CFG012`** bloqueia: a promoção geraria um overlay que não funciona | Crie a `base/` do Kustomize do target. Veja [adicionar um target](../guias/adicionar-target.md) |
| Dois targets com o mesmo ID | O plano falha com "ID de target duplicado" | Renomeie um dos diretórios |
| Biblioteca sem `Dockerfile` | Nada de errado: ela é testada, mas não vira imagem | — |
| `catalog-info.yaml`, `observability/`, `docs/adr/` ausentes | Nada bloqueia hoje | Siga o padrão: são o que permite operar e entender o serviço |

---

## 4. O `hermes.yml`

**Quem cobra:** Hermes CI. Arquivo inválido ou ausente bloqueia (`CFG001`, `CFG002`).

### O que é

É o **contrato** entre o seu repositório e o Hermes. Fica na raiz e diz três coisas: quais
ambientes existem e em que ordem, quão rígida é a segurança e qual versão do Hermes usar. A
referência completa está em [hermes.yml v2](../referencia/hermes-yml.md).

```yaml
version: 2
produto: loja

ciclo:
  ambientes:
    - nome: dev
      automatico: true        # promove sozinho, sem aprovação
      smoke: true
    - nome: homolog
      promove_de: dev
      smoke: true
    - nome: prod
      promove_de: homolog
      producao: true          # exige candidata aceita e aprovação de outra pessoa
      aprovadores: [acme*leads]
      aceite: [acme*qa]

seguranca:
  nivel: silver               # wood | bronze | silver | gold
  modo: block                 # observe | warn | block

alvos:
  smoke:
    loja-api: {porta: 8080, caminho: /health, contem: ok}

engine:
  ref: hermes/v0.41.0         # sempre uma versão fixa
```

### O que você pode e o que não pode mudar

| Pode mudar (num PR normal, revisado) | Não pode |
|---|---|
| Adicionar ambiente, ligar `smoke`, congelar um ambiente (`entrega.pausar`) | **Baixar** `seguranca.nivel` ou `seguranca.modo` (`GOV009`) |
| Configurar o smoke de um target (`alvos.smoke`) | Ficar abaixo do piso da org (`POL001`) |
| Desligar testes de um target legado (`alvos.overrides[].testes: false`) | Usar versão móvel do engine (`main`, `latest`): só `hermes/vX.Y.Z` |
| **Subir** o nível ou o modo de segurança | Chaves que não existem no contrato (`CFG001`) |
| Trocar `aprovadores` e `aceite` | Listar targets à mão (eles são descobertos) |

### A governança vem da branch base

Esta é a regra mais importante do arquivo, e a que mais confunde no começo:

> **Num PR, o Hermes lê o `hermes.yml` (e o `waivers.yml`) da branch de destino, não do seu PR.**

### Por que existe

Se o CI lesse a configuração do próprio PR, qualquer PR poderia se dar passe livre: baixar o
nível de segurança, desligar um check ou criar uma exceção para si mesmo, **e ser avaliado pelas
regras que acabou de afrouxar**. É como o aluno que corrige a própria prova.

```mermaid
sequenceDiagram
    participant Dev as Você
    participant PR as Seu PR
    participant Base as main (base)
    participant CI as Hermes CI
    Dev->>PR: muda hermes.yml (nivel silver para wood) e código
    PR->>CI: abre o PR
    CI->>Base: lê hermes.yml da main
    Base-->>CI: nivel silver
    CI->>PR: compara com o hermes.yml do PR
    CI-->>Dev: GOV009 - afrouxou a segurança, vale silver
```

Consequências práticas:

- **Mudança no `hermes.yml` só vale depois do merge.** Um PR que adiciona o ambiente `qa` ainda é
  avaliado com a lista antiga.
- Quer mudar a política? Faça um **PR só com essa mudança**, faça o merge, e depois abra o PR do
  código.
- Exceção: o primeiro PR que **cria** o `hermes.yml` num repositório usa o do próprio PR, porque a
  base ainda não tem um (aviso `GOV001`).

Mais em [governança lida da base](../explicacao/governanca-da-base.md).

### Congelar um ambiente

Às vezes o time precisa que um ambiente **pare de receber mudanças** por um tempo: uma semana
de testes em homolog, uma data crítica em produção. Para isso, liste o ambiente em
`ciclo.entrega.pausar` do `hermes.yml`, num PR só com essa mudança:

```yaml
ciclo:
  entrega:
    pausar: [prod]
```

Depois do merge, o ambiente fica **congelado**:

- o Hermes não abre promoção, candidata nem PR de produção para ele;
- desde a v0.23.0, um PR que já estava aberto e muda o ambiente (overlay, candidata ou aceite)
  também é barrado pelo **`ENV001`** no próximo CI do PR;
- a exceção é o **rollback** do Hermes: o PR `hermes: rollback ...` (branch
  `hermes/rollback-...`) passa, porque devolver uma versão que já rodou é a correção de
  emergência que se quer justamente num ambiente congelado.

```mermaid
flowchart TD
    PR["PR muda overlay, candidata<br/>ou aceite de prod"] --> Q{"prod está em pausar<br/>no hermes.yml da main?"}
    Q -- "não" --> OK["segue as regras normais"]
    Q -- "sim" --> RB{"PR de rollback<br/>do Hermes?"}
    RB -- "sim" --> OK
    RB -- "não" --> B["ENV001 bloqueia"]
```

Para descongelar, tire o ambiente de `pausar` num PR próprio e faça o merge. Como a governança
vem da base, descongelar dentro do PR bloqueado não adianta.

### Se eu não seguir

| Regra | Quando | Como resolver |
|---|---|---|
| `CFG001` | Campo errado, tipo errado ou chave desconhecida | Rode `hermes validate` localmente e corrija |
| `CFG002` | Não existe `hermes.yml` | Gere com `hermes init` |
| `GOV009` | O PR baixa nível ou modo em relação à base | Desfaça. Baixar segurança exige conversa com a plataforma, num PR separado |
| `POL001` | Nível ou modo abaixo do mínimo da org | Use o mínimo da org ou mais rígido |
| `ENV001` | O PR muda um ambiente congelado em `ciclo.entrega.pausar` da base | Espere o descongelamento ou descongele num PR próprio; depois atualize a branch do PR |

---

## 5. Gates, níveis e modos

**Quem cobra:** Hermes CI.

### O que é

Um **gate** é uma verificação automática, como um portão que o código precisa atravessar. Cada
gate tem um nome que diz **o que** verifica, não **qual ferramenta** usa (a ferramenta pode
mudar; o nome fica).

| Gate | Em português simples |
|---|---|
| `compliance` | O repositório segue as regras do Hermes? (contratos, aprovações, overlays) |
| `secrets` | Tem senha, token ou chave no código? |
| `test` | O código compila e os testes passam? |
| `sast` | Tem padrão de código inseguro? (análise estática) |
| `vulnerability` | Alguma dependência tem falha grave conhecida que já tem correção? |
| `sca` | Alguma dependência tem licença proibida? |
| `sbom` | Foi gerada a "lista de ingredientes" das dependências? |
| `signature` | A imagem foi assinada pelo Hermes e a assinatura confere? |
| `dast` | Testes de segurança com a aplicação rodando (ainda não executado nesta versão) |

### Níveis: wood, bronze, silver, gold

O **nível** diz quais gates rodam e quais podem travar o merge. Pense numa academia de artes
marciais: cada faixa exige tudo da anterior e mais um pouco.

| Gate | wood | bronze | silver | gold |
|---|---|---|---|---|
| `compliance` | trava | trava | trava | trava |
| `secrets` | trava | trava | trava | trava |
| `sast` | – | trava | trava | trava |
| `test` | – | trava | trava | trava |
| `vulnerability` | – | – | trava | trava |
| `signature` | – | – | trava | trava |
| `sca` | – | só informa | trava | trava |
| `sbom` | – | só informa | só informa | trava |
| `dast` | – | – | só informa | trava |

`–` quer dizer que o gate não roda.

### Modos: observe, warn, block

Ligar todos os gates de uma vez num projeto antigo deixaria tudo vermelho no primeiro dia. O
**modo** permite adotar aos poucos. Ele muda o que acontece quando um gate que **travaria**
falha:

| Modo | Analogia | O que acontece com a falha |
|---|---|---|
| `observe` | Câmera de segurança: grava, não para ninguém | Fica registrada como informação no relatório |
| `warn` | Placa de "atenção": todo mundo vê | Aparece como aviso no resumo do PR, sem travar |
| `block` | Cancela fechada | Trava o merge até corrigir |

```mermaid
flowchart TD
    F["Um gate falhou"] --> A{"É compliance<br/>ou secrets?"}
    A -- "sim" --> X["Trava o merge<br/>em qualquer modo"]
    A -- "não" --> N{"O nível marca<br/>esse gate como trava?"}
    N -- "não, só informa" --> I["Vira informação"]
    N -- "sim" --> M{"Modo do repositório"}
    M -- "block" --> X
    M -- "warn" --> W["Aviso no PR,<br/>não trava"]
    M -- "observe" --> I
```

!!! danger "`secrets` e `compliance` travam sempre"
    Não importa o nível nem o modo. Uma senha no Git é um vazamento no momento do push, e não dá
    para "observar" isso. E as regras de `compliance` são as que garantem que ninguém pule a
    aprovação de produção ou use imagem sem digest.

### O piso da org: "só endurece"

A org define um **mínimo** de nível e de modo (o piso). O repositório pode pedir **mais** rigor,
nunca menos. Se pedir menos, o Hermes aplica o piso mesmo assim e mostra `POL001`, que não pode
ser dispensado.

```text
✅ org exige bronze/observe, repo pede silver/block  → vale silver/block
❌ org exige bronze/observe, repo pede wood          → vale bronze, e aparece POL001
```

### Se eu não seguir

| Regra | Gate | O que fazer |
|---|---|---|
| `SEC001` | `secrets` | **Remova o segredo e troque-o (revogue)**. Depois que foi para o Git, considere vazado, mesmo que você apague o commit |
| `TST001` | `test` | Rode `make test` localmente e corrija |
| `SAS001` | `sast` | Corrija o trecho apontado; se for falso positivo, discuta um waiver |
| `VUL001` | `vulnerability` | Atualize a dependência para a versão corrigida |
| `SCA001` | `sca` | Troque a dependência ou fale com quem cuida de licenças |
| `SBM001` | `sbom` | Veja o log do gate; normalmente é problema de build |

Referência completa: [níveis e gates](../referencia/niveis-e-gates.md).

---

## 6. Waivers: exceções com prazo

**Quem cobra:** Hermes CI (`WAI001` a `WAI004`, `GOV008`).

### O que é

Um **waiver** é uma exceção escrita: "sabemos que o gate `sast` reclama do target legado, e
aceitamos isso até tal data, sob responsabilidade de tal time". Fica em `.hermes/waivers.yml`.

```yaml
version: 1
waivers:
  - regra: sast                          # nome do gate
    alvo: apps/legado/legado-api         # caminho do target; sem alvo = repositório inteiro
    dono: acme*pagamentos
    justificativa: Código legado em reescrita; achados triados no ticket LOJA-123.
    criado: 2026-11-28
    expira: 2027-02-15
```

### Por que existe

Às vezes um problema não pode ser corrigido hoje: um código legado que vai ser reescrito, um
falso positivo de ferramenta. Sem waiver, o time desligaria o gate inteiro. Com waiver, a
exceção é **pequena** (um gate, um target), **tem dono**, **tem prazo** e **fica visível**: o
achado continua no relatório, marcado como "dispensado por waiver de X até Y".

### Quando pedir

- ✅ Falso positivo confirmado de `sast`.
- ✅ Dependência vulnerável (HIGH) sem versão compatível ainda, com plano de troca.
- ✅ Target legado sem testes enquanto é reescrito.
- ❌ "Para o PR passar logo."
- ❌ Para um segredo no código.

### As regras do waiver

- **PR próprio.** O waiver entra num PR que só mexe no `waivers.yml`, revisado, **antes** do
  código. Como a governança vem da base, um waiver criado no mesmo PR do código não valeria de
  qualquer jeito, e o Hermes ainda acusa `GOV008`.
- **Validade máxima.** `expira - criado` não pode passar do limite da org (90 dias por padrão).
  Acima disso: `WAI002`.
- **Venceu, parou de valer.** Waiver expirado não dispensa nada e gera o aviso `WAI001`. Corrija
  o problema ou renove num PR próprio.
- **O que nunca pode ser dispensado:**
    - `secrets` (segredo no código) e vulnerabilidades **CRITICAL**: são a lista
      `nunca_dispensaveis` da org (`secrets`, `critical-vuln`). Um waiver de `secrets` gera
      `WAI003`.
    - Regras de configuração, política, governança e produção (`CFG`, `POL`, `CMT`, `GOV`,
      `WAI`, `ACE`, `REL`, `PRD`).
    - Assinatura de imagem (`SIG001`, `SIG002`): nenhum waiver dispensa os achados do gate
      `signature`.

  Hoje, só os achados dos gates `test`, `sast`, `vulnerability` (HIGH), `sca` e `sbom` podem ser
  dispensados.

Passo a passo em [pedir um waiver](../guias/waivers.md); campos em
[.hermes/waivers.yml](../referencia/waivers-yml.md).

---

## 7. Imagens: só por digest, construídas uma vez

**Quem cobra:** Hermes CI (`CFG011`, `CFG010`, `SIG002`).

### O que é

- Cada imagem é construída **uma única vez**, no merge na `main`.
- Cada ambiente aponta para a imagem pelo **digest** (`sha256:...`), nunca por uma tag como
  `latest` ou `1.5.0`.
- A **mesma** imagem, com o mesmo digest, passa por dev, homolog e prod.

Uma tag é como um apelido: `latest` hoje pode ser outra imagem amanhã. O digest é a **impressão
digital** da imagem: se um único byte muda, o digest muda.

```mermaid
flowchart LR
    M["Merge na main"] --> B["Build único<br/>ghcr.io/acme/loja-api"]
    B --> D["digest sha256:8ca4..."]
    D --> DEV["dev"]
    DEV -- "PR de promoção" --> HML["homolog"]
    HML -- "candidata + aceite" --> PRD["prod"]
```

### Por que existe

- **O que roda em produção é exatamente o que foi testado.** Reconstruir para cada ambiente
  pode puxar outra versão de dependência; com tag, alguém pode apontar a tag para outra imagem.
- **Rastreabilidade.** Ao lado de cada overlay, o arquivo `hermes-origem.yaml` diz de qual
  commit, de qual execução e de qual versão aquele digest veio.
- **Rollback confiável.** Voltar é só apontar de novo para um digest anterior, que continua
  existindo, idêntico.

Os ambientes moram em `infra/kubernetes/kustomize/<ID>/overlays/<ambiente>/kustomization.yaml`:

```yaml
# ✅ certo: só digest (o Hermes escreve isso na promoção)
images:
  - name: ghcr.io/acme/loja-api
    digest: sha256:8ca45d656acdec84fc078ec06b9699aff3eedf22bb831671b521ee493d52bd91
```

```yaml
# ❌ errado: tag
images:
  - name: ghcr.io/acme/loja-api
    newTag: latest
```

!!! note "E as tags `v1.5.0-rc.3`, `v1.5.0`?"
    Elas existem, mas são só **rótulos para pessoas**, gravados no mesmo digest. O deploy nunca
    usa tag. Veja [tags de imagem e Git](../referencia/tags.md).

### Se eu não seguir

| Regra | Quando | Como resolver |
|---|---|---|
| `CFG011` | Imagem de overlay sem `digest: sha256:...` ou com tag | Não edite o digest à mão: deixe a promoção do Hermes escrever |
| `CFG010` | O overlay alterado não renderiza ou não é Kubernetes válido | Rode `kustomize build` no overlay e corrija |
| `SIG002` | Digest colado num overlay que não foi assinado pelo Hermes para este repositório (silver e gold) | Promova a partir de um build do Hermes; imagem de fora não entra |

---

## 8. Produção: candidata, aceite e aprovação de outra pessoa

**Quem cobra:** Hermes CI (`ACE001`, `PRD001`, `REL001`, `REL002`).

### O que é

Ninguém "faz deploy em produção". O caminho é sempre este:

```mermaid
flowchart TD
    H["Promoção entra em homolog<br/>e o smoke passa"] --> C["Hermes abre o PR da candidata N<br/>infra/releases/candidata-N.yaml"]
    C --> A{"Aceite (UAT) de quem<br/>está em aceite?<br/>o autor não conta"}
    A -- "não" --> AB["ACE001 trava"]
    A -- "sim, merge" --> P["Hermes abre o PR de prod<br/>com os digests da candidata"]
    P --> AP{"Aprovação de quem<br/>está em aprovadores?<br/>o autor não conta"}
    AP -- "não" --> PB["PRD001 trava"]
    AP -- "sim, merge" --> L["Liberação: tag loja-api/v1.5.0,<br/>tag v1.5.0 na imagem, GitHub Release"]
```

1. **Candidata.** Quando algo novo chega em homolog, o Hermes **congela** num arquivo
   (`candidata-<N>.yaml`) exatamente quais digests vão para produção. Cada imagem ganha o rótulo
   `vX.Y.Z-rc.N` (de *release candidate*).
2. **Aceite (UAT).** Alguém da lista `aceite` testa e aprova o PR da candidata.
3. **Aprovação de produção.** O merge da candidata abre o PR de prod. Alguém da lista
   `aprovadores` aprova.
4. **Liberação.** No merge, o Hermes grava a versão (`loja-api/v1.5.0`) e publica as notas.

### Por que existe

- **O que foi aceito é o que vai.** Sem candidata, o conjunto podia mudar entre o teste e o
  merge.
- **Quatro olhos.** Quem escreveu o código não aprova a própria ida para produção. Não é
  desconfiança: é o jeito mais barato de pegar erro e é exigência de auditoria.
- **Trilha.** Quem aceitou, quem aprovou e o que foi está registrado no Git, em arquivos que
  nunca mudam (`infra/releases/`).

### Se eu não seguir

| Regra | Quando | Como resolver |
|---|---|---|
| `ACE001` | PR da candidata sem aceite válido | Peça a alguém da lista `aceite` (ou `aprovadores`, se vazia) para aprovar o PR |
| `PRD001` | PR de prod sem aprovação válida | Peça a alguém da lista `aprovadores` que não seja o autor |
| `REL002` | Digest novo em prod que não está numa candidata aceita | Não edite overlay de prod à mão; siga o fluxo da candidata |
| `REL001` | O PR altera ou apaga arquivo de `infra/releases/` | Desfaça: esses arquivos são registros e nunca mudam |

!!! note "E se eu estiver sozinho?"
    Existe o [modo desenvolvimento](../guias/modo-dev.md): uma exceção com prazo de no máximo 90
    dias e aviso `DEV001` em toda execução. Liga na org inteira (sandbox) ou só no seu
    repositório, se a org permitir. Saia dele quando o time tiver uma segunda pessoa.

Passo a passo em [aprovar uma produção](../guias/aprovar-producao.md) e o porquê em
[candidata e aceite](../explicacao/candidata-e-aceite.md).

---

## 9. Um único check obrigatório: `Hermes CI`, sem bypass

**Quem cobra:** GitHub (ruleset `hermes-main`).

### O que é

Por dentro, o Hermes roda muita coisa: plano, testes de cada target, gates, build. Mas para o
GitHub só existe **um** check que decide o merge: o `Hermes CI`. Ele fica verde só se tudo o que
o plano exigia rodou e passou. E o ruleset da `main` **não tem lista de bypass**: nem
administradores pulam.

### Por que existe

- **Um nome só, em todo repositório.** Você não precisa saber quais checks são obrigatórios em
  cada projeto: é sempre o `Hermes CI`.
- **Falha fechada.** No GitHub, um job pulado conta como "passou". O `Hermes CI` roda sempre e
  confere o que **deveria** ter rodado. Check ausente, pulado sem motivo ou com zero testes
  reprova. Se o status nem chega a ser publicado, o merge continua travado.
- **Sem bypass.** Se alguém pode pular a regra "só desta vez", a regra não existe. A exceção
  legítima tem caminho próprio, visível e com prazo: o waiver.

### Se eu não seguir

Não tem como não seguir: o botão de merge fica desabilitado. Quando o `Hermes CI` estiver
vermelho, leia o comentário do Hermes no PR (ou o resumo da execução) e procure o ID da regra. O guia
[diagnosticar o Hermes CI vermelho](../guias/diagnosticar-hermes-ci.md) mostra o caminho.

---

## Resumo em uma tabela

| Padrão | Por quê, em uma frase | Quem cobra | Regra |
|---|---|---|---|
| Título do PR em Conventional Commits | O título vira o assunto do commit do squash, e a versão sai dele | Hermes CI | `CMT001` |
| Tipo certo e escopo = ID do target | A versão sobe no target certo e no nível certo | Convenção | — |
| Rodapé `Versao: <alvo>=<nivel>` (ou `Versão:`) na descrição do PR | Ajustar a versão por target num PR que toca vários | Convenção | — |
| Só squash, histórico linear | `main` linear, um commit por PR, fácil de desfazer | GitHub | ruleset e configuração de merge |
| Branch curta e PR pequeno | Menos conflito e revisão de verdade | Hermes CI (aviso; bloqueio por decisão da org) | `TBD001`, `TBD002` |
| `main` vermelha: só `fix`/`revert` | A `main` volta logo a ser liberável | Hermes CI (aviso; bloqueio por decisão da org) | `TBD003` |
| Estrutura e IDs do monorepo | Um nome para tudo, só constrói o que mudou | Hermes CI | `CFG012` |
| `hermes.yml` válido | O contrato com a plataforma | Hermes CI | `CFG001`, `CFG002` |
| Governança da base | Um PR não afrouxa o próprio gate | Hermes CI | `GOV009`, `GOV008` |
| Ambiente congelado não recebe mudança | Congelar vale até para PR já aberto; rollback passa | Hermes CI | `ENV001` |
| Nível e modo, piso da org | Adotar aos poucos, sem descer do mínimo | Hermes CI | `POL001` |
| `secrets` e `compliance` sempre travam | Vazamento não se "observa" | Hermes CI | `SEC001` |
| Waiver com dono e prazo | Exceção pequena, visível e temporária | Hermes CI | `WAI001`–`WAI004` |
| Só digest, build único | Produção roda o que foi testado | Hermes CI | `CFG011`, `CFG015`, `SIG002` |
| Candidata, aceite e aprovação | Quem participou da mudança não a aprova; trilha até produção | Hermes CI | `ACE001`, `PRD001`, `REL001`, `REL002` |
| Afrouxar o ciclo pede a org | A lista de quem aprova não se amplia num PR comum | Hermes CI | `GOV010` |
| Digest rejeitado não volta sozinho | O que um rollback tirou só volta com liberação | Hermes CI | `QUA001`–`QUA003` |
| Check único `Hermes CI`, sem bypass | Falha fechada, sem "só desta vez" | GitHub | ruleset |
