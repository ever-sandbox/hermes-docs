# Fazer rollback

Rollback é **voltar um ambiente para uma versão que ele já usou**. No Hermes, rollback também é um
PR.

O que o PR faz: devolve o overlay do ambiente ao **último digest não rejeitado** (a imagem boa mais
recente que esteve lá), tirado do histórico Git do próprio overlay. **Nada é reconstruído**: a imagem
antiga já existe e é reaproveitada.

!!! info "O que mudou na v0.34.0"
    - **`target` vazio não volta mais tudo.** Volta só os targets que a **última promoção** pôs no
      ambiente: ele fica como estava antes dela. Para voltar todos, escreva `*`.
    - O **rollback automático** volta só o que a promoção mudou (e o que tinha ficado sem teste).
      Um target instável de outra entrega não é revertido.
    - O `hermes rollback` no terminal descobre o repositório pelo `origin` do clone.

!!! info "O que mudou na v0.33.0"
    - O digest que sai entra em **quarentena** naquele ambiente: não volta sozinho.
    - Dá para escolher o **target** e o **digest** pelo GitHub.
    - Depois do merge, o **smoke** roda nos targets que voltaram.

## Quando usar este guia

- Uma versão subiu para um ambiente (`dev`, `homolog`, `prod`) e está com problema.
- O Hermes abriu um PR `hermes: rollback <ambiente> (<sha7>)` sozinho e você quer entender por
  quê.

## O que você precisa antes

- [ ] O nome do ambiente que vai voltar (por exemplo `prod`).
- [ ] Um motivo curto. Ele vai para o PR. Exemplo: "latência alta depois da versão 1.4.0".
- [ ] Permissão para rodar workflows no repositório (aba **Actions**).
- [ ] Para produção: um aprovador disponível que **não** seja você. Quem pede o rollback não pode
      aprová-lo.

## Visão geral

```mermaid
flowchart TD
    START{"Quem pediu o rollback?"}
    START -- "você" --> MAN["Actions: hermes-rollback, ou hermes rollback no CLI"]
    START -- "smoke falhou depois de uma promoção" --> AUTO["Hermes abre o rollback sozinho"]
    MAN --> PR["PR: hermes: rollback ambiente (sha7)"]
    AUTO --> PR
    PR --> TIPO{"Que ambiente?"}
    TIPO -- "automático, ex.: dev" --> AM["Auto-merge"]
    TIPO -- "produção" --> APR["Aprovação de outra pessoa (PRD001) e digest de candidata aceita (REL002)"]
    TIPO -- "outro, ex.: homolog" --> REV["Revise e faça o merge"]
    AM --> MERGE["Merge"]
    APR --> MERGE
    REV --> MERGE
    MERGE --> QUA["Digest que saiu: em quarentena"]
    QUA --> SMK["Smoke dos targets que voltaram (smoke: true)"]
    SMK --> SUSP["Cadeia de promoção suspensa até o próximo build"]
    SUSP --> FIX["Correção pelo caminho normal: PR, merge, build, dev, homolog, candidata, prod"]
```

## Passo a passo: rollback manual pelo GitHub

1. Abra o repositório no GitHub e vá em **Actions**.
2. Na lista da esquerda, escolha **hermes-rollback**.
3. Clique em **Run workflow**.
4. Confira que **Use workflow from** está na branch padrão (`main`): desde a v0.32.0, outra branch
   é recusada. Preencha:
    - **ambiente**: por exemplo `prod`;
    - **target**: o que voltar (veja a tabela abaixo);
    - **digest**: vazio volta ao último não rejeitado; veja
      [Escolher a versão](#escolher-a-versao);
    - **motivo**.
5. Clique em **Run workflow** de novo para confirmar.

    | O que você escreve em **target** | O que volta (desde a v0.34.0) |
    |---|---|
    | nada (vazio) | Os targets que a **última promoção** ainda em vigor pôs no ambiente. O ambiente fica como estava antes dela |
    | `loja-api` ou `loja-api,loja-web` | Só esses |
    | `*` | **Todos** os targets do ambiente, cada um para o seu último digest não rejeitado |

    Até a v0.33.0, vazio voltava todos. Se você quer mesmo todos, use `*`.

6. Espere o workflow terminar. Ele abre o PR `hermes: rollback <ambiente> (<sha7>)`, na branch
   `hermes/rollback-<ambiente>-<sha7>`. A descrição do PR começa com o alerta **WARNING**
   "Rollback de <ambiente>", que diz como o PR entra, e traz o motivo e a lista dos arquivos
   restaurados.
7. Faça o merge do PR, conforme o tipo do ambiente:
    - **Ambiente automático** (ex.: `dev`): o PR já vem com auto-merge. Entra sozinho quando o
      `Hermes CI` passar.
    - **Produção:** precisa da aprovação de um aprovador que não é o autor (`PRD001`). Além disso,
      o digest de destino precisa ter estado numa candidata aceita (`REL002`). Veja
      [Aprovar uma produção](aprovar-producao.md).
    - **Outros ambientes** (ex.: `homolog`): revise e faça o merge.

!!! tip "Rollback funciona em ambiente congelado"
    Se o ambiente está em `ciclo.entrega.pausar`, o rollback do Hermes passa mesmo assim: a
    regra `ENV001` (desde a v0.23.0) deixa passar o PR com título `hermes: rollback` e branch
    `hermes/rollback-`. Não é preciso descongelar para voltar a versão. Um PR feito à mão que
    mexe no overlay do ambiente congelado é barrado.

## Passo a passo: rollback manual pelo terminal

O mesmo workflow, disparado pelo `gh`:

```bash
gh workflow run hermes-rollback --ref main -f ambiente=prod -f target=loja-api \
  -f motivo="latência alta depois da versão 1.4.0"
```

Por baixo, o workflow roda `hermes rollback` com esses valores.

### Escolher a versão

Para voltar **mais** de uma versão, ou para uma específica, informe um target **e** o digest completo
(`sha256:` e 64 caracteres). O digest precisa já ter estado naquele ambiente: o
[portal](ler-portal.md) e o histórico do overlay mostram quais.

```bash
git log -p --format='%h %s' -- infra/kubernetes/kustomize/loja-api/overlays/prod/kustomization.yaml
gh workflow run hermes-rollback --ref main -f ambiente=prod -f target=loja-api \
  -f digest=sha256:... -f motivo="a 1.3.0 também tem o problema"
```

!!! note "O formulário só mostra o ambiente e o motivo?"
    O caller do seu repositório é antigo. Ele continua funcionando, sem os campos novos. Para tê-los,
    copie o `hermes-rollback.yml` que o `hermes init` da v0.34.0 gera numa pasta vazia.

### Pelo CLI

O mesmo comando roda num checkout com histórico completo, na `main`. Ele precisa de um token que
possa criar branch e PR. Desde a v0.34.0, o repositório vem do remote `origin` do clone (github.com);
`GITHUB_REPOSITORY` só é preciso fora de um clone assim:

```bash
export HERMES_TOKEN=$(gh auth token)
hermes rollback --ambiente homolog --target loja-api --target loja-web --motivo "..."
```

Repita `--target` ou separe os IDs por vírgula. Sem `--target`, voltam os targets da última promoção;
`--target '*'` volta todos (use aspas, para o shell não expandir o `*`).

## Rollback automático

Quando uma promoção entra num ambiente com `smoke: true` e o smoke de um target falha, o Hermes:

1. abre o PR de rollback daquele ambiente, só para os targets que falharam, de volta ao último digest
   não rejeitado;
2. **não** abre a promoção desses targets para o ambiente seguinte.

Desde a v0.34.0, **cada um responde pelo que mudou**:

- O smoke testa só os targets que **esta promoção mudou**, mais os de promoções anteriores cuja
  entrega não terminou (falhou, foi cancelada ou ainda roda). Os outros ficam de fora.
- Um target de outra entrega que está instável **não é revertido** junto e não vai para a quarentena.
- Cada teste tem **três tentativas** antes de reprovar.
- Os targets que passaram seguem para o próximo ambiente; só o que tem rollback aberto espera.

Se o smoke nem conseguiu rodar (a imagem não baixou, nome do ambiente que não resolve: problema de
infraestrutura), o Hermes não faz o rollback nem a próxima promoção. Serviço que sobe e morre, não
abre a porta em 180 s ou não responde é falha do app: aí, sim, volta.

## Como saber que deu certo

- O PR `hermes: rollback <ambiente> (<sha7>)` entrou na `main`.
- O overlay do ambiente (`infra/kubernetes/kustomize/<alvo>/overlays/<ambiente>/`) voltou a
  apontar para o digest escolhido.
- No [portal](ler-portal.md), o target mostra "Chegou por" o PR de rollback.
- O log do job `entrega` desse merge diz `merge de rollback: cadeia de promoção suspensa até o próximo
  build` e, com `smoke: true`, o resultado do smoke de cada target que voltou.
- `hermes quarentena` lista o digest que saiu.

## Depois do merge

- **A cadeia de promoção fica suspensa até o próximo build.** Nada novo é promovido em cima do
  rollback por conta própria.
- **O digest que saiu fica em quarentena** naquele ambiente. Promoção, candidata, outro rollback ou
  PR à mão não o trazem de volta (`QUA001`), nem para o ambiente seguinte. Uma imagem reconstruída do
  **mesmo código** também fica de fora. Um build corrigido passa normalmente. A imagem era boa? Veja
  [Liberar um digest em quarentena](liberar-quarentena.md).
- **O smoke roda de novo**, só nos targets que voltaram, se o ambiente tem `smoke: true`. Se falhar, o
  Hermes avisa e **para**: não abre outro rollback em cascata. Escolha outra versão com `target` e
  `digest`.
- **PRs de promoção abertos** para aquele ambiente são refeitos sobre a `main`, sem o que não vale
  mais (digest rejeitado ou código velho). Se nada sobra, o PR é fechado com o motivo.
- **A correção segue o caminho normal:** PR, merge, build, `dev`, `homolog`, candidata e `prod`.
  Se ela não pode esperar e o time ligou o hotfix, use
  [Corrigir produção com hotfix](hotfix.md) (desde a v0.26.0).
- **Rollback antigo sai sozinho.** Se uma promoção entra no ambiente, o rollback aberto dos **mesmos**
  targets fica obsoleto: eles saem do PR (ou o PR fecha, se não sobra nenhum). Os outros targets
  continuam nele.

## Problemas comuns

| O que aparece | Por quê | O que fazer |
|---|---|---|
| `nenhum digest anterior não rejeitado no histórico` | O overlay só teve um digest, ou os anteriores estão em quarentena | Corrija pelo caminho normal, ou [libere](liberar-quarentena.md) um deles |
| `... nunca usou este digest em ...` (código 3) | O rollback só volta a digest que o ambiente já usou | Confira o digest no histórico do overlay |
| `... foi rejeitado em ... pelo rollback ... (quarentena)` (código 3) | O digest pedido está em quarentena | Use outro ou [libere-o](liberar-quarentena.md) |
| `o digest é de um target: informe exatamente um em target` (código 3) | Digest sem target, ou com vários | Informe um target só |
| `... mudou depois deste pedido` (código 3) | Você reexecutou um pedido antigo | Dispare o `hermes-rollback` de novo |
| Voltou menos targets do que você esperava | Desde a v0.34.0, `target` vazio volta só os da última promoção | Rode de novo com `target` = `*` ou com os IDs |
| `não sei em qual repositório agir` (código 2) no CLI | O clone não tem `origin` no github.com e não há `GITHUB_REPOSITORY` | Rode num clone do GitHub ou exporte `GITHUB_REPOSITORY=acme/loja` |
| O PR de rollback de prod não fica verde | Falta aprovação (`PRD001`) ou o digest antigo não está numa candidata aceita (`REL002`) | Peça a aprovação a alguém da lista de `aprovadores` |
| `✗ rode a partir da branch padrão (main)` | O workflow foi disparado em outra branch | Rode de novo escolhendo a `main` |
| `HERMES_TOKEN ausente` | Nem o App Hermes Entrega nem o `HERMES_PAT` chegam ao workflow | Veja [Diagnosticar o Hermes CI](diagnosticar-hermes-ci.md) |
| Erro de clone raso no CLI | O checkout não tem o histórico completo | `git fetch --unshallow` |
| O PR de rollback foi fechado sozinho | Uma promoção dos mesmos targets entrou no ambiente | Se ainda precisar, rode o `hermes-rollback` de novo |
| `⚠ <target>: sem digest anterior não rejeitado para voltar` | Esse target não tem para onde voltar no ambiente | Normal: os outros voltam |
| A versão restaurada também falhou no smoke | O problema pode ser do ambiente, não da imagem | Confira o ambiente; para outra versão, use `target` e `digest` |
