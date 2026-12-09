# Pedido de repositório (`hermes novo`)

O `hermes novo` cria um repositório **pronto para o Hermes e seguro desde o primeiro commit**, no
padrão de monorepo ou como single repo (um target na raiz, ID `root`). É o motor dos botões
"Criar monorepo" e "Criar single repo" do portal (desde a v0.43.0,
[ADR 0038](../explicacao/adrs.md)). O passo a passo para quem pede está em
[Criar um repositório](../guias/criar-repositorio.md). A referência canônica é
[`docs/referencia/novo.md`]({hermes_github}/hermes-engine/blob/main/docs/referencia/novo.md)
no engine.

## O pedido (`hermes-novo.schema.json`)

O pedido é um JSON (ou YAML) no contrato `schemas/hermes-novo.schema.json` do engine. O portal e o
`hermes novo --spec` usam o mesmo contrato: mudar um campo é mudança de contrato.

```json
{
  "version": 1,
  "tipo": "monorepo",
  "nome": "varejo-lojas-loja",
  "produto": "loja",
  "descricao": "Loja de exemplo.",
  "visibilidade": "private",
  "times": {"squad": "squad-loja", "lead": "squad-loja-lead", "release_manager": "squad-loja-release-manager"},
  "alvos": [
    {"categoria": "backend", "nome": "loja-api", "bc": null, "stack": "dotnet", "banco": true, "porta": 8080},
    {"categoria": "backend", "nome": "api", "bc": "catalogo", "stack": "java", "banco": true, "porta": 8081},
    {"categoria": "frontend", "nome": "web-portal", "bc": null, "stack": "angular", "banco": false, "porta": 8080}
  ],
  "seguranca": {"nivel": "bronze", "modo": "warn"},
  "pedido_por": "login-de-quem-pediu"
}
```

| Campo | Regra |
|---|---|
| `version` | `1` |
| `tipo` | `monorepo` ou `single` |
| `nome` | Nome do repositório em kebab-case, 3 a 63 caracteres (`^[a-z][a-z0-9-]*[a-z0-9]$`). No monorepo, o recomendado é `<bu>-<vertical>-<produto>` |
| `produto` | kebab-case, 2 a 40 caracteres. Vira o `produto` do `hermes.yml` |
| `descricao` | Até 200 caracteres |
| `visibilidade` | `private` (padrão) ou `internal`. Público não é oferecido |
| `times.squad`, `times.lead`, `times.release_manager` | Slugs de times do GitHub, sem a org. Vazios: `squad-<produto>`, `squad-<produto>-lead` e `squad-<produto>-release-manager` |
| `alvos` | Os targets. Single repo: exatamente 1 (`categoria`, `nome` e `bc` são ignorados; o target fica na raiz, ID `root`). Monorepo: 1 a 20 |
| `alvos[].categoria` | `backend` (padrão), `frontend` ou `services`: a pasta em `apps/` |
| `alvos[].nome`, `alvos[].bc` | kebab-case, 2 a 40 caracteres. Sem `bc`: pasta `apps/<categoria>/<nome>/`, ID `<nome>`. Com `bc` (bounded context): `apps/<categoria>/<bc>/<nome>/`, ID `<bc>-<nome>` |
| `alvos[].stack` | `dotnet`, `java` ou `angular` (obrigatório) |
| `alvos[].banco` | `true` liga as migrações Liquibase ([Migrações de banco](../guias/migracoes-de-banco.md)). `angular` não tem banco |
| `alvos[].porta` | Porta HTTP do contêiner, 1024 a 65535 (padrão 8080) |
| `seguranca.nivel` | `bronze` (padrão), `silver` ou `gold`. `wood` não é oferecido para repositório novo. Veja [Níveis e gates](niveis-e-gates.md) |
| `seguranca.modo` | `warn` (padrão) ou `block`. Segredos bloqueiam sempre |
| `fila_de_merge` | Opcional: `true` ou `false`, gravado no `hermes.yml` do repositório. Ausente: a fila da org. Dá para trocar depois no `hermes.yml` (desde a v0.45.0) |
| `pedido_por` | Login do GitHub de quem pediu. No pedido por issue, o Hermes troca pelo autor da issue |

IDs repetidos (inclusive entre um target direto `loja-api` e o subtarget `api` do bounded context
`loja`) e um target com o mesmo nome de um bounded context da mesma categoria são recusados.

Para validar só o pedido: `hermes-schemas validate novo.json novo`.

## `hermes novo`

```text
hermes novo --spec novo.json --org ORG [--config hermes-org.yml] [--apply]
            [--issue N --issue-repo OWNER/REPO] [--saida-md ARQ] [--materializar DIR]
            [--versao-engine X.Y.Z]
```

| Opção | O quê |
|---|---|
| `--spec` | O pedido (JSON ou YAML) |
| `--org` | Org do GitHub onde o repositório nasce (e dona do `.github`) |
| `--config` | `hermes-org.yml` da org: engine, registry e link da documentação (padrão: `./hermes-org.yml`) |
| `--apply` | Cria de verdade. Sem ele, só valida e mostra o plano. Requer `GH_TOKEN` |
| `--issue`, `--issue-repo` | A issue do pedido: o plano (sem `--apply`) ou o resultado (com `--apply`) vira um comentário nela. `--issue-repo` padrão: `<org>/.github` |
| `--saida-md` | Grava o mesmo resumo em Markdown num arquivo |
| `--materializar` | Grava a árvore gerada numa pasta local, para olhar, construir ou testar |
| `--versao-engine` | Versão do engine fixada no repositório (padrão: a do engine que roda) |

**Sem `--apply`**, nada é escrito: o comando valida o pedido, monta a árvore em memória, confere e
mostra o plano (arquivos, o que fica protegido e o PR de governança). Antes de devolver a árvore,
ele confere o que o CI do repositório novo vai conferir: o `hermes.yml` contra o contrato, os
targets descobertos iguais aos pedidos (IDs, stacks e pastas), a base do Kustomize de todo target
com `Dockerfile` e todo YAML e JSON legível. Um pedido que geraria um repositório vermelho é
recusado antes de existir.

**Com `--apply`**, usa como `GH_TOKEN` o token da App Hermes Governança (o PAT só como reserva, se
a org permitir em `governanca.permitir_pat`):

1. cria o repositório, privado ou interno, já com merge só por squash (título e corpo do PR),
   auto-merge e apagar a branch no merge;
2. grava um commit só na branch padrão, `chore: repositório criado pelo Hermes`. Como a API do
   GitHub não escreve em repositório vazio, o Hermes grava um arquivo provisório e troca a branch
   pelo commit definitivo. Se uma regra da org proibir essa troca, o commit definitivo entra por
   cima do provisório (dois commits, com um aviso);
3. liga secret scanning com push protection e os alertas e correções do Dependabot. O que o plano
   da org não permitir vira aviso, e a governança tenta de novo;
4. abre no `<org>/.github` (branch `hermes/novo-<nome>`) o PR que acrescenta o repositório a
   `governanca.repositorios`, sem mexer no resto do arquivo. O merge desse PR liga o ruleset
   `hermes-main` com o check **Hermes CI**, a fila de merge (a do `hermes.yml`, senão a da org) e os environments;
5. avisa, no plano e no corpo do PR de governança, os times do `CODEOWNERS` que ainda não existem;
6. com `--issue`, comenta na issue o link do repositório, o do PR de governança e os próximos
   passos.

**Rodar de novo** depois de uma falha continua de onde parou: repositório que já existe não é
criado de novo; vazio (ou só com o commit provisório) recebe o commit; com o commit do Hermes fica
como está; PR de governança aberto é reaproveitado. Repositório com conteúdo que o Hermes não
criou é erro ([código de saída](codigos-de-saida.md) 3), e nada é sobrescrito.

### O que é gerado

| Arquivo | O quê |
|---|---|
| `hermes.yml` | O mesmo do `hermes init`, com `alvos.smoke` de cada target (`/health`, `contem: ok`) e, se algum target tem banco, `banco.modo: aplicar` e `banco.imagem_base` na versão da `hermes-liquibase` igual à do engine |
| `.github/workflows/hermes*.yml`, `.hermes/waivers.yml` | Os callers e os waivers do `hermes init` |
| `.github/CODEOWNERS` | Padrão de monorepo: `devops` por padrão, a squad em `/apps/`, `banco-de-dados` em `/infra/database/`, `sre` em `/infra/kubernetes/`, o release manager em `/infra/releases/`, o lead em `/hermes.yml`, `/.github/` e `/docs/adr/`. No single repo, a squad é dona de `*` |
| App de cada target | .NET 8 (`<ID>.sln`, `src/<Produto>.<Target>.Api/`, teste xUnit), Java 21 (`pom.xml`, teste JUnit) ou Angular (`package.json` com `package-lock.json`, `angular.json`, teste com `node --test`). Todos respondem `GET /health` com `{"status":"ok"}` |
| `Dockerfile` de cada target | Multi-stage, contexto na raiz do repositório, imagens base com tag fixa, usuário não root, `HEALTHCHECK` |
| `infra/kubernetes/kustomize/<ID>/` | `base/` (Deployment com probes e `readOnlyRootFilesystem`, Service) e `overlays/{dev,homolog}/` sem `images:` (o digest vem da promoção). Desde a v0.43.2, sem `overlays/prod/`: a primeira promoção para produção o cria, já com o digest (um overlay de prod sem digest reprova com [`CFG011`](regras.md#cfg011) no primeiro PR que mexer no render) |
| Banco | `infra/database/liquibase/<ID>/changelog-master.xml` vazio (o cabeçalho explica expandir e contrair e `DB001` a `DB005`), `infra/kubernetes/components/liquibase/` (com o marcador `<target>-banco-versao`) e, em dev e homolog, o `banco.yaml` e o componente. Em prod, o componente entra depois que a primeira promoção trouxer o digest da imagem de migração ([`CFG011`](regras.md#cfg011)) |
| `Makefile`, `compose.yaml`, `.env.example` | `make local-up`, `db-migrate`, `test` (`hermes ci --execute`), `plan`, `doctor`, `validate` |
| `.devcontainer/devcontainer.json` | As stacks do repositório, Docker e uv |
| `.github/dependabot.yml` | O ecossistema de cada stack, `docker` e `github-actions`, toda semana, com espera de 7 dias |
| `README.md`, `catalog-info.yaml`, `docs/adr/0001-registro-de-decisoes.md`, `.gitignore`, `.editorconfig`, `.dockerignore` | O básico do repositório |

### Skills de IA

Os textos ficam em `src/hermes/templates/ai/` no engine e andam com a versão dele. Cada regra é
escrita uma vez e entra em todos os arquivos que precisam dela:

| Arquivo | O quê |
|---|---|
| `AGENTS.md` | Fonte única: targets, padrão de monorepo (ou de single repo), comandos, regras (`CMT001`, `TBD001` a `TBD003`, segredos, arquivos do Hermes), por stack, banco (expandir e contrair, `DB001` a `DB005`) e ownership |
| `CLAUDE.md` | `@AGENTS.md` e o que é só do Claude Code |
| `.claude/skills/novo-target/SKILL.md` | Criar um target completo (só no monorepo) |
| `.claude/skills/novo-bounded-context/SKILL.md` | Criar um bounded context (só no monorepo) |
| `.claude/skills/nova-migracao/SKILL.md` | changeSet com rollback, expandir e contrair |
| `.claude/skills/revisar-antes-do-pr/SKILL.md` | Os checks do Hermes CI antes de abrir o PR |
| `.github/copilot-instructions.md` | As mesmas regras do `AGENTS.md` |
| `.github/instructions/*.instructions.md` | Por stack (com `applyTo` nas pastas dos targets), Kubernetes e banco |

Levar uma mudança dos templates (uma regra nova no `AGENTS.md`, por exemplo) para repositórios que
já existem é uma decisão à parte: hoje o `hermes bump` não faz isso.

## Pedido por issue (`hermes novo-pedido`)

O fluxo do portal roda no `.github` da org, no workflow `hermes-novo-repo.yml` que o
`hermes setup org` instala (caller do workflow reutilizável `novo-repo.yml` do engine), junto com
as etiquetas `hermes-novo-repo`, `aprovado`, `criando`, `pronto`, `recusado` e `invalido`.

| Quando | O que acontece |
|---|---|
| Issue `hermes: criar <nome>` aberta ou editada (ou com a etiqueta `hermes-novo-repo`) | `hermes novo-pedido validar`: põe a etiqueta, lê o primeiro bloco ```` ```json ```` do corpo, troca `pedido_por` pelo autor da issue e publica o plano. Inválido: o erro no mesmo comentário e a etiqueta `invalido` (a edição que corrige a tira) |
| Um admin comenta `/aprovar` | `hermes novo-pedido decidir`: confere o admin (`administradores`, login ou `<org>*<time>`), os quatro olhos (não o autor da issue) e o pedido; põe `aprovado` e `criando`. O job `criar`, no environment `hermes-governanca`, roda `hermes novo-pedido extrair` e `hermes novo --apply --issue N`. No fim, `hermes novo-pedido concluir` põe `pronto` e fecha a issue, ou comenta a falha e tira `criando` |
| Um admin comenta `/recusar <motivo>` | Etiqueta `recusado`, o motivo num comentário e a issue fechada |
| Quem não é admin comenta `/aprovar` ou `/recusar` | Resposta gentil com a lista de admins; nada muda |

- O pedido usado na criação é o do evento do `/aprovar`: o mesmo corpo que o admin viu.
- Pedido com `criando`, `pronto` ou `recusado` não é validado nem decidido de novo.
- Os jobs de plano e de decisão têm só `contents: read` e `issues: write`; só o job de criação
  alcança o environment `hermes-governanca` e a chave da App. Um pedido roda por vez.
- Times em `administradores` só valem com a App Hermes Leitura configurada; sem ela, valem os
  logins da lista.

## Testar localmente

```bash
hermes novo --spec novo.json --org acme --config hermes-org.yml --materializar /tmp/loja
cd /tmp/loja && git init -q && git add . && git commit -qm "chore: repositório criado pelo Hermes"
hermes doctor --org ../hermes-org.yml
docker build -f apps/backend/loja-api/Dockerfile .
```
