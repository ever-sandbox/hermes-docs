# Preparar uma org nova

Este guia deixa uma org do GitHub pronta para usar o Hermes, do zero até a primeira entrega em
produção. Você faz **uma vez por org**. Depois, cada repositório entra pelo guia
[Adotar um repositório](adotar-repositorio.md).

Os exemplos usam a org fictícia `acme`, com as pessoas `ana` e `beto`. Troque pelos seus nomes.

## Quando usar este guia

- A org nunca usou o Hermes.
- Você quer conferir se uma org que já usa está completa.

Quer só experimentar, com um repositório de teste? Faça o
[tutorial do zero à produção](../tutoriais/do-zero-ao-prod.md).

## O que você precisa antes

- [ ] Ser **owner** da org.
- [ ] `gh` autenticado (`gh auth status`), `uv`, `git` e `openssl`.
- [ ] **Duas pessoas**, com contas diferentes no GitHub. Quem pede uma produção nunca pode aprovar
      a própria. Com uma pessoa só, dá para começar em [modo desenvolvimento](modo-dev.md), que é
      temporário (até 90 dias).
- [ ] Saber o **plano do GitHub** da org. Repositório público funciona em qualquer plano. Em
      repositório **privado**, rulesets e environments dependem do plano: sem eles, nada obriga o
      `Hermes CI` e a chave do App não tem onde ficar protegida.

## Decida antes de começar

Essas escolhas mudam os passos. Leve uns minutos com elas.

| Pergunta | Opções | Recomendação |
|---|---|---|
| De onde vem o engine? | **Cópia na própria org** (`acme/hermes-engine`) ou **o engine de outra org** | Cópia própria: você controla quando cada versão entra e protege as tags. Usando o de outra org, quem protege as tags é quem cuida dela |
| Quem aprova produção? | Lista de logins ou um time (`acme*plataforma`) | Comece com **logins**. Time exige o App Leitura (passo 5). Troque pelo time quando ele existir |
| Uma ou duas pessoas no começo? | Duas pessoas ou modo desenvolvimento | Duas. O modo desenvolvimento é só para validar sozinho e expira |
| Fila de merge? | `fila_de_merge: true` ou `false` | `true` em repositórios com muitos PRs. Atenção ao problema da `--delete-branch` [abaixo](#problemas-comuns) |
| Quão rígida é a segurança no começo? | `observe`, `warn` ou `block` | `observe` na org; suba para `block` repositório por repositório |
| Repositórios públicos ou privados? | — | Se o `.github` for privado, o App Leitura é obrigatório |

## Visão geral

```mermaid
flowchart TD
    A["1. Engine na org"] --> B["2. Repositório .github"]
    B --> C["3. hermes-org.yml"]
    C --> D["4. hermes setup org --apply"]
    D --> E["5. GitHub Apps"]
    E --> F["6. setup org de novo"]
    F --> G["7. Primeiro repositório"]
    G --> H["8. Ensaio do ciclo completo"]
    H --> I["9. Fechar o acesso"]
    I --> J["10. Teams, portal e políticas (opcional)"]
```

## Passo a passo

### 1. Tenha o engine na org

Os workflows e o CLI vêm do repositório `<org>/hermes-engine`. Copie-o **com as tags**: cada
repositório usa uma versão fixa (`hermes/vX.Y.Z`), nunca a `main`.

```bash
git clone --mirror https://github.com/<origem>/hermes-engine.git
gh repo create acme/hermes-engine --public
git -C hermes-engine.git push https://github.com/acme/hermes-engine.git 'refs/heads/main:refs/heads/main' --tags
```

!!! warning "O engine precisa ser legível sem login"
    Os jobs baixam o engine com `git+https`, sem credencial. Num repositório privado, isso falha.

Se a org limita quais actions podem rodar (**Settings → Actions → General**), libere as que o engine
usa: `actions/checkout`, `actions/upload-artifact`, `actions/download-artifact`,
`actions/create-github-app-token` e `astral-sh/setup-uv`. Todas são fixadas por SHA.

### 2. Crie o repositório `.github`

```bash
gh repo create acme/.github --public --add-readme
```

Ele guarda o `hermes-org.yml`. Precisa ser **legível pelos outros repositórios**: se o CI não
consegue ler o arquivo, para com o código 4. O arquivo não tem segredo nenhum. Para deixá-lo
privado, configure antes o App Leitura (passo 5 e passo 9).

### 3. Escreva o `hermes-org.yml`

```yaml title="hermes-org.yml"
version: 1
engine:
  repo: acme/hermes-engine
  ref: hermes/v0.43.1
registry: ghcr.io/acme
runner: ubuntu-latest
aprovadores_padrao: [ana, beto]     # logins; troque por um time (acme*plataforma) depois do App Leitura
administradores: [ana]              # quem vê as políticas no portal
seguranca:
  nivel_minimo: bronze
  modo_minimo: observe              # comece informando; suba para block depois
waivers:
  max_dias: 90
  nunca_dispensaveis: [secrets, critical-vuln]
governanca:
  repositorios: [hermes-engine, loja]
  aprovacoes_minimas: 1
  code_owners: true
  fila_de_merge: true
  # Só enquanto houver uma pessoa. Tire o bloco quando a segunda chegar:
  # modo_dev:
  #   expira: 2027-01-31
  #   motivo: validação inicial com uma única pessoa
```

- Inclua o `hermes-engine` em `governanca.repositorios`: é assim que o App de Governança alcança as
  tags dele.
- Coloque em `aprovadores_padrao` **as duas pessoas**. Elas também são quem libera um PR que afrouxa
  o ciclo de um repositório (`GOV010`).
- Todos os campos estão na [referência](../referencia/hermes-org-yml.md).

### 4. Aplique

Olhe o plano primeiro. Sem `--apply`, nada muda:

```bash
uv tool install git+https://github.com/acme/hermes-engine@hermes/v0.43.1
export GH_TOKEN=$(gh auth token)
hermes setup org acme --config hermes-org.yml
hermes setup org acme --config hermes-org.yml --apply
```

O que ele faz:

- publica o `hermes-org.yml` no `.github` e cria as variables da org (`HERMES_ENGINE_REPO`,
  `HERMES_ENGINE_REF`, `HERMES_REGISTRY`, `HERMES_RUNNER`);
- em cada repositório governado: ruleset `hermes-main` na `main` (PR obrigatório, `Hermes CI`
  exigido, sem bypass), só squash, secret scanning com push protection e os environments do
  `hermes.yml`;
- protege o `.github` (ruleset `hermes-org`) e as tags `hermes/v*` do engine (ruleset `hermes-tags`).

Repositório vazio ou sem `hermes.yml` é pulado: rode de novo depois.

!!! info "Rulesets sem bypass"
    Nem owner passa por cima. Daqui em diante, toda mudança na `main` desses repositórios é por PR,
    inclusive as suas.

### 5. Crie os GitHub Apps

Siga [Criar os GitHub Apps](configurar-apps.md). São três:

| App | Para quê | Chave guardada em |
|---|---|---|
| Entrega | Build, PRs de promoção, tags e Releases | environment `hermes-entrega` de cada repositório de produto |
| Governança | Reaplicar a governança todo dia | environment `hermes-governanca` do `.github` |
| Leitura | Aprovador por time e `.github` privado | secret da org |

Para cada App, são duas coisas: a variable `HERMES_<APP>_CLIENT_ID` na org e o secret
`HERMES_<APP>_CHAVE` com o arquivo `.pem`. O `setup org` mostra, na linha `[pendente ]`, o comando
exato de cada um.

!!! danger "Não use o token de um owner como `HERMES_PAT` da org"
    A governança diária precisa de muito poder (administrar repositórios). Um `HERMES_PAT` visível a
    todos os repositórios, com esse poder, é uma chave-mestra ao alcance de quem escreve em qualquer
    um deles. Dê a governança ao App, que só existe no `.github`. Se precisar de um PAT de reserva
    para a entrega enquanto os Apps não existem, dê a ele só **Contents** e **Pull requests**, e
    planeje removê-lo (passo 9).

### 6. Rode o `setup org` de novo

```bash
hermes setup org acme --config hermes-org.yml --apply
hermes apps conferir acme --config hermes-org.yml
```

Agora que as chaves existem, ele liga os Apps. Como o `.github` já está protegido, uma mudança nos
arquivos dele vira o PR `chore: governança via hermes setup org`: revise o diff e faça o merge.

Daqui em diante, o workflow `hermes-governanca` do `.github` reaplica tudo **todo dia** e a cada
mudança no `hermes-org.yml`. Para mudar a org, abra um PR no `.github`.

### 7. Adote o primeiro repositório

Siga [Adotar um repositório](adotar-repositorio.md). Comece por um pequeno, em `modo: observe`.
Depois de adotado, inclua-o em `governanca.repositorios` e rode o `setup org` (ou espere a execução
diária).

### 8. Ensaie o ciclo completo

Antes de abrir para os times, leve **uma mudança até produção** com as duas pessoas. É o teste que
mostra se proteção, aprovação e liberação estão certas.

| Etapa | Quem | O que conferir |
|---|---|---|
| PR `fix:` no repositório | `ana` abre | `Hermes CI` verde; o título vira a versão |
| Merge | `ana` | O PR `hermes: promover dev` abre sozinho e entra |
| Promoção para homolog | `beto` aprova | O PR `hermes: promover homolog` entra |
| Candidata | `beto` aceita (UAT) | O PR `hermes: candidata N para prod` passa no `ACE001` |
| Produção | `beto` aprova | O `PRD001` passa. Depois do merge: tag `<alvo>/vX.Y.Z` e Release |

Teste também o que **não** pode passar:

- `ana` aprovando a produção que ela mesma pediu: o `Hermes CI` não fica verde (`PRD001`; desde a
  v0.40.0, ele fica pendente com `aguardando aprovação`, em vez de vermelho).
- Um PR que afrouxa o `ciclo` do `hermes.yml` sem revisão de `aprovadores_padrao`: `GOV010`.

Detalhes em [Aprovar uma produção](aprovar-producao.md).

### 9. Feche o acesso

Com os Apps provados numa entrega real, tire o que era provisório:

1. Se ligou o `modo_dev` da org, apague o bloco num PR no `.github`.
2. Troque `aprovadores_padrao` por um time (`[acme*plataforma]`), se o App Leitura estiver ligado.
3. Desligue o PAT de reserva: `governanca.permitir_pat: false`. Depois, apague o secret
   `HERMES_PAT` da org e **revogue o token** no GitHub.
4. Se quiser, deixe o `.github` privado (o App Leitura passa a ler o `hermes-org.yml`).
5. Rode `hermes setup org acme --config hermes-org.yml` sem `--apply`: só `ok` e `pular`.

### 10. Teams, portal e políticas (opcional)

- **Teams:** siga [Receber avisos no Teams](teams.md). O endereço do webhook fica só em secret.
- **Portal:** as variáveis estão no
  [README do hermes-portal](https://github.com/ever-sandbox/hermes-portal#readme). Em produção, ligue
  o login com GitHub e dê ao portal um token **somente leitura**.
- **Políticas:** comece auditando, com [Auditar as políticas da organização](politicas-da-org.md).

## Manter a org atualizada

Cada versão nova do engine entra numa ordem fixa. O passo a passo está em
[Versão do engine](../operacao/versao-do-engine.md); em resumo:

1. Copie a tag nova para o seu `hermes-engine`. Ela é validada nos repositórios sandbox do anel 0
   (um ciclo real, até produção) antes de chegar aos outros anéis.
2. Atualize **um repositório piloto** e acompanhe uma entrega até homolog.
3. Atualize os outros repositórios.
4. Suba o `engine.ref` do `hermes-org.yml` e rode o `setup org`. Revise e faça o merge do PR no
   `.github`.

## Checklist final

- [ ] `hermes setup org acme --config hermes-org.yml` (sem `--apply`) mostra só `ok` e, no máximo,
      `pular` em repositório vazio ou sem `hermes.yml`.
- [ ] `hermes apps conferir acme --config hermes-org.yml` responde
      `✓ permissões e repositórios dos Apps conferem`.
- [ ] No `.github`, a execução de **hermes-governanca** está verde.
- [ ] Uma mudança chegou a produção com aprovação de outra pessoa, com tag e Release.
- [ ] O autor aprovando a própria produção foi barrado.
- [ ] Num PR `hermes: promover dev`, o autor é o **App** e o log não mostra
      `⚠ usando o PAT de reserva`.
- [ ] Sem `modo_dev` na org e sem `HERMES_PAT` (depois do passo 9).

## Problemas comuns

| O que aparece | Por quê | O que fazer |
|---|---|---|
| Código 4 com HTTP 403 no `setup org` | O token não é de owner | `gh auth refresh -s admin:org` com um owner, e exporte o `GH_TOKEN` de novo |
| `[pendente ]` com `falta secret ...` | Falta guardar a chave do App | A própria linha mostra o comando |
| `[pendente ]` com `sem permissão` | App criado antes da v0.32.0, sem a permissão nova | Aceite a permissão na instalação do App |
| `[pular    ] ... o engine é de outra org: proteja as tags lá` | `engine.repo` é de outra org | Normal. Quem cuida daquela org protege as tags |
| CI para com `O Hermes não avalia sem a configuração da org` | `.github` ausente, privado ou sem o `hermes-org.yml` | Deixe o `.github` legível, ou configure o [App Leitura](configurar-apps.md#github-privado), e confira o passo 4 |
| `⚠ usando o PAT de reserva` | O App não está ligado naquele repositório | Veja o plano do `setup org`: ele diz o que falta |
| `APR001` | Aprovador por time sem o App Leitura | Configure o App ou liste logins |
| `GOV002` | O repositório não está em `governanca.repositorios` | Inclua e rode o `setup org` |
| `PRD001` mesmo com uma aprovação | Quem aprovou pediu a promoção ou empurrou commit no PR | Peça a outra pessoa de `aprovadores_padrao` |
| PR fechado sem merge logo depois de `gh pr merge --squash --delete-branch` | Com fila de merge, apagar a branch tira o PR da fila | Use `gh pr merge --squash` sem `--delete-branch`. Se já aconteceu, recrie a branch no mesmo commit e reabra o PR |
| Produção sem tag nova, com a linha "imagem reconstruída da versão X" | A imagem foi só reconstruída, com o mesmo conteúdo da versão liberada | Normal desde a v0.40.0: a versão continua a mesma, sem tag nem Release novos |
| Release com versão acima da candidata, depois de um `REL003` | A versão da candidata já era de outro conteúdo | Normal desde a v0.40.0: ele recebe a próxima versão livre. Veja [REL003](diagnosticar-hermes-ci.md#rel003-a-versao-ja-foi-liberada) |
