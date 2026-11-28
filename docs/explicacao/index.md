# Explicação

Estas páginas explicam **por que** o Hermes funciona do jeito que funciona. Elas não são passo a
passo: leia quando quiser entender uma decisão ou avaliar uma mudança.

| Tema | Pergunta que responde |
|---|---|
| [Arquitetura](arquitetura.md) | Onde mora cada decisão e por que o GitHub Actions é só um gatilho? |
| [Promoção por PR](promocao-por-pr.md) | Por que um ambiente é um ponteiro de digest no Git? |
| [Governança lida da base](governanca-da-base.md) | Por que mudar o `hermes.yml` só vale depois do merge? |
| [Assinatura das imagens](assinatura.md) | Como o Hermes garante que o digest foi construído por ele? |
| [Candidata e aceite](candidata-e-aceite.md) | Por que dois PRs humanos antes de produção? |
| [SemVer por target](semver-por-target.md) | De onde vem a versão de cada target? |
| [Cache por conteúdo](cache-por-conteudo.md) | Por que uma mudança de configuração não reconstrói nada? |
| [Portal](portal.md) | Por que o portal só lê? |
| [Decisões (ADRs)](adrs.md) | Resumo de cada ADR do engine |
