# PAGE_TEMPLATE — a página Morning Packet é um renderizador

A página TODAY **não guarda conteúdo**. Ela contém um bloco de dados e o código que o
transforma em interface. O conteúdo da semana vive em `state/week.json`;
o contrato dos campos está em `WEEK_PACKET_SCHEMA.md`.

Isso é o oposto do arranjo anterior, em que o pacote da semana era o próprio HTML: a
página era ao mesmo tempo dado de entrada e renderização de saída, e uma edição manual
descuidada apagava dados. Era o item B3 da auditoria, e a causa estrutural do incidente
de 13/09.

## A regra

**Publicar é rodar `build.py`.** Ele lê `state/week.json`, lê `page/template.html`,
troca o marcador `__WEEK_JSON__` pelos dados e escreve `docs/index.html`.

```
state/week.json  +  page/template.html  ──build.py──►  docs/index.html
```

`docs/index.html` é **derivado**. Não se edita, não se revisa, não se corrige ali. O
próximo build desfaz, e o CI reprova antes: há um passo no `validate.yml` que regera a
página e falha se o resultado for diferente do que está commitado.

`page/template.html` — `<style>`, fontes, o renderizador, a navegação por dia — é
**código**, não conteúdo. Nenhuma automação o reescreve. Se o desenho precisar mudar,
isso é uma decisão tomada em conversa, com commit próprio, separada de conteúdo.

Consequências que vale dizer por extenso:

- **Ninguém escreve HTML de lição.** Não há como uma execução inventar markup, cor ou
  classe: ela só produz dados. A invariante 4 deixa de depender de disciplina.
- **A tabela do alfabeto, o check-in de domingo e os rótulos de seção são do
  renderizador.** Não aparecem nos dados e não podem faltar num dia.
- **Se o JSON não abrir, a página diz isso** em vez de aparecer em branco, e aponta o
  arquivo-fonte. Um pacote quebrado é visível, não silencioso.
- A página nunca é reduzida a um único dia: os sete estão sempre lá, e o script abre o de
  hoje pelo `getDay()` do navegador.

## Como a página é montada

Tudo é um arquivo só, `page/template.html`: o estilo, os ícones (Tabler Icons 3.31, licença MIT)
e o código. `build.py` acrescenta aos dados da semana três coisas derivadas: o SVG dos mapas
(`viz.py`), o lugar da história (`page/lugares.json`) e a lista de palavras já testadas
(`state/lexicon.md` e `state/checkin_log.md`).

De cima para baixo, em cada língua de cada dia:

1. **Abertura**: a foto (`cover`), o título na língua do texto e a tradução (`head`), os sete
   dias. A foto define a cor de destaque da página (`tone`) e a luz de fundo (`amb`). O botão do
   sol troca entre escuro e claro.
2. **Abas**: grego, italiano ou inglês; no domingo, também o check-in.
3. **Lembrar** (`recall`): uma pergunta por vez. O cartão tem sempre a mesma altura — a página
   mede todas as faces do dia e usa a maior — e os botões não saem do lugar. εἰς, πρός e ἐν têm
   cena animada própria; os substantivos com foto mostram a foto como pista: peça de museu recortada e
   inteira, sobre um foco de luz; cena, em foto.
4. **O texto.** Grego: frase a frase, só o capítulo do dia, com a tradução aberta. Os anteriores
   ficam num cartão recolhido, "A história até aqui", separados por dia e com um fim visível. Italiano e
   inglês: diálogo em balões, texto corrido em parágrafos.
5. **De novo**: só se alguma palavra não veio em Lembrar.
6. **Painéis**: forma, som, curiosidade, mapas e linhas do tempo (`viz`); no grego, ainda "Onde a
   história acontece" (`place`), "Quem é quem" (`cast`), alfabeto e palavras. No italiano e no
   inglês, as perguntas, com a resposta ao toque.
7. **Sobre esta semana**: o resumo, as notas do rodapé, o registro dos textos, o aviso da voz
   sintética e o botão que apaga as marcas.

Sempre presentes: a **pílula** (ouvir o texto, apoio, "li hoje"), que entra quando o texto
aparece na tela e fica até o fim da página; e o **player**, com ±5 s, velocidade e "ouça e
repita", que para no fim de cada frase pelo tempo de repetir.

Tudo isso **degrada sozinho**: sem o dado correspondente, o recurso não aparece. Sem `cover`, a
página usa a primeira foto que tiver; sem `head`, usa o cabeçalho da semana ou a linha de contexto.

**Marcas do aluno, só no aparelho** (`localStorage`, uma chave por semana): as respostas de
Lembrar, "esqueci" no card, "li hoje", as frases do sábado e as notas de domingo. No domingo o
check-in já vem preenchido com elas; falta só dar as três notas e copiar. Nada disso sai do
aparelho sozinho e nada disso é dado do curso: quem decide promoção é o planejador, a partir do
que Mathews diz.

## Marcação inline nos dados

Os campos de texto aceitam, e só, `<b> <i> <em> <code> <a> <span class="gi">`. Tudo o
mais é escapado, pela função `R()`. `.gi` é grego dentro de texto português.

## Tema e tons

Escuro por padrão; o claro só aparece se o leitor escolher, no botão do sol. Nunca inverta isso:
a página é lida às 5h da manhã.

Os tons da abertura são seis: `terracota`, `lima`, `azul`, `ouro`, `mar` e `rosa`. Escolhe-se o
que já está na foto. `python3 tools/foto.py capa <chave> <tom>` prepara a foto.
