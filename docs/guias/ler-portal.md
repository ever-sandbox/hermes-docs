# Ler o portal

O [hermes-portal](https://github.com/ever-sandbox/hermes-portal) é **somente leitura**. Ele mostra
o que está nos relatórios `hermes-report.json` e no Git: `hermes.yml`, overlays, PRs do Hermes,
candidatas e releases. Ele não aprova, não promove e não dispara nada. Toda ação continua sendo um
PR no GitHub.

A hierarquia é **Time → Monorepos → Targets**.

## Perguntas e onde responder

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

## Como ler os estados

- **Saúde** (Saudável, Degradado, Desconhecido): o veredito da última execução do monorepo. Para
  um target, os gates dele na última execução em que ele entrou no plano.
- **Sincronia por ambiente:** sincronizado; promoção pendente (PR aberto ou digest diferente do
  ambiente anterior); ou sem dados (nenhum overlay com digest).
- **Chegou por:** o PR que mudou o overlay pela última vez (promoção ou rollback), quem fez o
  merge e quem aprovou (revisões APPROVED e, no modo dev, a etiqueta `hermes:aprovado`).
- **Origem:** lida do `hermes-origem.yaml` ao lado do overlay (build, commit, execução,
  assinatura, versão e candidata).
- **Candidata:** aguardando aceite, aceita, em prod, liberada, substituída ou reprovada.
- **Pendentes:** para cada PR aberto do Hermes, o que falta, na ordem do engine: `Hermes CI`,
  rascunho, aprovação de produção, ambiente congelado, conflito e o merge (ou auto-merge).
- **Cache:** na linha do tempo, cada target mostra `reused` (imagem reaproveitada) ou `executed`.

!!! note "Dados recentes"
    O portal guarda overlays e PRs em cache por 60 segundos e o modo dev por 5 minutos. Relatórios
    vêm dos artefatos do Actions: se o artefato expirou, a interface diz "execução não
    encontrada".

## Rodar o portal

Localmente, com os exemplos fictícios:

```bash
npm ci
npm run dev        # http://localhost:3000
```

Com dados reais, defina `HERMES_PORTAL_SOURCE=github`, `HERMES_PORTAL_REPOS` e um
`HERMES_PORTAL_TOKEN` **somente leitura** (Actions, Contents, Pull requests e Members: read). O
token só é lido no servidor. Todas as variáveis estão no `README.md` do portal.
