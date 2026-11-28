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
| `GOV001` | info | — | Adoção: a base não tem `hermes.yml`, então vale o do head |
| `GOV008` | block | não | O PR adiciona waiver junto com outras mudanças |
| `GOV009` | block | não | O PR afrouxa `seguranca` em relação à base |
| `WAI001` | warn | não | Waiver expirado |
| `WAI002` | block | não | Validade do waiver acima de `waivers.max_dias` da org |
| `WAI003` | block | não | Waiver para regra que nunca pode ser dispensada |

## Entrega e produção

| Regra | Severidade | Dispensável | Quando |
|---|---|---|---|
| `ACE001` | block | não | PR da candidata sem aceite (UAT) de quem pode aceitar (o autor não conta) |
| `REL001` | block | não | O PR altera ou remove arquivo já liberado em `infra/releases/` |
| `REL002` | block | não | Digest novo em overlay de produção fora de uma candidata aceita |
| `PRD001` | block | não | PR de promoção para produção sem APPROVED de aprovador permitido (o autor não conta) |

## Gates

| Regra | Gate | Severidade | Dispensável | Quando |
|---|---|---|---|---|
| `TST001` | `test` | block/warn | sim | Build ou testes de um target falharam |
| `SEC001` | `secrets` | block | não | gitleaks encontrou segredo |
| `SAS001` | `sast` | block/warn | sim | Semgrep encontrou achado |
| `VUL001` | `vulnerability` | block/warn | sim | Trivy: dependência com CVE HIGH/CRITICAL corrigível |
| `SCA001` | `sca` | block/warn | sim | Trivy: licença proibida/restrita em dependência |
| `SBM001` | `sbom` | block/warn | sim | Syft não gerou o SBOM |
| `SIG001` | `signature` | block/warn | não | cosign não assinou a imagem publicada (sem `id-token: write`, por exemplo); bloqueante: a imagem não é promovida |
| `SIG002` | `signature` | block/warn | não | PR de overlay com digest sem assinatura do workflow do engine para este repo |

## Engine e modo desenvolvimento

| Regra | Severidade | Quando |
|---|---|---|
| `ENG001` | info | Gates do nível ainda não executados por esta versão do engine |
| `DEV001` | warn | Modo desenvolvimento ativo: o autor pode aprovar a própria promoção via `hermes:aprovado` |
| `DEV002` | warn | Modo desenvolvimento expirado: ignorado |
| `DEV003` | warn | Modo desenvolvimento com validade acima de 90 dias: ignorado |
