# Ler o portal

O [hermes-portal](https://github.com/ever-sandbox/hermes-portal) é um site que mostra, num lugar
só, o que está acontecendo nos repositórios do Hermes: o que está em cada ambiente, o que está
esperando alguém e por que um PR ficou vermelho.

!!! note "O portal mostra. Quem decide é o PR."
    O portal lê os relatórios `hermes-report.json` e o Git (`hermes.yml`, overlays, PRs do
    Hermes, candidatas e releases). A única ação é o botão **Promover**, que só pede ao Hermes
    para abrir um PR (veja [Promover pelo portal](promover-sob-demanda.md)). O portal não
    aprova, não faz merge e não escreve no Git.

## Quando usar este guia

- Você quer saber **qual versão está em cada ambiente** e quem aprovou.
- Você quer ver **o que está esperando alguém** (um PR para aprovar, uma candidata para aceitar).
- Você quer entender um PR vermelho sem abrir o log do Actions.
- Você vai rodar o portal no seu computador.

## O que você precisa antes

- [ ] O endereço do portal da sua org (pergunte ao time da plataforma), **ou**
- [ ] Node.js instalado, para rodar o portal no seu computador.

## Como o portal se organiza

**Tudo fica dentro de um monorepo.** A página inicial lista os monorepos. Você entra em um e,
na barra lateral, aparecem as seções dele: Visão geral, Targets, Ambientes, Candidatas, Pull
requests, Execuções e Releases. As mesmas seções aparecem como abas no topo da página.

```mermaid
flowchart LR
    HOME["/monorepos (início)<br/>lista + Promoções pendentes<br/>+ Candidatas em andamento"] --> REPO["/monorepos/repo<br/>Visão geral"]
    REPO --> TGT["Targets"]
    REPO --> AMB["Ambientes"]
    REPO --> CAND["Candidatas"]
    REPO --> PRS["Pull requests"]
    REPO --> RUN["Execuções"]
    REPO --> REL["Releases"]
    TGT --> TGT1["um target"]
    PRS --> PR1["um PR"]
    RUN --> RUN1["uma execução"]
```

As migalhas no topo mostram onde você está, por exemplo
**Monorepos › loja › Execuções › Execução 9**. Clique em qualquer parte para voltar.

## Passo a passo: responder uma pergunta

1. Abra o portal. A página inicial é `/monorepos`.
2. Ache sua pergunta na tabela.
3. Entre no monorepo e vá na seção indicada (ou abra o endereço, trocando `<repo>`,
   `<target>`, `<n>` e `<id>` pelos seus valores).
4. Leia os estados com a ajuda da seção [Como ler os estados](#como-ler-os-estados).

| Pergunta | Onde clicar | Endereço |
|---|---|---|
| O que está esperando alguém? | Início: painéis **Promoções pendentes** e **Candidatas em andamento** | `/monorepos` |
| Quais monorepos estão saudáveis? | Início: lista com filtros de time, saúde e sincronia | `/monorepos` |
| Como está este monorepo? | Monorepo › **Visão geral**: resumo e árvore do plano | `/monorepos/<repo>` |
| O que está em cada ambiente e por quê? | Monorepo › **Ambientes** | `/monorepos/<repo>/ambientes`, e `?amb=<ambiente>` para o detalhe |
| O que pode ser promovido agora? | Monorepo › **Ambientes** › **Pode receber** | `/monorepos/<repo>/ambientes` |
| Qual digest, build e aprovação de um target em cada ambiente? | Monorepo › **Targets** › o target | `/monorepos/<repo>/targets/<target>` |
| Por que este PR está vermelho? | Monorepo › **Pull requests** › o PR: resumo, árvore, gates e achados com "como corrigir" | `/monorepos/<repo>/pr/<n>` |
| O que uma execução fez? | Monorepo › **Execuções** › a execução: gates, nível, SBOM e imagens com assinatura | `/monorepos/<repo>/runs/<id>` |
| Qual candidata está em UAT e quem aceitou? | Monorepo › **Candidatas** | `/monorepos/<repo>/candidatas` |
| O que foi liberado? | Monorepo › **Releases** | `/monorepos/<repo>/releases` |

Exemplo: para ver o que está em `prod` no repositório `loja`, abra
`/monorepos/loja/ambientes?amb=prod`.

!!! tip "Links antigos continuam funcionando"
    Endereços da navegação anterior redirecionam para o lugar novo: `/monorepos/<repo>?aba=ambientes`
    vai para `/monorepos/<repo>/ambientes`; `/`, `/times`, `/execucoes` e `/releases` vão para
    `/monorepos`; `/candidatas` vai para o painel **Candidatas em andamento** do início.

## Como ler os estados

- **Saúde** (Saudável, Degradado, Desconhecido): o resultado da última execução do monorepo.
  Para um target, os gates dele na última execução em que ele entrou no plano.
- **Sincronia por ambiente:**
    - *sincronizado*;
    - *promoção pendente*: existe um PR aberto, ou o digest é diferente do ambiente anterior;
    - *sem dados*: nenhum overlay com digest.
- **Chegou por:** o PR que mudou o overlay pela última vez (promoção ou rollback), quem fez o
  merge e quem aprovou (revisões APPROVED e, no modo dev, a etiqueta `hermes:aprovado`).
- **Origem:** lida do `hermes-origem.yaml` ao lado do overlay (build, commit, execução,
  assinatura, versão e candidata).
- **Candidata:** aguardando aceite, aceita, em prod, liberada, substituída ou reprovada.
- **Pendentes:** para cada PR aberto do Hermes, o que falta, na ordem do engine: `Hermes CI`,
  rascunho, aprovação de produção, ambiente congelado, conflito e o merge (ou auto-merge).
- **Cache:** na linha do tempo, cada target mostra `reused` (imagem reaproveitada) ou `executed`
  (construída de novo).

!!! note "Os dados podem demorar um pouco"
    O portal guarda overlays e PRs em cache por 60 segundos e o modo dev por 5 minutos.
    Relatórios vêm dos artefatos do Actions: se o artefato expirou, a interface diz "execução
    não encontrada".

## Passo a passo: rodar o portal no seu computador

1. Clone o repositório do portal e entre na pasta.
2. Instale as dependências e suba o servidor. Sem configurar nada, ele usa os exemplos
   fictícios:

    ```bash
    npm ci
    npm run dev        # http://localhost:3000
    ```

3. Abra `http://localhost:3000` no navegador.

Para ver dados reais, defina antes de subir:

- `HERMES_PORTAL_SOURCE=github`;
- `HERMES_PORTAL_REPOS` (os repositórios `<owner>/<nome>`, separados por vírgula);
- `HERMES_PORTAL_TOKEN`, um token do GitHub **somente leitura** (Actions, Contents, Pull requests
  e Members: read). O token só é lido no servidor.

Todas as variáveis estão no `README.md` do portal.

## Como saber que deu certo

- A página inicial (`/monorepos`) abre com os painéis **Promoções pendentes** e **Candidatas em
  andamento** e a lista de monorepos.
- O seu repositório aparece na lista com a saúde e a sincronia de cada ambiente. Clicando nele,
  a barra lateral mostra as seções do monorepo.

## Problemas comuns

| O que aparece | Por quê | O que fazer |
|---|---|---|
| "execução não encontrada" | O artefato `hermes-report` expirou no Actions | Normal para execuções antigas. Veja uma mais recente |
| Aprovei um PR e o portal ainda mostra pendente | Cache de 60 segundos | Espere um minuto e recarregue |
| A faixa do modo dev não some | Cache de 5 minutos | Espere e recarregue |
| Ambiente "sem dados" | O overlay do ambiente ainda não tem digest | Normal antes da primeira promoção para esse ambiente |
| Meu repositório não aparece (rodando local) | Ele não está em `HERMES_PORTAL_REPOS`, ou `HERMES_PORTAL_SOURCE` não é `github` | Ajuste as variáveis e suba de novo |

Para entender por que o portal quase só lê, leia [Portal](../explicacao/portal.md).
