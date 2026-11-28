# Adotar um repositório

Este guia coloca um repositório que já existe sob o Hermes. A org já precisa estar preparada com
`hermes setup org` (veja o [tutorial](../tutoriais/do-zero-ao-prod.md#2-prepare-a-org-com-hermes-setup-org)).

## Antes de começar

- O repositório tem pelo menos um target que o Hermes reconhece (`.sln`/`.csproj`, `pom.xml`,
  `build.gradle(.kts)` ou `angular.json`) e, para entregar, um `Dockerfile` no target.
- Num monorepo, os targets seguem o padrão de pastas: `apps/<categoria>/<target>/`,
  `apps/<categoria>/<bc>/<sub>/` ou `shared/libraries/<lib>/`. Fora do padrão o Hermes ainda
  funciona, mas o ID vira o caminho com `-` e o `doctor` avisa.
- Você tem o CLI instalado na versão da org (`hermes --version`).

## Passos

1. **Inclua o repositório na governança.** Adicione o nome em `governanca.repositorios` do
   `hermes-org.yml` e aplique:

    ```bash
    hermes setup org acme --config hermes-org.yml --apply
    ```

2. **Gere os arquivos** numa branch:

    ```bash
    git switch -c chore/adotar-hermes
    hermes init --org hermes-org.yml --nivel bronze --modo observe
    ```

    Para começar sem bloquear ninguém, use `--modo observe`: os gates rodam e informam, mas só
    `compliance` e `secrets` bloqueiam. O `init` nunca sobrescreve arquivos que já existem.

3. **Revise o `hermes.yml`.** Ajuste a cadeia de ambientes, os `aprovadores` e o `aceite` de
   produção e o smoke de cada target (`alvos.smoke`). Veja a
   [referência](../referencia/hermes-yml.md).

4. **Confira localmente:**

    ```bash
    hermes validate
    hermes doctor
    hermes plan --base origin/main --why
    ```

5. **Remova o CI antigo** que faria o mesmo trabalho, para não ter dois pipelines. O caller
   `.github/workflows/hermes.yml` não deve ganhar lógica: cada `run:` é uma chamada ao engine.

6. **Abra o PR** com um título Conventional Commits (`chore: adota o Hermes`). O achado
   `GOV001` (info) diz que, por ser a adoção, vale o `hermes.yml` do próprio PR. Faça o merge com
   o `Hermes CI` verde.

7. **Rode o setup de novo** para criar o ruleset e os environments, que dependem do
   `hermes.yml` já estar na `main`:

    ```bash
    hermes setup org acme --config hermes-org.yml --apply
    ```

## Depois da adoção

- Mudanças no `hermes.yml` e nos waivers valem só depois do merge, porque o Hermes lê a
  governança da branch base.
- Suba o modo para `block` quando os gates estiverem limpos. Baixar nível ou modo num PR gera
  `GOV009` e é bloqueado.
- Se o repositório já tem imagens publicadas fora do Hermes, saiba que em `silver` e `gold` só
  digests assinados pelo workflow do engine passam na promoção (`SIG002`). Promova a partir de
  um build novo.
