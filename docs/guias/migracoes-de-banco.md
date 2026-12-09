# Migrações de banco (Liquibase)

Desde a v0.42.0, a migração do banco anda **junto com a aplicação**: o Hermes empacota as
migrações de cada target numa imagem própria, promove essa imagem pelos mesmos PRs da aplicação, e
o Argo CD roda a migração **antes** de a aplicação nova subir. Se a migração falhar, nada muda: a
versão antiga continua no ar. Decisão completa na
[ADR 0037](../explicacao/adrs.md).

## Quando usar este guia

- O seu target tem (ou vai ter) migrações do Liquibase.
- O comentário do Hermes no PR mostrou um aviso `DB001` a `DB007`.
- Você quer entender o que acontece com o banco numa promoção ou num rollback.

## O que você precisa antes

- [ ] As migrações na pasta `infra/database/liquibase/<target>/`, com o changelog mestre
      `changelog-master.xml` (ou outro, em [`banco.alvos.<id>.changelog`](../referencia/hermes-yml.md#banco)).
- [ ] `banco.imagem_base` definido no `hermes-org.yml` da org ou no seu `hermes.yml`. Sem ele, o
      PR avisa com [`DB006`](../referencia/regras.md#db006) e só a aplicação é promovida.
- [ ] No cluster, o Secret `<target>-banco` com `url`, `usuario` e `senha` do **usuário de
      migração**. Quem cria é a plataforma ou o time de banco, nunca no git.

## Como funciona

```mermaid
flowchart LR
    PR["PR com changeSet novo"] --> CHK["Hermes CI confere<br/>DB001 a DB005"]
    CHK --> MAIN["Merge na main"]
    MAIN --> IMG["Duas imagens:<br/>aplicação + target-banco"]
    IMG --> OV["PR de promoção leva<br/>os dois digests"]
    OV --> PRE["Argo CD: Job PreSync<br/>roda a migração"]
    PRE -- "deu certo" --> APP["A aplicação nova sobe"]
    PRE -- "falhou" --> OLD["A sincronização para:<br/>a versão antiga continua no ar"]
    APP --> POS["Job PostSync:<br/>changeSets com label pos"]
```

1. **No PR**, o job Política lê os changelogs que você mudou e avisa (⚠) quando algo é perigoso:
   changeSet antigo alterado, sem rollback, destrutivo, fora da pasta ou ilegível. Começa só
   avisando; a org pode passar a bloquear.
2. **No merge**, o build gera duas imagens: a da aplicação e a `<registry>/<repositório>/<target>-banco`, com
   as migrações e a versão do target dentro. Mudar só a migração já é versão nova do target.
3. **Na promoção**, o overlay de cada ambiente leva os dois digests. dev, homolog e produção rodam
   exatamente o mesmo SQL.
4. **No cluster**, o Argo CD roda o Job `<target>-banco` antes de trocar a aplicação. Se falhar, a
   sincronização para ali: a aplicação nova não sobe e a antiga segue atendendo.
5. **Depois**, um segundo Job (`<target>-banco-pos`) roda os changeSets com o label `pos`, quando
   a aplicação nova já está no ar.

## Passo a passo: uma migração segura

1. Escreva um **changeSet novo** num arquivo da pasta do target. Nunca edite um que já rodou em
   algum banco ([`DB001`](../referencia/regras.md#db001)).
2. Escreva o **rollback** dele, se o Liquibase não sabe desfazer sozinho
   ([`DB002`](../referencia/regras.md#db002)).
3. Vai apagar ou trocar algo (coluna, tabela, tipo)? Faça em **duas versões**
   ([`DB003`](../referencia/regras.md#db003)):

    ```mermaid
    timeline
        title Expandir e contrair: renomear a coluna nome para nome_completo
        Versão N : changeSet cria nome_completo e copia os dados : a aplicação passa a usar nome_completo
        Versão N+1 : changeSet com labels="pos" apaga a coluna nome
    ```

    A migração roda **antes** da aplicação nova. Se a versão N já apagasse `nome`, a aplicação
    antiga, ainda no ar, quebraria.

4. Abra o PR e leia o comentário do Hermes. Cada aviso `DB` tem um link para
   [Regras: Banco de dados](../referencia/regras.md#banco-de-dados), com o que fazer.
5. Depois do merge, siga a promoção como sempre. No Argo CD, o Job `<target>-banco` aparece antes
   da aplicação.

## O modo do Job

| `banco.modo` | O que o Job faz |
|---|---|
| `plano` (padrão) | Só mostra no log o SQL que rodaria. Não muda o banco. Use para adotar: o log precisa listar **só os changeSets novos** |
| `aplicar` | Roda a migração de verdade antes da aplicação |
| `desligado` | Nenhum Job e nenhuma imagem de migração |

## Como saber que deu certo

- O comentário do PR não tem aviso `DB`, ou cada aviso foi resolvido ou justificado.
- O PR de promoção mostra **duas** imagens no overlay: a da aplicação e a `<target>-banco`.
- No Argo CD, o Job `<target>-banco` terminou e o log termina com
  `hermes-banco: OK: N changeSet(s) aplicado(s)`.

## Rollback e banco

O [rollback](rollback.md) volta os dois digests (aplicação e migração), mas **o banco não
volta**: a migração antiga roda num banco que já tem tudo dela, e o Liquibase não faz nada. Por
isso a versão N precisa funcionar com o banco da N+1 (expandir e contrair). Desfazer o banco de
verdade é `liquibase rollback-to-tag <versão>`, num PR de [hotfix](hotfix.md).

## O marcador da migração

O Argo CD só sincroniza (e só roda os Jobs de migração) quando um recurso que ele **acompanha**
muda. Os Jobs de migração são *hooks*, e o Argo CD não os compara. Por isso o componente
`liquibase` traz um terceiro recurso, o **marcador** `<target>-banco-versao`: um `PodTemplate`
parado, que nenhum controlador usa, com o mesmo digest da imagem de migração.

```mermaid
flowchart LR
    P["Promoção troca só o digest<br/>de target-banco"] --> M["O marcador muda junto"]
    M --> O["Application fica OutOfSync"]
    O --> S["A sincronização roda<br/>o Job da migração"]
    S --> A["A aplicação não reinicia<br/>(ela não mudou)"]
```

Sem o marcador, dois casos ficariam parados: a promoção que só troca a migração (a aplicação
igual, como num revert com a imagem do cache) e o PR que inclui o componente num overlay. A
Application ficaria `Synced` e a migração não rodaria.

**Sua cópia do componente é antiga?** O marcador chegou na v0.43.0. Se a pasta
`infra/kubernetes/components/liquibase/` do seu repositório não tem o arquivo `versao.yaml`, o
Hermes avisa com [`DB007`](../referencia/regras.md#db007) quando o render de produção muda. Copie
de novo a pasta `components/liquibase/` do engine, na versão do seu `engine.ref`. Repositório
criado pelo [`hermes novo`](criar-repositorio.md) já nasce com o marcador.

## Problemas comuns

| O que aparece | O que fazer |
|---|---|
| `DB001` a `DB007` no comentário do PR | Veja a regra em [Regras: Banco de dados](../referencia/regras.md#banco-de-dados). Para justificar um aviso, há waivers `changeset-alterado`, `sem-rollback`, `destrutivo` e `fora-da-pasta` ([Pedir um waiver](waivers.md)) |
| `BLD001` com `403 Forbidden` no build da imagem de migração | O repositório não consegue baixar a `hermes-liquibase`. A plataforma torna o pacote público ou dá leitura ao repositório (*Package settings → Manage Actions access*) |
| `CFG011` no overlay de produção | O overlay de produção inclui o componente `liquibase` antes de a promoção trazer o digest da imagem de migração. Inclua o componente depois da primeira promoção com banco |
| O Job falhou com `hermes-banco: FALHOU no changeSet ...` | A versão antiga continua no ar. Leia o motivo na linha seguinte do log, corrija com um changeSet novo e abra um PR |
| O pod do Job não sobe (`CreateContainerConfigError`) | Falta o Secret `<target>-banco` no namespace. Peça à plataforma |
| `DB007` no PR que mexe em produção | A sua cópia do componente `liquibase` é antiga, sem o marcador. Veja [O marcador da migração](#o-marcador-da-migracao) |
| A promoção entrou, a Application está `Synced` e a migração não rodou | Mesmo caso do `DB007`: atualize o componente. Até lá, sincronize a Application à mão no Argo CD |
| O Job falho roda de novo a cada merge na `main` | Com a Application `OutOfSync`, cada commit novo é uma revisão nova, e o Argo CD tenta de novo (até o prazo do Job, 15 min, a cada vez). A versão antiga segue no ar. Corrija para a frente ou reverta logo o changeSet; não pause a Application, senão a correção também não entra |
| `DB006` no PR que **liga** o banco (acrescenta `banco.imagem_base`) | Esperado: no PR, o Hermes lê o `hermes.yml` da `main`, que ainda não tem o bloco. A imagem de migração é construída no merge |

A referência técnica completa (wrapper, variáveis, componente Kustomize, Oracle e SQL Server) está
em `docs/referencia/banco.md`
do engine.
