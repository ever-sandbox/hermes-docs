# Receber avisos no Teams

O Hermes pode avisar num canal do Microsoft Teams quando algo precisa de ação ou dá errado. Cada
squad pode receber no próprio canal só o que é dos seus targets. Desde a `hermes/v0.29.0` (canais por
squad: desde a `hermes/v0.30.0`).

## Quando usar este guia

- Você quer que quem aprova saiba, sem abrir o GitHub, que há uma produção esperando.
- Você quer separar os avisos de um monorepo por squad.

## O que você precisa antes

- [ ] Poder criar um webhook no canal do Teams.
- [ ] Ser owner da org (para criar secrets da org) ou admin do repositório.
- [ ] Os três callers do repositório repassando os secrets do Teams (veja o passo 3).

## O que é avisado

| Evento | Quando |
|---|---|
| `aprovacao_pendente` | Abriu um PR que espera alguém: promoção não automática, candidata ou produção |
| `promovido` | Uma promoção entrou num ambiente |
| `falha` | Build ou gates da `main` falharam, ou o smoke falhou |
| `hotfix` | O PR urgente abriu, ou entrou em produção |
| `rollback` | O PR de rollback abriu, ou entrou |
| `release` | Saíram a tag e o GitHub Release |

O CI vermelho de um PR comum **não** gera aviso.

Desde a v0.41.0, o aviso de `falha` na `main` diz também **qual commit** a deixou vermelha (campo
**Commit**) e **como destravar** (campo **Para destravar**): `git revert <sha>` num PR
`revert: ...`, ou um PR `fix: ...`. Enquanto a `main` está vermelha, os outros PRs recebem o aviso
`TBD003`. Veja [A `main` está vermelha](diagnosticar-hermes-ci.md#a-main-esta-vermelha-corrija-ou-desfaca).

## Passo a passo

### 1. Crie o webhook de cada canal

No Teams: canal → **Workflows** → *Post to a channel when a webhook request is received*. Copie o
endereço.

!!! danger "O endereço é uma senha"
    Quem tem o endereço consegue postar no canal. Ele fica **só em secret**: nunca no YAML, no chat
    ou no código.

### 2. Guarde os endereços

O canal padrão:

```bash
gh secret set HERMES_TEAMS_WEBHOOK --org acme --visibility all     # cole o endereço
```

Canais por squad (opcional): um JSON com um nome para cada canal. O nome usa minúsculas e hífens.

```json title="canais.json (não faça commit deste arquivo)"
{
  "plataforma": "https://...",
  "squad-loja": "https://..."
}
```

```bash
gh secret set HERMES_TEAMS_CANAIS --org acme --visibility all < canais.json
rm canais.json
```

Um secret do **repositório** com o mesmo nome vale no lugar do da org.

### 3. Confira os callers

Os três workflows (`hermes.yml`, `hermes-rollback.yml` e `hermes-promover.yml`) precisam repassar:

```yaml
    secrets:
      # ...
      teams-webhook: ${{ secrets.HERMES_TEAMS_WEBHOOK }}
      teams-canais: ${{ secrets.HERMES_TEAMS_CANAIS }}
```

Os que o `hermes init` gera já repassam. Em repositório antigo, acrescente à mão: o `init` não
sobrescreve. O `hermes doctor` (verificação `teams`) e o `hermes setup org` avisam se faltar.

### 4. Escolha quem recebe o quê (opcional)

Sem nenhuma configuração, tudo vai para o canal padrão. Para mudar, use a mesma forma em três
lugares. **O mais específico vence, campo a campo**: org → repositório → target.

```yaml title="hermes-org.yml (padrão de todos)"
notificacoes:
  teams:
    canal: plataforma
    eventos: [aprovacao_pendente, promovido, falha, hotfix, rollback, release]
```

```yaml title="hermes.yml (deste repositório)"
notificacoes:
  teams:
    eventos: [aprovacao_pendente, falha, rollback]
    targets:
      loja: {canal: squad-loja}                       # contexto: loja-api, loja-worker...
      pagamentos-api: {canal: squad-pag, eventos: [falha]}   # um target exato vence o contexto
      loja-legado: {ligado: false}                    # sem avisos
```

- `ligado: false` desliga dali para baixo. Na org, desliga **todos** os repositórios.
- Um aviso que toca targets de vários canais vira um card por canal, cada um só com os seus targets.
- Uma chave de `targets` que não existe no repositório reprova o CI (`CFG013`).

!!! warning "No `hermes-org.yml`, só depois que todos atualizarem"
    Um engine antigo recusa o bloco `notificacoes`. Publique na org só quando todos os repositórios
    usarem um engine que o conheça. No `hermes.yml`, basta o próprio repositório estar atualizado.

### 5. Teste

O `read -rs` evita deixar o endereço no histórico do terminal:

```bash
read -rs HERMES_TEAMS_WEBHOOK && export HERMES_TEAMS_WEBHOOK
hermes notificar teste --repositorio acme/loja                 # canal padrão

read -rs HERMES_TEAMS_CANAIS && export HERMES_TEAMS_CANAIS     # cole o JSON numa linha só
hermes notificar teste --canal squad-loja                      # um canal
hermes notificar teste --target loja-api --org hermes-org.yml  # o canal que o target usa
```

## Como saber que deu certo

- O card de teste apareceu no canal.
- `hermes doctor` mostra `callers repassam os secrets do Teams`.
- Na próxima promoção que espera alguém, o canal recebe o aviso com o botão **Abrir PR**.

## Problemas comuns

Um problema no Teams **nunca** muda o resultado da entrega: vira um aviso `⚠` no log.

| O que aparece | Por quê | O que fazer |
|---|---|---|
| Nenhum aviso chega | O secret não existe, ou um caller não o repassa | `hermes doctor` e passo 3 |
| `⚠ canal X sem webhook em HERMES_TEAMS_CANAIS` | O nome no YAML não está no JSON. O aviso foi para o canal padrão | Corrija o nome ou inclua o canal |
| `✗ config: canal X sem webhook` no teste (código 2) | A variável não está no seu terminal, ou falta a chave | Repita o `read -rs` |
| Código 4 no teste | O Teams recusou ou não respondeu | Confira se o webhook ainda existe |
| `CFG013` | Chave de `targets` que não é target nem contexto | Use o ID que `hermes doctor` mostra em `alvos` |
| O endereço vazou | — | [Segredo vazado](../operacao/segredo-vazado.md#endereco-do-teams-webhook) |
