# Do zero à produção

!!! warning "Para administradores"
    Este tutorial prepara uma org do GitHub: você precisa ser **dono (owner) da org** e reservar
    de 75 a 90 minutos. Quer só aprender o ciclo de um PR num repositório que já usa o Hermes?
    Faça o [Seu primeiro PR](primeiro-pr.md) (cerca de 15 minutos).

Neste tutorial você vai, passo a passo:

1. preparar uma org do GitHub para o Hermes;
2. adotar um repositório;
3. levar uma mudança do primeiro PR até a **produção**;
4. e, no fim, **voltar a versão** (rollback).

Você não precisa saber DevOps. Cada passo diz o que digitar, o que vai acontecer e o que você deve
ver na tela (os **checkpoints ✅**). Se algo não bater com o checkpoint, pare e confira antes de
seguir.

!!! info "Quanto tempo leva"
    Com a org já preparada (passos 1 e 2 prontos), quem nunca usou o Hermes leva **cerca de 45
    minutos a 1 hora** do passo 3 ao 11. Preparar a org pela primeira vez (token, repositório
    `.github`, `hermes setup org`) soma mais uns 30 minutos. Boa parte do tempo é esperar o CI.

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
| Uma org no GitHub em que você é **owner** (o papel de administrador da org, o mais alto; veja [owner](../referencia/glossario.md#owner-da-org)) | `hermes setup org` cria variables da org e rulesets |
| [`gh`](https://cli.github.com/) autenticado (`gh auth status`) | O Hermes usa o token do `gh` no setup |
| [`uv`](https://docs.astral.sh/uv/) | Instala o CLI `hermes` |
| O repositório do engine acessível pela org (`<org>/hermes-engine` ou uma cópia) | Os workflows reutilizáveis e o CLI vêm dele |
| Um repositório com **um target** e um `Dockerfile` | O que vamos entregar (veja abaixo) |
| Um token de automação (PAT) | O secret `HERMES_PAT`, que abre os PRs de promoção. Numa org real, no lugar dele, os [GitHub Apps](../guias/configurar-apps.md) |

Não é owner da org? Dá para fazer o tutorial a partir do passo 3, mas antes leia o quadro
["Não é owner da org?"](#2-prepare-a-org-com-hermes-setup-org) no fim do passo 2: alguém da
plataforma precisa governar o seu repositório.

### O repositório de exemplo

Vamos usar a org fictícia `acme`, o repositório `loja` e um serviço .NET chamado `loja-api`. O
Hermes descobre os **targets** (as coisas que ele constrói) pelos arquivos da stack:

| Stack | Marcador |
|---|---|
| .NET | `*.sln` na raiz do target (ou cada `*.csproj`, sem `.sln`) |
| Java | `pom.xml`, `build.gradle` ou `build.gradle.kts` |
| Angular | `angular.json` |

Um serviço mínimo basta. Crie estes quatro arquivos num repositório novo:

```text
loja/
├── .dockerignore
└── apps/backend/loja-api/
    ├── LojaApi.csproj
    ├── Program.cs
    └── Dockerfile
```

Pelo padrão de pastas, o target em `apps/backend/loja-api/` tem o ID **`loja-api`**. O ID aparece
na imagem, nos overlays, nos checks e nas tags (veja [IDs de target](../referencia/glossario.md#target)).

O projeto .NET (o arquivo `.csproj` é o marcador que faz o Hermes achar o target):

```xml title="apps/backend/loja-api/LojaApi.csproj"
<Project Sdk="Microsoft.NET.Sdk.Web">
  <PropertyGroup>
    <TargetFramework>net8.0</TargetFramework>
    <Nullable>enable</Nullable>
    <ImplicitUsings>enable</ImplicitUsings>
  </PropertyGroup>
</Project>
```

O serviço, com o endereço de saúde `/health` que o smoke vai chamar:

```csharp title="apps/backend/loja-api/Program.cs"
var builder = WebApplication.CreateBuilder(args);
var app = builder.Build();

app.MapGet("/", () => "loja-api no ar");
app.MapGet("/health", () => Results.Ok(new { status = "ok" }));

app.Run();
```

A receita da imagem:

```dockerfile title="apps/backend/loja-api/Dockerfile"
# O Hermes constrói da raiz do repositório:
#   docker build -f apps/backend/loja-api/Dockerfile .
# Por isso os caminhos do COPY partem da raiz.
FROM mcr.microsoft.com/dotnet/sdk:8.0 AS build
WORKDIR /src
COPY apps/backend/loja-api/ ./
RUN dotnet publish LojaApi.csproj -c Release -o /out

FROM mcr.microsoft.com/dotnet/aspnet:8.0
WORKDIR /app
COPY --from=build /out .
ENV ASPNETCORE_HTTP_PORTS=8080
EXPOSE 8080
# Usuário sem privilégios, com UID numérico (exigência do runAsNonRoot do Kubernetes).
USER $APP_UID
ENTRYPOINT ["dotnet", "LojaApi.dll"]
```

E, na raiz, um `.dockerignore` para não mandar para o build as pastas que o `dotnet` gera no seu
computador:

```text title=".dockerignore"
**/bin/
**/obj/
.git/
```

!!! warning "O build roda da raiz do repositório"
    O Hermes sempre constrói a imagem com `docker build -f <pasta do target>/Dockerfile .`,
    **a partir da raiz do repositório**, não de dentro da pasta do target. Por isso o `COPY` usa o
    caminho completo (`COPY apps/backend/loja-api/ ./`). Um `COPY . .` copiaria o repositório
    inteiro, e um `COPY Program.cs .` não acharia o arquivo. Num monorepo, isso também permite
    copiar uma biblioteca de `shared/libraries/` para dentro da imagem.

Por que cada detalhe:

- **Porta 8080.** O smoke e o `deployment.yaml` gerado pelo `init` esperam o serviço na 8080. A
  imagem `aspnet:8.0` já usa essa porta; o `ENV` só deixa isso explícito.
- **`USER $APP_UID`.** A imagem oficial do .NET traz um usuário sem privilégios com UID
  numérico (`APP_UID`). O `deployment.yaml` gerado pelo `init` liga o `runAsNonRoot` do
  Kubernetes, que **recusa** contêiner rodando como root e só consegue conferir isso com um UID
  numérico (`USER app`, por nome, também é recusado). Sem essa linha, o pod não sobe.
- **Sem testes ainda.** O Hermes roda `dotnet test` no target. Sem projeto de testes, isso só
  compila. Acrescente testes quando quiser.

Antes de seguir, confira na sua máquina (se tiver Docker), também da raiz:

```bash
docker build -f apps/backend/loja-api/Dockerfile -t loja-api .
docker run --rm -p 8080:8080 loja-api      # em outro terminal: curl localhost:8080/health
```

Faça o commit desses arquivos na `main` e dê push: o repositório precisa ter conteúdo para o
`hermes setup org` configurá-lo.

!!! note "Por que um PAT?"
    PRs abertos com o `GITHUB_TOKEN` do Actions **não disparam** outros workflows. Sem CI, o PR
    de promoção nunca ficaria verde. Por isso o Hermes abre os PRs com o `HERMES_PAT`. Ele
    precisa criar branches, commits, PRs, etiquetas, tags e releases nos repositórios
    governados. Um token *fine-grained* com **Contents** e **Pull requests** em leitura e
    escrita nesses repositórios atende a isso.

    Guarde uma consequência: no GitHub, o **autor** de todo PR que o Hermes abre é a **pessoa
    dona desse token** (veja [autor dos PRs do Hermes](../referencia/glossario.md#autor-dos-prs-do-hermes)).
    Se o token é seu, os PRs do Hermes aparecem como seus, e o GitHub não deixa você aprovar o
    próprio PR. Isso importa nos passos 9 e 10.

## 1. Instale o CLI

Use sempre uma versão fixa do engine (`hermes/vX.Y.Z`). Refs móveis, como `main`, não são aceitas
nos contratos.

```bash
uv tool install git+https://github.com/acme/hermes-engine@hermes/v0.42.1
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
  ref: hermes/v0.42.1             # versão padrão da org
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
  modo_dev_no_repo: true          # deixa um repo novo começar em modo desenvolvimento
```

Todos os campos estão na [referência do `hermes-org.yml`](../referencia/hermes-org-yml.md).

O `hermes setup org` grava esse arquivo no repositório `<org>/.github`. Se a org ainda não tem esse
repositório, crie-o antes:

```bash
gh repo create acme/.github --public --add-readme
```

Ele precisa ser legível pelos outros repositórios: desde a v0.32.0, o CI para se não conseguir ler o
`hermes-org.yml`. O arquivo não tem nenhum segredo.

!!! tip "Org de verdade?"
    Neste tutorial, o token de uma pessoa (PAT) basta. Numa org real, siga
    [Preparar uma org nova](../guias/preparar-org.md), que inclui os
    [GitHub Apps](../guias/configurar-apps.md). Sem o App Hermes Leitura, um time em
    `aprovadores_padrao` não é reconhecido: troque `acme*plataforma` pelo seu login.

Primeiro, **veja o plano**. Sem `--apply`, nada muda:

```bash
export GH_TOKEN=$(gh auth token)
hermes setup org acme --config hermes-org.yml
```

!!! success "✅ Checkpoint"
    A saída lista cada passo com um estado (`ok`, `criar`, `atualizar`, `pular`, `pendente`) e
    termina com "Plano apenas (dry-run)". Se o `loja` aparecer como `repositório vazio`, você
    ainda não fez o push dos arquivos do exemplo:

    ```
    [criar    ] acme/.github:hermes-org.yml
    [criar    ] variable HERMES_ENGINE_REPO  acme/hermes-engine
    [criar    ] variable HERMES_ENGINE_REF  hermes/v0.42.1
    [criar    ] variable HERMES_REGISTRY  ghcr.io/acme
    [criar    ] variable HERMES_RUNNER  ubuntu-latest
    [ok       ] secret HERMES_PAT  sem reserva (opcional)
    [atualizar] acme/loja merge  ajustar allow_auto_merge, ... (squash com título e corpo do PR, auto-merge, apagar branch)
    [criar    ] acme/loja ruleset  hermes-main, sem bypass
    [pular    ] acme/loja environments  sem hermes.yml (rode hermes init)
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
- cria um GitHub Environment para cada ambiente do `hermes.yml` do repositório (por isso, no
  `loja`, os environments só aparecem quando você rodar de novo, no passo 4).

O comando é idempotente: pode rodar quantas vezes quiser. Rode de novo sempre que mudar o
`hermes-org.yml` ou adotar um repositório novo.

!!! success "✅ Checkpoint"
    Rodando o plano de novo (sem `--apply`), o secret `HERMES_PAT` aparece como
    `reserva disponível` e as variables não aparecem mais como `criar`.

!!! danger "Não é owner da org? Seu repositório precisa ser governado"
    Quase todo o resto do tutorial supõe que o repositório é **governado**: está na lista
    `governanca.repositorios` do `hermes-org.yml` e o `hermes setup org --apply` já rodou depois
    disso. Se você não é owner da org, **peça ao time da plataforma** para incluir o seu
    repositório em `governanca.repositorios` e rodar `hermes setup org <org> --config
    hermes-org.yml --apply`. Isso é feito de novo depois do merge do PR de adoção (passo 4).

    Sem isso, o Hermes até roda, mas várias coisas quebram sem aviso claro:

    | O que falta | O que você vê |
    |---|---|
    | Ruleset `hermes-main` | O `Hermes CI` não é obrigatório: dá para fazer merge com ele vermelho, e um `CMT001` (título fora do padrão) não impede o merge |
    | Environments | `dev`, `homolog` e `prod` não aparecem em **Settings → Environments** |
    | Auto-merge | O PR `hermes: promover dev` não entra sozinho: fica parado esperando um merge manual |
    | Squash com o título do PR | O merge pode usar a mensagem dos commits em vez do título do PR, e a versão sai dessa mensagem, não do título que o `CMT001` conferiu |

    **Como conferir.** O `hermes doctor` olha só os arquivos no seu computador; ele não enxerga
    as configurações do GitHub. Confira no repositório:

    - **Settings → Rules → Rulesets:** existe o `hermes-main`;
    - **Settings → General → Pull Requests:** só *Allow squash merging* marcado, com a mensagem
      "Pull request title and description", e *Allow auto-merge* ligado;
    - **Settings → Environments:** um environment por ambiente do `hermes.yml`.

    Quem tem acesso pode rodar o plano (`hermes setup org <org> --config hermes-org.yml`, sem
    `--apply`): num repositório governado, as linhas `merge`, `ruleset` e `env` dele aparecem como
    `ok`. Versões novas do Hermes também avisam no comentário do PR quando o repositório não
    parece governado.

## 3. Adote o repositório com `hermes init`

Na raiz do repositório `loja`, numa branch nova:

```bash
git switch -c chore/adotar-hermes
hermes init --org ../hermes-org.yml
```

Com `--org`, o `init` lê o engine, a versão e o registry do arquivo da org. Também dá para passar
tudo por flag (`--engine-repo`, `--engine-ref`, `--registry`). O `init` **nunca sobrescreve** um
arquivo existente. Use `--dry-run` para só ver o que seria criado.

!!! warning "A versão do engine vem da org"
    Com `--org`, o `init` copia o `engine.ref` do `hermes-org.yml` para o `hermes.yml` e para os
    workflows. Se a org está numa versão antiga do Hermes, o repositório nasce nessa versão
    antiga. Confira o `engine.ref` do `hermes-org.yml` antes (aqui, `hermes/v0.42.1`). Para usar
    outra versão, passe `--engine-ref hermes/vX.Y.Z` ou peça ao time da plataforma para atualizar
    a org.

Ele cria:

| Arquivo | O que é |
|---|---|
| `hermes.yml` | O contrato do repositório: ambientes, nível de segurança e versão do engine |
| `.hermes/waivers.yml` | Lista de exceções, vazia |
| `.github/workflows/hermes.yml` | O **caller**: um workflow curto que só chama (*call*) o workflow reutilizável do engine, onde está toda a lógica (veja [caller](../referencia/glossario.md#caller)) |
| `.github/workflows/hermes-rollback.yml` | O workflow de rollback manual |
| `.github/workflows/hermes-promover.yml` | O workflow de promoção sob demanda (pelo Actions ou pelo portal; veja [promover sob demanda](../guias/promover-sob-demanda.md)) |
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
  ref: hermes/v0.42.1

# Modo desenvolvimento (ADR 0022): o autor pode aprovar a própria ida para
# produção com a etiqueta hermes:aprovado. Vale só se a org permitir
# (governanca.modo_dev_no_repo) e até a data. Para sair, apague este bloco num PR.
modo_dev:
  expira: 2027-02-28          # hoje + 90 dias
  motivo: projeto novo em adoção do Hermes
```

!!! info "O projeto nasce em modo desenvolvimento"
    Desde a `hermes/v0.27.0`, o `init` acrescenta o bloco `modo_dev`, com validade de 90 dias.
    Com ele, depois do merge do PR de adoção, **você mesmo** pode aprovar as idas para produção
    com a etiqueta `hermes:aprovado` (passos 9 e 10). Junto com `aprovacoes_minimas: 0` na org
    (passo 2), é o que permite seguir este tutorial sozinho. Só vale se a org permitir (`modo_dev_no_repo: true`, como no passo 2); senão, o
    Hermes avisa com `DEV004` e ignora o bloco. Quando o time tiver uma segunda pessoa, apague o
    bloco num PR (veja [Modo desenvolvimento](../guias/modo-dev.md)). Para outro prazo, use
    `--dias-modo-dev 30`; para não gerar o bloco, `--sem-modo-dev`.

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
hermes validate   # contratos válidos?
hermes doctor     # git, contratos, caller, promover, alvos, padrão, kustomize
```

!!! success "✅ Checkpoint"
    - `hermes validate` **não imprime nada** e termina com código 0 (`echo $?` mostra `0`). Sem
      saída e código 0 = tudo certo. Só aparece texto quando há achado.
    - `hermes doctor` mostra o checklist sem itens bloqueantes (`✗`). Itens bloqueantes fazem o
      comando sair com código 2; `!` é só aviso.

O `hermes plan` (o que o CI rodaria neste PR) fica para o próximo passo: ele compara **commits**
(a base com o seu `HEAD`), então só enxerga o `hermes.yml` depois do commit. Rodado antes, ele
falha com `hermes.yml não existe na base nem no head`.

!!! warning "Histórico completo"
    O Hermes precisa do histórico Git inteiro para calcular o plano e a versão. Num clone raso,
    o `plan` falha com código 4. Localmente, rode `git fetch --unshallow` se for o caso. No CI,
    o workflow do engine já usa `fetch-depth: 0`.

## 4. Abra o PR de adoção

Faça commit com uma mensagem no formato Conventional Commits (`tipo: descrição`, veja
[os padrões](../comece-aqui/padroes.md)) e confira o plano, agora que os arquivos estão
commitados:

```bash
git add -A
git commit -m "chore: adota o Hermes"
hermes plan --base origin/main --why   # o que rodaria neste PR e por quê
```

!!! success "✅ Checkpoint"
    `hermes plan --why` lista o target `loja-api` e o motivo (arquivos que mudaram).

Abra o PR. Com um commit só, o `--fill` usa a mensagem dele como **título do PR**, e é o título
que o Hermes confere (`CMT001`):

```bash
git push -u origin chore/adotar-hermes
gh pr create --fill
```

O caller dispara o workflow do engine, que roda `hermes ci`.

!!! success "✅ Checkpoint"
    No PR você vê:

    - o check **`Hermes CI`**, o único que importa para o merge;
    - desde a v0.40.0, um check por gate (`hermes / Política`, `hermes / Segredos`...), cada um
      com o resumo e o log inteiro dele. Eles ajudam a achar um erro, mas o merge depende só do
      `Hermes CI` (veja [Hermes CI vermelho](../guias/diagnosticar-hermes-ci.md));
    - o **comentário do Hermes** no PR (o mesmo conteúdo do resumo do job) com o veredito, os
      gates, o plano e os achados, cada um com "como corrigir";
    - o achado informativo `GOV001`: a base ainda não tem `hermes.yml`, então vale o do PR. Isso só
      acontece na adoção. Depois, a governança sempre vem da branch base (veja
      [por quê](../explicacao/governanca-da-base.md));
    - nenhum `CMT001`. Se ele aparecer, o título do PR está fora do padrão: edite o título pelo
      site ou com `gh pr edit <número> --title "chore: adota o Hermes"`, e o check roda de novo.
      Se o seu `gh` for antigo e o `gh pr edit` falhar com um erro sobre *Projects (classic)*,
      use a API direto: `gh api -X PATCH repos/acme/loja/pulls/<número> -f title='chore: adota o Hermes'`.

Com o `Hermes CI` verde, faça o merge (squash).

Agora que o repositório tem `hermes.yml` na `main`, rode o setup de novo (ou peça ao time da
plataforma) para criar os environments. O ruleset e o squash já foram configurados no passo 2;
se não foram, esta execução também os cria:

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

1. **Plano.** Quais targets o diff afeta e em que ordem. A ordem vem em **ondas** (*waves*):
   cada onda é um grupo de targets que não dependem um do outro e rodam juntos; as bibliotecas
   vêm antes de quem as usa (veja [wave](../referencia/glossario.md#wave)). Aqui há um target só,
   então uma onda só. Um PR que mexe só no `docs/` ou em `*.md` **fora** das pastas dos targets
   não seleciona target nenhum.
2. **Gates** do nível de segurança: `compliance` e `secrets` sempre; em `bronze`, também `sast`,
   `test`, `sca` e `sbom` (veja [níveis e gates](../referencia/niveis-e-gates.md)).
3. **Testes** de cada target selecionado, num contêiner da stack.
4. **Versão prevista** de cada target em "Versões". Um `feat` sobe o MINOR. No PR, a versão é só
   informativa e nunca reprova.

!!! success "✅ Checkpoint"
    O comentário do Hermes (e o resumo do job) mostra `loja-api` selecionado e, em "Versões", `loja-api` com a versão
    prevista `0.1.0` (é a primeira versão: sem tag anterior, o Hermes começa em `0.1.0`).

!!! info "Um gate com ❌ e o `Hermes CI` verde?"
    É o **modo `observe`** do `hermes.yml` (`seguranca.modo`). Nele, os gates de segurança
    (`sast`, `sca`, `sbom`...) rodam e mostram o resultado, mas **só observam**: um ❌ ali fica
    registrado e não trava o merge. Só `compliance` e `secrets` travam em qualquer modo. Serve para
    adotar os gates aos poucos; depois, suba para `warn` ou `block` (veja
    [modo](../referencia/glossario.md#modo-observe-warn-block)).

!!! info "Aviso `DEV001` (ou `DEV004`) em todo PR?"
    Com o [modo desenvolvimento](../guias/modo-dev.md) ativo, na org ou no repositório,
    **toda** execução do Hermes mostra o aviso `DEV001`. Ele só lembra que o modo está ativo e
    não trava nada. Some quando o modo é desligado ou expira. Neste PR de adoção ele ainda não
    aparece pelo bloco do repositório: o `modo_dev` é lido da branch base, que ainda não tem
    `hermes.yml`, e passa a valer depois do merge. Se aparecer o `DEV004`, a org não permite o
    modo por repositório: peça `governanca.modo_dev_no_repo: true` à plataforma ou apague o
    bloco.

Se o `Hermes CI` ficar vermelho, siga [Hermes CI vermelho](../guias/diagnosticar-hermes-ci.md).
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

As duas são internas: o Hermes as usa para achar e reaproveitar a imagem. A versão (`0.1.0`) vai
no relatório e, mais adiante, na etiqueta da candidata e na da liberação.

Em push confiável, a imagem também é assinada com cosign keyless (gate `signature`). Todas as tags
estão na [referência de tags](../referencia/tags.md).

!!! success "✅ Checkpoint"
    Em **Packages** da org aparece `loja-api` com as duas tags no mesmo digest.

!!! note "A imagem nasce privada"
    No GHCR, um pacote novo é criado **privado**: só quem tem acesso à org consegue baixar. Isso
    é o esperado. Para mudar, abra o pacote e vá em **Package settings → Change visibility**.
    Um cluster que vai rodar a imagem privada precisa de um *pull secret* (uma credencial de
    leitura do registry); veja [o cluster local](../guias/cluster-local.md), que mostra como
    passar esse token.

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
    O PR `hermes: promover dev (...)` aparece, fica verde e é mergeado sozinho. Desde a v0.40.0,
    o título termina com a etapa e a versão (`· etapa 2/5 · loja-api ...`), e o PR de código que
    você mergeou ganha o comentário **Caminho até produção**, com `código ✅ → dev ⏳ → ...`.

!!! warning "O PR de dev ficou verde e não entrou sozinho?"
    Confira **Settings → General → Allow auto-merge** no repositório. Desligado, o GitHub não
    deixa o PR entrar sozinho. É sinal de que o `hermes setup org --apply` não rodou com o
    repositório em `governanca.repositorios` (veja o quadro
    ["Não é owner da org?"](#2-prepare-a-org-com-hermes-setup-org)). Por enquanto, faça o merge
    manual do PR e peça o setup ao time da plataforma.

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
de cada target. O Hermes também grava a etiqueta `v0.1.0-rc.1` nas imagens, no mesmo
digest.

O PR fica bloqueado pelo achado **`ACE001`** até alguém que pode aceitar aprovar:

- quem está em `aceite` do ambiente de produção;
- se `aceite` estiver vazio, quem está em `aprovadores` (que, vazio, herda os
  `aprovadores_padrao` da org);
- **o autor do PR não conta**, nem, fora do modo dev, quem participou da mudança
  ([quatro olhos](../guias/aprovar-producao.md#quatro-olhos-quem-conta)).

!!! warning "Quem é o autor deste PR?"
    Neste tutorial, os PRs do Hermes são abertos com o token `HERMES_PAT`, então o GitHub mostra como **autor a
    pessoa dona do token** (veja [autor dos PRs do Hermes](../referencia/glossario.md#autor-dos-prs-do-hermes)).
    O GitHub não deixa o autor aprovar o próprio PR: o botão **Approve** nem aparece para ele.
    Se o token é seu, quem aprova precisa ser **outra pessoa** da lista.

    Está sozinho? Use o [modo desenvolvimento](../guias/modo-dev.md): com ele ativo (o bloco
    `modo_dev` que o `init` gerou, ou o da org), você (estando na lista) coloca a etiqueta **`hermes:aprovado`** no PR e ela vale como
    aprovação, aqui e no passo 10.

**Como o aprovador fica sabendo.** Desde a v0.26.1, o Hermes **pede a revisão** (*review
request*) a quem pode aceitar e menciona essas pessoas (`@usuario`) na descrição do PR. Elas
recebem a notificação e o e-mail do GitHub, e o PR aparece na lista *Review requested* delas. Um
time no formato `org*time` vira um pedido de revisão para o time (`@org/time`). O autor do PR
fica de fora do pedido, porque não pode aprovar.

Quem pode aceitar valida o comportamento em homolog e aprova o PR (**Files changed → Review
changes → Approve**). O caller escuta `pull_request_review`, então o `Hermes CI` é reavaliado
sozinho e fica verde. Faça o merge.

!!! success "✅ Checkpoint"
    Antes da aprovação, o `Hermes CI` do PR da candidata está vermelho com `ACE001` (desde a
    v0.40.0, fica pendente, amarelo, com `aguardando aprovação (ACE001)`: nada a corrigir, só
    falta a aprovação). Depois da aprovação, fica verde sem você rodar nada.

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

Os aprovadores recebem o pedido de revisão e a menção, como no passo 9. Um deles (que não seja
o autor, isto é, o dono do token) aprova. Com o `Hermes CI` verde, faça o merge. Num sandbox com
uma só pessoa, use o [modo desenvolvimento](../guias/modo-dev.md): nele, a etiqueta
`hermes:aprovado` colocada por um aprovador também vale.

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
só `v0.1.0`. Se a versão já existe (a tag já está em outro commit), o Hermes compara o
conteúdo: se é o mesmo, não sai tag nem Release novos; se é outro, o target recebe a próxima
versão livre (desde a v0.40.0). Reexecutar é seguro. Veja [SemVer por target](../explicacao/semver-por-target.md).

## 12. Rollback

Suponha que a versão em produção tem um problema. Abra o rollback manual pelo workflow que o
`init` criou:

```bash
gh workflow run hermes-rollback -f ambiente=prod -f motivo="erro 500 no endpoint raiz"
```

(ou **Actions → hermes-rollback → Run workflow**.)

O Hermes abre **`hermes: rollback prod (<sha7>)`**. Sem `target`, ele volta os targets da última
promoção de prod (aqui, `loja-api`); com `-f target='*'`, todos. Cada overlay volta ao último
digest não rejeitado, tirado do histórico Git do overlay. Em prod, a aprovação continua obrigatória
(`PRD001`), e o digest de destino precisa ter estado numa candidata aceita (`REL002`).

!!! note "Na primeira entrega não há para onde voltar"
    O rollback procura o digest **anterior** no histórico do overlay. Se esta foi a primeira vez
    que `loja-api` entrou em prod, não há digest anterior e o Hermes responde "nenhum digest
    anterior não rejeitado no histórico". Para ver o rollback funcionando, faça mais uma entrega
    (passos 5 a 11) antes.

Aprove e faça o merge. Depois de um merge de rollback, a cadeia de promoção fica suspensa até o
próximo build e o digest que saiu fica em [quarentena](../guias/liberar-quarentena.md). A correção segue o caminho normal: PR, build, dev,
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
