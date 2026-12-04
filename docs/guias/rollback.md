# Fazer rollback

Rollback é **voltar um ambiente para a versão anterior**. No Hermes, rollback também é um PR.

O que o PR faz: devolve o overlay do ambiente ao **digest anterior** (a imagem que estava lá
antes), tirado do histórico Git do próprio overlay. **Nada é reconstruído**: a imagem antiga já
existe e é reaproveitada.

## Quando usar este guia

- Uma versão subiu para um ambiente (`dev`, `homolog`, `prod`) e está com problema.
- O Hermes abriu um PR `hermes: rollback <ambiente> (<sha7>)` sozinho e você quer entender por
  quê.

## O que você precisa antes

- [ ] O nome do ambiente que vai voltar (por exemplo `prod`).
- [ ] Um motivo curto. Ele vai para o PR. Exemplo: "latência alta depois da versão 1.4.0".
- [ ] Permissão para rodar workflows no repositório (aba **Actions**).
- [ ] Para produção: um aprovador disponível que **não** seja você.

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
    MERGE --> SUSP["Cadeia de promoção suspensa até o próximo build"]
    SUSP --> FIX["Correção pelo caminho normal: PR, merge, build, dev, homolog, candidata, prod"]
```

## Passo a passo: rollback manual pelo GitHub

1. Abra o repositório no GitHub e vá em **Actions**.
2. Na lista da esquerda, escolha **hermes-rollback**.
3. Clique em **Run workflow**.
4. Confira que **Use workflow from** está na branch padrão (`main`): desde a v0.32.0, outra branch
   é recusada. Preencha o **ambiente** (ex.: `prod`) e o **motivo**.
5. Clique em **Run workflow** de novo para confirmar.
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
gh workflow run hermes-rollback -f ambiente=prod -f motivo="latência alta depois da versão 1.4.0"
```

Por baixo, o workflow roda `hermes rollback --ambiente <ambiente> --motivo <motivo>`.

### Voltar só alguns targets

O workflow `hermes-rollback` volta **todos** os targets do ambiente que têm overlay. Para voltar
só alguns, use o CLI direto, num checkout com histórico completo, na `main`. Ele precisa saber o repositório e ter um token que possa criar
branch e PR:

```bash
export GITHUB_REPOSITORY=acme/loja
export HERMES_TOKEN=$(gh auth token)
hermes rollback --ambiente homolog --target loja-api --target loja-web --motivo "..."
```

Repita `--target` para cada target.

## Rollback automático

Quando uma promoção entra num ambiente com `smoke: true` e o smoke de um target falha, o Hermes:

1. abre o PR de rollback daquele ambiente, só para os targets que falharam, de volta ao digest
   anterior;
2. **não** abre a promoção para o ambiente seguinte.

Se o smoke nem conseguiu rodar (problema de infraestrutura), o Hermes não faz nem o rollback nem a
próxima promoção.

## Como saber que deu certo

- O PR `hermes: rollback <ambiente> (<sha7>)` entrou na `main`.
- O overlay do ambiente (`infra/kubernetes/kustomize/<alvo>/overlays/<ambiente>/`) voltou a
  apontar para o digest anterior.
- No [portal](ler-portal.md), o target mostra "Chegou por" o PR de rollback.
- O log da promoção seguinte diz `merge de rollback: cadeia de promoção suspensa até o próximo
  build`.

## Depois do merge

- **A cadeia de promoção fica suspensa até o próximo build.** Nada novo é promovido em cima do
  rollback por conta própria.
- **PRs de promoção abertos** para aquele ambiente são refeitos sobre a `main`, com o mesmo
  conteúdo, para não ficarem em conflito.
- **A correção segue o caminho normal:** PR, merge, build, `dev`, `homolog`, candidata e `prod`.
  Se ela não pode esperar e o time ligou o hotfix, use
  [Corrigir produção com hotfix](hotfix.md) (desde a v0.26.0).
- **Rollback antigo é fechado sozinho.** Se uma promoção mais nova entra no ambiente, os PRs de
  rollback ainda abertos para ele são fechados como obsoletos. Se ainda precisar, abra outro.

## Problemas comuns

| O que aparece | Por quê | O que fazer |
|---|---|---|
| `nenhum digest anterior encontrado no histórico` | O overlay daquele ambiente só teve um digest até agora | Não há para onde voltar. Corrija pelo caminho normal |
| O PR de rollback de prod não fica verde | Falta aprovação (`PRD001`) ou o digest antigo não está numa candidata aceita (`REL002`) | Peça a aprovação a alguém da lista de `aprovadores` |
| `✗ rode a partir da branch padrão (main)` | O workflow foi disparado em outra branch | Rode de novo escolhendo a `main` |
| `HERMES_TOKEN ausente` | Nem o App Hermes Entrega nem o `HERMES_PAT` chegam ao workflow | Veja [Diagnosticar o Hermes CI](diagnosticar-hermes-ci.md) |
| Erro de clone raso no CLI | O checkout não tem o histórico completo | `git fetch --unshallow` |
| O PR de rollback foi fechado sozinho | Uma promoção mais nova entrou no ambiente | Se ainda precisar, rode o `hermes-rollback` de novo |
| Um target ficou de fora do rollback | Esse target não tinha digest anterior no ambiente | Normal: só volta quem tem para onde voltar |
