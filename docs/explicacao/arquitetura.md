# Arquitetura

Esta página explica **o que roda onde** no Hermes. Você não precisa saber DevOps para entender.
A ideia central cabe numa frase:

> **O GitHub Actions só aperta o botão. Quem decide é o engine do Hermes.**

## Os personagens

Pense numa cozinha de restaurante:

| Peça | Analogia | O que faz de verdade |
|---|---|---|
| **GitHub Actions** | A campainha | Percebe que algo aconteceu (um PR, um merge, uma revisão) e chama o Hermes. Não decide nada. |
| **Engine do Hermes** (`hermes`) | O chef | Programa em Python que decide tudo: o que testar, se passou, o que publicar e para onde promover. |
| **Dagger** | As bancadas isoladas | Roda cada tarefa pesada (testes, scans, build, smoke) dentro de um contêiner limpo, sempre do mesmo jeito. |
| **Registry** (GHCR, `ghcr.io/<org>`) | A despensa | Guarda as imagens prontas. Cada imagem tem um **digest**, uma "impressão digital" única. |
| **Git** (overlays em `infra/kubernetes/kustomize/`) | O cardápio do dia | Diz qual digest deve rodar em cada ambiente. |
| **Argo CD** | O garçom | Fica fora do Hermes. Depois do merge, lê o Git e aplica no cluster o que o overlay manda. |
| **`hermes-report.json`** | A comanda | O resultado de cada execução. Alimenta o resumo do job, o portal e a CLI. |

## Como as peças se ligam

```mermaid
flowchart LR
    DEV["Dev abre PR<br/>ou faz merge"] --> GHA["GitHub Actions<br/>caller fino"]
    GHA -->|"cada run: e uma chamada"| ENG["Engine hermes<br/>(Python)"]
    ENG -->|"testes, scans,<br/>build, smoke"| DAG["Dagger<br/>contêineres"]
    DAG -->|"publica imagem<br/>(só push na main)"| REG[("Registry<br/>GHCR")]
    ENG -->|"abre PR de promoção<br/>com o digest"| GIT[("Git<br/>overlays")]
    ENG --> REP["hermes-report.json"]
    REP --> SUM["Resumo do job"]
    REP --> POR["Portal"]
    ENG -->|"status Hermes CI"| GHA
    GIT -->|"depois do merge"| ARGO["Argo CD"]
    ARGO -->|"aplica"| K8S["Cluster"]
    REG -.->|"imagem pelo digest"| K8S
```

Repare em três coisas:

1. O GitHub Actions aparece só nas pontas: ele **chama** o engine e **mostra** o resultado.
2. O engine nunca aplica nada no cluster. Ele só **abre PRs** que mudam o Git.
3. Quem aplica no cluster é o Argo CD, lendo o Git depois do merge.

## O que acontece num PR

Este é o caminho de um PR comum, do push até o check verde (ou vermelho):

```mermaid
sequenceDiagram
    actor Dev
    participant GH as GitHub
    participant GHA as GitHub Actions
    participant ENG as Engine hermes
    participant DAG as Dagger

    Dev->>GH: abre ou atualiza o PR
    GH->>GHA: evento pull_request
    GHA->>ENG: job Politica: hermes ci --gate politica
    ENG->>GH: le hermes.yml e waivers da branch BASE
    ENG->>GH: le hermes-org.yml do repo .github da org
    ENG->>ENG: monta o plano e diz quais gates rodam
    par um job por gate
        GHA->>ENG: hermes ci --execute --gate GATE
        ENG->>DAG: roda testes e scans em conteiner
        DAG-->>ENG: passou ou falhou
    end
    GHA->>ENG: job Relatorio: hermes relatorio juntar
    ENG-->>GHA: hermes-report.json e resumo do job
    GHA->>ENG: hermes status (roda sempre)
    ENG->>GH: publica o status "Hermes CI"
    GH-->>Dev: check verde libera o merge
```

Depois do merge na `main`, o mesmo workflow roda de novo, agora como **push confiável**. Nesse
caso o engine também constrói e publica as imagens, assina cada uma e abre o PR de promoção para
o primeiro ambiente. Veja [Promoção por PR](promocao-por-pr.md).

## Por que não um YAML gigante?

Muita empresa escreve o CI/CD inteiro no arquivo YAML do workflow. Funciona no começo. Depois de
um tempo, o arquivo vira um monstro:

- **Não dá para testar.** Para saber se uma mudança no YAML funciona, você precisa rodar o CI de
  verdade e esperar.
- **Não dá para rodar no seu computador.** O YAML só funciona dentro do GitHub Actions.
- **A lógica fica duplicada.** Um pedaço no YAML, outro em scripts, outro na cabeça de alguém.
- **Cada repositório vira um caso especial.** Cada um copia e ajeita o YAML do seu jeito.

O Hermes faz o contrário. É como uma receita de bolo: o YAML só diz "chame o chef". A receita
de verdade mora no engine, que é um programa Python com testes.

```mermaid
flowchart LR
    subgraph RUIM["YAML gigante"]
        Y1["Centenas de linhas de YAML<br/>com if e scripts"] --> Y2["Sem testes"]
        Y1 --> Y3["Só roda no CI"]
    end
    subgraph HERMES["Hermes"]
        H1["Caller de poucas linhas"] --> H2["hermes ci"]
        H2 --> H3["Python testado"]
        H3 --> H4["Roda igual no laptop<br/>e no CI"]
    end
```

O que você ganha com isso:

- **O mesmo comando roda no seu laptop e no CI.** Por exemplo, `hermes plan --base main --why`
  mostra o que o CI vai testar e por quê.
- **Todo repositório usa o mesmo workflow.** O seu repositório tem só um caller fino, gerado por
  `hermes init`, que aponta para `<org>/hermes-engine/.github/workflows/ci.yml@hermes/vX.Y.Z`.
- **Trocar de orquestrador é barato.** Só a camada fina muda.

A regra da casa: cada `run:` do workflow é **uma única chamada** ao `hermes`. No próprio
repositório do engine, um guard chamado `workflows` reprova qualquer `run:` com lógica (`&&`,
`|`, `;`, `if` ou várias linhas).

## Por dentro do engine: camadas

Por dentro, o engine é dividido em camadas. Cada camada só pode usar as que estão abaixo dela.
O `import-linter` confere essa regra em todo PR do engine.

```mermaid
flowchart TD
    E["entrypoints/<br/>CLI: lê argumentos e escreve a saída"] --> S["services/<br/>casos de uso: plan, ci, promote, rollback..."]
    S --> AD["adapters/<br/>conversa com o mundo: git, GitHub, registry, YAML, Dagger"]
    AD --> C["contracts/<br/>formatos dos arquivos: hermes.yml, report..."]
    C --> D["domain/<br/>regras puras, sem IO"]
```

| Camada | Pode importar | Para que serve |
|---|---|---|
| `entrypoints/` | services, adapters, contracts, domain | A CLI `hermes`: lê argumentos e mostra a saída |
| `services/` | adapters, contracts, domain | Os casos de uso (`plan`, `ci`, `promote`, `rollback`, `init`, `doctor`, `setup`...) |
| `adapters/` | contracts, domain | Tudo que toca o mundo de fora: arquivos, YAML estrito, git, GitHub, registry, Dagger |
| `contracts/` | domain | Os modelos dos arquivos; deles saem os JSON Schemas |
| `domain/` | só a biblioteca padrão do Python | Regras puras, testadas em milissegundos, sem rede nem disco |

Por que isso importa para você? Porque as regras que decidem se seu PR passa ficam no `domain/`,
cobertas por testes rápidos. Só o `adapters/containers.py` conhece o Dagger, e só os adapters
rodam processos externos.

## Os arquivos que o Hermes entende

Cada propósito tem **um** arquivo, com um schema gerado dos modelos e conferido no CI:

| Arquivo | Para que serve |
|---|---|
| `hermes.yml` v2 | O ciclo e a segurança de um repositório |
| `hermes-org.yml` | A política da org (fica no repositório `<org>/.github`) |
| `.hermes/waivers.yml` | As exceções aprovadas |
| `hermes-report.json` | O resultado de cada execução |

O YAML é lido no **modo estrito**: um erro de digitação vira erro, nunca um campo ignorado em
silêncio. Mudar um contrato de forma incompatível exige uma versão nova e uma ADR.

## A org define o piso: "só endurece"

A org define um mínimo de segurança. O repositório pode pedir **mais**, nunca **menos**.

```mermaid
flowchart LR
    ORG["hermes-org.yml<br/>piso da org"] --> EF{"vale o<br/>mais rígido"}
    REPO["hermes.yml<br/>pedido do repo"] --> EF
    EF --> RES["regra efetiva"]
```

Se o repositório omite um campo, herda o piso. Se pede menos que o piso, o piso continua valendo
e aparece o achado `POL001`, que não pode ser dispensado.

## Travas que ninguém contorna

1. **Um único check obrigatório: `Hermes CI`.** O veredito vem do plano: check ausente, pulado
   sem motivo ou com zero testes reprova. O job que publica esse status roda **sempre**, porque
   no GitHub um job pulado conta como aprovado. Desde a v0.39.0, cada gate roda no seu job (ADR
   0032): a **Política** decide quais rodam, e o **Relatório** junta as partes e reprova se um
   gate esperado não entregou a dele.
2. **As regras vêm da branch base.** Um PR não afrouxa a própria prova. Veja
   [Governança lida da base](governanca-da-base.md).
3. **Waivers** têm dono, justificativa e validade, e entram num PR só deles.
4. **Rulesets** aplicados por `hermes setup org`: PR obrigatório, `Hermes CI` exigido, histórico
   linear, squash e nenhum bypass (code owners e merge queue conforme a configuração da org).
5. **Promoção** só para o ambiente seguinte, sempre por digest e por PR. Produção exige candidata
   aceita e aprovação de outra pessoa.

## Nenhum nome de org no código

Se o nome da org, do registry ou do runner estiver escrito no código, a plataforma fica presa a
um lugar e, num repositório público, vaza informação. Por isso tudo que é da org mora no
`hermes-org.yml`. Os exemplos usam a org fictícia `acme` e o produto `loja`. O guard `literals` reprova
termos proibidos, que vêm de um secret e nunca ficam no repositório. Levar o Hermes para outra
org é rodar `hermes setup org` e `hermes init`, sem editar código.

## Para saber mais

- [O ciclo do Hermes](../comece-aqui/o-ciclo.md), do PR até produção.
- [Glossário](../referencia/glossario.md) para digest, overlay, target e outros termos.
- [Arquitetura do engine](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/arquitetura.md).
- ADRs [0001](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0001-orquestrador-fino.md),
  [0002](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0002-contratos-unicos.md),
  [0004](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0004-so-endurece.md),
  [0005](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0005-sem-org-fixa.md) e
  [0006](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0006-status-hermes-ci.md).
