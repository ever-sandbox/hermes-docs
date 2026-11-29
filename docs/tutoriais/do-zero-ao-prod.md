# Do zero à produção

Neste tutorial você vai, passo a passo:

1. preparar uma org do GitHub para o Hermes;
2. adotar um repositório;
3. levar uma mudança do primeiro PR até a **produção**;
4. e, no fim, **voltar a versão** (rollback).

Você não precisa saber DevOps. Cada passo diz o que digitar, o que vai acontecer e o que você deve
ver na tela (os **checkpoints ✅**). Se algo não bater com o checkpoint, pare e confira antes de
seguir.

## O caminho todo

```mermaid
timeline
    title Do zero a producao em 12 passos
    section Preparar (uma vez por org)
        1. Instalar o CLI : hermes --version
        2. Preparar a org : hermes setup org
    section Adotar (uma vez por repositorio)
        3. Gerar os arquivos : hermes init
        4. PR de adocao : primeiro Hermes CI verde
    section Entregar uma mudanca
        5. PR de codigo : testes e versao prevista
        6. Build : imagem construida uma vez
        7. Dev : PR automatico
        8. Homolog : PR com merge humano e smoke
    section Chegar em producao
        9. Candidata : congela e espera o aceite
        10. Producao : aprovacao de outra pessoa
        11. Liberacao : tag, imagem e Release
    section Voltar se der problema
        12. Rollback : PR para o digest anterior
```

Os passos 1 a 4 você faz uma vez. Os passos 5 a 11 se repetem a cada mudança. Por trás de tudo,
uma ideia só: **a imagem é construída uma vez e anda de ambiente em ambiente por PRs**. Se quiser
entender isso antes de começar, leia [o ciclo do Hermes](../comece-aqui/o-ciclo.md).

!!! tip "Faça num sandbox"
    Use uma org de teste ou um repositório descartável. O tutorial cria rulesets, variables,
    environments, tags e releases **de verdade**.

## O que você precisa

| Item | Para quê |
|---|---|
| Uma org no GitHub em que você é **owner** | `hermes setup org` cria variables da org e rulesets |
| [`gh`](https://cli.github.com/) autenticado (`gh auth status`) | O Hermes usa o token do `gh` no setup |
| [`uv`](https://docs.astral.sh/uv/) | Instala o CLI `hermes` |
| O repositório do engine acessível pela org (`<org>/hermes-engine` ou uma cópia) | Os workflows reutilizáveis e o CLI vêm dele |
| Um repositório com **um target** e um `Dockerfile` | O que vamos entregar (veja abaixo) |
| Um token de automação (PAT) | O secret `HERMES_PAT`, que abre os PRs de promoção |

### O repositório de exemplo

Vamos usar a org fictícia `acme`, o repositório `loja` e um serviço .NET chamado `loja-api`. O
Hermes descobre os **targets** (as coisas que ele constrói) pelos arquivos da stack:

| Stack | Marcador |
|---|---|
| .NET | `*.sln` na raiz do target (ou cada `*.csproj`, sem `.sln`) |
| Java | `pom.xml`, `build.gradle` ou `build.gradle.kts` |
| Angular | `angular.json` |

Um serviço mínimo basta:

```text
loja/
└── apps/backend/loja-api/
    ├── LojaApi.csproj
    ├── Program.cs
    └── Dockerfile
```

Pelo padrão de pastas, o target em `apps/backend/loja-api/` tem o ID **`loja-api`**. O ID aparece
na imagem, nos overlays, nos checks e nas tags (veja [IDs de target](../referencia/glossario.md#target)).

!!! note "Por que um PAT?"
    PRs abertos com o `GITHUB_TOKEN` do Actions **não disparam** outros workflows. Sem CI, o PR
    de promoção nunca ficaria verde. Por isso o Hermes abre os PRs com o `HERMES_PAT`. Ele
    precisa criar branches, commits, PRs, etiquetas, tags e releases nos repositórios
    governados. Um token *fine-grained* com **Contents** e **Pull requests** em leitura e
    escrita nesses repositórios atende a isso.

## 1. Instale o CLI

Use sempre uma versão fixa do engine (`hermes/vX.Y.Z`). Refs móveis, como `main`, não são aceitas
nos contratos.

```bash
uv tool install git+https://github.com/acme/hermes-engine@hermes/v0.24.0
hermes --version
```

!!! success "✅ Checkpoint"
    `hermes --version` responde com a versão, sem erro.

## 2. Prepare a org com `hermes setup org`

A política da org mora num único arquivo, o `hermes-org.yml`. Pense nele como o "regulamento da
org": de onde vem o Hermes, onde ficam as imagens e quem aprova produção. Crie-o localmente:

```yaml title="hermes-org.yml"
version: 1
engine:
  repo: acme/hermes-engine        # de onde vêm o CLI e os workflows
  ref: hermes/v0.24.0             # versão padrão da org
registry: ghcr.io/acme            # prefixo das imagens
runner: ubuntu-latest
aprovadores_padrao: [acme*plataforma]   # usuário ou <org>*<time>
seguranca:
  nivel_minimo: wood              # piso: repos podem subir, nunca descer
  modo_minimo: observe
waivers:
  max_dias: 90
  nunca_dispensaveis: [secrets, critical-vuln]
governanca:
  repositorios: [loja]            # repos que recebem ruleset e environments
  aprovacoes_minimas: 1           # 0 num sandbox com uma pessoa
  code_owners: true
  fila_de_merge: false
```

Todos os campos estão na [referência do `hermes-org.yml`](../referencia/hermes-org-yml.md).

O `hermes setup org` grava esse arquivo no repositório `<org>/.github`. Se a org ainda não tem esse
repositório, crie-o antes:

```bash
gh repo create acme/.github --private --add-readme
```

Primeiro, **veja o plano**. Sem `--apply`, nada muda:

```bash
export GH_TOKEN=$(gh auth token)
hermes setup org acme --config hermes-org.yml
```

!!! success "✅ Checkpoint"
    A saída lista cada passo com um estado (`ok`, `criar`, `atualizar`, `pular`, `pendente`) e
    termina com "Plano apenas (dry-run)":

    ```
    [criar    ] acme/.github:hermes-org.yml
    [criar    ] variable HERMES_ENGINE_REPO  acme/hermes-engine
    [criar    ] variable HERMES_ENGINE_REF  hermes/v0.24.0
    [criar    ] variable HERMES_REGISTRY  ghcr.io/acme
    [criar    ] variable HERMES_RUNNER  ubuntu-latest
    [pendente ] secret HERMES_PAT  rode: gh secret set HERMES_PAT --org acme --visibility all < ~/.pat
    [pular    ] acme/loja  repositório vazio; rode de novo depois do primeiro push
    Plano apenas (dry-run). Para aplicar: --apply
    ```

Crie o secret do token. O valor nunca passa pelo Hermes; ele só confere se o secret existe:

```bash
gh secret set HERMES_PAT --org acme --visibility all < ~/.pat
```

Agora aplique:

```bash
hermes setup org acme --config hermes-org.yml --apply
```

Para cada repositório de `governanca.repositorios` que já tem conteúdo, o comando também:

- deixa **só o squash** ligado (desliga merge commit e rebase), com o título e a descrição do
  PR como mensagem do commit, liga o auto-merge e o "apagar branch depois do merge";
- cria o ruleset `hermes-main` no branch padrão: PR obrigatório, check `Hermes CI` exigido,
  histórico linear, sem force push, sem deleção e sem bypass;
- cria um GitHub Environment para cada ambiente do `hermes.yml` do repositório.

O comando é idempotente: pode rodar quantas vezes quiser. Rode de novo sempre que mudar o
`hermes-org.yml` ou adotar um repositório novo.

!!! success "✅ Checkpoint"
    Rodando o plano de novo (sem `--apply`), o secret `HERMES_PAT` não aparece mais como
    `pendente` e as variables não aparecem mais como `criar`.

## 3. Adote o repositório com `hermes init`

Na raiz do repositório `loja`, numa branch nova:

```bash
git switch -c chore/adotar-hermes
hermes init --org ../hermes-org.yml
```

Com `--org`, o `init` lê o engine, a versão e o registry do arquivo da org. Também dá para passar
tudo por flag (`--engine-repo`, `--engine-ref`, `--registry`). O `init` **nunca sobrescreve** um
arquivo existente. Use `--dry-run` para só ver o que seria criado.

Ele cria:

| Arquivo | O que é |
|---|---|
| `hermes.yml` | O contrato do repositório: ambientes, nível de segurança e versão do engine |
| `.hermes/waivers.yml` | Lista de exceções, vazia |
| `.github/workflows/hermes.yml` | O caller: um workflow fino que só chama o workflow do engine |
| `.github/workflows/hermes-rollback.yml` | O workflow de rollback manual |
| `infra/kubernetes/kustomize/loja-api/base/` | `kustomization.yaml` e `deployment.yaml` do target (só com registry) |

O `hermes.yml` gerado já descreve a cadeia `dev → homolog → prod`:

```yaml title="hermes.yml"
version: 2
produto: loja

ciclo:
  canais: [pull_request, merge_main]
  ambientes:
    - nome: dev
      automatico: true        # promoção com auto-merge
    - nome: homolog
      promove_de: dev
      smoke: true             # health check depois da promoção
    - nome: prod
      promove_de: homolog
      producao: true          # exige candidata aceita e aprovação
      aprovadores: []         # vazio = aprovadores_padrao da org
      aceite: []              # vazio = aprovadores

seguranca:
  nivel: bronze               # wood | bronze | silver | gold
  modo: observe               # observe | warn | block

engine:
  ref: hermes/v0.24.0
```

Agora configure o **smoke** do target: o teste rápido de "o serviço subiu?" que roda depois de
cada promoção. Sem uma entrada em `alvos.smoke`, o target não tem smoke. Acrescente ao
`hermes.yml`, com a porta e o caminho de health do seu serviço:

```yaml
alvos:
  smoke:
    loja-api:
      porta: 8080
      caminho: /health
```

Sem `urls`, o Hermes sobe a imagem promovida num contêiner e chama o health. Com um cluster,
informe a URL de cada ambiente em `urls` para testar o ambiente real.

Confira o resultado:

```bash
hermes validate                      # contratos válidos?
hermes doctor                        # git, contratos, caller, alvos, padrão, kustomize
hermes plan --base origin/main --why # o que rodaria neste PR e por quê
```

!!! success "✅ Checkpoint"
    - `hermes validate` não acusa erro.
    - `hermes doctor` mostra o checklist sem itens bloqueantes (itens bloqueantes saem com
      código 2).
    - `hermes plan --why` lista o target `loja-api`.

!!! warning "Histórico completo"
    O Hermes precisa do histórico Git inteiro para calcular o plano e a versão. Num clone raso,
    o `plan` falha com código 4. Localmente, rode `git fetch --unshallow` se for o caso. No CI,
    o workflow do engine já usa `fetch-depth: 0`.

## 4. Abra o PR de adoção

Faça commit com uma mensagem no formato Conventional Commits (`tipo: descrição`, veja
[os padrões](../comece-aqui/padroes.md)) e abra o PR. Com um commit só, o `--fill` usa a
mensagem dele como **título do PR**, e é o título que o Hermes confere (`CMT001`):

```bash
git add -A
git commit -m "chore: adota o Hermes"
git push -u origin chore/adotar-hermes
gh pr create --fill
```

O caller dispara o workflow do engine, que roda `hermes ci`.

!!! success "✅ Checkpoint"
    No PR você vê:

    - o check **`Hermes CI`**, o único que importa para o merge;
    - o **comentário do Hermes** no PR (o mesmo conteúdo do resumo do job) com o veredito, os
      gates, o plano e os achados, cada um com "como corrigir";
    - o achado informativo `GOV001`: a base ainda não tem `hermes.yml`, então vale o do PR. Isso só
      acontece na adoção. Depois, a governança sempre vem da branch base (veja
      [por quê](../explicacao/governanca-da-base.md));
    - nenhum `CMT001`. Se ele aparecer, o título do PR está fora do padrão: edite o título
      (`gh pr edit --title "chore: adota o Hermes"`) e o check roda de novo.

Com o `Hermes CI` verde, faça o merge (squash).

Agora que o repositório tem `hermes.yml`, rode o setup de novo para criar o ruleset e os
environments:

```bash
hermes setup org acme --config hermes-org.yml --apply
```

!!! success "✅ Checkpoint"
    Em **Settings → Rules** do repositório aparece o ruleset `hermes-main`. Em **Settings →
    Environments** aparecem `dev`, `homolog` e `prod`.

## 5. Primeiro PR de código

Faça uma mudança no serviço com um commit `feat` (uma novidade):

```bash
git switch main && git pull
git switch -c feat/saudacao
# edite apps/backend/loja-api/Program.cs
git commit -am "feat(loja-api): saudação no endpoint raiz"
git push -u origin feat/saudacao
gh pr create --fill
```

O `Hermes CI` agora roda o ciclo de PR completo:

1. **Plano.** Quais targets o diff afeta e em que ordem (waves). Um PR que mexe só no `docs/`
   ou em `*.md` **fora** das pastas dos targets não seleciona target nenhum.
2. **Gates** do nível de segurança: `compliance` e `secrets` sempre; em `bronze`, também `sast`,
   `test`, `sca` e `sbom` (veja [níveis e gates](../referencia/niveis-e-gates.md)).
3. **Testes** de cada target selecionado, num contêiner da stack.
4. **Versão prevista** de cada target em "Versões". Um `feat` sobe o MINOR. No PR, a versão é só
   informativa e nunca reprova.

!!! success "✅ Checkpoint"
    O comentário do Hermes (e o resumo do job) mostra `loja-api` selecionado e, em "Versões", `loja-api` com a versão
    prevista `0.1.0` (é a primeira versão: sem tag anterior, o Hermes começa em `0.1.0`).

Se o `Hermes CI` ficar vermelho, siga [diagnosticar o Hermes CI](../guias/diagnosticar-hermes-ci.md).
Com ele verde, faça o merge.

## 6. Build: a imagem é construída uma vez

O merge na `main` dispara o mesmo workflow, agora num push confiável. O `hermes ci --execute`
também **constrói e publica** a imagem de cada target selecionado em `<registry>/<alvo>`: aqui,
`ghcr.io/acme/loja-api`.

Esta é a única vez que essa imagem é construída. Daqui até a produção, **o mesmo digest** (a
impressão digital da imagem) é que vai andar.

Cada imagem recebe, no mesmo digest:

| Tag | Exemplo | Para quê |
|---|---|---|
| `hash-<40>` | `hash-3f2a...` | Cache por conteúdo: o próximo build com o mesmo conteúdo reaproveita esta imagem |
| `sha-<12>` | `sha-96783b6f3e17` | Commit que gerou o build |
| `X.Y.Z-build.N.sha7` | `0.1.0-build.42.96783b6` | Versão legível (o `+` do SemVer não é aceito em tags OCI) |

Em push confiável, a imagem também é assinada com cosign keyless (gate `signature`). Todas as tags
estão na [referência de tags](../referencia/tags.md).

!!! success "✅ Checkpoint"
    Em **Packages** da org aparece `loja-api` com as três tags no mesmo digest.

## 7. Dev: promoção automática

Logo depois do build, no mesmo job, o `hermes promote` abre o PR **`hermes: promover dev
(<sha7>)`**. Ele muda dois arquivos:

- `infra/kubernetes/kustomize/loja-api/overlays/dev/kustomization.yaml`, com a imagem **por
  digest**;
- `infra/kubernetes/kustomize/loja-api/overlays/dev/hermes-origem.yaml`, com o commit, a
  execução, a assinatura e a versão do build.

Promover não é reconstruir: é só trocar o digest que o arquivo do ambiente aponta (veja
[promoção por PR](../explicacao/promocao-por-pr.md)).

O ambiente `dev` é `automatico`, então o PR já nasce com auto-merge e entra sozinho quando o
`Hermes CI` passa. Se você usa Argo CD, ele aplica o overlay depois do merge.

!!! success "✅ Checkpoint"
    O PR `hermes: promover dev (...)` aparece, fica verde e é mergeado sozinho.

!!! note "Aprovações do ruleset"
    O ruleset vale para todo PR na `main`, inclusive os do Hermes. Com
    `governanca.aprovacoes_minimas` maior que 0, o auto-merge também espera essa quantidade de
    aprovações de revisão. Num sandbox com uma pessoa, use `aprovacoes_minimas: 0`.

!!! note "Sem mudança, sem PR"
    O PR de dev só leva digests diferentes dos que já estão em dev. Se o build reaproveitou a mesma
    imagem (por exemplo, numa mudança só de configuração), nenhum PR é aberto.

## 8. Homolog: promoção com merge humano

O merge do PR de dev é um novo push na `main`. O Hermes abre então **`hermes: promover homolog
(<sha7>)`**, com o **mesmo digest** que está em dev. Nada é reconstruído.

`homolog` não é automático: revise e faça o merge. Depois do merge, como `homolog` tem
`smoke: true`, o Hermes roda o smoke do target:

- **passou:** a cadeia segue para a candidata;
- **falhou:** o Hermes abre um PR de rollback de homolog (digest anterior) e não abre a próxima
  etapa.

O resultado do smoke fica no `hermes-report.json` daquele commit e aparece no portal.

!!! success "✅ Checkpoint"
    Depois do seu merge, o job da `main` mostra o smoke de `loja-api` em homolog verde, e um PR
    novo aparece: o da candidata.

## 9. Candidata e aceite (UAT)

Homolog é o ambiente anterior à produção. Com o smoke verde, o Hermes não abre a promoção de prod
direto. Ele abre **`hermes: candidata 1 para prod (<sha7>)`**, com o manifesto
`infra/releases/candidata-1.yaml`:

```yaml title="infra/releases/candidata-1.yaml"
alvos:
  loja-api:
    digest: sha256:f108...
    imagem: ghcr.io/acme/loja-api
    versao: 0.1.0
candidata: 1
commit: 3bef9dc...
de: homolog
para: prod
```

A candidata **congela** o que vai para produção: só os digests que diferem de prod, com a versão
de cada target. O Hermes também grava as etiquetas `rc.1` e `v0.1.0-rc.1` nas imagens, no mesmo
digest.

O PR fica bloqueado pelo achado **`ACE001`** até alguém que pode aceitar aprovar:

- quem está em `aceite` do ambiente de produção;
- se `aceite` estiver vazio, quem está em `aprovadores` (que, vazio, herda os
  `aprovadores_padrao` da org);
- **o autor do PR não conta.**

Valide o comportamento em homolog e aprove o PR (**Approve** na revisão). O caller escuta
`pull_request_review`, então o `Hermes CI` é reavaliado sozinho e fica verde. Faça o merge.

!!! success "✅ Checkpoint"
    Antes da aprovação, o `Hermes CI` do PR da candidata está vermelho com `ACE001`. Depois da
    aprovação, fica verde sem você rodar nada.

!!! info "Fechar é reprovar"
    Fechar o PR da candidata sem merge é reprovar a candidata. Se uma candidata nova chegar antes
    do merge, ela substitui a anterior, que é fechada com a etiqueta `hermes:substituido`. Os
    detalhes estão em [candidata e aceite](../explicacao/candidata-e-aceite.md) e em
    [o que vai para produção](../explicacao/o-que-vai-para-producao.md).

## 10. Produção: aprovação de outra pessoa

O merge da candidata abre **`hermes: promover prod com a candidata 1 (<sha7>)`**. O PR leva:

- os overlays de prod com os digests do manifesto;
- o registro de aceite `infra/releases/aceite-candidata-1.yaml` (hash do manifesto, PR e quem
  aceitou);
- o `hermes-origem.yaml` do target com `candidata: 1`.

Dois achados protegem este PR:

| Regra | O que exige |
|---|---|
| `PRD001` | APPROVED de um aprovador permitido que não seja o autor |
| `REL002` | Todo digest novo em prod está numa candidata aceita (o CI confere o manifesto e o aceite na API) |

Peça a aprovação. Com o `Hermes CI` verde, faça o merge. Num sandbox com uma só pessoa, use o
[modo desenvolvimento](../guias/modo-dev.md): nele, a etiqueta `hermes:aprovado` colocada por um
aprovador também vale.

!!! success "✅ Checkpoint"
    O PR de prod fica vermelho com `PRD001` até a aprovação, e verde depois dela.

## 11. Liberação

O merge do PR de produção dispara a **liberação** do target:

- a tag Git `loja-api/v0.1.0` no **commit do build** (o do passo 6);
- a tag `v0.1.0` na imagem, no mesmo digest;
- um GitHub Release `loja-api v0.1.0` com as notas desde a versão anterior, agrupadas em quebras,
  novidades e correções.

Confira:

```bash
git fetch --tags && git tag --list
gh release list
```

!!! success "✅ Checkpoint"
    `git tag --list` mostra `loja-api/v0.1.0` e `gh release list` mostra `loja-api v0.1.0`.

Cada target tem a própria versão. Para um target na raiz do repositório (ID `root`), a tag seria
só `v0.1.0`. Se a tag já existe em outro commit, o target é pulado sem gravar nada. Reexecutar é
seguro. Veja [SemVer por target](../explicacao/semver-por-target.md).

## 12. Rollback

Suponha que a versão em produção tem um problema. Abra o rollback manual pelo workflow que o
`init` criou:

```bash
gh workflow run hermes-rollback -f ambiente=prod -f motivo="erro 500 no endpoint raiz"
```

(ou **Actions → hermes-rollback → Run workflow**.)

O Hermes abre **`hermes: rollback prod (<sha7>)`**, que devolve cada overlay de prod ao digest
anterior, tirado do histórico Git do overlay. Em prod, a aprovação continua obrigatória
(`PRD001`), e o digest de destino precisa ter estado numa candidata aceita (`REL002`).

!!! note "Na primeira entrega não há para onde voltar"
    O rollback procura o digest **anterior** no histórico do overlay. Se esta foi a primeira vez
    que `loja-api` entrou em prod, não há digest anterior e o Hermes responde "nenhum digest
    anterior encontrado no histórico". Para ver o rollback funcionando, faça mais uma entrega
    (passos 5 a 11) antes.

Aprove e faça o merge. Depois de um merge de rollback, a cadeia de promoção fica suspensa até o
próximo build. A correção segue o caminho normal: PR, build, dev,
homolog, candidata, prod.

!!! success "✅ Checkpoint"
    Depois do merge, `infra/kubernetes/kustomize/loja-api/overlays/prod/kustomization.yaml`
    aponta para o digest anterior, e o `hermes-origem.yaml` volta a descrever aquele build.

## O que você viu

- A org ganhou política central (`hermes-org.yml`), variables e um ruleset que ninguém contorna.
- O repositório ganhou um contrato (`hermes.yml`) e um caller sem lógica.
- Cada etapa foi um PR com trilha: promoção, candidata, aceite, produção e rollback.
- O mesmo digest atravessou dev, homolog e prod, e a versão `0.1.0` foi calculada dos commits.

Próximos passos:

- [Do commit à produção: imagens, rc e o que vai para prod](../explicacao/o-que-vai-para-producao.md),
  para entender de vez o que sobe e quando.
- [Adicionar um target](../guias/adicionar-target.md) e trabalhar com monorepo.
- Subir o [nível de segurança](../referencia/niveis-e-gates.md) e passar o modo para `block`.
- Acompanhar tudo pelo [portal](../guias/ler-portal.md).
