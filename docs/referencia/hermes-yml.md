# hermes.yml v2

O contrato de cada repositório. Fica na raiz e descreve o ciclo de entrega, o nível de segurança e
a versão do engine. Os targets **não** são listados: o Hermes os descobre pelos arquivos.

- Schema: [`schemas/hermes.schema.json`](https://github.com/ever-sandbox/hermes-engine/blob/main/schemas/hermes.schema.json)
- Gerado por `hermes init`; validado por `hermes validate`.
- Em PRs, é lido da **branch base** (veja [governança lida da base](../explicacao/governanca-da-base.md)).

## Exemplo completo

```yaml
version: 2
produto: loja

ciclo:
  canais: [pull_request, merge_main, hotfix_pr, rollback_pr]
  ambientes:
    - nome: dev
      automatico: true
    - nome: homolog
      promove_de: dev
      smoke: true
    - nome: prod
      promove_de: homolog
      producao: true
      aprovadores: [acme*leads]
      aceite: [acme*qa]
  hotfix:
    declarantes: [acme*leads]
    aprovadores: [acme*plataforma]
    posmortem_horas: 48
  entrega:
    pausar: []

seguranca:
  nivel: bronze
  modo: observe

alvos:
  overrides:
    - path: apps/legado/legado-api
      testes: false
  smoke:
    loja-api:
      porta: 8080
      caminho: /health

engine:
  ref: hermes/v0.20.0
```

## Raiz

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `version` | `2` | sim | Versão do contrato |
| `produto` | identificador | sim | Nome de exibição do repositório/monorepo. Minúsculas, números e `-` |
| `ciclo` | objeto | sim | Canais e cadeia de ambientes |
| `seguranca` | objeto | sim | Nível e modo de adoção |
| `alvos` | objeto | não | Ajustes de targets e smoke |
| `engine` | objeto | sim | Versão fixa do engine |

## `ciclo`

| Campo | Tipo | Padrão | Descrição |
|---|---|---|---|
| `canais` | lista | `[pull_request, merge_main]` | Eventos aceitos: `pull_request`, `merge_main`, `hotfix_pr`, `rollback_pr` |
| `ambientes` | lista (mín. 1) | — | Cadeia linear de ambientes, na ordem de promoção |
| `entrega.pausar` | lista de nomes | `[]` | Ambientes congelados: a promoção os pula |
| `hotfix` | objeto ou nulo | `null` | Quem declara e aprova hotfix, e o prazo do pós-mortem |

### `ciclo.ambientes[]`

| Campo | Tipo | Padrão | Descrição |
|---|---|---|---|
| `nome` | identificador | — | Nome do ambiente; também o nome do overlay e do GitHub Environment |
| `promove_de` | identificador | `null` | Ambiente anterior na cadeia |
| `automatico` | bool | `false` | O PR de promoção ganha auto-merge (sem aprovação humana) |
| `smoke` | bool | `false` | Roda o smoke depois que a promoção entra |
| `producao` | bool | `false` | Exige candidata aceita (`ACE001`, `REL002`) e aprovação (`PRD001`) |
| `aprovadores` | lista (máx. 50) | `[]` | Quem aprova produção. Usuário do GitHub ou `<org>*<time>` |
| `aceite` | lista (máx. 50) | `[]` | Produção: quem aceita a candidata (UAT). Vazio usa `aprovadores` |

!!! warning "`aprovadores` vazio"
    O schema diz que a lista vazia herda os aprovadores padrão da org. Na versão atual do engine,
    a checagem `PRD001` com lista vazia aceita qualquer revisor que não seja o autor. Preencha a
    lista para restringir.

### `ciclo.hotfix`

| Campo | Tipo | Padrão | Descrição |
|---|---|---|---|
| `declarantes` | lista (mín. 1) | — | Quem pode declarar um hotfix |
| `aprovadores` | lista (mín. 1) | — | Quem aprova o hotfix |
| `exigir_incidente` | bool | `true` | Exige referência a um incidente |
| `posmortem_horas` | inteiro 1–240 | `48` | Prazo do pós-mortem |

!!! note
    O contrato já aceita a política de hotfix e o canal `hotfix_pr`. A linha de manutenção
    `release/X.Y` ainda está no [roadmap](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/roadmap.md).

## `seguranca`

| Campo | Tipo | Padrão | Descrição |
|---|---|---|---|
| `nivel` | `wood` \| `bronze` \| `silver` \| `gold` | — | Quais gates rodam e bloqueiam. Veja [níveis e gates](niveis-e-gates.md) |
| `modo` | `observe` \| `warn` \| `block` | `block` | Fora de `block`, gates bloqueantes só informam, exceto `compliance` e `secrets` |

O valor efetivo nunca fica abaixo do piso da org (`POL001`). Um PR não pode afrouxar estes campos
em relação à base (`GOV009`).

## `alvos`

| Campo | Tipo | Descrição |
|---|---|---|
| `overrides[].path` | caminho relativo | Diretório do target |
| `overrides[].testes` | bool ou nulo | `false` desliga os testes do target |
| `smoke.<id>` | objeto | Smoke do target com esse ID |

### `alvos.smoke.<id>`

| Campo | Tipo | Padrão | Descrição |
|---|---|---|---|
| `porta` | inteiro 1–65535 | — | Porta do health |
| `caminho` | caminho | `/health` | Caminho HTTP |
| `contem` | texto | `null` | Texto esperado na resposta |
| `urls` | mapa ambiente → URL | `{}` | URL base por ambiente. Sem URL, o Hermes sobe a imagem por digest num contêiner |

O smoke só roda em ambientes com `smoke: true` e para targets listados aqui.

## `engine`

| Campo | Tipo | Descrição |
|---|---|---|
| `ref` | `hermes/vX.Y.Z` ou `hermes/vX.Y.Z-rc.N` | Versão fixa do engine. Refs móveis não são aceitas. Deve ser igual ao `engine-ref` do caller |

## Identificadores e aprovadores

- **Identificador:** `^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$` (ex.: `loja-api`).
- **Aprovador/dono:** usuário do GitHub (`maria-ops`) ou time no formato `<org>*<time>`
  (`acme*leads`).
