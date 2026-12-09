# Seu dia a dia

O fluxo é sempre o mesmo: uma branch curta, um PR, o `Hermes CI` verde, a revisão de um colega e o
merge. Não existe `develop`: tudo sai da `main` e volta para ela.

Curta quer dizer **até 3 dias** e PR de **até 400 linhas** (os padrões). Desde a v0.41.0, o Hermes
avisa quando passa disso (`TBD001` e `TBD002`) e quando você abre um PR com a `main` vermelha
(`TBD003`). Trabalho maior entra aos poucos, atrás de uma
[feature flag](https://ever-sandbox.github.io/hermes-docs/guias/feature-flags/).

```mermaid
flowchart LR
    A["git switch -c<br/>feat/cupom"] --> B["commits"]
    B --> C["PR com título<br/>feat(loja-api): cupom"]
    C --> D{"Hermes CI"}
    D -->|vermelho| B
    D -->|verde| E["revisão de<br/>um colega"]
    E --> F["merge<br/>(squash)"]
```

## 1. Crie a branch

Use `<tipo>/<descricao-curta>`, em minúsculas, com hífens:

```bash
git switch main && git pull
git switch -c feat/cupom-desconto
```

!!! warning "Não use o prefixo `hermes/`"
    Branches `hermes/...` são do robô. Ele fecha e apaga branches com esse prefixo.

## 2. Escreva o título do PR no padrão

O merge é sempre **squash**: o título do PR vira a mensagem do commit na `main`. E é dessa mensagem
que sai a **versão** do serviço. Por isso o título é cobrado (`CMT001`).

```text
<tipo>(<ID do target>): <o que mudou>
```

| Tipo | Quando | Versão (de 1.4.0) |
|---|---|---|
| `feat` | Algo novo para quem usa | `1.5.0` |
| `fix` | Correção de defeito | `1.4.1` |
| `feat!` ou `fix!` | Quebra quem usa (campo removido, rota mudou) | `2.0.0` |
| `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `style`, `revert` | O resto | `1.4.1`, se mudou arquivo do serviço |
| `docs` | Só a documentação do serviço (`docs/`, `mkdocs.yml`) | não muda |

Exemplos:

```text
✅ feat(loja-api): desconto por cupom
✅ fix(catalogo-importador): ignora linhas vazias
✅ feat(loja-api,web-portal): desconto no carrinho
❌ Ajustes no cupom                 # sem tipo: CMT001
❌ feat(backend): cupom             # backend não é um target
```

Esqueceu? Edite o título no GitHub. O check roda de novo sozinho.

## 3. Leia o comentário do Hermes

Em todo PR, o Hermes deixa **um comentário** e o check **`Hermes CI`**. O comentário diz:

- quais targets ele testou e por quê;
- o resultado de cada [gate](gates.md);
- os problemas, cada um com um código (`TST001`, `CMT001`...) e o que fazer.

Cada gate também aparece como um check próprio na lista do PR (`hermes / Segredos`, por exemplo),
com o log inteiro dele. Veja [Hermes CI vermelho](ci-vermelho.md#onde-olhar).

O `Hermes CI` é o **único check obrigatório**. Sem ele verde, o merge não acontece, nem para admin.

## 4. Peça a revisão e faça o merge

Um colega revisa e aprova. O autor nunca aprova o próprio PR. Com aprovação e `Hermes CI` verde,
faça o merge.

Depois do merge você não faz mais nada: o Hermes constrói a imagem e leva até `dev`. Para saber
onde a mudança está, olhe o comentário **Caminho até produção** que o Hermes deixa no seu PR:

```text
código ✅ → dev ✅ → homolog ⏳ → candidata ○ → prod ○
Próximo passo: merge manual do PR #212 (qualquer pessoa com acesso de escrita).
```

O caminho até produção está em [Do merge à produção](ate-producao.md#onde-esta-a-minha-mudanca).

## Antes de abrir o PR

Com o CLI instalado, você vê na sua máquina o que o Hermes vai testar:

```bash
uv tool install git+https://github.com/acme/hermes-engine@hermes/v0.43.1
hermes plan --base origin/main --why    # quais targets entram e por quê
hermes doctor                           # confere o repositório
```

E roda o mesmo teste que o CI roda (veja os comandos por stack em [O que é construído](build.md)).
