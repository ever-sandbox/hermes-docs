# Portal

Resumo: **o [hermes-portal](https://github.com/ever-sandbox/hermes-portal) é uma tela para
ver o estado da entrega. Ele mostra tudo, mas não aprova, não faz merge e não reverte nada. A
única ação, o botão Promover, só pede ao Hermes para abrir um PR.**

Pense no painel de voos de um aeroporto. Ele mostra qual voo saiu, qual atrasou e qual está
embarcando. Mas ninguém decola apertando o painel. Quem decide é a torre. No Hermes, a "torre"
são os PRs no GitHub e o engine.

## O que você encontra no portal

**Tudo é característica de um monorepo.** Por isso o portal começa pela lista de monorepos e
todo o resto fica dentro de cada um.

| Onde | O que mostra |
|---|---|
| **Início** (`/monorepos`) | A lista de monorepos (filtros de time, saúde e sincronia) e dois painéis: **Promoções pendentes** e **Candidatas em andamento** |
| Monorepo › **Visão geral** | Resumo do monorepo e a árvore do plano (ondas → targets → gates) |
| Monorepo › **Targets** | Os targets do monorepo, com filtros de stack e saúde. Cada target mostra versão e digest por ambiente |
| Monorepo › **Ambientes** | A matriz de versões por ambiente, o painel **Pode receber** com o botão **Promover**, os PRs pendentes e o "por quê" de cada ambiente |
| Monorepo › **Candidatas** | As candidatas a produção e em que pé está cada uma (aguardando aceite, aceita, em prod...) |
| Monorepo › **Pull requests** | Os PRs do monorepo. Cada PR abre em abas: resumo, árvore, gates e achados |
| Monorepo › **Execuções** | As execuções do Hermes CI. Cada uma abre em abas: **Resumo**, **Árvore**, **Gates**, **Achados** e **Imagens** |
| Monorepo › **Releases** | As versões candidatas e liberadas (Releases do GitHub) |

Dentro de um monorepo, a barra lateral mostra o nome dele e essas seções. As migalhas no topo
(Monorepos › loja › Ambientes) levam de volta.

## Quando usar

| Sua pergunta | Onde olhar |
|---|---|
| "Qual versão está em dev, homolog e prod?" | Entre no monorepo › **Ambientes** |
| "O que dá para promover agora?" | Entre no monorepo › **Ambientes** › **Pode receber** |
| "Por que meu PR testou esses targets?" | Monorepo › **Pull requests** › o PR: **targets selecionados e por quê** |
| "Meu Hermes CI ficou vermelho. O que conserto?" | Monorepo › **Execuções** › a execução › aba **Achados**: cada achado traz o "como corrigir" |
| "O que falta para esse PR de promoção entrar?" | Início › **Promoções pendentes**, ou monorepo › **Ambientes**: a lista do que falta |
| "Essa imagem foi assinada?" | O selo de assinatura na célula do ambiente ou na aba **Imagens** da execução |
| "Quem aprovou o que está em produção?" | Monorepo › **Ambientes**: "chegou por", com o PR, quem aprovou e quem fez o merge |
| "A candidata já foi aceita?" | Início › **Candidatas em andamento**, ou monorepo › **Candidatas** |

O passo a passo de leitura está no guia [ler o portal](../guias/ler-portal.md).

## Por que o portal (quase) só lê?

Aprovar, promover e reverter são **PRs no GitHub**. Se o portal também tivesse botões que
mudassem os ambientes, haveria dois caminhos para a mesma decisão, e só um deles deixaria rastro
no Git. Por isso o botão **Promover** não promove: ele dispara o workflow `hermes-promover.yml`,
que abre o PR. Aprovação, CI e merge continuam no PR (veja
[Promover pelo portal](../guias/promover-sob-demanda.md)).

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

- **Token só no servidor.** O navegador nunca fala com a API do GitHub. O token que lê os
  dados é somente leitura. O disparo do **Promover** usa outro token (o de quem clicou, com o
  login do GitHub ligado). O pedido de repositório novo também: o portal abre a issue no `.github`
  em nome de quem pediu, e quem cria o repositório é o engine, depois do aceite de um admin
  (veja [Criar um repositório](../guias/criar-repositorio.md)).
- **Cada um vê o que já lê no GitHub.** Só entra quem é membro da org (ou do time) permitida, e cada
  repositório é conferido com o token da própria pessoa (cache de 1 minuto). Falha ao conferir fecha,
  nunca abre. Veja [quem entra e o que vê](../guias/ler-portal.md#quem-entra-e-o-que-ve).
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
