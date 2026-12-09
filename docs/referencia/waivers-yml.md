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
| `waivers[].regra` | identificador | sim | Nome do gate dispensado: `test`, `sast`, `vulnerability`, `sca` ou `sbom`. Desde a v0.41.0, também uma garantia trunk-based: `branch-longa` (`TBD001`), `pr-grande` (`TBD002`) ou `main-vermelha` (`TBD003`), sempre sem `alvo`. Desde a v0.42.0, também uma regra de banco: `changeset-alterado` (`DB001`), `sem-rollback` (`DB002`), `destrutivo` (`DB003`) ou `fora-da-pasta` (`DB004`), sempre sem `alvo` |
| `waivers[].alvo` | caminho ou nulo | não | Diretório do target; vazio vale para o repositório inteiro. Os waivers trunk-based só valem sem `alvo`: com `alvo`, não dispensam nada |
| `waivers[].dono` | usuário ou `<org>*<time>` | sim | Responsável pela exceção |
| `waivers[].justificativa` | texto 20–500 | sim | Por que a exceção existe |
| `waivers[].criado` | data | sim | Início. Não pode estar no futuro (`WAI004`, desde a v0.32.0) |
| `waivers[].expira` | data | sim | Fim. `expira - criado` ≤ `waivers.max_dias` da org |

Regras relacionadas: `WAI001` (expirado), `WAI002` (validade acima do máximo), `WAI003` (regra
nunca dispensável), `WAI004` (criado no futuro), `GOV008` (waiver junto com outras mudanças).

!!! note "Aplicação (desde a v0.20.4)"
    O waiver ativo dispensa o achado do gate `regra` no target `alvo` (ou no repositório inteiro,
    sem `alvo`): o achado vira `info` e o gate fica `waived`. Veja
    [pedir um waiver](../guias/waivers.md).

!!! warning "O que nenhum waiver dispensa"
    - Os gates da lista `waivers.nunca_dispensaveis` da org (padrão `secrets` e
      `critical-vuln`). Um waiver para eles gera `WAI003`.
    - Achados marcados como não dispensáveis no [catálogo](regras.md): configuração, política,
      governança, produção, o título do PR (`CMT001`) e a assinatura (`SIG001`, `SIG002`).
      Um waiver com `regra: signature` não gera erro, mas não dispensa nada.
    - Vulnerabilidades CRITICAL, nem com `regra: vulnerability`.
