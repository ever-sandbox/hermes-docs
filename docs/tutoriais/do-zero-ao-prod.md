# Do zero à produção

Neste tutorial você prepara uma org do GitHub para o Hermes, adota um repositório e leva uma
mudança do primeiro PR até a liberação em produção. No fim, você faz um rollback.

Você vai passar por todas as etapas do ciclo:

```
setup org ─► init ─► PR de adoção ─► primeiro PR ─► build ─► dev ─► homolog
          ─► candidata (aceite/UAT) ─► prod ─► liberação ─► rollback
```

!!! tip "Faça num sandbox"
    Use uma org de teste ou um repositório que possa ser descartado. O tutorial cria rulesets,
    variables, environments, tags e releases de verdade.

## O que você precisa

| Item | Para quê |
|---|---|
| Uma org no GitHub em que você é **owner** | `hermes setup org` cria variables da org e rulesets |
| [`gh`](https://cli.github.com/) autenticado (`gh auth status`) | O Hermes usa o token do `gh` no setup |
| [`uv`](https://docs.astral.sh/uv/) | Instala o CLI `hermes` |
| O repositório do engine acessível pela org (`<org>/hermes-engine` ou uma cópia) | Os workflows reutilizáveis e o CLI vêm dele |
| Um repositório com **um target** e um `Dockerfile` | O que vamos entregar (veja abaixo) |
| Um token de automação (PAT) | O secret `HERMES_PAT`, que abre os PRs de promoção |

O Hermes descobre os targets pelos marcadores de stack. Na versão atual:

| Stack | Marcador |
|---|---|
| .NET | `*.sln` na raiz do target (ou cada `*.csproj`, sem `.sln`) |
| Java | `pom.xml`, `build.gradle` ou `build.gradle.kts` |
| Angular | `angular.json` |

Para este tutorial, um serviço .NET mínimo na raiz do repositório basta: `Service.csproj`,
`Program.cs` e um `Dockerfile`. O target na raiz do repositório tem o ID `root`. Num monorepo,
o ID segue o padrão de pastas (veja [IDs de target](../referencia/glossario.md#target)).

!!! note "Por que um PAT?"
    PRs abertos com o `GITHUB_TOKEN` do Actions **não disparam** outros workflows. Sem CI, o PR
    de promoção nunca ficaria verde. Por isso o Hermes abre os PRs com o `HERMES_PAT`. Ele
    precisa criar branches, commits, PRs, etiquetas, tags e releases nos repositórios
    governados. Um token *fine-grained* com **Contents** e **Pull requests** em leitura e
    escrita nesses repositórios atende a isso.

## 1. Instale o CLI

Use sempre uma versão fixa do engine (`hermes/vX.Y.Z`). Refs móveis não são aceitas nos
contratos.

```bash
uv tool install git+https://github.com/<org>/hermes-engine@hermes/v0.20.0
hermes --version
```

## 2. Prepare a org com `hermes setup org`

A política da org mora num único arquivo, o `hermes-org.yml`. Crie-o localmente:

```yaml title="hermes-org.yml"
version: 1
engine:
  repo: acme/hermes-engine        # de onde vêm o CLI e os workflows
  ref: hermes/v0.20.0             # versão padrão da org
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

O `hermes setup org` grava esse arquivo no repositório `<org>/.github`. Se a org ainda não tem
esse repositório, crie-o antes:

```bash
gh repo create acme/.github --private --add-readme
```

Veja o plano antes de aplicar. Sem `--apply`, nada muda:

```bash
export GH_TOKEN=$(gh auth token)
hermes setup org acme --config hermes-org.yml
```

A saída lista cada passo com o estado (`ok`, `criar`, `atualizar`, `pular`, `pendente`):

```
[criar    ] acme/.github:hermes-org.yml
[criar    ] variable HERMES_ENGINE_REPO  acme/hermes-engine
[criar    ] variable HERMES_ENGINE_REF  hermes/v0.20.0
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

Aplique o plano:

```bash
hermes setup org acme --config hermes-org.yml --apply
```

Para cada repositório de `governanca.repositorios` que já tem conteúdo, o comando também:

- liga squash merge, auto-merge e "apagar branch depois do merge";
- cria o ruleset `hermes-main` no branch padrão: PR obrigatório, check `Hermes CI` exigido,
  histórico linear, sem force push, sem deleção e sem bypass;
- cria um GitHub Environment para cada ambiente do `hermes.yml` do repositório.

O comando é idempotente. Rode de novo sempre que mudar o `hermes-org.yml` ou adotar um
repositório novo.

## 3. Adote o repositório com `hermes init`

Na raiz do repositório, numa branch nova:

```bash
git switch -c chore/adotar-hermes
hermes init --org ../hermes-org.yml
```

Com `--org`, o `init` lê o engine, a versão e o registry do arquivo da org. Também dá para
passar tudo por flag (`--engine-repo`, `--engine-ref`, `--registry`). O `init` **nunca
sobrescreve** um arquivo existente. Use `--dry-run` para só ver o que seria criado.

Ele cria:

| Arquivo | O que é |
|---|---|
| `hermes.yml` | O contrato do repositório: ciclo de ambientes, nível de segurança e versão do engine |
| `.hermes/waivers.yml` | Lista de exceções, vazia |
| `.github/workflows/hermes.yml` | O caller fino que chama o workflow reutilizável do engine |
| `.github/workflows/hermes-rollback.yml` | O workflow de rollback manual |
| `infra/kubernetes/kustomize/<alvo>/base/` | `kustomization.yaml` e `deployment.yaml` de cada target com `Dockerfile` (só com registry) |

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
      aprovadores: []
      aceite: []

seguranca:
  nivel: bronze               # wood | bronze | silver | gold
  modo: observe               # observe | warn | block

engine:
  ref: hermes/v0.20.0
```

Configure o smoke do target. Sem uma entrada em `alvos.smoke`, o target não tem smoke. Acrescente
ao `hermes.yml`, com a porta e o caminho de health do seu serviço:

```yaml
alvos:
  smoke:
    root:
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

O `doctor` mostra um checklist. Itens bloqueantes saem com código 2.

!!! warning "Histórico completo"
    O Hermes precisa do histórico git inteiro para calcular o plano e a versão. Num clone raso,
    o `plan` falha com código 4. Localmente, rode `git fetch --unshallow` se for o caso. No CI,
    o workflow do engine já usa `fetch-depth: 0`.

## 4. Abra o PR de adoção

Faça commit com uma mensagem no formato Conventional Commits e abra o PR:

```bash
git add -A
git commit -m "chore: adota o Hermes"
git push -u origin chore/adotar-hermes
gh pr create --fill
```

O caller dispara o workflow do engine, que roda `hermes ci`. No PR você vê:

- o check **`Hermes CI`**, o único que importa para o merge;
- o resumo do job com o plano, os gates e os achados, cada um com "como corrigir";
- o achado informativo `GOV001`: a base ainda não tem `hermes.yml`, então vale o do PR. Isso só
  acontece na adoção. Depois, a governança sempre vem da branch base (veja
  [por quê](../explicacao/governanca-da-base.md)).

Com o `Hermes CI` verde, faça o merge com squash.

Agora que o repositório tem `hermes.yml`, rode o setup de novo para criar o ruleset e os
environments:

```bash
hermes setup org acme --config hermes-org.yml --apply
```

## 5. Primeiro PR de código

Faça uma mudança no serviço com um commit `feat`:

```bash
git switch main && git pull
git switch -c feat/saudacao
# edite Program.cs
git commit -am "feat: saudação no endpoint raiz"
git push -u origin feat/saudacao
gh pr create --fill
```

O `Hermes CI` agora roda o ciclo de PR completo:

1. **Plano.** Quais targets o diff afeta e em que ordem (waves). O PR que mexe só em `docs/` ou
   em `*.md` não seleciona target nenhum.
2. **Gates** do nível de segurança: `compliance` e `secrets` sempre; em `bronze`, também
   `sast`, `test`, `sca` e `sbom` (veja [níveis e gates](../referencia/niveis-e-gates.md)).
3. **Testes** de cada target selecionado, num contêiner da stack.
4. **Versão prevista** de cada target em "Versões". Um `feat` sobe o MINOR. No PR, a versão é
   só informativa e nunca reprova.

Se o `Hermes CI` ficar vermelho, siga
[diagnosticar o Hermes CI](../guias/diagnosticar-hermes-ci.md). Com ele verde, faça o merge.

## 6. Build: a imagem é construída uma vez

O merge na `main` dispara o mesmo workflow num push confiável. Agora o `hermes ci --execute`
também constrói e publica a imagem de cada target selecionado em `<registry>/<alvo>`, por
exemplo `ghcr.io/acme/root`.

Cada imagem recebe, no mesmo digest:

| Tag | Exemplo | Para quê |
|---|---|---|
| `hash-<40>` | `hash-3f2a...` | Cache por conteúdo: o próximo build com o mesmo conteúdo reaproveita esta imagem |
| `sha-<12>` | `sha-96783b6f3e17` | Commit que gerou o build |
| `X.Y.Z-build.N.sha7` | `0.1.0-build.42.96783b6` | Versão legível (o `+` do SemVer não é aceito em tags OCI) |

Em push confiável, a imagem também é assinada com cosign keyless (gate `signature`). Todas as
tags estão na [referência de tags](../referencia/tags.md).

## 7. Dev: promoção automática

Logo depois do build, no mesmo job, o `hermes promote` abre o PR **`hermes: promover dev
(<sha7>)`**. Ele muda dois arquivos por target:

- `infra/kubernetes/kustomize/root/overlays/dev/kustomization.yaml`, com a imagem **por
  digest**;
- `infra/kubernetes/kustomize/root/overlays/dev/hermes-origem.yaml`, com o commit, a execução, a
  assinatura e a versão do build.

O ambiente `dev` é `automatico`, então o PR já nasce com auto-merge e entra sozinho quando o
`Hermes CI` passa. Se você usa Argo CD, ele aplica o overlay depois do merge.

!!! note "Aprovações do ruleset"
    O ruleset vale para todo PR na `main`, inclusive os do Hermes. Com
    `governanca.aprovacoes_minimas` maior que 0, o auto-merge também espera essa quantidade de
    aprovações de revisão. Num sandbox com uma pessoa, use `aprovacoes_minimas: 0`.

!!! note "Sem mudança, sem PR"
    O PR de dev só leva digests diferentes dos que já estão em dev. Se o build reaproveitou a
    mesma imagem (por exemplo, numa mudança só de configuração), nenhum PR é aberto.

## 8. Homolog: promoção com merge humano

O merge do PR de dev é um novo push na `main`. O Hermes abre então **`hermes: promover homolog
(<sha7>)`**, com o **mesmo digest** que está em dev. Nada é reconstruído.

`homolog` não é automático: revise e faça o merge. Depois do merge, como `homolog` tem
`smoke: true`, o Hermes roda o smoke do target:

- **passou:** a cadeia segue para a candidata;
- **falhou:** o Hermes abre um PR de rollback de homolog (digest anterior) e não abre a próxima
  etapa.

O resultado do smoke fica no `hermes-report.json` daquele commit e aparece no portal.

## 9. Candidata e aceite (UAT)

Homolog é o ambiente anterior à produção. Com o smoke verde, o Hermes não abre a promoção de
prod direto. Ele abre **`hermes: candidata 1 para prod (<sha7>)`**, com o manifesto
`infra/releases/candidata-1.yaml`:

```yaml title="infra/releases/candidata-1.yaml"
alvos:
  root:
    digest: sha256:f108...
    imagem: ghcr.io/acme/root
    versao: 0.1.0
candidata: 1
commit: 3bef9dc...
de: homolog
para: prod
```

A candidata congela o conjunto que vai para produção: só os digests que diferem de prod, com a
versão de cada target. O Hermes também grava as etiquetas `rc.1` e `v0.1.0-rc.1` nas imagens,
no mesmo digest.

O PR fica bloqueado pelo achado **`ACE001`** até alguém que pode aceitar aprovar:

- quem está em `aceite` do ambiente de produção;
- se `aceite` estiver vazio, quem está em `aprovadores`;
- **o autor do PR não conta.**

Valide o comportamento em homolog e aprove o PR (**Approve** na revisão). O caller escuta
`pull_request_review`, então o `Hermes CI` é reavaliado sozinho e fica verde. Faça o merge.

!!! info "Fechar é reprovar"
    Fechar o PR da candidata sem merge é reprovar a candidata. Se uma candidata nova chegar
    antes do merge, ela substitui a anterior, que é fechada com a etiqueta
    `hermes:substituido`.

## 10. Produção: aprovação de outra pessoa

O merge da candidata abre **`hermes: promover prod com a candidata 1 (<sha7>)`**. O PR leva:

- os overlays de prod com os digests do manifesto;
- o registro de aceite `infra/releases/aceite-candidata-1.yaml` (hash do manifesto, PR e quem
  aceitou);
- o `hermes-origem.yaml` de cada target com `candidata: 1`.

Dois achados protegem este PR:

| Regra | O que exige |
|---|---|
| `PRD001` | APPROVED de um aprovador permitido que não seja o autor |
| `REL002` | Todo digest novo em prod está numa candidata aceita (o CI confere o manifesto e o aceite na API) |

Peça a aprovação. Com o `Hermes CI` verde, faça o merge. Num sandbox com uma só pessoa, use o
[modo desenvolvimento](../guias/modo-dev.md).

## 11. Liberação

O merge do PR de produção dispara a liberação de cada target com versão:

- a tag Git `v0.1.0` no commit do build (o target está na raiz do repositório; num monorepo
  seria `<alvo>/v0.1.0`);
- a tag `v0.1.0` na imagem, no mesmo digest;
- um GitHub Release `root v0.1.0` com as notas desde a versão anterior, agrupadas em quebras,
  novidades e correções.

Confira:

```bash
git fetch --tags && git tag --list
gh release list
```

Num monorepo, cada target tem a própria versão e a tag fica `<alvo>/vX.Y.Z`. Se a tag já
existe em outro commit, o target é pulado sem gravar nada. Reexecutar é seguro. Veja
[SemVer por target](../explicacao/semver-por-target.md).

## 12. Rollback

Suponha que a versão em produção tem um problema. Abra o rollback manual pelo workflow que o
`init` criou:

```bash
gh workflow run hermes-rollback -f ambiente=prod -f motivo="erro 500 no endpoint raiz"
```

(ou **Actions → hermes-rollback → Run workflow**.)

O Hermes abre **`hermes: rollback prod (<sha7>)`**, que devolve cada overlay de prod ao digest
anterior, tirado do histórico git do overlay. Em prod, a aprovação continua obrigatória
(`PRD001`), e o digest de destino precisa ter estado numa candidata aceita (`REL002`).

Aprove e faça o merge. Depois de um merge de rollback, a cadeia de promoção fica suspensa até o
próximo build. A correção segue o caminho normal: PR, build, dev, homolog, candidata, prod.

## O que você viu

- A org ganhou política central (`hermes-org.yml`), variables e um ruleset que ninguém contorna.
- O repositório ganhou um contrato (`hermes.yml`) e um caller sem lógica.
- Cada etapa foi um PR com trilha: promoção, candidata, aceite, produção e rollback.
- O mesmo digest atravessou dev, homolog e prod, e a versão `0.1.0` foi calculada dos commits.

Próximos passos:

- [Adicionar um target](../guias/adicionar-target.md) e trabalhar com monorepo.
- Subir o [nível de segurança](../referencia/niveis-e-gates.md) e passar o modo para `block`.
- Acompanhar tudo pelo [portal](../guias/ler-portal.md).
