# Portal

## Uma superfície de leitura

O [hermes-portal](https://github.com/ever-sandbox/hermes-portal) mostra o estado da entrega, mas
não decide nada. As fontes de verdade continuam sendo:

- o `hermes-report.json` de cada execução, o mesmo arquivo que alimenta o resumo do job e o
  comentário do PR;
- o Git: `hermes.yml`, overlays, `hermes-origem.yaml`, `infra/releases/*` e os PRs que o Hermes
  abre.

Aprovar, promover e reverter são PRs no GitHub. Se o portal também agisse, haveria dois caminhos
para a mesma decisão, e só um deles teria trilha no Git.

```
 GitHub Actions ── artefato "hermes-report" (hermes-report.json)
 GitHub API ────── hermes.yml, overlays, PRs hermes:*, releases, execuções
        │
        ▼
 ReportSource (servidor)   FixtureSource (exemplos acme) │ GitHubSource (token somente leitura)
        │
        ▼
 features/  funções puras: fluxo de ambientes, PR explicado, candidatas, pendências
        │
        ▼
 app/       páginas React Server Components
```

## Decisões de projeto

- **Token só no servidor.** O navegador nunca fala com a API do GitHub. O token é somente
  leitura.
- **Mesmas regras do engine.** O portal reproduz a matriz de níveis, a regra do modo dev e a ordem
  das pendências do engine, para que "o que falta" no portal seja o que o CI vai exigir.
- **O contrato é o schema.** Os tipos do portal são gerados do `hermes-report.schema.json` do
  engine; um teste reprova se estiverem desatualizados. Relatórios inválidos são ignorados com
  aviso.
- **Degrada sem quebrar.** Falhas parciais (times, overlays, `hermes.yml`, modo dev) viram avisos
  na própria página.
- **Sem marca no repositório.** A identidade visual vem de um pacote de marca externo, escolhido
  no build. O repositório só traz um pacote neutro.

## Como os dados são derivados

| Informação | Fonte |
|---|---|
| Ambientes e ordem | `ciclo.ambientes` do `hermes.yml` |
| Digest por ambiente | `images[].digest` do overlay |
| Build de um digest | `hermes-origem.yaml`; sem ele, o relatório de `push` que lista o digest em `artifacts` |
| Como chegou | Último commit no overlay e o PR (promoção ou rollback), com quem aprovou e fez o merge |
| Candidatas | `infra/releases/candidata-*.yaml`, `aceite-candidata-*.yaml` e os PRs de candidata |
| Assinatura | `artifacts[].signed` do relatório do build |
| Smoke | `smoke` do relatório do push que mergeou a promoção |

Para usar o portal, veja o guia [ler o portal](../guias/ler-portal.md). Os detalhes de
implementação estão na
[arquitetura do portal](https://github.com/ever-sandbox/hermes-portal/blob/main/docs/arquitetura.md).
