# Diagnosticar o Hermes CI vermelho

O `Hermes CI` é um commit status publicado pelo job final do workflow do engine. Ele só fica verde
se todos os jobs exigidos terminaram com sucesso. Este guia mostra onde olhar e como resolver os
casos mais comuns.

## 1. Ache o achado

1. No PR, clique em **Details** ao lado do `Hermes CI`, ou abra a execução do workflow `hermes`.
2. Abra o job **plano e gates**. O resumo do job (Summary) mostra:
    - a tabela de gates, com o estado de cada um (✅ passou, ❌ falhou, 💥 erro, ⛔ bloqueado,
      🟡 dispensado);
    - o plano: quais targets entraram e **por quê**;
    - os achados, cada um com o ID da regra, a mensagem e o **como corrigir**.
3. O mesmo conteúdo está no artefato `hermes-report` (`hermes-report.json`) e no
   [portal](ler-portal.md), na página do PR.

Todo achado tem um ID no formato `ABC123`. Procure-o no [catálogo de regras](../referencia/regras.md).

## 2. Entenda o código de saída

| Código | Significado | Onde olhar |
|---|---|---|
| 1 | Um check falhou (teste, scan) | Gate com ❌ e o log do contêiner |
| 2 | Configuração inválida | `hermes.yml`, `waivers.yml`, `hermes-org.yml` |
| 3 | Bloqueado por política | Achados `POL`, `GOV`, `PRD`, `ACE`, `REL`, `SIG` |
| 4 | Erro de infraestrutura | Clone raso, token ausente, registry, API do GitHub |

Com vários achados, vale a precedência 4 > 2 > 3 > 1.

## 3. Reproduza localmente

O engine roda igual no laptop e no CI:

```bash
hermes validate                              # contratos
hermes plan --base origin/main --why         # o que entra no plano e por quê
hermes ci --base origin/main                 # o mesmo ciclo do PR, com relatório local
hermes ci --base origin/main --execute       # também testes e scans em contêiner (Dagger)
```

Sem as variáveis do GitHub Actions, o `hermes ci` grava o resumo na saída padrão e o relatório em
`hermes-report.json`. Use `--org hermes-org.yml` para aplicar os pisos da org. Com `--execute`, é
preciso um runtime de contêiner (Docker) disponível.

## Casos comuns

| Sintoma | Causa provável | Correção |
|---|---|---|
| `CFG001` | Campo, tipo ou chave desconhecida num contrato | Compare com a [referência](../referencia/hermes-yml.md). Chaves desconhecidas, âncoras e aliases YAML são proibidos |
| `CFG002` | `hermes.yml` ausente | `hermes init` |
| `CFG010` | Overlay alterado não renderiza (`kustomize build`) ou falha no `kubeconform -strict` | Corrija o overlay ou a base |
| `CFG011` | Imagem de overlay com tag em vez de `digest: sha256:...` | Overlays usam só digest. Deixe o Hermes gravar |
| `CFG012` | Target com `Dockerfile` sem base do Kustomize | `hermes init` gera a base que falta |
| `POL001` | `seguranca` abaixo do piso da org | Suba o nível/modo no `hermes.yml` |
| `GOV008` | Waiver junto com outras mudanças | Separe o waiver num PR próprio |
| `GOV009` | O PR afrouxa `seguranca` em relação à base | Não dá para baixar o nível ou o modo num PR |
| `TST001` | Build ou testes de um target falharam | Veja o log do gate `test` do target |
| `SEC001` | gitleaks achou um segredo | Remova o segredo e **revogue a credencial**. Não é dispensável |
| `SAS001`, `VUL001`, `SCA001`, `SBM001` | Achado de Semgrep, Trivy ou Syft | Corrija, ou peça um waiver; no modo `warn` eles avisam e no `observe` só informam |
| `SIG001` | A imagem não foi assinada no build | O caller precisa de `permissions: id-token: write` (`hermes doctor` acusa) |
| `SIG002` | Digest no overlay sem assinatura do workflow do engine para este repo | Promova a partir de um build do Hermes |
| `PRD001`, `ACE001` | Falta aprovação/aceite válido | Veja [aprovar uma produção](aprovar-producao.md) |
| `REL001`, `REL002` | Arquivo de `infra/releases/` alterado, ou digest de prod fora de candidata aceita | Veja [aprovar uma produção](aprovar-producao.md#problemas-comuns) |
| Código 4 e "clone raso" | Checkout com `fetch-depth: 1` | O workflow do engine usa `fetch-depth: 0`; localmente, `git fetch --unshallow` |
| `HERMES_TOKEN ausente` no `promote` | Secret `HERMES_PAT` não existe ou não chega ao caller | `hermes setup org` mostra como criar; o caller passa `hermes-token: ${{ secrets.HERMES_PAT }}` |
| `Hermes CI` nunca aparece | O workflow não rodou (caller ausente, evento não escutado) | `hermes doctor` confere o caller; compare com o [caller de referência](../referencia/workflows.md) |
| `ENG001` (info) | O nível pede gates que esta versão do engine ainda não executa (ex.: `dast`) | Só informativo |

## Ainda não resolveu?

- Rode `hermes doctor`: ele confere git, contratos, caller alinhado ao engine, targets, padrão de
  pastas e bases do Kustomize.
- Confira se a versão do engine do caller (`engine-ref`) é a mesma do `engine.ref` do `hermes.yml`.
