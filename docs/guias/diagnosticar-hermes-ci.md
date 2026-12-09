# Diagnosticar o Hermes CI vermelho

O `Hermes CI` é o check que decide se o seu PR pode entrar. Ele é um commit status publicado pelo
último job do workflow do engine e só fica verde se **todos** os jobs exigidos terminaram com
sucesso.

Este guia mostra onde olhar, como ler o que aparece e como resolver os casos mais comuns. Na
maioria das vezes, a resposta já está no **comentário do Hermes** no próprio PR.

!!! tip "Desde a v0.40.0: um job por gate"
    Cada gate roda no seu próprio job (`hermes / Segredos`, `hermes / Build e testes`...), com
    resumo, log inteiro e anotações na linha só dele. A descrição do `Hermes CI` diz o gate e a
    regra que falharam, por exemplo `1 gate falhou: Segredos (SEC001)`. Para o passo a passo de
    onde clicar e dos três tipos de vermelho, veja
    [Entendendo o vermelho do Hermes](entender-o-vermelho.md).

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
    APARECE -- "sim" --> COM["Leia o comentário do Hermes no PR<br/>ou clique em Details"]
    COM --> ID["Leia o ID do achado, ex.: CFG012, PRD001, TST001"]
    ID --> TIPO{"Que tipo de achado?"}
    TIPO -- "CFG: configuração" --> CFG["Corrija hermes.yml, waivers.yml ou overlays"]
    TIPO -- "CMT: título do PR" --> CMT["Edite o título do PR, sem push"]
    TIPO -- "PRD ou ACE: aprovação" --> APR["Peça a aprovação a alguém da lista"]
    TIPO -- "ENV: ambiente congelado" --> ENV["Espere ou descongele num PR próprio"]
    TIPO -- "TST, SAS, VUL, SCA, SBM: gate" --> GATE["Corrija o código ou peça um waiver"]
    TIPO -- "SEC: segredo" --> SEC["Remova o segredo e revogue a credencial"]
    TIPO -- "POL, GOV, REL, SIG: política" --> POL["Veja a tabela de casos comuns"]
    TIPO -- "erro de infraestrutura" --> INF["Clone raso, token, registry ou API do GitHub"]
    CFG --> LOCAL["Reproduza no seu computador com hermes ci"]
    GATE --> LOCAL
    LOCAL --> PUSH["Corrija, faça push e o CI roda de novo"]
```

## Como ler o comentário do Hermes no seu PR

Desde a v0.22.0, a cada execução do CI o Hermes deixa **um comentário** no seu PR com o
resultado. Ele não cria um comentário novo a cada push: **atualiza o mesmo**, então o que está
ali é sempre o da última execução. O conteúdo é o mesmo do resumo do job, só que no lugar onde
você já está.

Um comentário de CI aprovado, com um aviso, fica assim no Markdown (no GitHub, ele aparece
formatado, com cores e ícones):

```markdown
<h3><img src="https://raw.githubusercontent.com/acme/hermes-engine/hermes/v0.40.0/assets/hermes-icon.png" width="26" height="26" align="top" alt="Hermes"> Hermes · ✅ CI aprovado</h3>
<sub><b>ACME</b> · commit <code>a1b2c3d</code> · nível <b>wood</b> · modo <b>block</b></sub>

<!-- hermes:relatorio -->

> [!TIP]
> **Tudo certo.** O PR pode seguir para revisão e merge. Há 1 aviso(s) para olhar com calma.

#### ⚠️ Avisos

| Regra | O que aconteceu | Como corrigir |
|---|---|---|
| `DEV001` | MODO DESENVOLVIMENTO ATIVO até 2026-12-31: o autor pode aprovar a própria promoção. | Desligue governanca.modo_dev no hermes-org.yml antes de ir para produção real. |

#### Gates

| Gate | Exigência | Resultado |
|---|---|---|
| Conformidade | bloqueia | ✅ aprovado |
| Segredos | bloqueia | ✅ aprovado |

<details>
<summary>🧭 Plano: 1 de 1 target(s)</summary>

| Target | Stack | Imagem | Por que entrou |
|---|---|---|---|
| `root` | dotnet | — | entrada global alterada: hermes.yml |

**Ordem de execução (ondas):**

1. `root`

</details>

<details>
<summary>🏷️ Versões que este código vai gerar</summary>

| Target | Atual | Próxima | Nível |
|---|---|---|---|
| `root` | 0.1.0 | **0.1.1** | patch |

</details>

---
<sub><img src="https://raw.githubusercontent.com/acme/hermes-engine/hermes/v0.40.0/assets/hermes-icon.png" width="14" height="14" align="top" alt="Hermes"> Hermes v0.40.0 · ACME · <a href="https://github.com/acme/loja/actions/runs/123456789">execução</a> · <a href="https://docs.acme.example.com/hermes/">documentação</a></sub>
```

Leia de cima para baixo:

| Parte | O que diz | O que fazer |
|---|---|---|
| **Cabeçalho** | ✅ CI aprovado ou ❌ CI reprovado, a organização, o commit avaliado e o nível e o modo de segurança | Confira se o commit é o último que você enviou |
| **Veredito** (caixa colorida) | Verde (`TIP`): pode seguir para revisão e merge. Vermelho (`CAUTION`): quantos bloqueios impedem o merge | Se estiver vermelho, vá para a tabela de bloqueios |
| **⛔ Bloqueios** | Só aparece quando algo trava o merge. Cada linha tem a regra, o que aconteceu (e onde, em letra menor) e **como corrigir**. Desde a v0.40.0, a linha começa com `🔧 infraestrutura, não é o seu código` ou `⏸️ aguardando alguém` quando o problema não está no seu código | Siga a coluna "Como corrigir". O check roda de novo a cada push. Com 🔧, rode o job de novo; com ⏸️, peça a aprovação |
| **⚠️ Avisos** | Coisas para olhar com calma, que não travam o merge | Leia; resolva quando fizer sentido |
| **Gates** | Cada verificação, se ela bloqueia, avisa ou só observa, e o resultado: ✅ aprovado, ❌ reprovado, 💥 erro, ⛔ bloqueado, 🟡 dispensado. Desde a v0.40.0, também o **Tempo** de cada gate | Um ❌ num gate que "bloqueia" é o que deixa o check vermelho. O log desse gate está no job dele, na lista de checks do PR |
| **🧭 Plano** (recolhido) | Quais targets entraram e por quê, se a imagem foi ♻️ reaproveitada ou 🔨 construída, e a ordem (ondas) | Abra quando um target entrou (ou não entrou) e você não esperava |
| **🏷️ Versões** (recolhido) | A versão atual e a próxima de cada target, e o nível (major, minor, patch) | Confira se o tipo do título do PR gera a versão que você quer |
| **🔎 Informações** (recolhido) | Achados só informativos, como um gate dispensado por waiver | Nada a fazer, em geral |
| **Rodapé** | Versão do Hermes, organização, link da **execução** (o log completo) e da documentação | Clique em "execução" para ver o log |

Quando o CI reprova, o veredito e a tabela de bloqueios ficam assim (exemplo com um título de
PR fora do padrão):

```markdown
> [!CAUTION]
> **1 bloqueio(s) impedem o merge.** Cada um diz abaixo como corrigir; o check roda de novo a cada push.

#### ⛔ Bloqueios

| Regra | O que aconteceu | Como corrigir |
|---|---|---|
| `CMT001` | título do PR fora do padrão Conventional Commits: 'Ajustes no cupom'<br><sub>título do PR</sub> | edite o título do PR para '<tipo>(<target>): <descrição>', ... ex.: 'fix(loja-api): corrige o frete'. ... |
```

!!! info "Detalhes do comentário"
    - A linha `<!-- hermes:relatorio -->` é invisível no GitHub: é como o Hermes reconhece o
      próprio comentário para atualizá-lo. Não apague o comentário; se apagar, a próxima
      execução cria outro.
    - O autor do comentário é o `github-actions` (desde a v0.32.0; antes, o dono do `HERMES_PAT`).
    - O comentário **nunca** muda o resultado do check. Se o Hermes não conseguir comentar, o
      check continua valendo e o resumo do job continua lá.
    - PR vindo de **fork** não recebe comentário (o GitHub não entrega o token a ele). Use o
      resumo do job.
    - Uma aprovação (dada, mudada ou retirada) também atualiza o comentário.

## Passo a passo

### 1. Ache o achado

1. Leia o **comentário do Hermes** no PR. Na maioria dos casos, ele basta.
2. Para o log completo, clique em **Details** ao lado do `Hermes CI` (ou no link "execução" do
   rodapé do comentário). Ou abra a execução do workflow `hermes` na aba **Actions**.
3. Desde a v0.40.0, abra o **job do gate que falhou** na lista de checks do PR (por exemplo
   `hermes / Segredos`). O resumo do job (**Summary**) mostra só aquele gate, o log traz a saída
   inteira num grupo por target ou scanner, e os achados com arquivo e linha viram anotações na aba
   **Files changed**. O resumo do job **Relatório** tem o mesmo conteúdo do comentário:
    - a tabela de gates, com o estado de cada um: ✅ passou, ❌ falhou, 💥 erro, ⛔ bloqueado,
      🟡 dispensado;
    - o plano: quais targets entraram e **por quê**;
    - os achados, cada um com o ID da regra, a mensagem e o **como corrigir**.

    Até a v0.37.0, tudo isso ficava num job só, **plano e gates**, e o vermelho dizia só
    `plan: failure`. Veja [Entendendo o vermelho do Hermes](entender-o-vermelho.md).
4. O mesmo conteúdo está no artefato `hermes-report` (arquivo `hermes-report.json`) e no
   [portal](ler-portal.md), na página do PR.

Todo achado tem uma **regra**: um ID como `CFG001` ou `DB003`. As letras dizem o assunto (por
exemplo, `CFG` é configuração, `PRD` é produção e `DB` é banco de dados). Cada regra tem a sua
seção no [catálogo de regras](../referencia/regras.md): `regras/#cfg001`, por exemplo.

!!! note "Regra não é código de saída"
    **Regra** é o ID do achado (`CFG001`). **Código de saída** é o número de 0 a 4 com que o
    `hermes` termina, e diz só o tipo do problema (passo 2).

### 2. Entenda o código de saída

O código de saída diz o **tipo** de problema:

| Código de saída | Significado | Onde olhar |
|---|---|---|
| 1 | Um check falhou (teste, build da imagem, scan) | Gate com ❌ e o log do contêiner |
| 2 | Configuração inválida | `hermes.yml`, `waivers.yml`, `hermes-org.yml` |
| 3 | Bloqueado por política | Regras `POL`, `CMT`, `GOV`, `PRD`, `ACE`, `REL`, `ENV`, `HOT`, `SIG` |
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
- **Aprovação (`PRD001`, `ACE001`):** o CI é reavaliado quando alguém envia a revisão. Desde a
  v0.40.0, enquanto só falta a aprovação, o `Hermes CI` fica **pendente** (🟡) com
  `aguardando aprovação`, e não vermelho. O merge continua bloqueado até a aprovação.
- **Ambiente congelado (`ENV001`):** depois que o ambiente for descongelado num PR próprio,
  clique em **Update branch** no seu PR (ou faça merge da `main` na branch) para o CI rodar de
  novo.

## Como saber que deu certo

- `hermes ci --base origin/main` termina com código 0 no seu computador.
- No PR, o comentário do Hermes mostra **✅ CI aprovado** e o check fica verde.

## BLD001: o build da imagem falhou

Desde a v0.26.0, o `Hermes CI` do PR **constrói a imagem** de cada target afetado que tem
`Dockerfile`, mas **não publica**: nada vai para o registry. Se o build quebra, o PR reprova com
`BLD001`. Antes, esse erro só aparecia depois do merge, com a `main` já quebrada.

No comentário do Hermes, o gate aparece como **Build da imagem (sem publicar)** com ❌ (desde a
v0.40.0, **Build da imagem**, com job próprio e o log inteiro do build). A mensagem diz o target,
o `Dockerfile` e as últimas linhas do erro:

```text
BLD001  build da imagem (sem publicar) falhou no alvo loja-api (apps/loja/loja-api/Dockerfile):
        COPY failed: file not found in build context: "config/app.json"
```

Para consertar:

1. Reproduza no seu computador, **na raiz do repositório** (o Hermes usa a raiz como contexto
   do build, não a pasta do target):

    ```bash
    docker build -f apps/loja/loja-api/Dockerfile .
    ```

2. Corrija o que o erro diz. Os casos mais comuns:

    | Erro | Causa provável | Correção |
    |---|---|---|
    | `COPY failed: file not found` | O caminho do `COPY` não existe a partir da raiz do repo | Use caminhos relativos à raiz, como `COPY apps/loja/loja-api/ ./` |
    | `pull access denied` ou `manifest unknown` | A imagem base (`FROM`) não existe ou foi digitada errado | Confira o nome e a tag da imagem base |
    | Erro num `RUN` (compilação, `npm ci`, `dotnet publish`) | O build da aplicação falha dentro do contêiner | Rode o mesmo comando localmente e corrija o código ou a dependência |
    | Arquivo some no build, mas existe no disco | O `.dockerignore` da raiz exclui o arquivo | Ajuste o `.dockerignore` |

3. Rode o `docker build` de novo até passar e faça `git push`. O CI roda de novo sozinho.

!!! warning "Não dá para pedir waiver"
    O `BLD001` não é dispensável: uma imagem que não constrói não pode ir para nenhum ambiente.
    Como os outros gates, ele segue o `seguranca.modo`: em `warn` vira aviso e em `observe` só
    informa.

## DPL001: a implantação não foi confirmada

Desde a v0.35.0, só com `implantacao.confirmar` ligado
([o que é](../explicacao/promocao-por-pr.md#como-o-hermes-sabe-que-o-cluster-aplicou)). Aparece no
job **entrega** de um push na `main`, depois do merge de uma promoção ou de um rollback, e não no seu
PR. O `Hermes CI` do commit fica vermelho, o Hermes comenta no PR que foi mergeado e avisa no Teams.
Nada segue (smoke, próximo PR, Release) e nada volta sozinho.

A mensagem diz qual dos três casos foi:

| Mensagem | O que houve | O que fazer |
|---|---|---|
| `o CD informou 'failure' na implantação de a1b2c3d` | O CD tentou aplicar e falhou: sincronização com erro, pod em CrashLoop, imagem que não baixa | Abra o link da mensagem (o log do CD) e corrija o ambiente. Se a versão nova é o problema, [faça rollback](rollback.md) |
| `não foi confirmada em 15 min` | Nenhum aviso chegou no prazo: CD parado, notificação mal configurada, App do CD sem permissão | Veja a aba **Deployments** do repositório. Confira o CD e a notificação ([Argo CD](cluster-local.md#avisar-o-hermes-que-a-promocao-foi-implantada)) |
| `sem acesso aos Deployments` | O caller não concede `deployments: read` ao job de entrega | Acrescente `deployments: read` em `permissions` do caller (veja o [caller de referência](../referencia/workflows.md)) |

Depois de consertar, **não precisa abrir PR nenhum**: o próximo push na `main` (ou rodar de novo a
entrega no run que falhou: **Re-run failed jobs**) reavalia. O prazo conta do merge, então a retomada consulta uma vez, sem
esperar de novo.

## REL003: a versão já foi liberada

Desde a v0.36.0, e com o comportamento abaixo desde a v0.40.0. É um **aviso**: não deixa o check
vermelho e não precisa de waiver. Aparece no PR da candidata e no PR de produção, numa caixa
**"Versão já liberada (REL003)"** na descrição e na lista de avisos do `Hermes CI`.

**Em uma frase:** a versão que este target leva já foi liberada com **outro conteúdo**, então na
liberação ele recebe a **próxima versão livre**.

Como isso acontece? A versão é calculada no build. Se dois PRs `fix:` da `loja-api` entram na
`main` antes da liberação, os dois calculam `1.4.1`. O primeiro vai para produção e leva a tag
`loja-api/v1.4.1`. Quando o segundo chega à candidata, a `1.4.1` já é de outro conteúdo:

```text
loja-api leva conteúdo novo com a versão 1.4.1, que já foi liberada (a tag loja-api/v1.4.1 já é
do commit 3f2a9c1; esta imagem é do 9c1e7a2): na liberação ele recebe a próxima versão livre.
```

```mermaid
flowchart LR
    A["loja-api 1.4.1<br/>liberada (tag e Release)"] --> B["outro PR fix:<br/>também calculou 1.4.1"]
    B --> C["candidata e PR de prod<br/>avisam REL003"]
    C --> D["merge em prod"]
    D --> E["liberação com a próxima<br/>versão livre: 1.4.2"]
```

A próxima versão livre é o nível dos commits desde a maior versão liberada, nunca menos que
PATCH. Ela ganha tag, etiqueta `vX.Y.Z` na imagem e Release próprios, e as notas dizem qual versão
já era de outro conteúdo. A candidata continua com a etiqueta antiga (`v1.4.1-rc.N`): a versão
final aparece no Release.

!!! note "Mesmo conteúdo não é aviso"
    Se a imagem só foi **reconstruída** (imagem base nova, cache perdido) e o conteúdo do target é
    o mesmo da versão liberada, a caixa mostra só uma linha, sem aviso no `Hermes CI`:

    ```text
    loja-api vai para produção como imagem reconstruída da versão 1.4.0, com o mesmo conteúdo (a
    tag loja-api/v1.4.0 já é do commit 3f2a9c1; esta imagem é do 9c1e7a2): sem tag nem Release novos.
    ```

    A versão continua a mesma. O digest novo fica no `hermes-origem.yaml` do ambiente.

O que fazer:

| Situação | O que fazer |
|---|---|
| Aviso `REL003` (outro conteúdo) | Nada. Aceite e aprove normalmente. Avise o QA e quem acompanha a versão: o número final será o do Release, não o da candidata |
| Linha "imagem reconstruída da versão X, com o mesmo conteúdo" | Nada. Não é aviso. A versão em produção continua a mesma |
| Você quer escolher a versão antes da liberação | Faça o próximo PR que toca o target com o título certo (`fix:`, `feat:` ou `!`). Ele gera uma candidata nova, que substitui esta |

!!! note "Se o GitHub não responder"
    O Hermes lê as tags na API do GitHub. Se essa leitura falhar, o PR abre sem a caixa. A
    liberação depois de produção compara o conteúdo de novo. Se o commit da tag não está no clone
    e não dá para comparar, o target vai para produção sem tag nem Release, com um aviso `⚠` no
    log.

!!! info "Como era antes da v0.40.0"
    O `REL003` aparecia quando a imagem mudava só com `chore:`, `docs:` ou `ci:`, que não subiam a
    versão. Da v0.37.0 à v0.38, essa entrega virava uma reconstrução `X.Y.Z+build.N`, com tag e
    Release próprios. Desde a v0.40.0, mudar arquivo do target sempre sobe a versão, e o Hermes
    não cria mais tags `+build`.

## Casos comuns

| O que aparece | Causa provável | Correção |
|---|---|---|
| `CFG001` | Campo, tipo ou chave desconhecida num contrato | Compare com a [referência](../referencia/hermes-yml.md). Chaves desconhecidas, âncoras e aliases YAML são proibidos |
| `CFG002` | `hermes.yml` ausente | `hermes init` |
| `CFG010` | Overlay alterado não renderiza (`kustomize build`) ou falha no `kubeconform -strict` | Corrija o overlay ou a base |
| `CFG011` | Imagem de overlay com tag em vez de `digest: sha256:...` | Overlays usam só digest. Deixe o Hermes gravar |
| `CFG011` ou `CFG015` num PR que muda produção (desde a v0.33.0) | O render de produção tem imagem pública, por tag ou fora do registry da org; ou o `kustomization` tem base remota, link, campo não aceito ou está duplicado | Use imagem da org por digest (faça dela um target) e só caminhos do repositório. Veja [as regras](../referencia/regras.md#configuracao) |
| `CFG012` | Target com `Dockerfile` sem base do Kustomize | `hermes init` gera a base que falta |
| `POL001` | `seguranca` abaixo do piso da org | Suba o nível ou o modo no `hermes.yml` |
| `CMT001` | O título do PR não segue Conventional Commits (`<tipo>(<escopo>)!: descrição`, com tipo entre `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`) | **Edite o título do PR** no GitHub ou com `gh pr edit <número> --title "fix(loja-api): corrige o frete"` (com `gh` antigo: `gh api -X PATCH repos/<org>/<repo>/pulls/<número> -f title='fix(loja-api): corrige o frete'`). O check roda de novo sozinho. Não é dispensável. Veja [os padrões](../comece-aqui/padroes.md#o-titulo-do-pr-importa) |
| `GOV008` | Waiver junto com outras mudanças | Separe o waiver num PR próprio |
| `GOV009` | O PR afrouxa `seguranca` em relação à base | Não dá para baixar o nível ou o modo num PR |
| `GOV010` | O PR afrouxa o ciclo do `hermes.yml` ou liga/renova o `modo_dev` (desde a v0.33.0) | Peça a revisão de alguém de `aprovadores_padrao` da org, ou desfaça. Veja [Afrouxar o ciclo](../explicacao/governanca-da-base.md#afrouxar-o-ciclo-pede-a-org) |
| `QUA001` a `QUA003` | Digest rejeitado por rollback, ou liberação inválida ou sem aprovação (desde a v0.33.0) | Veja [Liberar um digest em quarentena](liberar-quarentena.md#problemas-comuns) |
| `CAC001` (info) | Imagem reconstruída por falta de prova do cache | Normal uma vez por target na v0.33.0 |
| `TST001` num target que eu não mudei | O push anterior não entregou esse target, e o Hermes o retomou (`resumed`, desde a v0.33.0) | Corrija o target: até lá, os pushes da `main` reprovam |
| `TST001` | Build ou testes de um target falharam | Veja o log do gate `test` do target (desde a v0.40.0, no job **Build e testes**, um grupo por target) |
| `BLD001` | O build da imagem (sem publicar) de um target falhou | Reproduza na raiz com `docker build -f <target>/Dockerfile .`. Veja [acima](#bld001-o-build-da-imagem-falhou). Não é dispensável |
| `SEC001` | gitleaks achou um segredo | Remova o segredo e **revogue a credencial**. Não é dispensável. Veja [Segredo vazado](../operacao/segredo-vazado.md) |
| `SAS001`, `VUL001`, `SCA001`, `SBM001` | Achado de Semgrep, Trivy ou Syft | Corrija, ou peça um [waiver](waivers.md); arquivos de ignorar do repositório não contam (desde a v0.32.0). No modo `warn` eles avisam e no `observe` só informam |
| `SIG001` | A imagem não foi assinada no build | O caller precisa de `permissions: id-token: write` (`hermes doctor` acusa). Não é dispensável |
| `SIG002` | Digest no overlay sem assinatura do workflow do engine para este repo | Promova a partir de um build do Hermes. Não é dispensável |
| `PRD001`, `ACE001` | Falta aprovação ou aceite válido. `Aprovação que não conta (ADR 0030)` diz quem aprovou sem poder e por quê | Veja [Aprovar uma produção](aprovar-producao.md). A lista de quem aprova vem da `main`: mudar no próprio PR não adianta |
| `INF001`, código 4 | A infraestrutura falhou: Dagger, registry, API do GitHub ou download do scanner. **Não é o seu código** (desde a v0.32.0). Desde a v0.40.0, o `Hermes CI` diz `infraestrutura, rode de novo`, e um gate que não entregou o resultado (job cancelado ou morto) também vira `INF001` no job **Relatório** | Reexecute o job (**Re-run failed jobs**). Se continuar, veja [GitHub ou registry fora](../operacao/github-ou-registry-fora.md) |
| Código 4 e `O Hermes não avalia sem a configuração da org` | O `hermes-org.yml` não pôde ser lido: o `.github` não existe, é privado ou não tem o arquivo (desde a v0.32.0) | Peça à plataforma para deixar o `.github` legível ou, desde a v0.34.0, configurar o [App Hermes Leitura](configurar-apps.md#github-privado). Usa o Hermes sem org de propósito? Crie a variable `HERMES_SEM_ORG=true` (da org, se o `.github` não é visível e a entrega usa PAT) |
| `APR001` (aviso) | O aprovador é um time e o CI não lê os membros dele | [App Hermes Leitura](configurar-apps.md) ou liste os usuários |
| `GOV002` (aviso) | O repositório não está em `governanca.repositorios` | Peça à plataforma para incluí-lo e rodar `hermes setup org --apply` |
| `CFG013` | `notificacoes.teams.targets` com um nome que não é target nem contexto | Corrija a chave. Veja [Avisos no Teams](teams.md) |
| `CFG014` (aviso) | Ambiente com `smoke: true` e nenhum target em `alvos.smoke` | Configure o smoke de um target ou tire o `smoke: true` |
| `DB001` (aviso) | Você alterou um changeSet que já existia: o Liquibase recusa e a implantação para | Volte o changeSet como estava e escreva um changeSet **novo**. Veja [`DB001`](../referencia/regras.md#db001) |
| `DB002` (aviso) | changeSet novo sem rollback, com uma mudança que o Liquibase não desfaz sozinho | Escreva o rollback do changeSet. Veja [`DB002`](../referencia/regras.md#db002) |
| `DB003` (aviso) | changeSet que apaga ou troca algo (`DROP`, `dropColumn`...) fora do label `pos`: a aplicação antiga, ainda no ar, quebraria | Expandir e contrair: apague só na versão seguinte, com `labels="pos"`. Veja [`DB003`](../referencia/regras.md#db003) |
| `DB004` (aviso) | O changelog inclui arquivo de fora da pasta do target | Traga o arquivo para `infra/database/liquibase/<target>/`. Veja [`DB004`](../referencia/regras.md#db004) |
| `DB005` (aviso) | Um changelog não pôde ser lido (XML ou YAML inválido) | Corrija a sintaxe e rode `liquibase validate`. Veja [`DB005`](../referencia/regras.md#db005) |
| `DB006` (aviso) | O target tem migrações, mas a org não definiu `banco.imagem_base`: só a aplicação é promovida | Peça à plataforma o `banco.imagem_base`, ou use `banco.modo: desligado`. Veja [`DB006`](../referencia/regras.md#db006) |
| `LIN001` a `LIN010` | Regras da linha de manutenção | Veja [Corrigir só a versão em produção](linha-de-manutencao.md#problemas-comuns) |
| `HOT001` a `HOT009` | Regras do hotfix: hotfix desligado, quem declara, título, pós-mortem vencido, aprovação do PR urgente, registro alterado | Veja [Corrigir produção com hotfix](hotfix.md#problemas-comuns) |
| `ENV001` | O PR muda o overlay, a candidata ou o aceite de um ambiente que está em `ciclo.entrega.pausar` no `hermes.yml` da `main` (ambiente congelado). Vale até para PR aberto antes do congelamento | Espere o time descongelar. Para descongelar, tire o ambiente de `pausar` num PR **só com essa mudança** (no próprio PR não adianta: a regra lê a `main`). Depois do merge, atualize a branch do PR. Rollback pelo Hermes passa. Não é dispensável. Veja a [regra](../referencia/regras.md#env001-ambiente-congelado) |
| `REL001`, `REL002` | Arquivo de `infra/releases/` alterado, ou digest de prod fora de candidata aceita | Veja [Aprovar uma produção](aprovar-producao.md#problemas-comuns) |
| `REL003` (aviso) na candidata ou no PR de prod | A versão do target já foi liberada com outro conteúdo; na liberação ele recebe a próxima versão livre (desde a v0.40.0) | Não bloqueia. Siga normalmente. Veja [acima](#rel003-a-versao-ja-foi-liberada) |
| `WAI001` a `WAI004` | Waiver vencido, longo demais, para regra que nunca se dispensa ou com `criado` no futuro | Veja [Pedir um waiver](waivers.md#problemas-comuns) |
| `DEV001` (aviso) | O [modo desenvolvimento](modo-dev.md) está ativo. Na org: "MODO DESENVOLVIMENTO ATIVO até <data>". Só no repositório (desde a `hermes/v0.27.0`): "MODO DESENVOLVIMENTO DESTE REPOSITÓRIO ATIVO até <data>: o autor pode aprovar a própria promoção." | Não trava nada. Para sair do modo do repositório, apague o bloco `modo_dev` do `hermes.yml` num PR. O da org, a plataforma desliga no `hermes-org.yml` |
| `DEV002`, `DEV003` (aviso) | O modo desenvolvimento expirou, ou `expira` está mais de 90 dias à frente: ele é ignorado | Renove a data (até 90 dias) ou apague o bloco `modo_dev`. Veja [Modo desenvolvimento](modo-dev.md#problemas-comuns) |
| `DEV004` (aviso) | "modo_dev do hermes.yml ignorado: a org não permite modo desenvolvimento por repo." (desde a `hermes/v0.27.0`) | Peça à plataforma `governanca.modo_dev_no_repo: true` no `hermes-org.yml`, ou apague o bloco `modo_dev` do `hermes.yml` |
| `DEV005` (aviso) | O modo dev deste repositório já usou o total acumulado de dias (desde a v0.33.0) | Apague o bloco `modo_dev`. Só a org estende |
| Código 4, `o GitHub ainda não registrou o último push do PR` | A API ainda não diz quem empurrou | Reexecute o job |
| Código 4 e "clone raso" | Checkout com `fetch-depth: 1` | O workflow do engine usa `fetch-depth: 0`. No seu computador, `git fetch --unshallow` |
| `HERMES_TOKEN ausente` na entrega | Nem o App Hermes Entrega nem o PAT de reserva chegaram ao job | `hermes setup org` mostra o que falta. Compare o caller com o [de referência](../referencia/workflows.md) |
| `token recusado` e código 3 | A org proíbe o PAT (`permitir_pat: false`) e o App não está pronto neste repositório | Veja [Criar os GitHub Apps](configurar-apps.md#4-ligue-os-apps-no-hermes) |
| `⚠ usando o PAT de reserva` | O App não está configurado, ou a emissão do token falhou (o texto diz qual) | Não trava. Avise a plataforma |
| `✗ rode a partir da branch padrão` | Rollback ou promoção disparados em outra branch (desde a v0.32.0) | Em **Run workflow**, escolha a `main` |
| O workflow nem inicia (**Startup failure**) depois de subir para a v0.32.0 | Falta `pull-requests: write` nas permissões do caller | Copie o bloco do [caller de referência](../referencia/workflows.md) |
| O workflow nem inicia (**Startup failure**) depois de subir para a v0.35.0 | Falta `deployments: read` nas permissões do caller. Vale mesmo com a confirmação da implantação desligada | Acrescente `deployments: read` em `permissions` (o `hermes doctor` acusa) |
| `DPL001` na entrega | O cluster não confirmou a promoção (desde a v0.35.0) | Veja [acima](#dpl001-a-implantacao-nao-foi-confirmada) |
| Um job fica parado alguns minutos e depois segue | O GitHub pediu para esperar (limite de taxa da API). Desde a v0.35.0, o Hermes espera o que o GitHub pede (até 2 minutos por vez) e repete a chamada, até duas vezes | Nada. Se o GitHub pedir mais de 2 minutos, o Hermes falha na hora: reexecute mais tarde |
| Código 2 ao reexecutar (**Re-run**) um run antigo do PR | Desde a v0.34.0, o Hermes relê o PR. O evento é de outro commit, o PR mudou de base, ou o `hermes.yml` ou o `.hermes/waivers.yml` da base mudou desde então | Não reexecute o antigo: atualize a branch do PR (**Update branch**), ou feche e reabra |
| `✗ nada promovido` na entrega | O relatório do job anterior não bate com a impressão digital, o commit ou a execução | Reexecute **todos** os jobs (**Re-run all jobs**) |
| O `Hermes CI` não aparece num PR para outra branch que não a `main` | Desde a v0.32.0, só é publicado contra a branch padrão ou linha ligada | Mude a base do PR para a `main` |
| Editei o título, ou retirei a aprovação, e o `Hermes CI` não rodou de novo | O caller é antigo | Atualize o bloco `on:` do caller. Compare com o [caller de referência](../referencia/workflows.md) |
| O comentário do Hermes não aparece no PR | PR de fork, caller sem `pull-requests: write`, ou engine anterior à v0.22.0 | O check e o resumo do job continuam valendo. Confira o log do passo `hermes comment`: ele diz por que não publicou |
| `Hermes CI` nunca aparece | O workflow não rodou (caller ausente, evento não escutado) | `hermes doctor` confere o caller. Compare com o [caller de referência](../referencia/workflows.md) |
| `ENG001` (info) | O nível pede gates que esta versão do engine ainda não executa (ex.: `dast`) | Só informativo |

## Ainda não resolveu?

- Rode `hermes doctor` (ou `make doctor`). Ele confere, nesta ordem: `git` (histórico completo),
  `contratos`, `caller` (alinhado ao engine e com as permissões certas), `promover`, `teams`, `app`, `alvos`, `padrão` de pastas
  e `kustomize` (bases do Kustomize).
- Confira se a versão do engine no caller (`engine-ref` e o `@hermes/vX.Y.Z` do `uses:`) é a
  mesma do `engine.ref` do `hermes.yml`.
- Veja a lista completa de códigos em [Códigos de saída](../referencia/codigos-de-saida.md).
