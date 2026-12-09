# Pedir um waiver

Um **waiver** é uma exceção **temporária** a um gate. Ele diz: "este gate pode falhar neste
target, até esta data, por este motivo, e esta pessoa é a dona da exceção".

Todo waiver tem dono, justificativa e validade. Ele mora no arquivo `.hermes/waivers.yml`.

!!! note "Como o waiver age (desde a v0.20.4)"
    Um waiver ativo dispensa o achado do gate (`regra`) no target (`alvo`). O achado continua no
    relatório como `info`, com "dispensado por waiver de <dono> até <data>", e o resultado do
    gate fica `waived` (🟡 no resumo). Vulnerabilidades CRITICAL e achados não dispensáveis nunca
    são dispensados. O engine também valida o waiver: formato, validade máxima, regras nunca
    dispensáveis, PR próprio e expiração (`WAI001` a `WAI004`, `GOV008`).

## Quando usar este guia

- Um gate está reprovando seu PR por um motivo conhecido, e a correção vai demorar. Exemplo:
  achados de SAST num código legado que já está sendo reescrito.
- Um waiver venceu e você precisa renovar.

**Não use** waiver para esconder um problema sem plano de correção. Ele vence e o problema volta.

## O que você precisa antes

- [ ] O **nome do gate** que você quer dispensar (veja a tabela abaixo) ou, desde a v0.41.0, o
      nome de uma [garantia trunk-based](#garantias-trunk-based).
- [ ] O **caminho do target** (ex.: `apps/legado/legado-api`). Sem caminho, o waiver vale para o
      repositório inteiro.
- [ ] Um **dono**: um usuário ou um time (`acme*pagamentos`).
- [ ] Uma **justificativa** com um ticket ou plano de correção.
- [ ] Uma **data de validade** dentro do limite da org (padrão: 90 dias).

## O que pode e o que não pode

O campo `regra` do waiver é o **nome do gate**, não o ID do achado:

| Gate (`regra:`) | Achado que ele dispensa |
|---|---|
| `test` | `TST001` (build ou testes falharam) |
| `sast` | `SAS001` (Semgrep) |
| `vulnerability` | `VUL001` (Trivy: CVE), menos as CRITICAL |
| `sca` | `SCA001` (Trivy: licença) |
| `sbom` | `SBM001` (Syft não gerou o SBOM) |

**Nunca podem ser dispensados:**

- `secrets` e `critical-vuln` (padrão da org em `waivers.nunca_dispensaveis`);
- a assinatura das imagens (gate `signature`: `SIG001` e `SIG002`);
- o título do PR (`CMT001`);
- qualquer achado de política ou de configuração;
- qualquer achado marcado como não dispensável no [catálogo de regras](../referencia/regras.md).

Pedir waiver para uma regra da lista `nunca_dispensaveis` gera `WAI003` e bloqueia. Um waiver
com `regra: signature` não gera erro, mas também não dispensa nada.

### Garantias trunk-based

Desde a v0.41.0, as três garantias trunk-based têm waiver pelo **nome** abaixo. Elas valem para o
**repositório inteiro**: não use `alvo` (com `alvo`, o waiver não dispensa nada).

| `regra:` | Achado que ele dispensa | Exemplo de uso |
|---|---|---|
| `branch-longa` | `TBD001` (branch com mais dias que o limite) | Uma migração grande, planejada, que não dá para fatiar |
| `pr-grande` | `TBD002` (PR com mais linhas que o limite) | Mover uma pasta inteira de lugar, renomear um pacote |
| `main-vermelha` | `TBD003` (PR comum com a `main` vermelha) | A `main` está vermelha por causa de um serviço externo e o time combinou seguir entregando |

### Migrações de banco

Desde a v0.42.0, quatro regras de banco também têm waiver pelo **nome**, sempre sem `alvo`.
Prefira corrigir: o waiver só faz sentido quando o risco foi entendido e combinado com o time de
banco. Veja [Migrações de banco](migracoes-de-banco.md).

| `regra:` | Achado que ele dispensa | Exemplo de uso |
|---|---|---|
| `changeset-alterado` | `DB001` (changeSet antigo alterado) | O changeSet nunca rodou em nenhum banco ainda |
| `sem-rollback` | `DB002` (changeSet novo sem rollback) | Carga de dados que não tem como desfazer |
| `destrutivo` | `DB003` (mudança destrutiva fora do label `pos`) | Apagar uma tabela que nenhuma versão da aplicação usa mais |
| `fora-da-pasta` | `DB004` (arquivo de fora da pasta do target) | Período de transição de um changelog compartilhado |

```yaml title=".hermes/waivers.yml"
version: 1
waivers:
  - regra: pr-grande                  # sem alvo: vale para o repositório
    dono: acme*pagamentos
    justificativa: Migração do módulo de pagamentos para a nova estrutura; plano no ticket PAG-88.
    criado: 2026-12-08
    expira: 2026-12-22
```

Com o waiver ativo, o achado continua no comentário do PR, como `info`, com "dispensado por waiver
de <dono> até <data>". Prefira prazo curto: é uma exceção para uma tarefa, não um jeito de
desligar a regra. Para mudar o limite de vez, a org ajusta o bloco
[`trunk`](../referencia/hermes-org-yml.md#trunk).

## Como um waiver entra em vigor

```mermaid
flowchart LR
    A["PR só com o waivers.yml"] --> B{"Hermes CI verde?"}
    B -- "não: GOV008, WAI002, WAI003" --> A
    B -- "sim" --> C["Revisão e merge"]
    C --> D["Vale nos próximos PRs"]
    D --> E{"Passou da data expira?"}
    E -- "não" --> D
    E -- "sim: WAI001" --> F["Achado volta a contar"]
```

## Passo a passo

1. **Abra uma branch só para o waiver.** Um PR que adiciona waiver junto com outras mudanças é
   bloqueado (`GOV008`). O waiver entra **antes** do código que precisa dele.

    ```bash
    git switch -c chore/waiver-sast-legado-api
    ```

2. **Adicione a entrada** no `.hermes/waivers.yml`:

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

    Regras dos campos:

    - `justificativa`: de 20 a 500 caracteres.
    - `expira` precisa ser depois de `criado`.
    - `criado` não pode estar no futuro, senão `WAI004` (desde a v0.32.0).
    - `expira - criado` não pode passar de `waivers.max_dias` da org (padrão 90), senão `WAI002`.

3. **Valide no seu computador:**

    ```bash
    hermes validate
    ```

4. **Abra o PR e peça revisão.** Faça o merge com o `Hermes CI` verde.

!!! warning "No próprio PR do waiver ele ainda não vale"
    O Hermes lê a governança da branch base. Então o waiver só passa a valer **depois do merge**,
    nos próximos PRs. Veja [governança lida da base](../explicacao/governanca-da-base.md).

## Como saber que deu certo

- No PR seguinte, o gate dispensado aparece como 🟡 (`waived`) na tabela de gates.
- O achado continua listado, mas como `info`, com o texto
  "dispensado por waiver de <dono> até <data>".
- O `Hermes CI` fica verde (se não houver outro problema).

## Quando o waiver vence

Waiver vencido gera o aviso `WAI001` e **deixa de dispensar** o achado. Você tem duas saídas:

1. corrigir a causa (o melhor caminho); ou
2. se ainda for necessário, abrir um **novo PR só com o waiver**, com uma nova validade.

## Problemas comuns

| O que aparece | Por quê | O que fazer |
|---|---|---|
| `GOV008` | O PR tem o waiver e outras mudanças | Separe o waiver num PR só dele |
| `WAI002` | A validade passa do máximo da org | Reduza `expira` para no máximo `waivers.max_dias` depois de `criado` |
| `WAI003` | O gate está em `nunca_dispensaveis` (ex.: `secrets`) | Não dá para dispensar. Corrija a causa |
| `WAI004` | `criado` está no futuro (data UTC) | Use a data de hoje |
| Criei `.semgrepignore`, `nosemgrep`, `.trivyignore` ou `.gitleaksignore` e o achado continua | Desde a v0.32.0, esses arquivos e comentários do repositório não dispensam nada | Peça um waiver (o gate `secrets` nunca se dispensa: remova o segredo) |
| `WAI001` | O waiver venceu | Corrija ou renove num PR próprio |
| `CFG001` no `waivers.yml` | Campo errado ou faltando, ou justificativa curta | Compare com a [referência do waivers.yml](../referencia/waivers-yml.md) |
| O waiver entrou, mas o gate ainda reprova | `alvo` não é o caminho exato do target, `regra` usa o ID do achado em vez do nome do gate, a vulnerabilidade é CRITICAL ou o gate é `signature` (nunca dispensável) | Use o caminho da pasta do target e o nome do gate (`sast`, não `SAS001`). CRITICAL e assinatura só se resolvem corrigindo a causa |
| Ainda reprova no PR do próprio waiver | A governança vem da base | Normal. Faça o merge; vale nos próximos PRs |

Veja todos os campos na [referência do waivers.yml](../referencia/waivers-yml.md).
