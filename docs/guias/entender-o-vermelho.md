# Entendendo o vermelho do Hermes

Desde a v0.40.0, cada verificação (gate) do Hermes roda no **seu próprio job**. Na lista de checks
do PR, você vê um item por gate, como `hermes / Segredos` ou `hermes / Build e testes`, e o check
`Hermes CI` diz **qual gate** falhou e **por qual regra**.

Este guia mostra o que cada job verifica, onde clicar para achar o erro e como saber se o vermelho
é do seu código, da infraestrutura ou só espera de alguém.

## Quando usar este guia

- O `Hermes CI` do seu PR está vermelho (❌) ou amarelo parado (🟡) e você quer saber por quê.
- Você quer ver o log inteiro de um scanner ou de um teste, sem cortes.
- Você não sabe se precisa mexer no código ou só esperar.

Se o `Hermes CI` nem aparece no PR, ou se você precisa da tabela de todos os códigos, vá para
[Diagnosticar o Hermes CI vermelho](diagnosticar-hermes-ci.md).

## O que você precisa antes

- [ ] Acesso ao PR e à aba **Actions** do repositório.
- [ ] O repositório usando o engine `hermes/v0.40.0` ou mais novo (o `engine-ref` do caller). O
      caller não muda: só a versão.

## Como os jobs se encadeiam

```mermaid
flowchart LR
    POL["Política<br/>(segundos)"] --> SEC["Segredos"]
    POL --> SAS["Análise estática (SAST)"]
    POL --> VUL["Vulnerabilidades"]
    POL --> SCA["Licenças (SCA)"]
    POL --> SBM["SBOM"]
    POL --> TST["Build e testes"]
    POL --> SIG["Assinatura"]
    SEC --> BLD["Build da imagem"]
    SAS --> BLD
    VUL --> BLD
    SCA --> BLD
    SBM --> BLD
    TST --> BLD
    SIG --> BLD
    BLD --> REL["Relatório"]
    REL --> COM["comentário no PR"]
    REL --> CI["Hermes CI"]
```

1. **Política** roda primeiro e termina em segundos. Ela confere as regras (título do PR,
   governança, aprovações, ambiente congelado, hotfix, linha de manutenção), o plano e as versões,
   e decide **quais gates rodam**. Um título fora do padrão (`CMT001`) aparece aqui, sem esperar os
   testes. Mesmo com a Política vermelha, os gates rodam: você vê todos os problemas de uma vez.
2. **Os gates rodam em paralelo**, um job cada. Só aparecem os gates que o nível do repositório
   liga: num repositório `wood`, por exemplo, não há job de SAST.
3. **Build da imagem**: no PR, constrói a imagem **sem publicar** e roda mesmo se outro gate
   falhou, para você ver todos os problemas de uma vez. No push na `main`, só publica se nenhum
   gate falhou.
4. **Relatório** junta o resultado de todos os jobs num `hermes-report.json` (o mesmo de sempre,
   que o portal lê). Ele reprova se um gate reprovou ou se um gate que devia rodar **não entregou**
   o resultado (job cancelado ou morto vira `INF001`, nunca aprovação).
5. **Hermes CI** publica o check que decide o merge. Continua sendo o **único check
   obrigatório**: os jobs de gate ajudam a achar o erro, mas o merge depende só dele.

## O que cada job verifica

| Job na lista de checks | O que verifica | Ferramenta | Códigos que costuma dar |
|---|---|---|---|
| **Política** | Título do PR, `hermes.yml`, waivers, governança, aprovações, ambiente congelado, hotfix, overlays e, desde a v0.41.0, as garantias trunk-based | o próprio Hermes | `CMT001`, `CFG`, `GOV`, `PRD001`, `ACE001`, `ENV001`, `HOT`, `TBD` |
| **Segredos** | Senha, token ou chave no código | gitleaks | `SEC001` |
| **Análise estática (SAST)** | Padrões inseguros no código | Semgrep | `SAS001` |
| **Vulnerabilidades** | Dependências com falha grave conhecida | Trivy | `VUL001` |
| **Licenças (SCA)** | Dependências com licença proibida | Trivy | `SCA001` |
| **SBOM** | A lista de componentes foi gerada | Syft | `SBM001` |
| **Build e testes** | Cada target afetado compila e os testes passam | o runner da stack | `TST001` |
| **Assinatura** | A imagem do overlay foi assinada pelo Hermes | cosign | `SIG001`, `SIG002` |
| **Build da imagem** | A imagem constrói a partir do `Dockerfile` | Docker (Dagger) | `BLD001` |
| **Relatório** | Junta tudo; não roda o seu código | o próprio Hermes | `INF001` se faltou um gate |

Os níveis e modos que ligam cada gate estão em [Níveis e gates](../referencia/niveis-e-gates.md).

## Passo a passo

### 1. Leia a descrição do `Hermes CI`

Na lista de checks do PR, a linha do `Hermes CI` já diz o motivo. Por exemplo:

| Descrição | O que quer dizer |
|---|---|
| `1 gate falhou: Segredos (SEC001)` | O gate Segredos reprovou pela regra `SEC001` |
| `2 gates falharam: Build e testes (TST001); Licenças (SCA) (SCA001)` | Dois gates reprovaram; cada um com a sua regra |
| `1 gate falhou: Política (CMT001)` | Uma regra da Política reprovou (aqui, o título do PR) |
| `infraestrutura, rode de novo: 1 gate falhou: Vulnerabilidades (INF001)` | Uma ferramenta não conseguiu rodar. Não é o seu código |
| `aguardando aprovação (PRD001); nada a corrigir` | Falta só a aprovação de alguém. O check fica **pendente** (🟡), não vermelho |

### 2. Abra o job do gate que falhou

1. Na lista de checks do PR, clique em **Details** ao lado do job que está com ❌, por exemplo
   `hermes / Segredos`.
2. Abra o **Summary** do job (resumo). Ele mostra **só aquele gate**: o veredito, os bloqueios com
   o **como corrigir**, os avisos e o tempo que o gate levou.
3. Para ver o log, volte ao job e abra o passo do `hermes ci`. O log vem **inteiro**, sem cortes, e
   separado em **grupos** que abrem e fecham: um por target (nos testes e no build) ou um por
   scanner. Abra só o grupo do target ou do scanner que reprovou.

```mermaid
flowchart LR
    A["Lista de checks do PR"] --> B["Job com ❌<br/>ex.: hermes / Segredos"]
    B --> C["Summary:<br/>bloqueios e como corrigir"]
    B --> D["Log inteiro,<br/>um grupo por target ou scanner"]
    B --> E["Anotações na linha<br/>(aba Files changed)"]
```

### 3. Veja a linha do problema na aba Files changed

Quando o achado tem arquivo e linha (um segredo, um padrão inseguro do Semgrep, uma dependência
vulnerável), o Hermes cria uma **anotação** no PR. Abra a aba **Files changed**: a anotação aparece
logo abaixo da linha com o problema. O GitHub mostra até 50 anotações por job; o resto continua no
Summary e no log.

### 4. Descubra que tipo de vermelho é e aja

O comentário do Hermes no PR também marca cada bloqueio com o tipo:

| Tipo | Como aparece | O que fazer |
|---|---|---|
| **Seu código** | O bloqueio sem marca, com ❌ no gate | Siga a coluna **Como corrigir**, corrija na mesma branch e faça push. O CI roda de novo sozinho |
| **Infraestrutura** | `🔧 infraestrutura, não é o seu código:` no comentário e `infraestrutura, rode de novo` no `Hermes CI`. Regra `INF001` | Na execução, clique em **Re-run failed jobs**. Se continuar, veja [GitHub ou registry fora](../operacao/github-ou-registry-fora.md) |
| **Aguardando alguém** | `⏸️ aguardando alguém:` no comentário e `aguardando aprovação` no `Hermes CI`, que fica **pendente** (🟡). Regras `PRD001`, `ACE001`, `HOT006` ou `GOV010` | Nada a corrigir no código. Peça a aprovação a quem pode aprovar (o comentário diz quem). O check reavalia sozinho quando a pessoa aprova |

!!! warning "Pendente também trava o merge"
    O `Hermes CI` pendente por aprovação não é vermelho, mas o merge continua bloqueado: o GitHub
    só libera com o check verde. Quando a aprovação chega, o check fica verde sozinho.

## Avisos trunk-based: TBD001, TBD002 e TBD003

Desde a v0.41.0, o job **Política** confere três promessas do trunk-based (veja
[os padrões](../comece-aqui/padroes.md#as-quatro-promessas-e-quem-cobra-cada-uma)). Só em PR
para a `main` (a branch padrão): um PR empilhado sobre outra branch é avaliado quando chega à
`main`, e os PRs para uma linha `release/*` ficam de fora. Os PRs do próprio Hermes (`hermes/*`)
também ficam de fora.

!!! info "Por enquanto, só aviso"
    As três começam em `warn`: aparecem como ⚠ no comentário do PR, com o texto
    "(aviso: ainda não reprova; a org decide quando passa a bloquear)", e o `Hermes CI` continua
    verde. Quando a org ligar `block` (no [`hermes-org.yml`](../referencia/hermes-org-yml.md#trunk)),
    o mesmo achado deixa o `Hermes CI` vermelho com `Política (TBD00x)`. Os limites do seu
    repositório podem ser outros: o texto do achado sempre diz o limite que vale.

| Regra | Mensagem (exemplo) | O que quer dizer | Como resolver | Waiver |
|---|---|---|---|---|
| `TBD001` | `branch com 6 dias; o limite é 3` | O commit mais antigo do PR tem mais dias que o limite (padrão 3). Conta a **data de autoria**: rebase ou `commit --amend` não zeram | Integre na `main` em pedaços menores, pelo menos a cada 3 dias. O que não está pronto vai escondido atrás de uma [feature flag](feature-flags.md). PR `hotfix/*` fica de fora | `branch-longa` |
| `TBD002` | `PR com 1240 linhas alteradas; o limite é 400` | Linhas acrescentadas + removidas desde que a branch saiu da `main` passaram do limite (padrão 400). Binários, lockfiles (inclusive o `packages.lock.json` do NuGet) e `**/generated/**` não contam | Divida o PR em partes que entram sozinhas (refatoração antes, comportamento depois) ou entregue atrás de uma [feature flag](feature-flags.md). Arquivo gerado? Peça para listá-lo em `trunk.ignorar` | `pr-grande` |
| `TBD003` | `a main está vermelha desde a1b2c3d: feat(loja-api): cupom (#42); só entram correções` | O último `Hermes CI` decidido nos 10 commits mais recentes da `main` falhou, e o seu PR não é `fix` nem `revert`. O commit citado é o primeiro da sequência vermelha (o culpado provável) | Primeiro a `main` volta ao verde (veja abaixo). Depois, atualize a sua branch | `main-vermelha` |

Os três waivers valem para o repositório inteiro (sem `alvo`; com `alvo`, não dispensam nada), com dono, justificativa e prazo,
como qualquer waiver. São para exceção planejada, como uma migração grande. Veja
[Pedir um waiver](waivers.md#garantias-trunk-based).

### A `main` está vermelha: corrija ou desfaça

Enquanto a `main` está vermelha, nada que está nela pode ir para produção, e todo PR novo herda o
problema. A regra é simples: **primeiro a `main` volta ao verde**. Só entram PRs com título
`fix: ...` ou `revert: ...` (com ou sem escopo, como `fix(loja-api): ...`).

```mermaid
flowchart LR
    R["main vermelha<br/>desde a1b2c3d"] --> Q{"A correção é<br/>rápida e óbvia?"}
    Q -- "sim" --> F["PR 'fix: ...'"]
    Q -- "não" --> V["PR 'revert: ...'<br/>git revert a1b2c3d"]
    F --> G["main verde"]
    V --> G
    G --> U["Os outros PRs<br/>atualizam a branch"]
```

Na dúvida, **desfaça**: é um PR pequeno, sem conflito, e o autor corrige com calma depois. O commit
culpado aparece no `TBD003` e no aviso de falha do [Teams](teams.md) (campos **Commit** e **Para
destravar**). Para desfazer:

```bash
git switch main
git pull
git switch -c revert/cupom-quebrado
git revert a1b2c3d             # o commit que o TBD003 cita; o Git abre o editor com a mensagem
git push -u origin revert/cupom-quebrado
gh pr create --title "revert: feat(loja-api): cupom (#42)" --body "A main ficou vermelha com a1b2c3d. Desfaz para destravar."
```

Como a `main` usa squash, cada PR é **um commit só**: o `git revert` desfaz o PR inteiro, sem
precisar escolher commits. Depois do merge do revert, a `main` volta ao verde e os outros PRs
atualizam a branch (**Update branch** no PR) para o `TBD003` sumir.

!!! tip "O título do PR é o que conta"
    O `TBD003` olha o **título do PR**, não a mensagem do commit. Um título `revert: ...` também
    segue o Conventional Commits, então o `CMT001` passa.

## Como saber que deu certo

- Todos os jobs de gate na lista de checks estão com ✅ (ou não aparecem, porque o nível não os
  liga).
- O `Hermes CI` está verde.
- O comentário do Hermes mostra **✅ CI aprovado**, com a coluna **Tempo** de cada gate na tabela
  **Gates**.

## Problemas comuns

| O que aparece | Causa provável | O que fazer |
|---|---|---|
| Só o **Relatório** está com ❌, e os gates estão verdes | Um gate esperado não entregou o resultado (job cancelado ou morto): `INF001` | **Re-run failed jobs**. O Hermes nunca trata um gate que faltou como aprovado |
| A **Política** falhou e nenhum job de gate apareceu | A Política não conseguiu decidir quais gates rodam (configuração inválida ou infraestrutura) | Leia o Summary da Política: o código (`CFG`, `INF001`) diz o que fazer |
| O **Build da imagem** rodou no PR mesmo com outro gate vermelho | É de propósito: no PR, ele mostra tudo de uma vez. Nada é publicado | Corrija os outros gates normalmente |
| No push da `main`, o **Build da imagem** foi pulado | Um gate falhou ou foi cancelado: o Hermes não publica imagem de código reprovado | Corrija o gate que falhou num PR novo |
| O comentário mostra o log cortado | O comentário guarda só um trecho, para caber no PR | O log inteiro está no job do gate, nos grupos do passo `hermes ci` |
| ⚠ `TBD001`, `TBD002` ou `TBD003` no comentário, com o `Hermes CI` verde | A garantia trunk-based está em `warn` | Nada trava, mas resolva: veja [Avisos trunk-based](#avisos-trunk-based-tbd001-tbd002-e-tbd003) |
| `TBD003` num PR que já é `fix:` | O título do PR não começa com `fix` ou `revert` seguido de `: ` (por exemplo, `Fix: ...` ou `fix - ...`) | Edite o título para `fix: ...` ou `fix(<target>): ...` |
| Faltam anotações na aba **Files changed** | O achado não tem arquivo e linha, ou o job passou do limite de 50 anotações | Veja o Summary e o log do job |

Outro código? Procure na tabela de
[Diagnosticar o Hermes CI vermelho](diagnosticar-hermes-ci.md#casos-comuns) ou no
[catálogo de regras](../referencia/regras.md).
