# Do merge à produção

Depois do merge, o código segue sozinho até `dev`. A partir daí, cada passo é um **pull request**
que o Hermes abre. Quem aprova cada passo são pessoas, e nunca o autor da mudança.

```mermaid
sequenceDiagram
    participant V as Você
    participant H as Hermes
    participant Q as QA
    participant A as Aprovador
    V->>H: merge na main
    H->>H: constrói a imagem
    H->>H: PR "promover dev" (auto-merge)
    H->>Q: PR "promover homolog"
    Q->>H: aprova e faz o merge
    H->>Q: PR "candidata N para prod"
    Q->>H: aceita (teste de aceite)
    H->>A: PR "promover prod com a candidata N"
    A->>H: aprova e faz o merge
    H->>H: tag, Release e avisos
```

| Ambiente | Quem decide | O que você vê |
|---|---|---|
| `dev` | ninguém: entra sozinho, por auto-merge | o PR `hermes: promover dev`. Se a org exige revisão em todo PR, ele espera um aprovador |
| `homolog` | QA ou o time | o PR `hermes: promover homolog` |
| candidata | QA aceita o pacote para produção | o PR `hermes: candidata N para prod` |
| `prod` | um aprovador que **não** participou da mudança | o PR `hermes: promover prod com a candidata N` |

Cada ambiente pode rodar um **smoke** depois da promoção: uma chamada HTTP de saúde no serviço
(`/health`, por exemplo). Ele é declarado no `hermes.yml`, em `alvos.smoke`.

## A versão do seu serviço

Cada target tem a **própria versão**, que sai dos títulos dos PRs que mexeram nele desde a última
versão liberada:

```mermaid
flowchart LR
    A["loja-api 1.4.0<br/>em produção"] --> B["fix(loja-api): ..."]
    B --> C["feat(loja-api): ..."]
    C --> D["próxima versão<br/>1.5.0"]
```

O maior pedido ganha: um `feat` e um `fix` dão `1.5.0`. Quando a versão chega a produção, o Hermes
cria:

- a tag Git `loja-api/v1.5.0`;
- a etiqueta `v1.5.0` na imagem;
- o **GitHub Release** `loja-api v1.5.0`, com as notas tiradas dos títulos dos PRs.

### E se só entrou `chore:`?

Mudou arquivo do serviço, então a versão sobe pelo menos PATCH: um `chore(loja-api): ...` depois
da `1.4.0` gera a `1.4.1`. Uma versão é um conteúdo só.

E se a imagem foi só **reconstruída**, sem mudar nenhum arquivo (imagem base nova, por exemplo)?
Então a versão continua a mesma, sem tag nem Release novos. O PR de produção diz isso numa linha.

### O aviso `REL003`

Às vezes a versão que a candidata leva já foi liberada com **outro conteúdo** (por exemplo, dois
PRs `fix:` calcularam a mesma versão). A candidata e o PR de produção mostram o aviso **`REL003`**,
que não bloqueia. Na liberação, o serviço recebe a **próxima versão livre**, com tag e Release
próprios.

## Quando algo dá errado em produção

| Situação | O que fazer |
|---|---|
| A versão nova quebrou | Peça um **rollback**: o Hermes abre um PR que volta para a imagem anterior. Veja [Fazer rollback](https://ever-sandbox.github.io/hermes-docs/guias/rollback/) |
| Precisa corrigir produção já, sem esperar o ciclo | **Hotfix**: um PR de correção que vai direto para produção, com aprovação. Veja [Corrigir produção com hotfix](https://ever-sandbox.github.io/hermes-docs/guias/hotfix/) |

Os detalhes de cada etapa estão em
[O ciclo do Hermes](https://ever-sandbox.github.io/hermes-docs/comece-aqui/o-ciclo/).
