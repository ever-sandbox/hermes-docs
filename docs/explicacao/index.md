# Explicação

As páginas desta seção respondem **"por quê?"**. Elas não ensinam a fazer uma tarefa (para isso
existem os [guias](../guias/index.md)). Elas contam como o Hermes pensa, para que nada pareça
mágica.

Ainda não leu o básico? Comece por [O ciclo do Hermes](../comece-aqui/o-ciclo.md) e pelos
[padrões da plataforma](../comece-aqui/padroes.md). Encontrou uma palavra estranha? Veja o
[glossário](../referencia/glossario.md).

## Mapa da seção

```mermaid
flowchart TD
    A["Arquitetura<br/>quem faz o quê"] --> G["Governança lida da base<br/>o PR não muda as regras dele"]
    A --> P["Promoção por PR<br/>ambiente = digest no Git"]
    P --> S["Assinatura<br/>lacre na imagem"]
    P --> C["Candidata e aceite<br/>conferência antes de prod"]
    P --> V["SemVer por target<br/>número de versão automático"]
    A --> K["Cache por conteúdo<br/>não reconstruir à toa"]
    A --> O["Portal<br/>tela só de leitura"]
    A --> D["ADRs<br/>o registro das decisões"]
```

## Cada página em uma frase

| Página | Em uma frase |
|---|---|
| [Arquitetura](arquitetura.md) | O GitHub Actions só aperta o botão; o engine decide; o Dagger executa em contêineres; o registry guarda as imagens; o Argo CD aplica no cluster. |
| [Promoção por PR](promocao-por-pr.md) | Mudar o que roda num ambiente é trocar um digest num arquivo do Git, sempre por um PR. |
| [Governança lida da base](governanca-da-base.md) | As regras de um PR vêm da branch de destino, então ninguém afrouxa a própria prova. |
| [Assinatura das imagens](assinatura.md) | Toda imagem construída pelo Hermes ganha um "lacre", e só imagem lacrada entra num ambiente (em silver e gold). |
| [Candidata e aceite](candidata-e-aceite.md) | Antes de produção, um pacote congelado é conferido e aceito por uma pessoa. |
| [SemVer por target](semver-por-target.md) | A versão de cada target sai das mensagens de commit, sem ninguém escrever número à mão. |
| [Cache por conteúdo](cache-por-conteudo.md) | Se o código de um target não mudou, a imagem antiga é reaproveitada. |
| [Portal](portal.md) | Uma tela para ver o estado da entrega; ela mostra, mas não aprova nem promove nada. |
| [Decisões (ADRs)](adrs.md) | O que é uma ADR e a lista das decisões que moldaram o Hermes. |
