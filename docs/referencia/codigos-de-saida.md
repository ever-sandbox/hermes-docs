# Códigos de saída

Todo comando do Hermes usa os mesmos códigos. Eles também aparecem em `exit_code` no
`hermes-report.json`.

| Código | Significado | Exemplos |
|---|---|---|
| `0` | Passou | Nenhum achado bloqueante |
| `1` | Um check falhou | `TST001`, `SAS001` em modo `block`, `DPL001` na entrega (desde a v0.35.0) |
| `2` | Configuração inválida | `CFG001`, `CFG002`, `hermes.yml` ilegível, ambiente inexistente no `rollback`, `doctor` com verificação bloqueante |
| `3` | Bloqueado por política | Token recusado (`permitir_pat: false`), disparo manual fora da branch padrão, `POL001`, `CMT001`, `GOV009`, `PRD001`, `ACE001`, `REL002`, `GOV010`, `QUA001`, digest recusado no `rollback` |
| `4` | Erro de infraestrutura | `INF001` (Dagger, registry ou API fora do ar), `hermes-org.yml` ilegível no Actions, clone raso, falha na API do GitHub ou no git, `HERMES_TOKEN` ausente, smoke indisponível |

Com vários achados bloqueantes, vale a precedência **4 > 2 > 3 > 1**.

Só achados de severidade `block` alteram o código. A classe do achado (`validation`, `config`,
`policy`, `infrastructure`) define qual código ele produz.
