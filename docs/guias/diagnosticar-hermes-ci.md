# Diagnosticar o Hermes CI vermelho

O `Hermes CI` é o check que decide se o seu PR pode entrar. Ele é um commit status publicado pelo
último job do workflow do engine e só fica verde se **todos** os jobs exigidos terminaram com
sucesso.

Este guia mostra onde olhar, como ler o que aparece e como resolver os casos mais comuns.

## Quando usar este guia

- O `Hermes CI` do seu PR está vermelho (❌).
- O `Hermes CI` nem apareceu no PR.
- Um PR aberto pelo Hermes (promoção, candidata, rollback) está travado.

## O que você precisa antes

- [ ] Acesso ao PR e à aba **Actions** do repositório.
- [ ] Para reproduzir no seu computador: o CLI `hermes` instalado, o repositório clonado com
      histórico completo e, para rodar testes e scans, o Docker funcionando.

## O caminho do diagnóstico

```mermaid
flowchart TD
    START["Hermes CI vermelho"] --> APARECE{"O check Hermes CI aparece no PR?"}
    APARECE -- "não" --> NAO["Workflow não rodou: rode hermes doctor e confira o caller"]
    APARECE -- "sim" --> DET["Clique em Details e abra o job 'plano e gates'"]
    DET --> ID["Leia o ID do achado, ex.: CFG012, PRD001, TST001"]
    ID --> TIPO{"Que tipo de achado?"}
    TIPO -- "CFG: configuração" --> CFG["Corrija hermes.yml, waivers.yml ou overlays"]
    TIPO -- "CMT: título do PR" --> CMT["Edite o título do PR, sem push"]
    TIPO -- "PRD ou ACE: aprovação" --> APR["Peça a aprovação a alguém da lista"]
    TIPO -- "TST, SAS, VUL, SCA, SBM: gate" --> GATE["Corrija o código ou peça um waiver"]
    TIPO -- "SEC: segredo" --> SEC["Remova o segredo e revogue a credencial"]
    TIPO -- "POL, GOV, REL, SIG: política" --> POL["Veja a tabela de casos comuns"]
    TIPO -- "erro de infraestrutura" --> INF["Clone raso, token, registry ou API do GitHub"]
    CFG --> LOCAL["Reproduza no seu computador com hermes ci"]
    GATE --> LOCAL
    LOCAL --> PUSH["Corrija, faça push e o CI roda de novo"]
```

## Passo a passo

### 1. Ache o achado

1. No PR, clique em **Details** ao lado do `Hermes CI`. Ou abra a execução do workflow
   `hermes` na aba **Actions**.
2. Abra o job **plano e gates**. O resumo do job (**Summary**) mostra:
    - a tabela de gates, com o estado de cada um: ✅ passou, ❌ falhou, 💥 erro, ⛔ bloqueado,
      🟡 dispensado;
    - o plano: quais targets entraram e **por quê**;
    - os achados, cada um com o ID da regra, a mensagem e o **como corrigir**.
3. O mesmo conteúdo está no artefato `hermes-report` (arquivo `hermes-report.json`) e no
   [portal](ler-portal.md), na página do PR.

Todo achado tem um ID no formato `ABC123`. As letras dizem o assunto (por exemplo, `CFG` é
configuração e `PRD` é produção). Procure o ID no [catálogo de regras](../referencia/regras.md).

### 2. Entenda o código de saída

O código de saída diz o **tipo** de problema:

| Código | Significado | Onde olhar |
|---|---|---|
| 1 | Um check falhou (teste, scan) | Gate com ❌ e o log do contêiner |
| 2 | Configuração inválida | `hermes.yml`, `waivers.yml`, `hermes-org.yml` |
| 3 | Bloqueado por política | Achados `POL`, `CMT`, `GOV`, `PRD`, `ACE`, `REL`, `SIG` |
| 4 | Erro de infraestrutura | Clone raso, token ausente, registry, API do GitHub |

Com vários achados, vale o mais grave nesta ordem: 4 > 2 > 3 > 1. Resolva primeiro o de código
maior.

### 3. Reproduza no seu computador

O engine roda igual no laptop e no CI. Rode, do mais rápido para o mais completo:

```bash
hermes validate                              # os contratos estão certos?
hermes plan --base origin/main --why         # o que entra no plano e por quê
hermes ci --base origin/main                 # o mesmo ciclo do PR, com relatório local
hermes ci --base origin/main --execute       # também testes e scans em contêiner (Dagger)
```

- Fora do GitHub Actions, o `hermes ci` escreve o resumo na tela e o relatório em
  `hermes-report.json`.
- Use `--org hermes-org.yml` para aplicar os pisos de segurança da org, como no CI.
- Com `--execute`, é preciso um runtime de contêiner (Docker) funcionando.
- Num repositório com `Makefile` como o de exemplo: `make plan` e `make test` (que roda
  `hermes ci --execute --base origin/main`).

### 4. Corrija e envie

Faça a correção, `git push`, e o CI roda de novo sozinho. Dois casos não precisam de push:

- **Título do PR (`CMT001`):** edite o título no GitHub. O CI é reavaliado quando o PR é
  editado.
- **Aprovação (`PRD001`, `ACE001`):** o CI é reavaliado quando alguém envia a revisão.

## Como saber que deu certo

- `hermes ci --base origin/main` termina com código 0 no seu computador.
- No PR, o resumo do job mostra `Hermes CI ✅ aprovado` e o check fica verde.

## Casos comuns

| O que aparece | Causa provável | Correção |
|---|---|---|
| `CFG001` | Campo, tipo ou chave desconhecida num contrato | Compare com a [referência](../referencia/hermes-yml.md). Chaves desconhecidas, âncoras e aliases YAML são proibidos |
| `CFG002` | `hermes.yml` ausente | `hermes init` |
| `CFG010` | Overlay alterado não renderiza (`kustomize build`) ou falha no `kubeconform -strict` | Corrija o overlay ou a base |
| `CFG011` | Imagem de overlay com tag em vez de `digest: sha256:...` | Overlays usam só digest. Deixe o Hermes gravar |
| `CFG012` | Target com `Dockerfile` sem base do Kustomize | `hermes init` gera a base que falta |
| `POL001` | `seguranca` abaixo do piso da org | Suba o nível ou o modo no `hermes.yml` |
| `CMT001` | O título do PR não segue Conventional Commits (`<tipo>(<escopo>)!: descrição`, com tipo entre `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`) | **Edite o título do PR** no GitHub ou com `gh pr edit <número> --title "fix(loja-api): corrige o frete"`. O check roda de novo sozinho. Não é dispensável. Veja [os padrões](../comece-aqui/padroes.md#o-titulo-do-pr-importa) |
| `GOV008` | Waiver junto com outras mudanças | Separe o waiver num PR próprio |
| `GOV009` | O PR afrouxa `seguranca` em relação à base | Não dá para baixar o nível ou o modo num PR |
| `TST001` | Build ou testes de um target falharam | Veja o log do gate `test` do target |
| `SEC001` | gitleaks achou um segredo | Remova o segredo e **revogue a credencial**. Não é dispensável |
| `SAS001`, `VUL001`, `SCA001`, `SBM001` | Achado de Semgrep, Trivy ou Syft | Corrija, ou peça um [waiver](waivers.md). No modo `warn` eles avisam e no `observe` só informam |
| `SIG001` | A imagem não foi assinada no build | O caller precisa de `permissions: id-token: write` (`hermes doctor` acusa). Não é dispensável |
| `SIG002` | Digest no overlay sem assinatura do workflow do engine para este repo | Promova a partir de um build do Hermes. Não é dispensável |
| `PRD001`, `ACE001` | Falta aprovação ou aceite válido | Veja [Aprovar uma produção](aprovar-producao.md) |
| `REL001`, `REL002` | Arquivo de `infra/releases/` alterado, ou digest de prod fora de candidata aceita | Veja [Aprovar uma produção](aprovar-producao.md#problemas-comuns) |
| `WAI001`, `WAI002`, `WAI003` | Waiver vencido, longo demais ou para regra que nunca se dispensa | Veja [Pedir um waiver](waivers.md#problemas-comuns) |
| Código 4 e "clone raso" | Checkout com `fetch-depth: 1` | O workflow do engine usa `fetch-depth: 0`. No seu computador, `git fetch --unshallow` |
| `HERMES_TOKEN ausente` no `promote` | O secret `HERMES_PAT` não existe ou não chega ao caller | `hermes setup org` mostra como criar. O caller passa `hermes-token: ${{ secrets.HERMES_PAT }}` |
| Editei o título e o `Hermes CI` não rodou de novo | O caller não escuta `edited` (caller anterior à v0.21.0) | Atualize o caller: `pull_request` precisa de `types: [opened, synchronize, reopened, edited, labeled]`. Compare com o [caller de referência](../referencia/workflows.md) |
| `Hermes CI` nunca aparece | O workflow não rodou (caller ausente, evento não escutado) | `hermes doctor` confere o caller. Compare com o [caller de referência](../referencia/workflows.md) |
| `ENG001` (info) | O nível pede gates que esta versão do engine ainda não executa (ex.: `dast`) | Só informativo |

## Ainda não resolveu?

- Rode `hermes doctor` (ou `make doctor`). Ele confere, nesta ordem: `git` (histórico completo),
  `contratos`, `caller` (alinhado ao engine e com `id-token: write`), `alvos`, `padrão` de pastas
  e `kustomize` (bases do Kustomize).
- Confira se a versão do engine no caller (`engine-ref` e o `@hermes/vX.Y.Z` do `uses:`) é a
  mesma do `engine.ref` do `hermes.yml`.
- Veja a lista completa de códigos em [Códigos de saída](../referencia/codigos-de-saida.md).
