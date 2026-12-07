# hermes-report.json

O relatório de cada execução do Hermes. É a única fonte do resumo do job, do portal e do CLI. O
workflow do engine o publica como artefato `hermes-report`. O mesmo conteúdo, resumido, vira o
[comentário do Hermes no PR](../guias/diagnosticar-hermes-ci.md#como-ler-o-comentario-do-hermes-no-seu-pr).

- Schema: [`schemas/hermes-report.schema.json`](https://github.com/ever-sandbox/hermes-engine/blob/main/schemas/hermes-report.schema.json)
- Identificador: `"schema": "hermes-report/v1"`.
- Gerado por `hermes ci --report <arquivo>` (padrão `hermes-report.json`). O `hermes promote`
  acrescenta `smoke` e `delivery` no mesmo arquivo.

## Exemplo resumido

```json
{
  "schema": "hermes-report/v1",
  "engine": {"version": "0.37.0", "ref": "hermes/v0.37.0"},
  "run": {
    "repo": "acme/loja",
    "sha": "96783b6f3e17facc97a78d7a35bf0c23500a339b",
    "base_sha": null,
    "event": "push",
    "started_at": "2026-11-28T12:00:00Z",
    "finished_at": "2026-11-28T12:04:10Z",
    "url": "https://github.com/acme/loja/actions/runs/123"
  },
  "verdict": "passed",
  "exit_code": 0,
  "security": {"level": "bronze", "mode": "observe"},
  "plan": {
    "hash": "…",
    "waves": [["loja-api"]],
    "targets": [{
      "id": "loja-api", "path": "apps/servicos/loja-api", "stack": "dotnet",
      "selected": true, "reasons": ["arquivo alterado: apps/servicos/loja-api/Program.cs"],
      "content_hash": "3f2a…", "cache": "executed", "resumed": false
    }]
  },
  "gates": [{"gate": "test", "enforcement": "block", "status": "passed", "target": "loja-api"}],
  "findings": [],
  "versions": [{"target": "loja-api", "version": "0.2.0", "previous": "0.1.0", "level": "minor"}],
  "artifacts": [{
    "target": "loja-api", "image": "ghcr.io/acme/loja-api",
    "digest": "sha256:…", "tags": ["hash-…", "sha-96783b6f3e17", "0.2.0-build.42.96783b6"],
    "signed": true, "version": "0.2.0", "content_hash": "3f2a…"
  }],
  "sbom": {"artifact": "hermes-sbom", "path": "hermes-sbom.cdx.json"},
  "smoke": [],
  "delivery": ["PR de promoção para dev aberto: …"]
}
```

!!! note "Quem lê o relatório precisa conhecer a versão"
    O schema recusa campos desconhecidos. Ao subir o engine, atualize antes quem lê o relatório (o
    portal, por exemplo).

## Campos da raiz

| Campo | Obrigatório | Descrição |
|---|---|---|
| `schema` | sim | Sempre `hermes-report/v1` |
| `engine` | sim | `version` e `ref` do engine que gerou o relatório |
| `run` | sim | Repositório, commit, commit base, evento, início, fim e URL da execução |
| `verdict` | sim | Estado geral (mesmos valores de `CheckStatus`) |
| `exit_code` | sim | 0 a 4 (veja [códigos de saída](codigos-de-saida.md)) |
| `plan` | sim | Plano determinístico: `hash`, `targets` e `waves` |
| `gates` | sim | Resultado de cada gate, opcionalmente por target. Desde a v0.38.0, `seconds` traz a duração do gate (ou `null`), mostrada na coluna **Tempo** do comentário; o arquivo é juntado pelo job **Relatório** a partir das partes de cada job de gate, com o mesmo contrato |
| `findings` | não | Achados do repositório (fora de um gate) |
| `security` | não | Nível e modo **efetivos** (depois do piso da org) |
| `versions` | não | Versão SemVer calculada por target (no PR, a prevista) |
| `artifacts` | não | Imagens publicadas, sempre por digest |
| `sbom` | não | Onde o SBOM foi publicado; `null` se não foi gerado |
| `smoke` | não | Smoke por target e ambiente, gravado pelo `hermes promote` |
| `delivery` | não | Ações do `hermes promote` naquele commit (PRs abertos, tags, releases e o aviso `⚠` de PAT de reserva) |

## Tipos

| Tipo | Valores / campos |
|---|---|
| `Event` | `pull_request`, `merge_group`, `push`, `schedule`, `dispatch`, `local` |
| `CheckStatus` | `passed`, `failed`, `error`, `skipped:not-applicable`, `skipped:not-selected`, `skipped:inert`, `blocked`, `waived` |
| `Enforcement` | `off` (não roda), `observe` (roda e informa), `warn` (roda e avisa, desde a v0.20.3), `block` (bloqueia o merge) |
| `Gate` | `compliance`, `secrets`, `sast`, `test`, `build` (desde a v0.26.0), `vulnerability`, `signature`, `sca`, `sbom`, `dast` |
| `CacheStatus` | `reused`, `executed`, `unknown` |
| `TargetPlan` | `id`, `path` (`.` na raiz), `stack`, `selected`, `reasons` (o `--why`), `content_hash`, `cache`, `resumed` (desde a v0.33.0: não mudou neste commit; entrou porque ainda não chegou ao primeiro ambiente) |
| `GateResult` | `gate`, `enforcement`, `status`, `target`, `findings` |
| `Finding` | `rule_id` (`ABC123`), `severity` (`info`/`warn`/`block`), `finding_class` (`validation`/`config`/`policy`/`infrastructure`), `message`, `fix`, `location`, `waivable` |
| `VersionInfo` | `target`, `version`, `previous`, `level` (`""`, `patch`, `minor`, `major`) |
| `Artifact` | `target`, `image`, `digest` (`sha256:…`), `tags`, `signed`, `version`, `content_hash` (desde a v0.33.0: o conteúdo que a `main` construiu; imagem de linha de manutenção não tem) |
| `SmokeEntry` | `target`, `environment`, `ok`, `detail` |

Ausente, pulado sem motivo ou com zero testes **nunca** é sucesso. Só achados de severidade
`block` mudam o código de saída. A classe do achado define qual código ele produz.
