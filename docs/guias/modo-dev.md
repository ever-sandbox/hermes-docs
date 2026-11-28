# Modo desenvolvimento

O modo desenvolvimento serve para **validar a plataforma com uma única pessoa**. A regra de
produção exige a aprovação de alguém que não é o autor, e o GitHub não deixa o autor aprovar o
próprio PR. Sem o modo, uma pessoa sozinha nunca chega a produção.

!!! danger "Temporário e visível"
    O modo vale para a org inteira, tem prazo de no máximo 90 dias e aparece em toda execução
    como o aviso `DEV001`. Remova-o antes de qualquer uso real.

## Ligar

O modo só existe no `hermes-org.yml`, nunca no `hermes.yml` de um repositório:

```yaml title="hermes-org.yml"
governanca:
  aprovacoes_minimas: 0          # sandbox com uma pessoa
  modo_dev:
    expira: 2026-12-31           # obrigatório; no máximo 90 dias à frente
    motivo: validação inicial do sandbox com uma única pessoa
```

Publique com:

```bash
hermes setup org acme --config hermes-org.yml --apply
```

O CI lê o `hermes-org.yml` do repositório `<org>/.github`, então vale na próxima execução.

## Usar a etiqueta `hermes:aprovado`

Com o modo ativo, a etiqueta **`hermes:aprovado`**, colocada por um aprovador (inclusive o autor),
conta como aprovação de:

- produção (`PRD001`);
- aceite da candidata (`ACE001`).

```bash
gh pr edit <número> --add-label hermes:aprovado
```

O caller escuta `pull_request: labeled`, então o `Hermes CI` é reavaliado logo depois. Se a
etiqueta ainda não existe no repositório, crie-a uma vez:

```bash
gh label create hermes:aprovado --description "Aprovação em modo desenvolvimento do Hermes"
```

Conta quem colocou a etiqueta e não a tirou depois. Quem coloca precisa estar na lista de
aprovadores (ou de aceite) do ambiente.

## Avisos

| Regra | Quando |
|---|---|
| `DEV001` | Modo ativo: o autor pode aprovar a própria promoção pela etiqueta |
| `DEV002` | Modo expirado: é ignorado sozinho |
| `DEV003` | Validade acima de 90 dias: o modo é ignorado |

Fora do modo, a etiqueta é ignorada. O portal mostra uma faixa global "Modo desenvolvimento ativo
até <data>" enquanto ele estiver ligado.

## Desligar

Apague o bloco `modo_dev` do `hermes-org.yml`, volte `aprovacoes_minimas` ao valor real e rode o
`setup org --apply`. Ou simplesmente deixe expirar.
