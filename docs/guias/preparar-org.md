# Preparar uma org nova

Este guia deixa uma org do GitHub pronta para receber repositórios no Hermes. Você faz **uma vez
por org**. Depois, cada repositório entra pelo guia [Adotar um repositório](adotar-repositorio.md).

## Quando usar este guia

- A org nunca usou o Hermes.
- Você quer conferir se uma org que já usa está completa.

Quer só experimentar, com um repositório de teste? Faça o
[tutorial do zero à produção](../tutoriais/do-zero-ao-prod.md).

## O que você precisa antes

- [ ] Ser **owner** da org.
- [ ] `gh` autenticado (`gh auth status`), `uv`, `git` e `openssl`.
- [ ] Uma segunda pessoa para aprovar. Sem ela, só em
      [modo desenvolvimento](modo-dev.md), que é temporário.
- [ ] Saber o **plano do GitHub** da org. Repositório público funciona em qualquer plano. Em
      repositório **privado**, rulesets e environments dependem do plano: sem eles, nada obriga o
      `Hermes CI` e a chave do App não tem onde ficar protegida.

## Visão geral

```mermaid
flowchart TD
    A["1. Engine na org"] --> B["2. Repositório .github"]
    B --> C["3. hermes-org.yml"]
    C --> D["4. hermes setup org --apply"]
    D --> E["5. GitHub Apps"]
    E --> F["6. setup org de novo"]
    F --> G["7. Teams (opcional)"]
    G --> H["8. Primeiro repositório"]
    H --> I["9. Portal e políticas (opcional)"]
```

## Passo a passo

### 1. Tenha o engine na org

Os workflows e o CLI vêm do repositório `<org>/hermes-engine`. Copie-o **com as tags**: cada
repositório usa uma versão fixa (`hermes/vX.Y.Z`).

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
consegue ler o arquivo, para com o código 4. O arquivo não tem segredo nenhum.

### 3. Escreva o `hermes-org.yml`

```yaml title="hermes-org.yml"
version: 1
engine:
  repo: acme/hermes-engine
  ref: hermes/v0.34.0
registry: ghcr.io/acme
runner: ubuntu-latest
aprovadores_padrao: [ana, beto]     # um time (acme*plataforma) exige o App Leitura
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
```

Inclua o `hermes-engine` na lista: é assim que o App de Governança alcança as tags dele. Todos os
campos estão na [referência](../referencia/hermes-org-yml.md).

### 4. Aplique

Olhe o plano primeiro. Sem `--apply`, nada muda:

```bash
uv tool install git+https://github.com/acme/hermes-engine@hermes/v0.34.0
export GH_TOKEN=$(gh auth token)
hermes setup org acme --config hermes-org.yml
hermes setup org acme --config hermes-org.yml --apply
```

Isso publica o arquivo, cria as variables da org, protege a `main` dos repositórios, o `.github` e
as tags do engine. Repositório vazio é pulado: rode de novo depois do primeiro push.

### 5. Crie os GitHub Apps

Siga [Criar os GitHub Apps](configurar-apps.md). São três:

| App | Chave guardada em |
|---|---|
| Entrega | environment `hermes-entrega` de cada repositório de produto |
| Governanca | environment `hermes-governanca` do `.github` |
| Leitura | secret da org. Necessário para **aprovador por time** e, desde a v0.34.0, para um `.github` **privado** |

!!! danger "Não use o token de um owner como `HERMES_PAT` da org"
    A governança diária precisa de muito poder (administrar repositórios). Um `HERMES_PAT` visível a
    todos os repositórios, com esse poder, é uma chave-mestra ao alcance de quem escreve em qualquer
    um deles. Dê a governança ao App, que só existe no `.github`. Se precisar de um PAT de reserva
    para a entrega, dê a ele só **Contents** e **Pull requests**.

### 6. Rode o `setup org` de novo

```bash
hermes setup org acme --config hermes-org.yml --apply
```

Agora que as chaves existem, ele liga os Apps. Como o `.github` já está protegido, uma mudança nos
arquivos dele vira o PR `chore: governança via hermes setup org`: revise e faça o merge.

Daqui em diante, o workflow `hermes-governanca` do `.github` reaplica tudo **todo dia** e a cada
mudança no `hermes-org.yml`. Para mudar a org, abra um PR no `.github`.

### 7. Avisos no Teams (opcional)

Siga [Receber avisos no Teams](teams.md).

### 8. Adote o primeiro repositório

Siga [Adotar um repositório](adotar-repositorio.md). Comece por um pequeno, em `modo: observe`.

### 9. Portal e políticas (opcional)

- **Portal:** as variáveis estão no
  [README do hermes-portal](https://github.com/ever-sandbox/hermes-portal#readme). Em produção, ligue
  o login com GitHub e dê ao portal um token **somente leitura**.
- **Políticas:** comece auditando, com [Auditar as políticas da organização](politicas-da-org.md).

## Como saber que deu certo

- `hermes setup org acme --config hermes-org.yml` (sem `--apply`) mostra só `ok` e, no máximo,
  `pular` em repositório ainda vazio ou sem `hermes.yml`.
- `hermes apps conferir acme --config hermes-org.yml` responde
  `✓ permissões e repositórios dos Apps conferem`.
- No `.github`, a execução de **hermes-governanca** está verde.
- Numa entrega de teste, o PR `hermes: promover dev` tem o **App** como autor e o log não mostra
  `⚠ usando o PAT de reserva`.

## Problemas comuns

| O que aparece | Por quê | O que fazer |
|---|---|---|
| Código 4 com HTTP 403 no `setup org` | O token não é de owner | `gh auth refresh -s admin:org` com um owner, e exporte o `GH_TOKEN` de novo |
| `[pendente ]` com `falta secret ...` | Falta guardar a chave | A própria linha mostra o comando |
| `[pendente ]` com `sem permissão` | App criado antes da v0.32.0, sem a permissão nova | Aceite a permissão na instalação do App |
| `[pular    ] ... o engine é de outra org: proteja as tags lá` | `engine.repo` é de outra org | Normal. Quem cuida daquela org protege as tags |
| CI para com `O Hermes não avalia sem a configuração da org` | `.github` ausente, privado ou sem o `hermes-org.yml` | Deixe o `.github` legível, ou configure o [App Leitura](configurar-apps.md#github-privado), e confira o passo 4 |
| `⚠ usando o PAT de reserva` | O App não está ligado naquele repositório | Veja o plano do `setup org`: ele diz o que falta |
| `APR001` | Aprovador por time sem o App Leitura | Configure o App ou liste usuários |
| `GOV002` | O repositório não está em `governanca.repositorios` | Inclua e rode o `setup org` |
