# Pedir um waiver

Um waiver é uma exceção **temporária** a um gate, com dono, justificativa e validade. Ele mora em
`.hermes/waivers.yml`.

!!! note "Como o waiver age (desde a v0.20.4)"
    Um waiver ativo dispensa o achado do gate (`regra`) no target (`alvo`). O achado continua no
    relatório como `info`, com "dispensado por waiver de <dono> até <data>", e o resultado do
    gate fica `waived`. Vulnerabilidades CRITICAL e achados não dispensáveis nunca são
    dispensados. O engine também valida o waiver: formato, validade máxima, regras nunca
    dispensáveis, PR próprio e expiração (`WAI001`, `WAI002`, `WAI003`, `GOV008`).

## O que pode e o que não pode

| Pode ser dispensado (achados `dispensável: sim`) | Nunca pode |
|---|---|
| `TST001` testes, `SAS001` SAST, `VUL001` vulnerabilidade, `SCA001` licenças, `SBM001` SBOM | `secrets` e `critical-vuln` (padrão da org em `waivers.nunca_dispensaveis`) e qualquer achado de política ou configuração |

Pedir waiver para uma regra da lista `nunca_dispensaveis` gera `WAI003` e bloqueia.

## Passos

1. **Abra uma branch só para o waiver.** Um PR que adiciona waiver junto com outras mudanças é
   bloqueado (`GOV008`). O waiver entra antes do código que precisa dele.

2. **Adicione a entrada:**

    ```yaml title=".hermes/waivers.yml"
    version: 1
    waivers:
      - regra: sast                       # gate dispensado
        alvo: apps/legado/legado-api      # caminho do target; vazio = repo inteiro
        dono: acme*pagamentos             # usuário ou <org>*<time>
        justificativa: Código legado em reescrita; achados triados no ticket LOJA-123.
        criado: 2026-11-28
        expira: 2027-02-15
    ```

    - `justificativa`: de 20 a 500 caracteres.
    - `expira - criado` não pode passar de `waivers.max_dias` da org (padrão 90), senão `WAI002`.

3. **Valide:** `hermes validate`.

4. **Abra o PR e peça revisão.** Depois do merge, o waiver vale para os próximos PRs. No próprio
   PR do waiver ele ainda não vale, porque a governança vem da branch base.

## Quando o waiver vence

Waiver expirado gera o aviso `WAI001` e deixa de dispensar o achado. Corrija a causa ou, se ainda
for necessário, abra um novo PR com uma nova validade.

Veja todos os campos na [referência do waivers.yml](../referencia/waivers-yml.md).
