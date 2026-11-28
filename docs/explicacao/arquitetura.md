# Arquitetura

## O orquestrador é fino; a lógica mora no engine

Quando a lógica de CI/CD vai para o YAML do workflow ou para scripts do orquestrador, ela vira
arquivos enormes, sem testes e impossíveis de reproduzir localmente. O pipeline acaba definido duas
vezes: uma no YAML e outra no código.

O Hermes separa os papéis:

- **GitHub Actions** só dispara e mostra. Cada `run:` é uma única chamada ao `hermes`.
- **O engine** decide tudo: o que rodar, se passa, para onde promover. É código Python testável,
  que roda igual no laptop e no CI.
- **Dagger** executa o que precisa de contêiner (testes da stack, scans, build e smoke) de forma
  reproduzível.

```
 evento (PR, merge, review, dispatch)
        │
        ▼
 GitHub Actions ── caller fino (um arquivo por repo)
        │            └─ uses: <org>/hermes-engine/.github/workflows/ci.yml@hermes/vX.Y.Z
        ▼
 hermes CLI                          ← todo o comportamento
        │
        ├─ entrypoints/  CLI: só argumentos e saída
        ├─ services/     casos de uso (plan, ci, promote, rollback, init, doctor, setup)
        ├─ adapters/     IO: git, GitHub, registry, YAML estrito, Dagger (contêineres)
        ├─ contracts/    modelos pydantic → JSON Schemas (hermes.yml, org, waivers, report)
        └─ domain/       regras puras: plano, níveis, "só endurece", versão, promoção
        │
        ▼
 hermes-report.json ──► resumo do job · comentário do PR · portal · CLI
```

Trocar de orquestrador custa só a camada fina. O guard `workflows` do engine reprova qualquer `run:`
com lógica (`&&`, `|`, `;`, `if`, multilinha).

## Camadas

As importações só podem seguir uma direção, verificada pelo `import-linter` em todo PR:

| Camada | Pode importar | Responsabilidade |
|---|---|---|
| `entrypoints/` | services, adapters, contracts, domain | CLI e funções Dagger: parse de argumentos e saída |
| `services/` | adapters, contracts, domain | Casos de uso |
| `adapters/` | contracts, domain | IO: arquivos, YAML estrito, git, GitHub, registry, Dagger |
| `contracts/` | domain | Modelos de fronteira; fonte dos JSON Schemas |
| `domain/` | só a biblioteca padrão | Regras puras, testáveis em milissegundos, sem IO |

O `domain/` não pode importar pydantic, YAML, Dagger, `os`, `pathlib` nem `subprocess`. Processos
externos só rodam em `adapters/`.

## Contratos únicos

Um contrato por propósito, gerado dos modelos e conferido no CI:

| Contrato | Propósito |
|---|---|
| `hermes.yml` v2 | O ciclo e a segurança de um repositório |
| `hermes-org.yml` | A política da org |
| `.hermes/waivers.yml` | As exceções |
| `hermes-report.json` | O resultado de cada execução, que alimenta todas as superfícies |

Mudança de contrato passa por um só lugar. Mudança incompatível exige versão nova e um ADR. O YAML é
lido no modo estrito para que um erro de digitação nunca vire um campo ignorado em silêncio.

## Configuração em camadas: "só endurece"

```
hermes-org.yml (piso)  ──►  hermes.yml do repo (pode subir)  ──►  efetivo
```

Cada campo de política tem uma direção de rigor. O valor efetivo é o mais rígido entre o piso da
org e o pedido do repositório. Omitir um campo herda o piso. Pedir menos gera `POL001`, que não pode
ser dispensado. Assim a org garante mínimos sem revisar cada repositório.

## Gates que ninguém contorna

1. **Um único required check, `Hermes CI`.** O veredito vem do plano esperado: check ausente,
   pulado sem motivo ou com zero testes reprova. O job final roda sempre, porque um job pulado
   conta como aprovado no GitHub.
2. **Governança lida da branch base.** Um PR não consegue afrouxar o próprio gate.
3. **Waivers** com dono, justificativa e validade, num PR próprio.
4. **Rulesets** aplicados por `hermes setup org`: PR obrigatório, histórico linear, squash, sem
   bypass.
5. **Promoção** só para o ambiente seguinte, sempre por digest e por PR. Produção exige candidata
   aceita e aprovação de outra pessoa.

## Nenhum nome de org no código

Org, registry e runner escritos direto no código amarram a plataforma a um lugar e, num repositório
público, vazam informação. Tudo que é específico de org mora no `hermes-org.yml`. Os exemplos usam
a org fictícia `acme`, e um guard reprova termos proibidos, que vêm de um secret e nunca ficam no
repositório. Levar o Hermes para outra org é `hermes setup org` + `hermes init`, sem editar código.

## Ciclo de entrega

```
PR ─► Hermes CI (plano, gates, testes) ─► (merge queue) ─► main
main ─► build único ─► imagem por digest ─► PR promover dev
dev ─► PR homolog ─► smoke ─► candidata vX.Y.Z-rc.N ─► PR prod (aprovação)
prod ─► liberar (tag vX.Y.Z, release) │ falha ─► PR de rollback (digest anterior)
```

As tags nunca são reescritas, e o mesmo digest atravessa todos os ambientes.

Leia mais na [arquitetura do engine](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/arquitetura.md)
e nos ADRs [0001](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0001-orquestrador-fino.md),
[0002](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0002-contratos-unicos.md),
[0004](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0004-so-endurece.md) e
[0005](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0005-sem-org-fixa.md).
