# Configurar o Hermes em uma org

## Quando usar

- A plataforma vai sair de uma org de teste para a org oficial da empresa.
- Uma org vai ser incorporada por outra, e os repositórios com o Hermes vão junto.

Os exemplos levam tudo de `acme-sandbox` para `acme`. Troque pelos seus nomes.

## O que você precisa

- [ ] Ser **owner** da org nova e ler a org antiga.
- [ ] `gh` autenticado (escopos `admin:org`, `repo` e `workflow`), `git` e `uv`.
- [ ] O repositório `.github` da org antiga clonado: os dois scripts moram nele, em `scripts/`.
- [ ] As decisões abaixo tomadas.

## Decida antes

| Pergunta | Por que importa |
|---|---|
| Qual o **plano** da org nova? | No GitHub Free, repositório privado ou interno não tem rulesets, fila de merge, environments nem secret scanning: nada obriga o `Hermes CI`. Com Free, os repositórios precisam ser públicos |
| Os **IDs dos targets** são únicos na org? | A imagem é `<registry>/<ID>` para a org inteira. Dois repositórios com um target `loja-api` disputam o mesmo pacote, e o segundo leva 403 no push. Renomeie um deles ou dê a ele um [registry próprio](../referencia/hermes-org-yml.md#registry-por-repositorio) |
| Quais **repositórios** vão? | Os da plataforma (`hermes-engine`, `.github`, `hermes-portal`, `hermes-docs`, `hermes-politicas`) e os produtos reais. Repositórios de teste e demonstração podem ficar |
| Quem **aprova** e quem é **admin**? | Na org de teste costumam ser logins pessoais; na oficial, times. Times como aprovadores exigem o App Leitura |
| Que **registry** o cluster alcança? | O GHCR da org nova ou um registry interno. Os pacotes do GHCR **não** mudam de org: cada repositório publica de novo no primeiro push da `main` |

## Passo a passo

Os dois scripts só **simulam** por padrão: mostram o que fariam e as pendências. Acrescente
`--apply` para executar. Rodar de novo é seguro: o que já está feito aparece como `ok`.

```mermaid
flowchart LR
    A["1. bootstrap<br/>prepara a org"] --> B["2. migrar-repos<br/>copia os repositórios"]
    B --> C["3. Apps e<br/>hermes setup org"]
    C --> D["4. migrar-repos<br/>--trocar-refs"]
    D --> E["5. Merge dos PRs<br/>e primeiro ciclo"]
```

1. **Prepare a org nova**: times, variables da org, acesso aos workflows do engine e a lista de
   secrets que faltam.

    ```bash
    scripts/bootstrap-enterprise.sh --org acme --from acme-sandbox
    scripts/bootstrap-enterprise.sh --org acme --from acme-sandbox --apply
    ```

2. **Leve os repositórios.** O script cria cada um vazio na org nova, desliga o Actions durante a
   cópia, copia branches e tags (sem *force*), confere as tags e recria as Releases. Sem `--repo`,
   leva os repositórios da plataforma; repita `--repo` para escolher.

    ```bash
    scripts/migrar-repos.sh --org acme --from acme-sandbox --repo loja --repo pagamentos
    scripts/migrar-repos.sh --org acme --from acme-sandbox --repo loja --repo pagamentos --apply
    ```

    Antes de copiar, ele confere e lista como pendência:

    - repositório não público numa org Free;
    - o mesmo ID de target em dois repositórios, ou um pacote com esse nome já de outro
      repositório na org nova;
    - `overlays/prod` sem digest (repositórios criados pelo `hermes novo` até a v0.43.1). Apague
      o overlay: a primeira promoção para produção o cria de novo, já com o digest;
    - variables e secrets do próprio repositório, que não vão com a cópia. Recrie à mão; os
      valores de secret nunca são lidos.

3. **Crie os GitHub Apps e aplique a governança** ([Criar os GitHub Apps](../guias/configurar-apps.md)),
   com o `hermes-org.yml` da org nova:

    ```bash
    hermes setup org acme --config hermes-org.yml            # simulação
    hermes setup org acme --config hermes-org.yml --apply
    ```

4. **Troque as referências à org antiga.** Com o ruleset no lugar, o script abre em cada
   repositório o PR `chore: referências da org acme`: callers (`uses:`), `engine.repo`, registry,
   `CODEOWNERS`, aprovadores no formato `org*time` e o endereço do site. `CHANGELOG.md` e ADRs ficam
   como estão (são histórico). O que sobrar citando a org antiga aparece como pendência, para
   revisar no próprio PR.

    ```bash
    scripts/migrar-repos.sh --org acme --from acme-sandbox --repo loja --trocar-refs --apply
    ```

5. **Faça o merge dos PRs** pela fila (`gh pr merge N`, sem `--squash`: com fila de merge, o `gh`
   recusa escolher a estratégia, e nunca `--delete-branch`). Publique de novo a imagem base das
   migrações (`gh workflow run hermes-liquibase.yml -R acme/hermes-engine --ref <tag>`) e aponte o
   Argo CD para os repositórios e o registry novos.

## Como saber que deu certo

- [ ] `scripts/migrar-repos.sh ... ` sem `--apply` mostra só `ok` e "nada pendente".
- [ ] `hermes doctor` verde num clone de cada repositório da org nova.
- [ ] Um PR pequeno passa no `Hermes CI` e entra pela fila; o push na `main` publica as imagens em
      `<registry da org nova>/<ID>` e abre a promoção de dev.
- [ ] A org antiga continua de pé até o primeiro ciclo completo na nova: ela é o caminho de volta.
      Só depois marque os repositórios dela como somente leitura.
