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

- [ ] O endereço do portal da sua org (pergunte ao time da plataforma) e uma conta do GitHub que seja
      membro da org, **ou**
- [ ] Node.js instalado, para rodar o portal no seu computador.

## Quem entra e o que vê

Com dados reais, o login com GitHub é obrigatório, em duas camadas:

```mermaid
flowchart LR
    L["Entrar com GitHub"] --> M{"É membro ativo da org<br/>(ou do time) permitido?"}
    M -- "não" --> S["/sem-acesso"]
    M -- "sim" --> R["Vê só os repositórios<br/>que lê no GitHub"]
```

- **Quem entra:** membros ativos das orgs ou times configurados. Convite pendente não vale.
- **O que vê:** só os repositórios que a própria pessoa lê no GitHub. Os outros aparecem como se não
  existissem.
- **Perdeu ou ganhou acesso?** Vale no portal em até 1 minuto. A sessão dura até 8 horas, e **Sair**
  também revoga o token no GitHub.

A área **Políticas** é a exceção: mostra a org inteira, e só para
[administradores](politicas-da-org.md#ver-no-portal).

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
| Como peço um repositório novo? | **Novo repositório** › **Criar monorepo** ou **Criar single repo**. Veja [Criar um repositório](criar-repositorio.md) | `/novo` |
| Como está o meu pedido de repositório? | **Novo repositório** › **Ver os pedidos** | `/novo/pedidos` e `/novo/pedidos/<n>` |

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
  e Members: read). O token só é lido no servidor;
- o login com GitHub (`HERMES_PORTAL_OAUTH_CLIENT_ID`, `HERMES_PORTAL_OAUTH_CLIENT_SECRET` e
  `HERMES_PORTAL_SESSION_SECRET`). Só no `npm run dev`, `HERMES_PORTAL_DEV_NO_AUTH=true` abre sem
  login, com uma faixa de aviso.

## Para quem publica o portal

| Variável | Uso |
|---|---|
| `HERMES_PORTAL_ACCESS` | Quem entra: `org` ou `org*time`, por vírgula (`acme,acme*plataforma`). Padrão: as orgs donas de `HERMES_PORTAL_REPOS`. Confere com o token de leitura (Members: read) |
| `HERMES_PORTAL_REQUIRE_GITHUB_APP` | `true` recusa OAuth App. Recomendado em produção |
| `HERMES_PORTAL_SESSION_SECRET_PREVIOUS` | Rotação: o segredo antigo, só para ler sessões. Apague depois de 8 horas |
| `HERMES_PORTAL_TRUSTED_PROXIES` | Quantos proxies de confiança há na frente (padrão 0) |
| `HERMES_PORTAL_ALLOW_HTTP_LOCALHOST` | `true` aceita cookies sem `Secure` em `http://localhost` |
| `HERMES_PORTAL_DEV_NO_AUTH` | Só `next dev`. Um app compilado recusa subir com ela |

- **Use um GitHub App no login**, não um OAuth App: permissões de repositório **Actions** (leitura e
  escrita) e **Metadata** (leitura), instalado nos repositórios do portal, com callback
  `https://<portal>/auth/callback` e tokens de usuário que expiram. O OAuth App funciona, mas pede o
  escopo `repo` inteiro, e o portal avisa na subida. É outro App, separado dos três
  [Apps do Hermes](configurar-apps.md).
- **Configuração errada não sobe:** login pela metade, dados do GitHub sem login ou opção de
  desenvolvimento em produção encerram o processo, com o motivo no log.
- **Saúde:** `/healthz` diz se o processo responde; `/readyz`, se a configuração vale e o token de
  leitura é aceito (503 se não). Nenhum mostra dados.
- **Atualize o portal antes dos repositórios.** Ele lê o relatório no formato do engine que conhece:
  um portal anterior ignora os relatórios da v0.33.0.

Todas as variáveis estão no
[README do portal](https://github.com/ever-sandbox/hermes-portal/blob/main/README.md).

## Como saber que deu certo

- A página inicial (`/monorepos`) abre com os painéis **Promoções pendentes** e **Candidatas em
  andamento** e a lista de monorepos.
- O seu repositório aparece na lista com a saúde e a sincronia de cada ambiente. Clicando nele,
  a barra lateral mostra as seções do monorepo.

## Problemas comuns

| O que aparece | Por quê | O que fazer |
|---|---|---|
| "execução não encontrada" | O artefato `hermes-report` expirou no Actions | Normal para execuções antigas. Veja uma mais recente |
| "Sua conta não tem acesso" (`/sem-acesso`) | A conta não é membro ativo da org ou do time | Aceite o convite da org ou peça acesso. Espere um minuto e entre de novo |
| Não vejo um repositório do time | Você não lê esse repositório no GitHub, ou o App do login não está instalado nele | Peça acesso no GitHub; a plataforma confere a instalação do App |
| As execuções novas sumiram depois de atualizar o engine | O portal é mais antigo que o contrato do relatório | A plataforma atualiza o portal (o log mostra `report.invalid`) |
| O portal não sobe | Configuração de login recusada | Leia `startup.refused` no log |
| Aprovei um PR e o portal ainda mostra pendente | Cache de 60 segundos | Espere um minuto e recarregue |
| A faixa do modo dev não some | Cache de 5 minutos | Espere e recarregue |
| Ambiente "sem dados" | O overlay do ambiente ainda não tem digest | Normal antes da primeira promoção para esse ambiente |
| Meu repositório não aparece (rodando local) | Ele não está em `HERMES_PORTAL_REPOS`, ou `HERMES_PORTAL_SOURCE` não é `github` | Ajuste as variáveis e suba de novo |

Para entender por que o portal quase só lê, leia [Portal](../explicacao/portal.md).
