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
| Quais **repositórios** vão? | Os da plataforma (`hermes-engine`, `.github`, `hermes-portal`, `hermes-docs`, `hermes-politicas`) e os produtos. `--todos` leva todos os não arquivados; `--repo` escolhe |
| Quem **aprova** e quem é **admin**? | Na org de teste costumam ser logins pessoais; na oficial, times. Times como aprovadores exigem o App Leitura |
| A org nova **já está em uso**? | Ela quase sempre já tem o `.github` (perfil, templates, `CODEOWNERS`) e pode ter repositórios com o mesmo nome dos nossos. Os scripts e o `hermes setup org` (v0.46.0+) não sobrescrevem nada disso (veja [Org nova que já está em uso](#org-nova-que-ja-esta-em-uso)), mas o setup org propõe arquivos e ajusta proteções: combine com os donos antes |
| Que **registry** o cluster alcança? | O GHCR da org nova ou um registry interno. Os pacotes do GHCR **não** mudam de org: cada repositório publica de novo no primeiro push da `main`, em `<registry>/<repositório>/<ID>` (um pacote por imagem; o cluster precisa ler cada um). IDs de target só precisam ser únicos no repositório ([Registry por repositório](../referencia/hermes-org-yml.md#registry-por-repositorio)) |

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

    O que já existe com o mesmo nome aparece como `existe (igual)` ou
    `existe (diferente: manter)` e não é trocado (só com `--sobrescrever`; times nunca).

2. **Leve os repositórios.** O script cria cada um vazio na org nova, desliga o Actions durante a
   cópia, copia branches e tags (sem *force*), confere as tags e recria as Releases. Com
   `--todos`, leva todos os repositórios não arquivados da org antiga, plataforma e produtos
   (ele mostra qual é qual e copia a plataforma primeiro); sem `--todos`, só a plataforma, e
   `--repo` escolhe. Com `--copiar-imagens`, copia também as imagens que estão implantadas
   (os digests dos overlays, aplicação e `-banco`) para `<registry novo>/<repositório>/<ID>`,
   com o **mesmo digest**: o cluster novo roda o que já rodava, sem build. As assinaturas não vão
   (são da org antiga); a próxima promoção usa um build novo, assinado na org nova.

    ```bash
    scripts/migrar-repos.sh --org acme --from acme-sandbox --todos --copiar-imagens
    scripts/migrar-repos.sh --org acme --from acme-sandbox --todos --copiar-imagens --apply
    ```

    **Congele a org antiga** entre a cópia e o merge dos PRs do passo 4: sem merge, promoção nem
    bump lá. O que entrar depois da cópia não vai.

    Na simulação, cada repositório aparece com a situação na org nova: `ausente` (cria e copia),
    `vazio` (copia), `copia-nossa` (cópia anterior: completa) ou `existente` (já tem trabalho de
    outra pessoa: só abre um PR, veja abaixo).

    Antes de copiar, ele confere e lista como pendência:

    - PRs abertos (os de promoção e candidata do Hermes: faça o merge ou feche antes; PRs não
      vão com a cópia), issues com etiqueta `hermes*`, environments com regras ou secrets
      próprios, histórico de deployments (as métricas DORA recomeçam), alertas de segurança,
      webhooks, deploy keys e GitHub Pages;
    - a versão do engine de cada repositório: antes da v0.43.4 ela quebra com engine privado, e
      antes da v0.44.0 a imagem tem o nome antigo (o passo 4 resolve as duas);
    - repositório não público numa org Free;
    - `overlays/prod` sem digest (repositórios criados pelo `hermes novo` até a v0.43.1). Apague
      o overlay: a primeira promoção para produção o cria de novo, já com o digest;
    - variables e secrets do próprio repositório, que não vão com a cópia. Recrie à mão; os
      valores de secret nunca são lidos. A variable `HERMES_REGISTRY` de repositório não precisa
      ser recriada: desde a v0.44.0 a imagem já leva o nome do repositório.

3. **Crie os GitHub Apps e aplique a governança** ([Criar os GitHub Apps](../guias/configurar-apps.md)),
   com o `hermes-org.yml` da org nova:

    ```bash
    hermes setup org acme --config hermes-org.yml            # simulação
    hermes setup org acme --config hermes-org.yml --apply
    ```

4. **Troque as referências à org antiga.** Com o ruleset no lugar, o script abre em cada
   repositório o PR `chore: referências da org acme`: callers (`uses:`), `engine.repo`, registry,
   `CODEOWNERS`, aprovadores no formato `org*time` e o endereço do site. Ele também fixa a versão
   do engine (`--engine-ref`, padrão: a tag mais nova) em todos os callers e no `engine.ref`, e
   aponta os overlays para o registry novo com o mesmo digest: o `name` fica e a imagem nova vai
   em `newName`, como a promoção do Hermes faz. `CHANGELOG.md`, ADRs e candidatas ficam como
   estão (são histórico). O que sobrar citando a org antiga aparece como pendência, para revisar
   no próprio PR.

    ```bash
    scripts/migrar-repos.sh --org acme --from acme-sandbox --todos --trocar-refs --apply
    ```

5. **Faça o merge dos PRs** pela fila (`gh pr merge N`, sem `--squash`: com fila de merge, o `gh`
   recusa escolher a estratégia, e nunca `--delete-branch`). Publique de novo a imagem base das
   migrações (`gh workflow run hermes-liquibase.yml -R acme/hermes-engine --ref <tag>`) e aponte o
   Argo CD para os repositórios e o registry novos.

## Org nova que já está em uso

Repositório `existente` (o `.github` da org, por exemplo) nunca recebe push de branches ou tags,
troca de branch padrão, de Actions ou de configuração, nem Releases. O script abre nele **um PR**
(`hermes/adocao`) só com os arquivos do Hermes que ainda não existem lá, já com as referências da
org nova. Arquivo que existe com outro conteúdo (`CODEOWNERS`, `README`, um workflow com o mesmo
nome) não é tocado: aparece no PR como conflito, para unir à mão com os donos.

O `hermes setup org` (engine v0.46.0 ou mais novo) também não apaga nem sobrescreve o que não
criou:

- **Arquivos do `.github`:** sempre por PR (`hermes/governanca`), nunca direto na branch padrão.
  Arquivo no mesmo caminho que o Hermes não gerou (workflow sem `# Gerado por hermes setup org` na
  primeira linha, `hermes-org.yml` inválido) fica como está e aparece como `pendente`, "mescle à
  mão". A branch do PR nunca é forçada: se o PR aberto tem commit de outra pessoa, o Hermes abre
  outro em `hermes/governanca-<sha7>`.
- **Ruleset `hermes-org`:** opcional. Se a org já protege o `.github`, use
  `governanca.ruleset_org: false`. Ruleset de outro nome nunca é tocado.
- **Environments `hermes-governanca` e `hermes-entrega`:** revisores e espera que já existam
  ficam, com um aviso (eles travam a automação; um admin precisa tirá-los). Só sai regra de branch
  que o Hermes cria (branch padrão, `release/*`, `release/*/*`); as outras ficam e viram
  `pendente`.
- **Antes → depois:** a simulação (sem `--apply`) mostra cada escrita com o valor antigo e o novo
  (variables, opções de merge, environments, rulesets, `+N -M linhas` nos arquivos). O mesmo vai
  para o resumo do job `hermes-governanca`.

Antes do `hermes setup org --apply`:

- [ ] Faça o merge do PR de adoção do `.github` e leia a simulação: os `pendente` dizem o que
      unir à mão com os donos.
- [ ] Deixe o `.github` e os outros repositórios `existente` **fora** de
      `governanca.repositorios`: lá o setup org deixa o repositório só com squash e exige o
      `Hermes CI` para o merge.
- [ ] Combine com os donos do `.github` o ruleset `hermes-org` (PR obrigatório na branch padrão)
      ou desligue-o com `governanca.ruleset_org: false`.
- [ ] Variables da org `HERMES_*` com outro valor: o bootstrap mantém; o setup org converge para
      a do `hermes-org.yml` (mostrando antes → depois). Decida antes qual vale.

O roteiro completo, com tudo o que o setup org muda, fica no `.github`:
`docs/migracao-enterprise.md`, seção *Org de destino que já tem repositórios*.

## Como saber que deu certo

- [ ] `scripts/migrar-repos.sh ... ` sem `--apply` mostra só `ok` e "nada pendente".
- [ ] `hermes doctor` verde num clone de cada repositório da org nova.
- [ ] Um PR pequeno passa no `Hermes CI` e entra pela fila; o push na `main` publica as imagens em
      `<registry da org nova>/<repositório>/<ID>` e abre a promoção de dev.
- [ ] A org antiga continua de pé até o primeiro ciclo completo na nova: ela é o caminho de volta.
      Só depois marque os repositórios dela como somente leitura.
