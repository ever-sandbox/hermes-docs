# Quebra-vidro: quando o próprio Hermes não responde

Na `main`, todo merge passa pelo `Hermes CI`. Se o **próprio Hermes** cair (engine quebrado,
runner fora, GitHub Actions parado) e uma correção não puder esperar, um time pequeno da org pode
**passar por cima do ruleset**. É como o martelinho atrás do vidro do extintor: dá para usar, mas
todo mundo fica sabendo. Cada uso abre uma issue de pós-mortem, com prazo. Desde a v0.42.0
([ADR 0036](../explicacao/adrs.md)).

## Quando usar este guia

- O `Hermes CI` não roda ou falha por causa do Hermes (não do seu código), e há uma correção que
  não pode esperar.
- Chegou para você uma issue `quebra-vidro: <sha7> <título>`.
- Você é da plataforma e quer ligar o quebra-vidro na org.

!!! warning "Primeiro, tente de novo"
    Um vermelho de classe `infra` (`INF001`) diz "reexecute o job". Tente de novo antes de quebrar
    o vidro. Vermelho por causa do **seu código** não é caso de quebra-vidro: corrija o código.

## O que você precisa antes

- [ ] Estar no time de emergência da org (por exemplo `hermes-emergencia`).
- [ ] O quebra-vidro ligado: `governanca.quebra_vidro.time` no `hermes-org.yml` e o caller
      `.github/workflows/hermes-quebra-vidro.yml` no repositório.

## Visão geral

```mermaid
flowchart LR
    A["Hermes fora do ar"] --> B["Alguém do time de emergência<br/>faz o merge com bypass"]
    B --> C["push na main"]
    C --> D["workflow hermes-quebra-vidro"]
    D --> E["issue quebra-vidro: sha7 título"]
    D --> F["aviso no Teams"]
    E --> G["4 horas: voltar ao normal<br/>48 horas: pós-mortem"]
```

## Passo a passo: usar

1. Confirme que o problema é **do Hermes** e que a correção não pode esperar.
2. Faça o merge com bypass **só** do que não pode esperar.
3. Abra a issue `quebra-vidro: ...` que chegou para você e cumpra os prazos:
    - em até **4 horas**, a `main` volta ao caminho normal (o próximo PR entra com o `Hermes CI`
      verde);
    - em até **48 horas**, o pós-mortem está respondido (o que aconteceu, por que o Hermes não
      serviu, o que foi feito, o que muda) e a issue fechada.

## Passo a passo: ligar (plataforma)

1. Crie um time **fechado** e pequeno, de plantão:

    ```bash
    gh api -X POST orgs/acme/teams -f name=hermes-emergencia -f privacy=closed
    ```

2. Ligue no `hermes-org.yml` (só depois que todos os repositórios estiverem na v0.42 ou mais nova):

    ```yaml
    governanca:
      quebra_vidro:
        time: hermes-emergencia
    ```

3. Rode `hermes setup org acme --config hermes-org.yml` (plano) e depois com `--apply`. O time
   vira o **único** bypass do ruleset da `main` de cada repositório governado.
4. Ponha o caller `hermes-quebra-vidro.yml` em cada repositório: o `hermes init` cria (sem
   sobrescrever nada). Sem ele, o bypass funciona **sem** a issue de pós-mortem, e o plano do
   `hermes setup org` avisa com `pendente <repo> quebra-vidro`.

## Como saber que deu certo

- Depois do merge com bypass, aparece a issue `quebra-vidro: <sha7> <título>` com a etiqueta
  `hermes:quebra-vidro`, atribuída a quem fez o merge.
- Com o Teams configurado, chega o aviso `quebra_vidro`, com o botão da issue.

## Problemas comuns

| O que aparece | O que fazer |
|---|---|
| O merge com bypass não abriu issue | Falta o caller `hermes-quebra-vidro.yml` no repositório, ou o job dele falhou: rode o job de novo. Merge com o `Hermes CI` verde, mas sem aprovação, não abre issue |
| `pendente time hermes-emergencia` no `hermes setup org` | O time não existe. Crie e rode de novo; até lá, ninguém tem bypass |
| Quero usar numa linha `release/**` | Não dá: só a `main` tem bypass |

A auditoria **nunca muda o veredito** da entrega: é um workflow à parte, fora do `Hermes CI`.
Referência técnica: `docs/referencia/quebra-vidro.md`
do engine e [`hermes quebra-vidro`](../referencia/cli.md#hermes-quebra-vidro).
