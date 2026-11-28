# .hermes/waivers.yml

Exceções a regras, com dono, justificativa e validade. Como passo a passo, veja
[pedir um waiver](../guias/waivers.md).

- Schema: [`schemas/hermes-waivers.schema.json`](https://github.com/ever-sandbox/hermes-engine/blob/main/schemas/hermes-waivers.schema.json)
- Lido da branch base nos PRs. Waiver novo precisa de um PR próprio (`GOV008`).

```yaml
version: 1
waivers:
  - regra: sast
    alvo: apps/legado/legado-api
    dono: acme*pagamentos
    justificativa: Código legado em reescrita; achados triados no ticket LOJA-123.
    criado: 2026-11-28
    expira: 2027-02-15
```

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `version` | `1` | sim | Versão do contrato |
| `waivers[].regra` | identificador | sim | Regra dispensada (ex.: `sast`) |
| `waivers[].alvo` | caminho ou nulo | não | Diretório do target; vazio vale para o repositório inteiro |
| `waivers[].dono` | usuário ou `<org>*<time>` | sim | Responsável pela exceção |
| `waivers[].justificativa` | texto 20–500 | sim | Por que a exceção existe |
| `waivers[].criado` | data | sim | Início |
| `waivers[].expira` | data | sim | Fim. `expira - criado` ≤ `waivers.max_dias` da org |

Regras relacionadas: `WAI001` (expirado), `WAI002` (validade acima do máximo), `WAI003` (regra
nunca dispensável), `GOV008` (waiver junto com outras mudanças).

!!! warning "Estado atual (v0.20.0)"
    O engine valida os waivers, mas ainda não os aplica para dispensar o achado de um gate. Veja
    o aviso em [pedir um waiver](../guias/waivers.md).
