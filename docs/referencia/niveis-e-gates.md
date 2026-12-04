# Níveis e gates

## Gates

Os gates têm nomes agnósticos de ferramenta: o gate é o contrato, a ferramenta é detalhe.

| Gate | Ferramenta atual | O que verifica | Regra |
|---|---|---|---|
| `compliance` | engine | Contratos, governança, waivers, overlays, aprovações, título do PR | `CFG`, `POL`, `CMT`, `GOV`, `WAI`, `PRD`, `ACE`, `REL`, `ENV`, `HOT`, `LIN`, `APR` |
| `secrets` | gitleaks | Segredos no código | `SEC001` |
| `sast` | Semgrep | Análise estática | `SAS001` |
| `test` | runner da stack em contêiner | Build e testes por target | `TST001` |
| `build` | Docker (via Dagger) | Build da imagem de cada target afetado com `Dockerfile`, sem publicar, em PR, fila de merge e dispatch (desde a v0.26.0) | `BLD001` |
| `vulnerability` | Trivy (dependências) | CVEs HIGH/CRITICAL corrigíveis | `VUL001` |
| `sca` | Trivy (licenças) | Licenças proibidas/restritas | `SCA001` |
| `sbom` | Syft (CycloneDX) | SBOM gerado | `SBM001` |
| `signature` | cosign keyless | Imagem assinada no build e verificada na promoção | `SIG001`, `SIG002` |
| `dast` | — | Ainda não executado (`ENG001`) | — |

Um gate que **não pôde rodar** (Dagger, registry ou API fora do ar) aparece como `error`, com
`INF001`. Configuração do scanner vem do engine: `.semgrepignore`, `nosemgrep`, `.trivyignore`,
`trivy.yaml` e `.gitleaks*` do repositório não dispensam nada (desde a v0.32.0); use um
[waiver](../guias/waivers.md).

## Níveis

Cada nível é um superconjunto do anterior. `–` = o gate não roda; `observe` = roda e só informa;
`block` = bloqueia o merge.

| Gate | wood | bronze | silver | gold |
|---|---|---|---|---|
| `compliance` | block | block | block | block |
| `secrets` | block | block | block | block |
| `sast` | – | block | block | block |
| `test` | – | block | block | block |
| `build` | block | block | block | block |
| `vulnerability` | – | – | block | block |
| `signature` | – | – | block | block |
| `sca` | – | observe | block | block |
| `sbom` | – | observe | observe | block |
| `dast` | – | – | observe | block |

## Modos de adoção

`seguranca.modo` controla os gates que o nível marca como `block`:

| Modo | Efeito |
|---|---|
| `observe` | Gates bloqueantes rodam e só informam (enforcement `observe`, achados `info`) |
| `warn` | Gates bloqueantes rodam e avisam no PR sem bloquear (enforcement `warn`, achados `warn`; desde a v0.20.3) |
| `block` | Gates bloqueantes bloqueiam (padrão do schema) |

**`compliance` e `secrets` bloqueiam sempre**, em qualquer modo.

## Piso da org e "só endurece"

```
hermes-org.yml (piso)  ──►  hermes.yml do repo (pode subir)  ──►  efetivo
```

O valor efetivo é o mais rígido entre o piso da org (`seguranca.nivel_minimo`,
`seguranca.modo_minimo`) e o pedido do repositório. Pedir menos não rebaixa nada: o piso continua
valendo e o achado `POL001`, não dispensável, é emitido. Num PR, baixar nível ou modo em relação
à base gera `GOV009`. O nível e o modo efetivos ficam em `security` no `hermes-report.json`.

A ordem de rigor é `wood < bronze < silver < gold` e `observe < warn < block`.
