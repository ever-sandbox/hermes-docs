# Criar os GitHub Apps do Hermes

O Hermes abre PRs, cria tags e aplica as regras da org. Para isso ele precisa de uma identidade no
GitHub. Este guia cria essa identidade com **GitHub Apps**.

## Quando usar este guia

Ao preparar uma org para o Hermes, depois de escrever o `hermes-org.yml` e antes de colocar o
primeiro repositório em produção.

!!! info "Por que Apps, e não o token de uma pessoa?"
    - O token de um App dura pouco e vale só para o que foi pedido.
    - Os PRs aparecem em nome do App. Assim quem aprova nunca é confundido com quem abriu.
    - Se uma pessoa sai da org, nada para de funcionar.

## O que você precisa antes

- Ser **owner** da org no GitHub.
- O CLI do Hermes instalado ([tutorial, passo 1](../tutoriais/do-zero-ao-prod.md#1-instale-o-cli)),
  na `hermes/v0.32.0` ou mais nova.
- O `openssl` instalado.
- O `hermes-org.yml` com `governanca.repositorios` preenchido: é dele que sai a lista de
  repositórios de cada App.

## Os três Apps

Cada App tem só as permissões de que precisa. Quem obtiver a chave de um não consegue o que os
outros fazem.

| App | Para quê | Instale em |
|---|---|---|
| **Hermes Entrega** | Abrir PRs de promoção, rollback e hotfix; criar tags e Releases | Repositórios de produto |
| **Hermes Governanca** | Aplicar o `hermes-org.yml` (`hermes setup org`) | `.github` e os repositórios governados (inclua o engine: é ele quem protege as tags) |
| **Hermes Leitura** | Ler os times e o `hermes-org.yml` no CI. Obrigatório se o `.github` é privado | Só o `.github` |

Permissões que o comando pede (você não precisa marcar nada à mão):

| App | Permissões |
|---|---|
| Entrega | Contents e Pull requests: escrita. Members da org: leitura |
| Governanca | Administration, Contents, Pull requests, Workflows, Variables e Variables da org: escrita. Actions, Environments, Secrets e Secrets da org: leitura |
| Leitura | Contents e Members da org: leitura |

!!! danger "O App de Governanca é o mais poderoso"
    Ele administra os repositórios. A chave dele nunca deve ficar num secret que outros
    repositórios consigam ler.

## Passo a passo

### 1. Escolha os nomes

Os nomes padrão são `Hermes Entrega`, `Hermes Governanca` e `Hermes Leitura`. O nome de um App é
**único no GitHub inteiro** e tem até 34 caracteres, sem acento. Se o padrão já estiver em uso,
escolha outro:

```bash
# um prefixo para os três: "Acme CICD Entrega", "Acme CICD Governanca"...
hermes apps criar acme --config hermes-org.yml --prefixo "Acme CICD"

# ou o nome de um deles
hermes apps criar acme --config hermes-org.yml --nome entrega="Robo de Entrega"
```

O nome também pode ser trocado na própria tela de criação do GitHub.

### 2. Crie e instale

```bash
hermes apps criar acme --config hermes-org.yml
```

Para cada App:

1. O navegador abre uma página local. Clique em **Continuar no GitHub**.
2. Confira o nome e clique em **Create GitHub App**.
3. Abre a página de instalação. Escolha **Only select repositories** e marque **só** os
   repositórios que o terminal listou. Clique em **Install**.

O GitHub exige essas confirmações: não existe API para criar ou instalar um App sem elas.

O terminal espera até 15 minutos por App. Se parar no meio, rode de novo: o App que já tem chave é
pulado. Para fazer um só, use `--app entrega`, `--app governanca` ou `--app leitura`.

!!! tip "Fechou o terminal no meio? Rode de novo (desde a v0.34.0)"
    O Hermes guarda a resposta do GitHub antes de trocá-la pela chave. Rodando o `criar` de novo em
    até uma hora, ele termina o que faltava, sem criar outro App. Se passou do prazo, o comando para
    e explica: gere uma chave na página do App e use o `registrar` ([abaixo](#app-que-ja-existe)).

Se nem todo repositório governado é de produto (um portal, por exemplo), diga quais são:

```bash
hermes apps criar acme --config hermes-org.yml --repos-entrega loja,pagamentos
```

### 3. Confira

```bash
hermes apps conferir acme --config hermes-org.yml
```

Se usou `--repos-entrega` na criação, use de novo aqui.

### 4. Ligue os Apps no Hermes

Até aqui o Hermes ainda usa o token pessoal (PAT), com um aviso `⚠` em cada entrega.

1. Rode `hermes setup org acme --config hermes-org.yml --apply`. Ele cria o environment
   `hermes-entrega` em cada repositório de produto e o `hermes-governanca` no `.github`, os dois
   restritos à branch padrão. O plano lista, como `pendente`, os comandos que faltam.
2. Guarde cada chave **só** no environment, nunca como secret da org ou do repositório:

    ```bash
    gh secret set HERMES_ENTREGA_CHAVE --repo acme/loja --env hermes-entrega < ~/.hermes-apps/acme/entrega.pem
    gh secret set HERMES_GOVERNANCA_CHAVE --repo acme/.github --env hermes-governanca < ~/.hermes-apps/acme/governanca.pem
    ```

3. Crie as variables com o Client ID de cada App (está no `.json` ao lado da chave):

    ```bash
    gh variable set HERMES_ENTREGA_CLIENT_ID --org acme --visibility all
    gh variable set HERMES_GOVERNANCA_CLIENT_ID --org acme --visibility all
    ```

    O App **Leitura** é opcional com o `.github` **público**, mas sem ele um **time** na lista de
    aprovadores não é reconhecido (aviso `APR001`). Com o `.github` **privado**, ele é obrigatório
    ([veja abaixo](#github-privado)). A chave dele só lê, então pode ficar na org:

    ```bash
    gh secret set HERMES_LEITURA_CHAVE --org acme --visibility all < ~/.hermes-apps/acme/leitura.pem
    gh variable set HERMES_LEITURA_CLIENT_ID --org acme --visibility all
    ```

4. Rode o `setup org --apply` de novo. Faça uma entrega: o aviso `⚠` some e o autor do PR é o App.

### 5. Desligue o PAT (opcional, recomendado)

O PAT continua como reserva, caso o App não esteja configurado ou falhe. Para proibi-lo:

```yaml title="hermes-org.yml"
governanca:
  permitir_pat: false   # padrão: true
```

- Só a org decide; o `hermes.yml` de um repositório não muda isso.
- Só publique quando **todos** os repositórios estiverem na `hermes/v0.32.0` ou mais nova.
- O `setup org --apply` recusa a mudança se algum repositório ainda não tiver o App pronto.

!!! warning "Desligar não basta"
    A opção impede o Hermes de **usar** o PAT. Enquanto o secret existir, quem escreve num
    repositório ainda pode alcançá-lo. Termine apagando o secret `HERMES_PAT` e revogando o token.

### 6. Cuide das chaves

As chaves ficam em `~/.hermes-apps/<org>/`, legíveis só por você, e nunca aparecem na tela. Elas
são credenciais: não mande por chat ou e-mail e não coloque em repositório. Depois de guardá-las
no lugar definitivo, apague a cópia local.

## `.github` privado

Desde a v0.34.0, o `.github` da org pode ser **privado**. O `GITHUB_TOKEN` de um job não lê outro
repositório privado, então quem lê o `hermes-org.yml` é o App Hermes Leitura, em **todos** os jobs.

1. Crie o App Leitura e guarde a chave e o Client ID na org (passo 4 acima).
2. Nos repositórios, confira que os três callers repassam a chave. O `hermes-ci.yml` já tinha a linha;
   o `hermes-promover.yml` e o `hermes-rollback.yml` ganharam na v0.34.0. Se o seu é antigo, copie a
   linha do `hermes init`:

    ```yaml
          HERMES_LEITURA_CHAVE: ${{ secrets.HERMES_LEITURA_CHAVE }}   # só com .github privado
    ```

3. Pronto. Sem o App, os jobs param com o código 4 e a explicação.

!!! note "O token não chega ao código do PR"
    No job que roda código do PR (build e testes), a leitura é um passo próprio, `hermes leitura`,
    **antes** do checkout. Ele grava o resultado num arquivo da execução e revoga o token. O
    `hermes ci` e o seu código nunca recebem o token nem a chave.

Com o `.github` público, nada muda: a linha nova nos callers é inofensiva.

## App que já existe

Para um App criado à mão, com a chave perdida ou criado em outra máquina (desde a v0.34.0):

1. Na página do App no GitHub, gere uma chave privada (`.pem`) e anote o **App ID**.
2. Registre:

    ```bash
    hermes apps registrar acme --config hermes-org.yml --app entrega --id 123 --pem chave.pem
    ```

A chave só é gravada em `~/.hermes-apps/<org>/` depois que o GitHub confirma o App e a org. Um App
já registrado nunca é trocado.

Para **renomear** um App: troque o nome na página dele (o GitHub não tem API para isso) e rode
`hermes apps registrar acme --config hermes-org.yml --app entrega`, sem `--id`. O nome gravado é
atualizado; ID, chave e instalações continuam os mesmos.

## Como saber que deu certo

```
✓ permissões e repositórios dos Apps conferem
```

Rode essa conferência de tempos em tempos: ela acusa se alguém mudou as permissões ou instalou o
App onde não devia.

## Mudar depois

| Quero mudar | Como |
|---|---|
| O nome | Configurações do App no GitHub, depois `hermes apps registrar` sem `--id`. O ID e a chave continuam os mesmos |
| Os repositórios | Página de instalação do App, API ou Terraform |
| Dar mais permissão | Configurações do App; um owner aprova na instalação |
| Tirar permissão | Configurações do App |
| A chave | Gere outra nas configurações do App, troque onde ela é usada e apague a antiga |

## Problemas comuns

| O que aparece | O que fazer |
|---|---|
| O GitHub diz que o nome já está em uso | Troque o nome na tela ou use `--prefixo`/`--nome` |
| `ninguém confirmou a criação do App no navegador` | Passaram 15 minutos. Rode de novo |
| `já criado; nada a fazer`, mas o App não existe no GitHub | Apague os dois arquivos dele em `~/.hermes-apps/<org>/` e rode de novo |
| O App existe no GitHub, mas o comando quer criar outro | A chave não está nesta máquina. Use [`hermes apps registrar`](#app-que-ja-existe) (desde a v0.34.0) |
| O terminal fechou durante a criação | Rode o `criar` de novo em até uma hora: ele termina sem criar outro App |
| CI, promoção ou rollback param com código 4 e o `.github` é privado | Falta o App Leitura, ou a linha `HERMES_LEITURA_CHAVE` no caller. Veja [`.github` privado](#github-privado) |
| `não está instalado na org` | Abra a página de instalação do App e instale |
| `permissões (instalação) diferem` | Há uma mudança de permissão esperando a aprovação de um owner |
| `hermes-entrega` aparece em **Deployments** do repositório | Normal: cada entrega que usa o environment aparece ali |
| Repositório privado e o plano do GitHub não tem environment ou ruleset | O repositório segue com o PAT de reserva |
| `instalado a mais em ...` | Tire o repositório na página de instalação |
