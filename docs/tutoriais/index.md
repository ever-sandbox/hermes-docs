# Tutoriais

Tutoriais ensinam **fazendo**. Você segue os passos na ordem, num ambiente de teste, e no fim terá
visto o ciclo inteiro funcionar com os próprios olhos. Não precisa saber DevOps: cada passo diz o
que digitar e o que você deve ver (os checkpoints ✅).

| Tutorial | Para quem | O que você vai fazer | Tempo |
|---|---|---|---|
| [Seu primeiro PR](primeiro-pr.md) | Quem desenvolve | Abrir um PR, ver o `Hermes CI` vermelho, ler o motivo, corrigir e fazer o merge | ~15 min |
| [Do zero à produção](do-zero-ao-prod.md) | Administradores (precisa ser dono da org) | Preparar a org, adotar um repositório e levar uma mudança do PR até a liberação em produção, terminando com um rollback | 45 min a 1 hora com a org pronta; some uns 30 min para preparar a org |

Quem desenvolve começa pelo **Seu primeiro PR**. O **Do zero à produção** prepara a org e leva uma
mudança por todo o caminho até produção:

```mermaid
flowchart LR
    A["Preparar a org"] --> B["Adotar o repositório"]
    B --> C["PR e build"]
    C --> D["dev e homolog"]
    D --> E["Candidata e aceite"]
    E --> F["Produção e liberação"]
    F --> G["Rollback"]
```

Antes de começar, se quiser entender o "porquê" de cada etapa, leia
[o ciclo do Hermes](../comece-aqui/o-ciclo.md). Depois do tutorial, os [guias](../guias/index.md)
cobrem as tarefas do dia a dia.
