# CLI hermes

O CLI `hermes` é o engine. Os workflows só chamam estes comandos. A referência canônica é
[`docs/referencia/cli.md`]({hermes_github}/hermes-engine/blob/main/docs/referencia/cli.md)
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
| `hermes novo` | Cria um repositório novo (monorepo ou single repo) pronto para o Hermes e seguro desde o primeiro commit; sem `--apply`, só mostra o plano (desde a v0.43.0) |
| `hermes novo-pedido validar` · `decidir` · `extrair` · `concluir` | Pedido de repositório por issue no `.github`: plano ou erro na issue, `/aprovar` e `/recusar` de um admin, e o resultado (desde a v0.43.0) |
| `hermes ci` | Ciclo completo de uma execução de CI; grava `hermes-report.json` e o resumo. Com `--gate`, só as regras ou um gate (desde a v0.40.0) |
| `hermes relatorio juntar` | No job Relatório: junta as partes de cada job de gate num `hermes-report.json` (desde a v0.40.0) |
| `hermes leitura` | No CI, com `.github` privado ou aprovador por time: lê o `hermes-org.yml` e os times com o App Leitura, antes do código do PR, e revoga o token (desde a v0.34.0) |
| `hermes assinar` | Assina as imagens do relatório, num job próprio (desde a v0.32.0) |
| `hermes promote` | Abre o PR de promoção/candidata/produção, roda o smoke e libera versões; com `--ambiente`, abre sob demanda |
| `hermes rollback` | Abre o PR que devolve um ambiente ao último digest não rejeitado, ou ao digest pedido |
| `hermes quarentena` | Lista os digests rejeitados por rollback e o arquivo que libera cada um (desde a v0.33.0) |
| `hermes ambientes` | Mostra o que roda em cada ambiente (versão e digest de cada target) e, com token, o que espera alguém (desde a v0.40.0) |
| `hermes metricas` | DORA (lead time do merge até produção, entregas, taxa de falha, MTTR) e indicadores trunk-based (tamanho do PR, idade da branch, % do tempo com a `main` verde, o que `TBD001`–`TBD003` teriam bloqueado) (desde a v0.41.0) |
| `hermes status` | Publica o commit status `Hermes CI` |
| `hermes comment` | Cria ou atualiza o comentário do Hermes no PR com o relatório |
| `hermes apps criar` | Cria os três GitHub Apps do Hermes pelo navegador (desde a v0.32.0) |
| `hermes apps conferir` | Compara as permissões e os repositórios dos Apps com o esperado (desde a v0.32.0) |
| `hermes apps registrar` | Registra um App que já existe, ou o nome novo de um já registrado (desde a v0.34.0) |
| `hermes setup org` | Aplica arquivo da org, variables, rulesets e environments |
| `hermes notificar teste` | Manda um aviso de exemplo para um canal do Teams |
| `hermes bump` | Abre, um anel de cada vez, os PRs que levam uma versão nova do engine aos repositórios da org (desde a v0.42.0) |
| `hermes org simular` | Mostra o efeito de um `hermes-org.yml` novo em cada repositório da org, antes do merge (desde a v0.42.0) |
| `hermes quebra-vidro` | No push da `main`: abre a issue de pós-mortem de cada commit que entrou sem PR ou sem o `Hermes CI` verde (desde a v0.42.0) |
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

Desde a v0.33.0, num push que publica, o plano seleciona também os targets que **ainda não chegaram ao
primeiro ambiente** (push anterior que falhou, foi cancelado ou promoção que espera o merge). O motivo
aparece em `reasons`, com `resumed: true` no relatório.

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
            [--repositorio NOME] [--nivel wood|bronze|silver|gold] [--modo observe|warn|block] [--dry-run]
            [--dias-modo-dev 1..90 | --sem-modo-dev] [--repo DIR] [--org hermes-org.yml]
```

| Flag | Padrão | Descrição |
|---|---|---|
| `--produto` | do `hermes.yml` existente, senão o nome da pasta | Nome do produto |
| `--engine-repo` | `engine.repo` do `--org` | Obrigatório sem `--org` |
| `--engine-ref` | `engine.ref` do `--org`, senão `hermes/v<versão do CLI>` | Versão fixa |
| `--registry` | `registry` do `--org` | Sem registry, a base do Kustomize não é gerada |
| `--repositorio` | o nome da pasta | Nome do repositório no GitHub: a imagem da base é `<registry>/<repositório>/<alvo>` (desde a v0.44.0) |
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
| `caller` | `.github/workflows/hermes.yml` existe, chama o workflow do engine na versão do `hermes.yml` e tem `id-token: write`, desde a v0.32.0 `pull-requests: write` e, desde a v0.35.0, `deployments: read` |
| `promover` | Existe o `hermes-promover.yml` (aviso) |
| `teams` | Os callers repassam os secrets do Teams (aviso) |
| `app` | Os callers repassam a chave do App Hermes Entrega (aviso, desde a v0.32.0) |
| `alvos` | Targets encontrados e as stacks |
| `padrão` | Targets nas pastas do padrão de monorepo (aviso) |
| `kustomize` | Todo target implantável tem base do Kustomize |

Sai com 2 se alguma verificação bloqueante falhar.

## `hermes novo`

```
hermes novo --spec novo.json --org ORG [--config hermes-org.yml] [--apply]
            [--issue N --issue-repo OWNER/REPO] [--saida-md ARQ] [--materializar DIR]
            [--versao-engine X.Y.Z]
```

Desde a v0.43.0 ([ADR 0038](../explicacao/adrs.md)). Cria, a partir de um pedido em JSON, um
repositório inteiro no padrão: `hermes.yml`, callers, `CODEOWNERS`, app mínimo com teste e
`Dockerfile` por stack, Kustomize, banco, `Makefile`, Dev Container e skills de IA. Sem `--apply`,
só valida e mostra o plano; com `--apply` (requer `GH_TOKEN`, de preferência o da App Hermes
Governança), cria o repositório, liga push protection e Dependabot e abre o PR de governança no
`.github`. As opções, o formato do pedido e o que é gerado estão em
[Pedido de repositório](novo-repositorio.md).

## `hermes novo-pedido`

```
hermes novo-pedido validar|decidir|extrair|concluir
```

Desde a v0.43.0. Roda no workflow `hermes-novo-repo` do `.github`, a partir do evento do Actions,
e não é para uso local:

| Subcomando | Quando | O que faz |
|---|---|---|
| `validar` | Issue `hermes: criar <nome>` aberta ou editada | Lê o pedido do corpo, troca `pedido_por` pelo autor da issue e publica o plano (ou o erro, com a etiqueta `invalido`) |
| `decidir` | Comentário `/aprovar` ou `/recusar <motivo>` | Confere se é um admin (`administradores`) e se não é o autor do pedido; põe `aprovado` e `criando`, ou `recusado` e fecha |
| `extrair` | Job de criação | Entrega o pedido aceito ao `hermes novo --apply` |
| `concluir` | Fim da criação | Põe `pronto` e fecha a issue, ou comenta a falha e tira `criando` |

Veja [Criar um repositório](../guias/criar-repositorio.md) e
[Pedido por issue](novo-repositorio.md#pedido-por-issue-hermes-novo-pedido).

## `hermes ci`

```
hermes ci [--report F] [--engine-ref R] [--org hermes-org.yml] [--execute] [--registry R]
          [--gate G] [--repo DIR] [--base REV] [--head REV]
```

| Flag | Padrão | Descrição |
|---|---|---|
| `--report` | `hermes-report.json` | Onde gravar o relatório |
| `--engine-ref` | `local` | Ref do engine registrada no relatório |
| `--org` | — | `hermes-org.yml` local. No CI, sem a flag, lê `<org>/.github:hermes-org.yml` |
| `--execute` | — | Roda testes e scans em contêiner (Dagger) |
| `--registry` | — | Raiz das imagens: cada target publica em `<raiz>/<repositório>/<alvo>` (desde a v0.44.0). Só publica em push confiável no branch padrão |
| `--gate` | — | Desde a v0.40.0. `politica`: avalia só as regras, o plano e as versões, e grava a saída `gates` (os jobs de gate que rodam). `secrets`, `sast`, `vulnerability`, `sca`, `sbom`, `test`, `signature` ou `build`: roda só esse gate, com o log inteiro em grupos e anotações na linha. Sem a flag, tudo num processo só, como antes |
| `--base`, `--head` | — | Só local: base e head da comparação |

No CI, lê o evento das variáveis `GITHUB_*`. Grava o resumo em `GITHUB_STEP_SUMMARY` (ou na saída
padrão, localmente). Em PRs, também avalia `CMT001` (título do PR, desde a v0.21.0), `PRD001`,
`ACE001`, `REL001`, `REL002`, `ENV001` (ambiente congelado, desde a v0.23.0) e, desde a v0.33.0,
`GOV010`, `QUA001` a `QUA003` e o render de produção. Desde a v0.36.0, também o aviso `REL003`
(versão já liberada com outro conteúdo; desde a v0.40.0, o target recebe a próxima versão livre na
liberação). Desde a v0.24.0,
na fila de merge (`merge_group`), descobre o PR pela branch `gh-readonly-queue/<base>/pr-<N>-<sha>`
e roda essas mesmas regras contra a `main` atual.

**Reexecução de um run antigo** (desde a v0.34.0). O botão **Re-run** do GitHub repete o evento da
época. O `hermes ci` relê o PR pela API: título, corpo e autor são os de agora. Ele **recusa** (código
2) e pede uma execução nova quando o evento é de outro commit, quando o PR mudou de base ou quando o
`hermes.yml` ou o `.hermes/waivers.yml` da base mudou desde o evento. Nesse caso, atualize a branch do
PR, ou feche e reabra.

## `hermes leitura`

```
hermes leitura
```

Desde a v0.34.0. Só no CI, no job de plano e gates (desde a v0.40.0, na Política e em cada job de gate), **antes** do checkout do código do PR: lê o
`hermes-org.yml` e os membros dos times com o token do App Hermes Leitura (`HERMES_TOKEN_LEITURA`),
grava o resultado num arquivo da execução e revoga o token. O `hermes ci` lê esse arquivo e nunca
recebe o token nem a chave. Você não roda este comando à mão: o workflow `ci.yml` já o chama. Veja
[`.github` privado](../guias/configurar-apps.md#github-privado).

## `hermes relatorio juntar`

```
hermes relatorio juntar [--partes DIR] [--report F]
```

Desde a v0.40.0. Só no CI, no job **Relatório**: junta os `hermes-report-<job>.json` que cada job de
gate deixou na pasta num `hermes-report.json`, com o contrato de sempre. Cada gate leva os achados
dele e a duração (`seconds`). A variável `HERMES_GATES` diz quais gates eram esperados: um gate sem
parte (job cancelado ou morto) vira `INF001`, nunca aprovação. Sai com o código do relatório
juntado. Não roda código do PR. Você não roda este comando à mão.

## `hermes promote`

```
hermes promote [--report F] [--repo DIR] [--base REV] [--head REV]
```

Desde a v0.32.0, roda num job próprio (`entrega`), depois do `assinar`. Só age em push confiável no
branch padrão (e em push de [linha de manutenção](../guias/linha-de-manutencao.md) ligada, em que
abre o PR urgente). Confere o relatório que veio do outro job (`HERMES_RELATORIO_SHA256`). Requer
`HERMES_TOKEN`: o token do App Hermes Entrega ou o PAT de reserva (sem ele, sai com 4; o
`GITHUB_TOKEN` é sempre recusado, porque PR aberto com ele não dispara o CI). Conforme o que entrou
na `main`:

| O que entrou | O que o `promote` faz |
|---|---|
| Build com digests novos | Abre `hermes: promover <1º ambiente> (<sha7>)`. Desde a v0.33.0, leva também o que um push anterior não entregou |
| Push com o merge de um PR de código, ou que muda a etapa de um PR de código recente | Atualiza o comentário **Caminho até produção** desse PR (desde a v0.40.0; veja abaixo) |
| Merge de uma promoção para X | Roda o smoke de X (se `smoke: true`); abre a promoção do ambiente seguinte com o mesmo digest |
| Merge de promoção para o ambiente anterior à produção | Abre `hermes: candidata <N> para <prod> (<sha7>)`, só com os targets cujo digest difere do de produção, e grava `vX.Y.Z-rc.<N>` (desde a v0.40.0; target sem versão ganha `rc.<N>`). Se nada difere: "nada a liberar" |
| Merge de uma candidata | Abre `hermes: promover <prod> com a candidata <N> (<sha7>)` |
| Ambiente de destino em `ciclo.entrega.pausar` | Não abre promoção, candidata nem PR de produção (desde a v0.21.0, nem para uma candidata aberta antes do congelamento); a cadeia para ali |
| Merge do PR de produção | Libera: tag Git, tag `vX.Y.Z` na imagem e GitHub Release. Desde a v0.40.0, se a versão já tem tag em outro commit, compara o conteúdo: igual, vai sem tag nem Release novos; diferente, usa a próxima versão livre. Desde a v0.34.0, a marca de "liberado" é o **Release**: se a execução morre entre a tag e o Release, o push seguinte termina |
| Smoke falhou | Abre o PR de rollback só dos targets que falharam e não abre a etapa seguinte deles. Desde a v0.34.0, o smoke testa só o que a promoção mudou (e o que ficou sem teste) |
| Merge de um rollback | Suspende a cadeia até o próximo build e roda o smoke dos targets que voltaram (desde a v0.33.0; falha só avisa) |
| Merge de promoção ou rollback com [`implantacao.confirmar`](hermes-yml.md#cicloimplantacao) | **Antes** do smoke, do próximo passo e da Release, espera o GitHub Deployment `success` que o CD posta (consulta a cada 15 s, até `prazo_minutos` contados do merge). Sem ele: `DPL001`, sai com 1 e nada segue, sem rollback automático (desde a v0.35.0) |

Desde a v0.33.0 ([ADR 0028]({hermes_github}/hermes-engine/blob/main/docs/adr/0028-entrega-reconciliada.md)), tudo é calculado da **ponta da
`main` na hora da entrega**:

- o PR novo leva os targets do que ele substitui; o que sai aparece em **Fora deste PR**, com o motivo;
- uma execução antiga (lenta ou reexecutada) não desfaz nem fecha o PR de um commit mais novo;
- a etapa de um merge de promoção ou candidata que falhou (ou ficou 2 horas sem status) é feita pela
  próxima execução;
- digest em quarentena fica de fora;
- desde a v0.34.0, cada PR do Hermes é gravado num **commit só** (antes, um por arquivo); nada
  diferente = nenhum commit novo.

Grava `smoke` e `delivery` no relatório. Se o smoke não puder rodar (infraestrutura), nada é
promovido e sai com 4.

Desde a v0.40.0 ([ADR 0034]({hermes_github}/hermes-engine/blob/main/docs/adr/0034-promocao-legivel.md)):

- **Títulos.** O começo não muda (`hermes: promover <env> (<sha7>)`,
  `hermes: candidata <N> para <env> (<sha7>)`); o fim ganha a etapa e as versões:
  `hermes: promover homolog (abc1234) · etapa 3/5 · loja-api 1.3.2 → 1.4.0`. Até dois targets;
  depois, `+N`.
- **Corpo.** A linha **Caminho (etapa N/M)**, a versão de antes e a de agora de cada target
  (`1.3.2 → 1.4.0`) e a tabela **O que acontece**: quem aprova, o que acontece depois do merge
  e como voltar atrás (workflow `hermes-rollback`; na candidata, fechar o PR).
- **Caminho no PR de código.** A cada push na branch padrão, olha os 30 commits mais recentes e
  atualiza o comentário **Caminho até produção** dos PRs de código que mudaram de etapa: as
  etapas (`código ✅ → dev ✅ → homolog ⏳ → candidata ○ → prod ○`), a versão de cada target e o
  próximo passo, com o número do PR e quem precisa agir. Só PRs que entraram por squash com
  `(#N)` no fim do assunto e que mudaram um target com imagem. Falha ao escrever vira um aviso
  no log (`⚠ caminho do PR #N não atualizado: ...`); nunca para a entrega.

### Sob demanda: `hermes promote --ambiente`

```
hermes promote --ambiente X [--target T]... [--motivo M] [--repo DIR]
```

Desde a v0.25.0. Abre agora o mesmo PR que a cadeia abriria para o ambiente `X`, com os digests
que estão hoje no ambiente de origem (`promove_de`). Para o ambiente de produção, abre a
candidata. É o que o workflow `hermes-promover.yml` (e o botão **Promover** do portal) roda.
Veja o [guia](../guias/promover-sob-demanda.md).

Fora do Actions (desde a v0.34.0), este comando e o `hermes rollback` agem no repositório do remote
`origin` do clone (github.com) e na branch padrão dele, ou em `GITHUB_REPOSITORY=owner/nome`. Sem
nenhum dos dois, saem com 2 e a explicação.

| Código | Quando |
|---|---|
| 0 | PR aberto ou atualizado, ou "nada a promover" |
| 2 | Ambiente inexistente, sem `promove_de`, ou target sem imagem na origem |
| 3 | Ambiente congelado em `ciclo.entrega.pausar`, target pedido em quarentena, token recusado pela org (`permitir_pat: false`) ou disparo fora da branch padrão (desde a v0.32.0) |
| 4 | Sem `HERMES_TOKEN`, `hermes-org.yml` ilegível ou falha da API do GitHub |

## `hermes rollback`

```
hermes rollback --ambiente X [--target T]... [--digest D] [--motivo M] [--repo DIR]
```

| Flag | Padrão | Descrição |
|---|---|---|
| `--ambiente` | obrigatório | Ambiente do `hermes.yml` |
| `--target` | os da última promoção em vigor | Repita ou separe por vírgula. Sem a flag, voltam os targets que a última promoção ainda em vigor pôs no ambiente; `*` volta todos (desde a v0.34.0; antes, sem a flag voltavam todos) |
| `--digest` | o último não rejeitado | Digest completo que o target já usou no ambiente; exige exatamente um target (desde a v0.33.0) |
| `--motivo` | `rollback solicitado manualmente` | Vai para o corpo do PR |

Requer `HERMES_TOKEN`. Ambiente inexistente sai com 2. No Actions, só vale a partir da **branch
padrão**: outra branch sai com 3 (desde a v0.32.0). Também saem com 3: target sem overlay, digest
inválido, nunca usado, em quarentena ou já em uso, e reexecução de um pedido antigo depois que o
ambiente mudou (desde a v0.33.0).

## `hermes quarentena`

```
hermes quarentena [--rev HEAD] [--repo DIR]
```

Desde a v0.33.0. Só lê o Git: lista cada digest rejeitado por rollback (ambiente, target e o commit do
rollback) e o arquivo pronto para liberá-lo. Rode na `main` atualizada, com histórico completo. Sem
nada, diz `nenhum digest em quarentena`. Veja
[Liberar um digest em quarentena](../guias/liberar-quarentena.md).

## `hermes ambientes`

```
hermes ambientes [--repo DIR] [--json]
```

Desde a v0.40.0. Mostra a matriz de targets por ambiente: a versão e o começo do digest de cada
um, lidos dos overlays e do `hermes-origem.yaml` do clone (`--repo`, padrão: a pasta atual). Rode
na branch padrão atualizada. Os ambientes saem na ordem do ciclo.

```text
| Target | dev | homolog | prod |
|---|---|---|---|
| `loja-api` | 1.4.0 · `e6209169297c` | 1.3.2 · `9b1f0c2d4e5a` | 1.3.2 · `9b1f0c2d4e5a` |

Esperando alguém:

- **homolog**: merge manual do PR #212 (qualquer pessoa com acesso de escrita)
```

`—` quer dizer que o target não está naquele ambiente. Com um token (`GITHUB_TOKEN` ou
`HERMES_TOKEN`), lista também **Esperando alguém**: o PR aberto do Hermes de cada etapa e quem
aprova ou faz o merge. Sem PR aberto, diz `Nada esperando aprovação ou merge.` Sem token (ou se
a API falhar), a lista some e a matriz sai do mesmo jeito.

Com `--json`, a mesma informação para scripts:

```json
{
  "ambientes": ["dev", "homolog", "prod"],
  "alvos": {
    "loja-api": {
      "dev": {"versao": "1.4.0", "digest": "sha256:e620..."},
      "homolog": {"versao": "1.3.2", "digest": "sha256:9b1f..."},
      "prod": {"versao": "1.3.2", "digest": "sha256:9b1f..."}
    }
  },
  "esperando": [
    {"etapa": "homolog", "pr": 212, "o_que": "merge manual do PR #212 (qualquer pessoa com acesso de escrita)"}
  ]
}
```

`versao` é `null` quando não se sabe a versão do target ali (sem `hermes-origem.yaml` ou sem versão nele). A `etapa` da
candidata aparece como `candidata para prod`. Sem `hermes.yml` (ou com ele inválido), sai com 2.

## `hermes metricas`

```
hermes metricas [--repo DIR] [--dias 30] [--json] [--saida ARQ] [--sem-github]
```

Desde a v0.41.0. Calcula as métricas de entrega do repositório numa janela (padrão: 30 dias). O
que cada número quer dizer está em [Métricas (DORA)](../guias/metricas.md).

- **Do git** (sempre): lead time do merge até produção, entregas em produção, taxa de falha,
  MTTR e tamanho dos PRs. Rode num clone completo (`fetch-depth: 0`), na branch padrão
  atualizada. Precisa do `hermes.yml` (os ambientes de produção saem dele).
- **Do GitHub** (com `GH_TOKEN` ou `GITHUB_TOKEN`): idade das branches, % do tempo com a `main`
  verde e quantos PRs entraram com ela vermelha. Sem token, ou com `--sem-github`, esses números
  ficam `—`. Uma leitura que falha vira "não se sabe", nunca erro.
- Os limites do "teriam bloqueado" vêm do bloco `trunk` (org e `hermes.yml`). Com token
  (`GH_TOKEN` basta), o `hermes-org.yml` é lido do `.github` da org; sem token, valem o
  `hermes.yml` e os padrões. O "teriam bloqueado" é uma estimativa: veja
  [Métricas (DORA)](../guias/metricas.md#leia-com-cuidado).
- `--json` imprime o documento; `--saida` grava o mesmo JSON num arquivo (é o que o job
  `metricas` do CI publica como artefato `hermes-metricas` e o portal lê).
- No Actions, o resumo em tabela vai para o resumo do job; no terminal, para a tela.
- Sai com 0. Sem `hermes.yml` ou com ele inválido, sai com 2.

```bash
GH_TOKEN=$(gh auth token) hermes metricas --repo .
```

## `hermes assinar`

```
hermes assinar [--report hermes-report.json] [--repo DIR]
```

Desde a v0.32.0. Roda no job `assinar`, o único com permissão de assinar (`id-token: write`). Não
constrói nada: confere o relatório do job anterior e assina os digests que estão nele. Veja
[Assinatura das imagens](../explicacao/assinatura.md).

## `hermes status`

```
hermes status [--repo DIR]
```

Lê `NEEDS_JSON` (o `toJSON(needs)` do Actions) e publica o commit status de contexto `Hermes CI`:
`success` só se tudo o que era devido terminou com `success`. Job pulado conta como falha, menos
`assinar` e `entrega` num evento que não entrega nada (um PR, por exemplo), que precisam estar
pulados. Desde a v0.32.0, um PR para uma branch que não é a padrão roda os gates, mas não publica o
`Hermes CI`. Em linha de manutenção ligada, publica também `Hermes Linha`.

Desde a v0.40.0, com o relatório da execução, a descrição diz o gate e a regra, por exemplo
`1 gate falhou: Segredos (SEC001)`, e começa com `infraestrutura, rode de novo:` quando a falha é de
infraestrutura. Quando o único motivo é esperar alguém (`PRD001`, `ACE001`, `HOT006`, `GOV010`), o
estado fica `pending` com `aguardando aprovação`, e não `failure`. Veja
[Hermes CI vermelho](../guias/diagnosticar-hermes-ci.md).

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

Desde a v0.32.0, usa o `GITHUB_TOKEN` do job (antes, o `HERMES_TOKEN`). **Sempre sai com 0**: sem PR, sem token
ou sem relatório, só avisa que não publicou; se a API do GitHub recusar, também só avisa. O
comentário nunca reprova o check. No workflow reutilizável, roda num job separado do
`hermes ci`, nos eventos `pull_request` e `pull_request_review` (veja [Workflows](workflows.md)).

## `hermes apps`

```
hermes apps criar    ORG --config hermes-org.yml [--prefixo P] [--nome APP=NOME] [--app APP]
                         [--repos-entrega A,B] [--chaves DIR]
hermes apps conferir ORG --config hermes-org.yml [--app APP] [--repos-entrega A,B] [--chaves DIR]
hermes apps registrar ORG --config hermes-org.yml --app APP [--id N --pem F] [--chaves DIR]
```

Desde a v0.32.0. `criar` abre o navegador para criar e instalar os três Apps; `conferir` sai com 1
se alguma permissão ou repositório difere do esperado. Passo a passo em
[Criar os GitHub Apps](../guias/configurar-apps.md).

Desde a v0.34.0:

- **`criar` interrompido** retoma: rode de novo em até uma hora e ele termina, sem outro App.
- **`registrar`** grava um App que já existe (criado à mão, chave perdida, outra máquina), com
  `--id` e `--pem`. A chave só é gravada depois de o GitHub confirmar o App e a org; App já registrado
  nunca é trocado. Sem `--id`, atualiza o nome gravado de um App renomeado na página dele.

## `hermes bump` (saída em anéis)

```
hermes bump [--org ORG] [--config hermes-org.yml] [--versao hermes/vX.Y.Z]
            [--dry-run] [--reverter hermes/vX.Y.Z]
```

Desde a v0.42.0 ([ADR 0036](../explicacao/adrs.md)).
Leva uma versão nova do engine aos repositórios da org **por PR, um anel de cada vez**. Abre o
PR `hermes/bump-X.Y.Z` (título `chore(hermes): engine hermes/vA → hermes/vB`) em cada
repositório cujo anel já chegou e que ainda usa uma versão anterior. O PR troca só as linhas da
versão: `engine.ref` no `hermes.yml`, e o `uses: ...@` e o `engine-ref:` dos callers. Requer
`GH_TOKEN`.

```bash
export GH_TOKEN=$(gh auth token)
hermes bump --org acme --dry-run                           # plano: repo, anel, de → para, quando
hermes bump --org acme                                     # abre os PRs dos anéis que chegaram
hermes bump --org acme --versao hermes/v1.4.0 --dry-run    # outra versão (padrão: a maior estável)
hermes bump --org acme --reverter hermes/v1.4.0            # volta atrás em quem mergeou
```

```text
Hermes hermes/v1.4.0 (tag de 01/12/2026):
  pagamentos-api               anel 0  hermes/v1.3.2 → hermes/v1.4.0  devido desde 01/12/2026
  loja-web                     anel 1  hermes/v1.3.2 → hermes/v1.4.0  aguardando: o anel 1 recebe em 04/12/2026
  relatorios                   anel 2  hermes/v1.4.0  em dia
dry-run: nenhum PR aberto
```

- **Os anéis** ficam no bloco [`hermes`](hermes-org-yml.md#hermes-saida-em-aneis) do
  `hermes-org.yml`. Padrão: anel 0 no dia da Release, anel 1 três dias úteis depois, anel 2
  cinco dias úteis depois do anel 1. Dia útil é de segunda a sexta, sem feriados.
- **Só versão estável** (`hermes/vX.Y.Z`); uma `-rc.N` nunca sai sozinha.
- **Pode rodar de novo à vontade**: o PR aberto é atualizado, o mergeado fica, e o fechado sem
  merge (o time recusou) não é reaberto.
- **Segurar**: com `hermes.segurar: true` ou uma issue aberta com a etiqueta
  `hermes-segurar-anel` no `.github` ou no engine, nada é aberto e o plano diz por quê.
- **Voltar atrás**: `--reverter` abre `hermes/reverter-bump-X.Y.Z` em quem mergeou o bump e ainda
  está nessa versão. Depois disso, aquela versão não é oferecida de novo ao repositório.
- **Token**: precisa escrever conteúdo, PRs e workflows. A App Hermes Governança serve; o PAT de
  reserva vale salvo `governanca.permitir_pat: false`. Com `--dry-run`, basta leitura.

Para rodar todo dia, a org cria um workflow agendado no `.github`. O modelo está na
referência canônica do engine (linkada no topo desta página).
Veja também [Atualizar a versão do engine](../operacao/versao-do-engine.md#saida-em-aneis-hermes-bump).

## `hermes org simular`

```
hermes org simular --antes F|REV:F --depois F [--org ORG] [--json] [--saida F] [--comentar]
```

Desde a v0.42.0. Antes de mudar o `hermes-org.yml`, mostra o efeito do arquivo novo em **cada
repositório da org** que usa o Hermes. O `hermes-org.yml` não passa pelos anéis: vale para todos
no merge. Só lê; requer `GH_TOKEN`.

```bash
export GH_TOKEN=$(gh auth token)
hermes org simular --org acme --antes origin/main:hermes-org.yml --depois hermes-org.yml
hermes org simular --org acme --antes hoje.yml --depois proposto.yml --json --saida sim.json
```

| Resultado | Quando |
|---|---|
| **ficaria vermelho** | O `hermes.yml` ou um waiver deixa de valer com a org nova (`POL001`, `WAI00x`); o engine fixado no repositório não conhece um campo novo (contrato estrito); ou, estimado, `trunk.modo` vira `block` e um PR dos últimos 30 dias teria sido reprovado por `TBD001`/`TBD002` |
| muda | A política efetiva muda (segurança, gates, trunk, banco, aprovadores, implantação, linhas de manutenção, anel do engine, governança, quebra-vidro) |
| igual | Nada muda |

Cada linha diz `campo: antes → depois` e se aquilo **afrouxa** ou **aperta**. Arquivo novo
inválido sai com código 2. Com `--comentar`, publica o resultado no PR do `.github`: o caller
`.github/workflows/hermes-org-simular.yml` faz isso em todo PR que muda o `hermes-org.yml`.

## `hermes notificar teste`

```
hermes notificar teste [--org hermes-org.yml] [--repositorio O/R]
                       [--canal C | --target ID [--hermes-yml F]]
```

Manda um aviso de exemplo. Sem opção, vai para o canal `padrao` (`HERMES_TEAMS_WEBHOOK`); com
`--canal`, para um canal do `HERMES_TEAMS_CANAIS`; com `--target`, para o canal que aquele target
usa. Sai com 2 se o canal não tem webhook e com 4 se o envio falha. Veja
[Receber avisos no Teams](../guias/teams.md).

## `hermes setup org`

```
hermes setup org ORG --config hermes-org.yml [--apply] [--sem-pat-mesmo-assim]
```

Requer `GH_TOKEN` (por exemplo, `export GH_TOKEN=$(gh auth token)`). Sem `--apply`, só mostra o
plano. É idempotente. Desde a v0.21.0, deixa só o squash ligado nos repositórios (desliga merge
commit e rebase). Desde a v0.23.0, o squash usa o título e o corpo do PR como mensagem do commit
(`squash_merge_commit_title=PR_TITLE` e `squash_merge_commit_message=PR_BODY`); repositórios
configurados antes precisam de um novo `--apply`. O GitHub só apaga a branch de PR **mergeado**: a
de um PR do Hermes fechado sem merge é o próprio Hermes que apaga (desde a v0.36.0, também as que
sobraram de PRs antigos; veja [Branches que sobram](../explicacao/promocao-por-pr.md#branches-que-sobram)). Desde a v0.32.0, protege as tags do engine e o
`.github`, cria os environments dos Apps e, com `permitir_pat: false`, recusa (código 3) se algum
repositório ficaria sem token, a menos que você passe `--sem-pat-mesmo-assim`. Desde a v0.42.0, com `governanca.quebra_vidro.time`, o ruleset da `main` ganha esse time como **único** bypass, e o plano avisa (`pendente`) se o time não existe ou se falta o caller `hermes-quebra-vidro.yml` num repositório. Veja o que ele aplica na [referência do hermes-org.yml](hermes-org-yml.md#o-que-hermes-setup-org-aplica).

## `hermes quebra-vidro`

```
hermes quebra-vidro [--repo DIR]
```

Desde a v0.42.0. Roda no push da branch padrão, pelo workflow `hermes-quebra-vidro`. Para cada
commit que entrou **sem PR** ou **sem o `Hermes CI` verde** no PR, abre a issue de pós-mortem
`quebra-vidro: <sha7> <título>` e avisa no Teams. Só age com `governanca.quebra_vidro` ligado
para o repositório; nunca reprova a entrega. Veja [Quebra-vidro](../guias/quebra-vidro.md).

## `hermes politicas auditar`

```
hermes politicas auditar --org ORG --catalogo catalogo.yml --regras DIR --saida DIR
                         [--historico DIR] [--opa container|local] [--apenas-coletar]
```

Desde a `hermes/v0.28.0` ([ADR 0023]({hermes_github}/hermes-engine/blob/main/docs/adr/0023-politicas-da-org.md)).
Requer `GH_TOKEN`, com leitura da org (de um owner, para ver permissões e pacotes). Só faz
chamadas `GET`: não muda nada na org. Grava o retrato da org em `<saida>/estado.json`, entrega
catálogo e estado ao OPA e grava o resultado em `<saida>/conformidade.json`, com a proveniência (desde
a v0.33.0: versão do engine, regras, catálogo e estado). Mostra a contagem por status, as regras não
conformes por domínio, se a coleta ficou incompleta e até quando o relatório vale.

| Flag | Padrão | Descrição |
|---|---|---|
| `--org` | obrigatório | Org do GitHub auditada |
| `--catalogo` | obrigatório | O `catalogo.yml` com a política e os parâmetros da org |
| `--regras` | obrigatório | Pasta `policy/` do [`hermes-politicas`]({hermes_github}/hermes-politicas) (checagens em Rego) |
| `--saida` | obrigatório | Onde gravar os JSON |
| `--opa` | `container` | `container`: OPA de uma imagem fixada por digest, via Dagger. `local`: o `opa` (1.x) do `PATH` |
| `--historico` | — | Guarda também uma cópia datada em `DIR/<org>/`. Pasta privada (desde a v0.33.0) |
| `--apenas-coletar` | — | Só grava o `estado.json` |

Sai com `0` mesmo com regras não conformes (é auditoria); `2` para catálogo ou pasta de regras
inválidos; `4` para falha do GitHub ou do OPA. Como ler o resultado está em
[Auditar as políticas da organização](../guias/politicas-da-org.md).

## `hermes-schemas`

```
hermes-schemas export|check|validate
```

Gera os JSON Schemas a partir dos modelos, confere se estão em dia e valida arquivos contra eles. Desde a v0.43.0, `hermes-schemas validate novo.json novo` valida um
[pedido de repositório](novo-repositorio.md).

## Variáveis de ambiente

| Variável | Usada por | Para quê |
|---|---|---|
| `GITHUB_TOKEN` | `ci`, `assinar`, `promote`, `status`, `comment`, `ambientes` | API do GitHub, registry (publicar e etiquetar imagens) e o comentário do PR. No `ambientes`, só lê os PRs abertos |
| `HERMES_TOKEN` | `promote`, `rollback`, `ambientes` | Abrir PRs que disparam o CI: token do App Hermes Entrega ou, na falta dele, o secret `HERMES_PAT`. No `ambientes`, só lê os PRs abertos |
| `HERMES_TOKEN_LEITURA` | `leitura`, `comment`, `assinar`, `promote`, `rollback`, `status` | Token do App Hermes Leitura: membros de time e `hermes-org.yml`. Desde a v0.34.0, o `ci` não o recebe: lê o arquivo do `hermes leitura` |
| `HERMES_SEM_ORG` | `ci`, `assinar`, `promote`, `rollback`, `status` | `true` = usar o Hermes sem org de propósito. Só vale se o `hermes-org.yml` não existir (404); erro de acesso continua parando |
| `HERMES_RELATORIO_SHA256` | `assinar`, `promote` | Impressão digital do relatório passado entre os jobs |
| `HERMES_TEAMS_WEBHOOK`, `HERMES_TEAMS_CANAIS` | `promote`, `rollback`, `status`, `notificar teste` | Endereços dos canais do Teams (secrets) |
| `GH_TOKEN` | `setup org`, `politicas auditar`, `novo --apply` | Administração da org; leitura da org na auditoria de políticas; criar o repositório e abrir o PR de governança (token da App Hermes Governança) |
| `NEEDS_JSON` | `status` | Resultado dos jobs |
| `HERMES_ENGINE_REPO` | `ci` | Repositório do engine quando não há `hermes-org.yml` |
| `GITHUB_*` | todos no CI | Evento, commit, repositório e execução |
