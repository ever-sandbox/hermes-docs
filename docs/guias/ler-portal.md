# Ler o portal

O [hermes-portal](https://github.com/ever-sandbox/hermes-portal) é um site que mostra, num lugar
só, o que está acontecendo nos repositórios do Hermes: o que está em cada ambiente, o que está
esperando alguém e por que um PR ficou vermelho.

!!! note "O portal só mostra. Ele não faz nada."
    O portal é **somente leitura**. Ele lê os relatórios `hermes-report.json` e o Git
    (`hermes.yml`, overlays, PRs do Hermes, candidatas e releases). Ele não aprova, não promove e
    não dispara nada. Toda ação continua sendo um PR no GitHub.

## Quando usar este guia

- Você quer saber **qual versão está em cada ambiente** e quem aprovou.
- Você quer ver **o que está esperando alguém** (um PR para aprovar, uma candidata para aceitar).
- Você quer entender um PR vermelho sem abrir o log do Actions.
- Você vai rodar o portal no seu computador.

## O que você precisa antes

- [ ] O endereço do portal da sua org (pergunte ao time da plataforma), **ou**
- [ ] Node.js instalado, para rodar o portal no seu computador.

## Como o portal se organiza

A hierarquia é **Time → Monorepos → Targets**.

```mermaid
flowchart LR
    HOME["/ (início): o que está pendente"] --> MONOS["/monorepos"]
    MONOS --> REPO["/monorepos/repo"]
    REPO --> AMB["aba ambientes"]
    REPO --> CAND["aba candidatas"]
    REPO --> TGT["/targets/target"]
    REPO --> PRP["/pr/n"]
    REPO --> RUN["/runs/id"]
    REPO --> REL["/releases"]
```

## Passo a passo: responder uma pergunta

1. Ache sua pergunta na tabela.
2. Abra a página indicada (troque `<repo>`, `<target>`, `<n>` e `<id>` pelos seus valores).
3. Leia os estados com a ajuda da seção [Como ler os estados](#como-ler-os-estados).

| Pergunta | Página |
|---|---|
| O que está esperando alguém? | `/`: promoções pendentes e execuções recentes |
| Quais monorepos estão saudáveis? | `/monorepos`, com filtros de time, saúde e sincronia |
| O que está em cada ambiente e por quê? | `/monorepos/<repo>?aba=ambientes`, e `&amb=<ambiente>` para o detalhe |
| Qual digest, build e aprovação de um target em cada ambiente? | `/monorepos/<repo>/targets/<target>` |
| Por que este PR está vermelho? | `/monorepos/<repo>/pr/<n>`: resumo, árvore, gates e achados com "como corrigir" |
| O que uma execução fez? | `/monorepos/<repo>/runs/<id>`: gates, nível, SBOM e imagens com assinatura |
| Qual candidata está em UAT e quem aceitou? | `/monorepos/<repo>?aba=candidatas` ou `/candidatas` |
| O que foi liberado? | `/monorepos/<repo>/releases` ou `/releases` |

Exemplo: para ver o que está em `prod` no repositório `loja`, abra
`/monorepos/loja?aba=ambientes&amb=prod`.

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

- A página inicial (`/`) abre e lista promoções pendentes e execuções recentes.
- Em `/monorepos`, o seu repositório aparece com a saúde e a sincronia de cada ambiente.

## Problemas comuns

| O que aparece | Por quê | O que fazer |
|---|---|---|
| "execução não encontrada" | O artefato `hermes-report` expirou no Actions | Normal para execuções antigas. Veja uma mais recente |
| Aprovei um PR e o portal ainda mostra pendente | Cache de 60 segundos | Espere um minuto e recarregue |
| A faixa do modo dev não some | Cache de 5 minutos | Espere e recarregue |
| Ambiente "sem dados" | O overlay do ambiente ainda não tem digest | Normal antes da primeira promoção para esse ambiente |
| Meu repositório não aparece (rodando local) | Ele não está em `HERMES_PORTAL_REPOS`, ou `HERMES_PORTAL_SOURCE` não é `github` | Ajuste as variáveis e suba de novo |

Para entender por que o portal é só leitura, leia [Portal](../explicacao/portal.md).
