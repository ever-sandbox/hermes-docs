# CLI hermes

O CLI `hermes` é o engine. Os workflows só chamam estes comandos. A referência canônica é
[`docs/referencia/cli.md`](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/referencia/cli.md)
no engine; as flags abaixo vêm do código (`src/hermes/entrypoints/`).

```bash
uv tool install git+https://github.com/<org>/hermes-engine@hermes/vX.Y.Z
hermes --version
```

## Resumo

| Comando | O que faz |
|---|---|
| `hermes validate` | Valida `hermes.yml`, `.hermes/waivers.yml` e o piso da org |
| `hermes plan` | Diz quais targets rodam, em que ordem e por quê |
| `hermes init` | Cria os arquivos do Hermes no repositório, sem sobrescrever nada |
| `hermes doctor` | Checklist local: git, contratos, caller, targets, padrão, kustomize |
| `hermes ci` | Ciclo completo de uma execução de CI; grava `hermes-report.json` e o resumo |
| `hermes promote` | Abre o PR de promoção/candidata/produção, roda o smoke e libera versões; com `--ambiente`, abre sob demanda |
| `hermes rollback` | Abre o PR que devolve um ambiente ao digest anterior |
| `hermes status` | Publica o commit status `Hermes CI` |
| `hermes comment` | Cria ou atualiza o comentário do Hermes no PR com o relatório |
| `hermes setup org` | Aplica arquivo da org, variables, rulesets e environments |
| `hermes politicas auditar` | Coleta o estado da org (só leitura) e avalia as políticas no OPA; grava `estado.json` e `conformidade.json` |
| `hermes-schemas` | `export`, `check` e `validate` dos contratos |

## `hermes validate`

```
hermes validate [--repo DIR] [--org hermes-org.yml]
```

Valida a cópia de trabalho. Sai com o [código](codigos-de-saida.md) do achado mais grave.

## `hermes plan`

```
hermes plan --base REV [--head REV] [--why] [--json] [--repo DIR] [--org hermes-org.yml]
```

| Flag | Padrão | Descrição |
|---|---|---|
| `--base` | obrigatório | Commit/branch base. Config, waivers e política vêm daqui |
| `--head` | `HEAD` | Só fornece o diff |
| `--why` | — | Mostra o motivo de cada target |
| `--json` | — | Emite a seção `plan` do `hermes-report.json` |

Um clone raso falha com código 4. Use histórico completo (`fetch-depth: 0`).

Como cada arquivo alterado é classificado:

| Arquivo alterado | Efeito |
|---|---|
| `hermes.yml`, `.hermes/*`, `.github/*`, `global.json`, `Directory.*.props`, `nuget.config` | Todos os targets |
| Dentro de um target | Esse target (o mais profundo) e todos os seus dependentes |
| Raiz de bounded context (`apps/<categoria>/<bc>/`, fora dos subtargets) | Todos os subtargets do contexto |
| `docs/*`, `*.md`, `LICENSE`, `infra/*`, `observability/*` fora de um target | Nenhum target (um `*.md` dentro da pasta de um target conta como "dentro de um target") |
| Qualquer outro | Todos os targets (conservador) |

Selecionar um target não significa reconstruir a imagem: com o mesmo
[hash de conteúdo](../explicacao/cache-por-conteudo.md), a imagem é reaproveitada. Desde a
v0.23.0, mudar só `docs/`, `mkdocs.yml` ou `catalog-info.yaml` no topo da pasta de um target
ainda seleciona o target (testes e scans rodam), mas não muda o hash: a imagem vem do cache e a
versão não sobe.

## `hermes init`

```
hermes init [--produto X] [--engine-repo O/R] [--engine-ref hermes/vX.Y.Z] [--registry R]
            [--nivel wood|bronze|silver|gold] [--modo observe|warn|block] [--dry-run]
            [--dias-modo-dev 1..90 | --sem-modo-dev] [--repo DIR] [--org hermes-org.yml]
```

| Flag | Padrão | Descrição |
|---|---|---|
| `--produto` | do `hermes.yml` existente, senão o nome da pasta | Nome do produto |
| `--engine-repo` | `engine.repo` do `--org` | Obrigatório sem `--org` |
| `--engine-ref` | `engine.ref` do `--org`, senão `hermes/v<versão do CLI>` | Versão fixa |
| `--registry` | `registry` do `--org` | Sem registry, a base do Kustomize não é gerada |
| `--nivel` | `bronze` | Nível de segurança inicial |
| `--modo` | `observe` | Modo de adoção inicial |
| `--dias-modo-dev` | `90` | Validade, em dias (1 a 90), do bloco `modo_dev` gerado no `hermes.yml` (desde a `hermes/v0.27.0`) |
| `--sem-modo-dev` | — | Não gera o bloco `modo_dev`: o projeto não começa em modo desenvolvimento (desde a `hermes/v0.27.0`) |
| `--dry-run` | — | Só mostra o que seria criado |

Cria `hermes.yml`, `.hermes/waivers.yml`, `.github/workflows/hermes.yml`,
`.github/workflows/hermes-rollback.yml`, `.github/workflows/hermes-promover.yml` (desde a v0.25.0) e, com registry, `infra/kubernetes/kustomize/<alvo>/base/`
(`kustomization.yaml` e `deployment.yaml`) para cada target com `Dockerfile`. **Nunca
sobrescreve.** Sempre sai com 0 quando conclui.

Desde a `hermes/v0.27.0`, o `hermes.yml` gerado já vem com o bloco `modo_dev` (expira daqui a 90
dias): o projeto nasce em [modo desenvolvimento](../guias/modo-dev.md), que só vale se a org
permitir (`governanca.modo_dev_no_repo: true`). Sem a permissão, o bloco é ignorado com o aviso
`DEV004`.

## `hermes doctor`

```
hermes doctor [--repo DIR] [--org hermes-org.yml]
```

| Verificação | O que confere |
|---|---|
| `git` | Repositório com histórico completo |
| `contratos` | `hermes.yml` e waivers válidos |
| `caller` | `.github/workflows/hermes.yml` existe, chama o workflow do engine na versão do `hermes.yml` e tem `id-token: write` |
| `alvos` | Targets encontrados e as stacks |
| `padrão` | Targets nas pastas do padrão de monorepo (aviso) |
| `kustomize` | Todo target implantável tem base do Kustomize |

Sai com 2 se alguma verificação bloqueante falhar.

## `hermes ci`

```
hermes ci [--report F] [--engine-ref R] [--org hermes-org.yml] [--execute] [--registry R]
          [--repo DIR] [--base REV] [--head REV]
```

| Flag | Padrão | Descrição |
|---|---|---|
| `--report` | `hermes-report.json` | Onde gravar o relatório |
| `--engine-ref` | `local` | Ref do engine registrada no relatório |
| `--org` | — | `hermes-org.yml` local. No CI, sem a flag, lê `<org>/.github:hermes-org.yml` |
| `--execute` | — | Roda testes e scans em contêiner (Dagger) |
| `--registry` | — | Prefixo das imagens. Só publica em push confiável no branch padrão |
| `--base`, `--head` | — | Só local: base e head da comparação |

No CI, lê o evento das variáveis `GITHUB_*`. Grava o resumo em `GITHUB_STEP_SUMMARY` (ou na saída
padrão, localmente). Em PRs, também avalia `CMT001` (título do PR, desde a v0.21.0), `PRD001`,
`ACE001`, `REL001`, `REL002` e `ENV001` (ambiente congelado, desde a v0.23.0). Desde a v0.24.0,
na fila de merge (`merge_group`), descobre o PR pela branch `gh-readonly-queue/<base>/pr-<N>-<sha>`
e roda essas mesmas regras contra a `main` atual.

## `hermes promote`

```
hermes promote [--report F] [--repo DIR] [--base REV] [--head REV]
```

Roda depois do `hermes ci`, no mesmo job. Só age em push confiável no branch padrão. Requer
`HERMES_TOKEN` (sem ele, sai com 4: PR aberto com `GITHUB_TOKEN` não dispara o CI). Conforme o
que entrou na `main`:

| O que entrou | O que o `promote` faz |
|---|---|
| Build com digests novos | Abre `hermes: promover <1º ambiente> (<sha7>)` |
| Merge de uma promoção para X | Roda o smoke de X (se `smoke: true`); abre a promoção do ambiente seguinte com o mesmo digest |
| Merge de promoção para o ambiente anterior à produção | Abre `hermes: candidata <N> para <prod> (<sha7>)`, só com os targets cujo digest difere do de produção, e grava `rc.<N>` e `vX.Y.Z-rc.<N>`. Se nada difere: "nada a liberar" |
| Merge de uma candidata | Abre `hermes: promover <prod> com a candidata <N> (<sha7>)` |
| Ambiente de destino em `ciclo.entrega.pausar` | Não abre promoção, candidata nem PR de produção (desde a v0.21.0, nem para uma candidata aberta antes do congelamento); a cadeia para ali |
| Merge do PR de produção | Libera: tag Git, tag `vX.Y.Z` na imagem e GitHub Release |
| Smoke falhou | Abre o PR de rollback e não abre a etapa seguinte |
| Merge de um rollback | Suspende a cadeia até o próximo build |

Grava `smoke` e `delivery` no relatório. Se o smoke não puder rodar (infraestrutura), nada é
promovido e sai com 4.

### Sob demanda: `hermes promote --ambiente`

```
hermes promote --ambiente X [--target T]... [--motivo M] [--repo DIR]
```

Desde a v0.25.0. Abre agora o mesmo PR que a cadeia abriria para o ambiente `X`, com os digests
que estão hoje no ambiente de origem (`promove_de`). Para o ambiente de produção, abre a
candidata. É o que o workflow `hermes-promover.yml` (e o botão **Promover** do portal) roda.
Veja o [guia](../guias/promover-sob-demanda.md).

| Código | Quando |
|---|---|
| 0 | PR aberto ou atualizado, ou "nada a promover" |
| 2 | Ambiente inexistente, sem `promove_de`, ou target sem imagem na origem |
| 3 | Ambiente congelado em `ciclo.entrega.pausar` |
| 4 | Sem `HERMES_TOKEN` ou falha da API do GitHub |

## `hermes rollback`

```
hermes rollback --ambiente X [--target T]... [--motivo M] [--repo DIR]
```

| Flag | Padrão | Descrição |
|---|---|---|
| `--ambiente` | obrigatório | Ambiente do `hermes.yml` |
| `--target` | todos com overlay no ambiente | Repita para vários |
| `--motivo` | `rollback solicitado manualmente` | Vai para o corpo do PR |

Requer `HERMES_TOKEN`. Ambiente inexistente sai com 2.

## `hermes status`

```
hermes status [--repo DIR]
```

Lê `NEEDS_JSON` (o `toJSON(needs)` do Actions) e publica o commit status de contexto `Hermes CI`:
`success` só se todos os jobs terminaram com `success`. Job pulado conta como falha.

## `hermes comment`

```
hermes comment [--report hermes-report.json] [--org hermes-org.yml] [--repo DIR]
```

Desde a v0.22.0. Lê o `hermes-report.json` e mantém **um único comentário** do Hermes no PR: na
primeira execução cria, nas seguintes atualiza o mesmo (ele é reconhecido pelo marcador
`<!-- hermes:relatorio -->`). O conteúdo é o mesmo do resumo do job: veredito, bloqueios com
"como corrigir", avisos, gates e, recolhidos, plano, versões e informações. Veja
[como ler o comentário](../guias/diagnosticar-hermes-ci.md#como-ler-o-comentario-do-hermes-no-seu-pr).

| Flag | Padrão | Descrição |
|---|---|---|
| `--report` | `hermes-report.json` | Relatório gravado pelo `hermes ci` |
| `--org` | — | `hermes-org.yml` local (para o bloco `identidade`). No CI, lê `<org>/.github:hermes-org.yml` |

Exige o `HERMES_TOKEN`. **Sempre sai com 0**: sem PR, sem token
ou sem relatório, só avisa que não publicou; se a API do GitHub recusar, também só avisa. O
comentário nunca reprova o check. No workflow reutilizável, roda num passo separado do
`hermes ci`, nos eventos `pull_request` e `pull_request_review` (veja [Workflows](workflows.md)).

## `hermes setup org`

```
hermes setup org ORG --config hermes-org.yml [--apply]
```

Requer `GH_TOKEN` (por exemplo, `export GH_TOKEN=$(gh auth token)`). Sem `--apply`, só mostra o
plano. É idempotente. Desde a v0.21.0, deixa só o squash ligado nos repositórios (desliga merge
commit e rebase). Desde a v0.23.0, o squash usa o título e o corpo do PR como mensagem do commit
(`squash_merge_commit_title=PR_TITLE` e `squash_merge_commit_message=PR_BODY`); repositórios
configurados antes precisam de um novo `--apply`. Veja o que ele aplica na [referência do hermes-org.yml](hermes-org-yml.md#o-que-hermes-setup-org-aplica).

## `hermes politicas auditar`

```
hermes politicas auditar --org ORG --catalogo catalogo.yml --regras DIR --saida DIR
                         [--opa container|local] [--apenas-coletar]
```

Desde a `hermes/v0.28.0` ([ADR 0023](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0023-politicas-da-org.md)).
Requer `GH_TOKEN`, com leitura da org (de um owner, para ver permissões e pacotes). Só faz
chamadas `GET`: não muda nada na org. Grava o retrato da org em `<saida>/estado.json`, entrega
catálogo e estado ao OPA e grava o resultado, como veio, em `<saida>/conformidade.json`. Mostra
a contagem por status e as regras não conformes por domínio.

| Flag | Padrão | Descrição |
|---|---|---|
| `--org` | obrigatório | Org do GitHub auditada |
| `--catalogo` | obrigatório | O `catalogo.yml` com a política e os parâmetros da org |
| `--regras` | obrigatório | Pasta `policy/` do [`hermes-politicas`](https://github.com/ever-sandbox/hermes-politicas) (checagens em Rego) |
| `--saida` | obrigatório | Onde gravar os JSON |
| `--opa` | `container` | `container`: OPA de uma imagem fixada por digest, via Dagger. `local`: o `opa` (1.x) do `PATH` |
| `--apenas-coletar` | — | Só grava o `estado.json` |

Sai com `0` mesmo com regras não conformes (é auditoria); `2` para catálogo ou pasta de regras
inválidos; `4` para falha do GitHub ou do OPA. Como ler o resultado está em
[Auditar as políticas da organização](../guias/politicas-da-org.md).

## `hermes-schemas`

```
hermes-schemas export|check|validate
```

Gera os JSON Schemas a partir dos modelos, confere se estão em dia e valida arquivos contra eles.

## Variáveis de ambiente

| Variável | Usada por | Para quê |
|---|---|---|
| `GITHUB_TOKEN` | `ci`, `promote`, `status` | API do GitHub, registry (publicar e etiquetar imagens) |
| `HERMES_TOKEN` | `promote`, `rollback`, `comment` | Abrir PRs que disparam o CI e escrever o comentário do relatório (vem do secret `HERMES_PAT`) |
| `GH_TOKEN` | `setup org`, `politicas auditar` | Administração da org; leitura da org na auditoria de políticas |
| `NEEDS_JSON` | `status` | Resultado dos jobs |
| `HERMES_ENGINE_REPO` | `ci` | Repositório do engine quando não há `hermes-org.yml` |
| `GITHUB_*` | todos no CI | Evento, commit, repositório e execução |
