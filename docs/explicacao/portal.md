# Portal

Resumo: **o [hermes-portal](https://github.com/ever-sandbox/hermes-portal) é uma tela para
ver o estado da entrega. Ele mostra tudo, mas não aprova, não promove e não reverte nada.**

Pense no painel de voos de um aeroporto. Ele mostra qual voo saiu, qual atrasou e qual está
embarcando. Mas ninguém decola apertando o painel. Quem decide é a torre. No Hermes, a "torre"
são os PRs no GitHub e o engine.

## O que você encontra no portal

O portal segue a hierarquia **Time → Monorepos → Targets**. O menu lateral tem estas seções:

| Seção | O que mostra |
|---|---|
| **Visão geral** | Quantos times, monorepos e targets existem, a saúde deles e as promoções pendentes |
| **Times** | Os times e os monorepos de cada um |
| **Monorepos** | A lista de monorepos, com a saúde da última execução |
| **Targets** | Todos os targets de todos os monorepos, com filtros por time, monorepo, stack e saúde |
| **Candidatas** | As candidatas a produção e em que pé está cada uma (aguardando aceite, aceita, em prod...) |
| **Execuções** | As execuções do Hermes CI, com o relatório de cada uma |
| **Releases** | As versões liberadas (tags e Releases) |

Dentro de um monorepo, as abas são **Árvore**, **Targets**, **Ambientes**, **Candidatas**,
**Pull requests** e **Execuções**. Dentro de uma execução, as abas são **Resumo**, **Árvore**,
**Gates**, **Achados** e **Imagens**.

## Quando usar

| Sua pergunta | Onde olhar |
|---|---|
| "Qual versão está em dev, homolog e prod?" | Monorepo → aba **Ambientes** |
| "Por que meu PR testou esses targets?" | Página do PR: **targets selecionados e por quê** |
| "Meu Hermes CI ficou vermelho. O que conserto?" | Execução → aba **Achados**: cada achado traz o "como corrigir" |
| "O que falta para esse PR de promoção entrar?" | **Visão geral** ou Monorepo → **Ambientes**: as promoções pendentes, com a lista do que falta |
| "Essa imagem foi assinada?" | O selo de assinatura na célula do ambiente ou na aba **Imagens** |
| "Quem aprovou o que está em produção?" | Monorepo → **Ambientes**: "chegou por", com o PR, quem aprovou e quem fez o merge |
| "A candidata já foi aceita?" | **Candidatas** |

O passo a passo de leitura está no guia [ler o portal](../guias/ler-portal.md).

## Por que o portal só lê?

Aprovar, promover e reverter são **PRs no GitHub**. Se o portal também tivesse botões para isso,
haveria dois caminhos para a mesma decisão, e só um deles deixaria rastro no Git.

```mermaid
flowchart LR
    subgraph FONTES["Fontes de verdade"]
        REP["hermes-report.json<br/>artefato de cada execução"]
        GIT["Git: hermes.yml, overlays,<br/>hermes-origem.yaml, infra/releases"]
        PRS["PRs que o Hermes abre"]
    end
    FONTES -->|"token somente leitura,<br/>só no servidor"| POR["Portal"]
    POR --> DEV["Você lê"]
    DEV -->|"para agir"| GH["PR no GitHub"]
    GH -->|"merge muda o Git"| GIT
```

As setas só vão **para** o portal. Quando você quer agir, vai ao GitHub.

## De onde vêm os dados

| Informação | Fonte |
|---|---|
| Ambientes e ordem | `ciclo.ambientes` do `hermes.yml` |
| Digest em cada ambiente | `images[].digest` do overlay |
| Build de um digest | `hermes-origem.yaml`; sem ele, o relatório de `push` que lista o digest em `artifacts` |
| Como chegou | O último commit no overlay e o PR (promoção ou rollback), com quem aprovou e quem fez o merge |
| Candidatas | `infra/releases/candidata-*.yaml`, `aceite-candidata-*.yaml` e os PRs de candidata |
| Assinatura | `artifacts[].signed` do relatório do build |
| Smoke | `smoke` do relatório do push que mergeou a promoção |

## Decisões de projeto

- **Token só no servidor.** O navegador nunca fala com a API do GitHub. O token é somente
  leitura.
- **Mesmas regras do engine.** O portal usa a mesma matriz de níveis, a mesma regra do modo dev
  e a mesma ordem de pendências do engine. Assim, "o que falta" no portal é o que o CI vai
  exigir.
- **O contrato é o schema.** Os tipos do portal são gerados do `hermes-report.schema.json` do
  engine. Um teste reprova se estiverem desatualizados. Relatórios inválidos são ignorados com
  aviso.
- **Falha sem quebrar.** Se uma parte falha (times, overlays, `hermes.yml`, modo dev), a página
  mostra um aviso e o resto continua funcionando.
- **Sem marca no repositório.** A identidade visual vem de um pacote de marca externo, escolhido
  no build. O repositório só traz um pacote neutro.

Detalhes de implementação na
[arquitetura do portal](https://github.com/ever-sandbox/hermes-portal/blob/main/docs/arquitetura.md).
