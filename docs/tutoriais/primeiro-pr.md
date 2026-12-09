# Seu primeiro PR

Neste tutorial você abre um PR num repositório que já usa o Hermes, vê o `Hermes CI` ficar
**vermelho** de propósito, lê o motivo, corrige e vê o check ficar **verde**. No fim, você sabe o
ciclo que vai repetir em todo PR: abrir, ler o Hermes, corrigir, fazer o merge.

**Tempo:** cerca de 15 minutos, mais o tempo do CI. **Para quem:** quem desenvolve. Não precisa
ser dono da org nem instalar nada além do `git`.

!!! note "O que você precisa"
    - Acesso de escrita a um repositório que **já usa o Hermes**: na raiz existem o `hermes.yml`
      e o `.github/workflows/hermes.yml`. Se não existem, peça à plataforma ou siga
      [Adotar um repositório](../guias/adotar-repositorio.md).
    - `git` instalado e configurado.

O exemplo usa o repositório `acme/loja` e o target `loja-api`. Troque pelos seus nomes.

```mermaid
flowchart LR
    A["1. Branch"] --> B["2. Mudança"]
    B --> C["3. PR com título errado"]
    C --> D["4. Hermes CI vermelho<br/>CMT001"]
    D --> E["5. Corrija o título"]
    E --> F["6. Hermes CI verde"]
    F --> G["7. Merge"]
```

## 1. Crie uma branch

```bash
git clone https://github.com/acme/loja.git
cd loja
git switch -c docs/meu-primeiro-pr
```

✅ **Checkpoint:** `git branch --show-current` mostra `docs/meu-primeiro-pr`.

## 2. Faça uma mudança pequena

Uma mudança só de documentação é o jeito mais seguro de treinar:

```bash
echo "" >> README.md
echo "Meu primeiro PR com o Hermes." >> README.md
git add README.md
git commit -m "docs: meu primeiro PR"
git push -u origin docs/meu-primeiro-pr
```

## 3. Abra o PR com um título fora do padrão

No GitHub, abra o PR da sua branch para a `main` e, **de propósito**, use o título
`Ajustes no README`.

O Hermes exige que o título do PR siga o padrão Conventional Commits
(`<tipo>(<escopo>): descrição`), porque é dele que sai a versão de cada target. Este título não
segue.

## 4. Leia o vermelho

Espere alguns minutos.

✅ **Checkpoint:** na lista de checks do PR, o `Hermes CI` está vermelho (❌), com a descrição
`1 gate falhou: Política (CMT001)`. O Hermes deixou um comentário no PR com
**⛔ Bloqueios**.

No comentário, o bloqueio diz:

- a **regra**: `CMT001` · título fora do padrão. Com o endereço da documentação configurado pela
  org, ela é um link para a [seção da regra](../referencia/regras.md#cmt001);
- **O que aconteceu**: o título não segue o padrão;
- **Como corrigir**: o título certo, com um exemplo.

Este é o caminho de todo vermelho: **onde clicar** (o comentário ou o job com ❌), **que tipo de
vermelho é** (aqui, do seu PR) e **qual regra** explica. O guia
[Hermes CI vermelho](../guias/diagnosticar-hermes-ci.md) cobre todos os casos.

## 5. Corrija o título

Edite o título do PR no GitHub para `docs: meu primeiro PR`. Não precisa de push: o Hermes roda
de novo quando o PR é editado.

✅ **Checkpoint:** o `Hermes CI` fica verde (✅) e o comentário do Hermes, atualizado no mesmo
lugar, mostra **✅ CI aprovado**.

## 6. Faça o merge

Se o seu time pede revisão, peça a aprovação de alguém do time. Depois, clique em
**Squash and merge** (ou entre na fila de merge, se o repositório usa).

✅ **Checkpoint:** o PR aparece como **Merged**. A sua mudança está na `main`.

## Pronto

Você viu o ciclo de todo PR: abrir, ler o Hermes, corrigir na mesma branch (ou no título) e fazer
o merge. Próximos passos:

- [Seu primeiro dia](../comece-aqui/primeiro-dia.md): uma mudança de código acompanhada até o
  ambiente `dev`.
- [Hermes CI vermelho](../guias/diagnosticar-hermes-ci.md): os outros tipos de vermelho
  (testes, segurança, infraestrutura, espera por aprovação).
- [O ciclo do Hermes](../comece-aqui/o-ciclo.md): o caminho até produção inteiro.
