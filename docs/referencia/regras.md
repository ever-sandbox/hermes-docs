# Regras (IDs)

Todo achado do Hermes tem um ID no formato `ABC123`, uma severidade, uma mensagem e um **como
corrigir**. Este catálogo espelha o
[catálogo canônico do engine](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/referencia/regras.md).

- **Severidade:** `block` bloqueia (respeitando o modo do gate), `warn` avisa, `info` informa.
  `block/warn` depende do modo (`seguranca.modo`).
- **Dispensável:** se um waiver pode cobrir o achado.

## Configuração

| Regra | Severidade | Dispensável | Quando |
|---|---|---|---|
| `CFG001` | block | não | Contrato inválido (campo, tipo, chave desconhecida) |
| `CFG002` | block | não | `hermes.yml` ausente |
| `CFG010` | block | não | Overlay alterado não renderiza (`kustomize build`) ou falha no `kubeconform -strict` |
| `CFG011` | block | não | Imagem de overlay sem `digest: sha256:...` ou com tag |
| `CFG012` | block | não | Target do plano com `Dockerfile` sem `infra/kubernetes/kustomize/<alvo>/base/kustomization.yaml` |

## Política e governança

| Regra | Severidade | Dispensável | Quando |
|---|---|---|---|
| `POL001` | block | não | `seguranca` abaixo do piso da org |
| `CMT001` | block | não | Título do PR fora de Conventional Commits (desde a v0.21.0). O título vira o assunto do commit do squash e a versão; o corpo do PR vira o corpo do commit (desde a v0.23.0). PRs do próprio Hermes (branch `hermes/`) ficam de fora |
| `GOV001` | info | — | Adoção: a base não tem `hermes.yml`, então vale o do head |
| `GOV008` | block | não | O PR adiciona waiver junto com outras mudanças |
| `GOV009` | block | não | O PR afrouxa `seguranca` em relação à base |
| `WAI001` | warn | não | Waiver expirado |
| `WAI002` | block | não | Validade do waiver acima de `waivers.max_dias` da org |
| `WAI003` | block | não | Waiver para regra que nunca pode ser dispensada |

## Entrega e produção

| Regra | Severidade | Dispensável | Quando |
|---|---|---|---|
| `ACE001` | block | não | PR da candidata sem aceite (UAT) de quem pode aceitar (o autor não conta). Desde a v0.26.0, a lista `aceite` vem do `hermes.yml` da base |
| `REL001` | block | não | O PR altera ou remove arquivo já liberado em `infra/releases/` |
| `REL002` | block | não | Digest novo em overlay de produção fora de uma candidata aceita |
| `PRD001` | block | não | PR de promoção para produção sem APPROVED de aprovador permitido (o autor não conta). Desde a v0.26.0, a lista de aprovadores vem do `hermes.yml` da base |
| `ENV001` | block | não | O PR altera o overlay (`infra/kubernetes/kustomize/<alvo>/overlays/<env>/`), a candidata ou o aceite de um ambiente que está em `ciclo.entrega.pausar` no `hermes.yml` da branch base (desde a v0.23.0). Descongele num PR próprio antes. O PR de rollback do Hermes (título `hermes: rollback` e branch `hermes/rollback-`) passa |

## Gates

| Regra | Gate | Severidade | Dispensável | Quando |
|---|---|---|---|---|
| `TST001` | `test` | block/warn | sim | Build ou testes de um target falharam |
| `BLD001` | `build` | block/warn | não | Em PR, fila de merge ou dispatch, o build da imagem de um target afetado (sem publicar) falhou. A mensagem traz o fim do erro e o comando para reproduzir na raiz do repo: `docker build -f <target>/Dockerfile .` (desde a v0.26.0). Nenhum waiver dispensa: imagem quebrada não pode ser implantada |
| `SEC001` | `secrets` | block | não | gitleaks encontrou segredo |
| `SAS001` | `sast` | block/warn | sim | Semgrep encontrou achado |
| `VUL001` | `vulnerability` | block/warn | sim | Trivy: dependência com CVE HIGH/CRITICAL corrigível |
| `SCA001` | `sca` | block/warn | sim | Trivy: licença proibida/restrita em dependência |
| `SBM001` | `sbom` | block/warn | sim | Syft não gerou o SBOM |
| `SIG001` | `signature` | block/warn | não | cosign não assinou a imagem publicada (sem `id-token: write`, por exemplo); bloqueante: a imagem não é promovida. Nenhum waiver dispensa |
| `SIG002` | `signature` | block/warn | não | PR de overlay com digest sem assinatura do workflow do engine para este repo. Nenhum waiver dispensa |

## Hotfix

Desde a v0.26.0. Valem para o PR da branch `hotfix/<nome>`, para o PR urgente que o Hermes abre
(`hermes: hotfix <N> para <prod>`) e para o registro `.hermes/hotfix/<N>.yml`. A política vem
sempre do `hermes.yml` da branch base. Passo a passo em
[Corrigir produção com hotfix](../guias/hotfix.md).

| Regra | Severidade | Dispensável | Quando |
|---|---|---|---|
| `HOT001` | block | não | PR de branch `hotfix/` com o hotfix desligado na base: falta `ciclo.hotfix` ou `hotfix_pr` em `ciclo.canais`, ou o `hermes.yml` da base é inválido |
| `HOT002` | block | não | O autor do PR `hotfix/` não está em `ciclo.hotfix.declarantes` (login ou time `<org>*<time>`) |
| `HOT003` | block | não | Com `exigir_incidente`, o título do PR `hotfix/` não traz a chave do incidente (`[INC-123]`) |
| `HOT004` | block | não | O título do PR `hotfix/` não é `fix` ou tem `!`. Hotfix só corrige (versão PATCH) |
| `HOT005` | block/warn | não | Pós-mortem vencido: `posmortem_url` vazio depois de `posmortem_ate` num registro da base. Bloqueia PR `hotfix/` novo; nos outros PRs e no push é só aviso |
| `HOT006` | block | não | PR urgente sem APPROVED de alguém em `ciclo.hotfix.aprovadores`. Não contam o autor do PR nem o declarante. No modo dev vale a etiqueta `hermes:aprovado`. Substitui o `PRD001` nesse PR |
| `HOT007` | block | não | PR comum que cria, apaga ou altera `.hermes/hotfix/<N>.yml` além de preencher o `posmortem_url` vazio com `https://...` |
| `HOT008` | block | não | PR urgente diferente do que o Hermes abriria: registro inválido, arquivo fora do hotfix, digest diferente do registro, ou PR de origem que não é um `hotfix/` mergeado pelo declarante. Só sem `HOT008` os digests do registro dispensam a candidata no `REL002` |
| `HOT009` | warn | — | `ciclo.hotfix` escrito, mas sem efeito: falta `hotfix_pr` em `ciclo.canais` ou um ambiente de produção. Aparece também no `hermes validate` e no `hermes doctor` |

## Engine e modo desenvolvimento

| Regra | Severidade | Quando |
|---|---|---|
| `ENG001` | info | Gates do nível ainda não executados por esta versão do engine |
| `DEV001` | warn | Modo desenvolvimento ativo (da org ou, desde a `hermes/v0.27.0`, só deste repositório): o autor pode aprovar a própria promoção via `hermes:aprovado` |
| `DEV002` | warn | Modo desenvolvimento expirado: ignorado |
| `DEV003` | warn | Modo desenvolvimento com validade acima de 90 dias: ignorado |
| `DEV004` | warn | `modo_dev` no `hermes.yml`, mas a org não permite o modo por repositório (`governanca.modo_dev_no_repo`): ignorado (desde a `hermes/v0.27.0`) |

## `CMT001`: o título do PR

O título precisa casar com `<tipo>(<escopo>)!: <descrição>`:

- `tipo` em minúsculas, um de `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`,
  `build`, `ci`, `chore`, `revert`;
- `(<escopo>)` opcional: letras, números, `.`, `_`, `/`, `,` e `-`, sem espaços (vários
  targets separados por vírgula: `feat(loja-api,web-portal): ...`);
- `!` opcional, para quebra de compatibilidade;
- `: ` (dois-pontos e espaço) e uma descrição que não começa com espaço.

O achado aparece em PRs (eventos `pull_request` e `pull_request_review`). Para corrigir, edite o
título: o caller escuta `pull_request: edited` e o `Hermes CI` é reavaliado. Faz parte do gate
`compliance`, então bloqueia em qualquer nível e modo.

## `ENV001`: ambiente congelado

Desde a v0.23.0, um ambiente em `ciclo.entrega.pausar` não recebe mudança nem por um PR que já
estava aberto antes do congelamento. Desde a v0.24.0, com a fila de merge ligada, isso vale até
para um PR que já estava verde: a fila roda o `ENV001` de novo contra a `main` atual. No CI do PR, o Hermes olha cada arquivo alterado e descobre
de qual ambiente ele é:

| Arquivo alterado | Ambiente |
|---|---|
| `infra/kubernetes/kustomize/<alvo>/overlays/<env>/...` | o `<env>` do caminho |
| `infra/releases/candidata-<N>.yaml` | o campo `para` da candidata |
| `infra/releases/aceite-candidata-<N>.yaml` | o `para` da candidata `<N>` |

Se esse ambiente está em `ciclo.entrega.pausar` no `hermes.yml` da **branch base**, o achado
bloqueia (classe POLICY, não dispensável). Descongelar no próprio PR não adianta, porque a
governança vem da base: tire o ambiente de `pausar` num PR só com essa mudança e, depois do
merge, atualize a branch do PR bloqueado para o CI rodar de novo.

- **Exceção: rollback.** O PR de rollback aberto pelo Hermes passa, porque devolve o ambiente a
  uma versão que ele já usou. O Hermes exige as duas marcas juntas: título começando com
  `hermes: rollback` e branch começando com `hermes/rollback-`. Em produção, o rollback continua
  precisando da aprovação (`PRD001`).
- **Quando roda.** Só quando o CI do PR roda depois do congelamento: um push, uma edição do
  título, uma revisão ou uma atualização da branch. O PR de produção sempre passa por isso,
  porque a aprovação dispara o CI. Um PR de ambiente não produtivo com o check verde de antes do
  congelamento ainda pode ser mergeado sem nova execução.
- **Fila de merge.** Na fila (`merge_group`) não há título nem branch do PR, e a regra não roda.

## Como um waiver dispensa um achado

O waiver ativo (`.hermes/waivers.yml` da branch base) tem `regra` igual ao nome de um gate
executado (`test`, `sast`, `vulnerability`, `sca`, `sbom`) e `alvo` igual ao caminho de um
target, ou nenhum `alvo` para valer no repositório inteiro. O achado continua no relatório, como
`info`, com "dispensado por waiver de <dono> até <data>", e o gate fica `waived`. Achados não
dispensáveis (coluna acima, incluindo os de `signature`) e vulnerabilidades CRITICAL nunca são
dispensados.
