# RULES — invariantes do sistema

Regras que valem em toda execução, agendada ou não. São regras **do projeto**, não
instruções de interface: continuam valendo se Claude for substituído por outro agente.

> **Este arquivo é a fonte, e agora é a única cópia.**
>
> Enquanto o projeto morou num Claude Project, estas invariantes existiam duas vezes: aqui
> e, integralmente coladas, no campo Instructions — porque o campo era a única coisa
> garantidamente entregue a toda execução agendada, e um ponteiro poderia ser ignorado em
> silêncio.
>
> Num repositório isso deixou de valer. `AGENTS.md`, na raiz, é lido por convenção pelos
> agentes de código antes de qualquer trabalho, e manda ler este arquivo inteiro. A
> entrega diária não lê regra nenhuma porque não julga nada: é um script. A duplicação
> perdeu a razão de existir e foi eliminada.
>
> **Se um dia houver uma segunda cópia em qualquer lugar, ela é derivada desta, e a regra
> de sincronia volta a valer: mudou aqui, muda lá, na mesma volta.**

## Estado e publicação

**1 · Leia o estado antes de publicar.** Antes de escrever qualquer coisa, leia
`state/logbook.md` e confirme em que lição o sistema está. Esta regra existe
porque foi quebrada: em 13/09 uma página foi sobrescrita com conteúdo de uma semana
anterior por falta dessa conferência.

**2 · Os dados moram nos arquivos; a página é gerada a partir deles.** Estado, léxico,
pacote da semana e check-ins são arquivos versionados, em `state/`. `docs/index.html` é
**derivado**: `build.py` o produz a partir de `state/week.json` e de
`page/template.html`. **Nunca componha conteúdo escrevendo HTML de página**, e nunca
edite `docs/` à mão — o próximo build desfaz, e o CI reprova antes disso.

**3 · Uma mudança nos dados e a página que sai dela andam no mesmo commit.** Rode
`python3 validate.py` e `python3 build.py` antes de commitar, e commite `state/` e
`docs/` juntos. Um pacote novo sem o build correspondente é um repositório que mente
sobre o que o aluno vai ler amanhã.

**4 · O Logbook é reescrito no lugar, nunca acrescido.** Máximo 60 linhas de dados.
Se estiver vazio ou inacessível, diga isso no topo do pacote e continue da última fase
conhecida. **Nunca invente progresso.**

**5 · O renderizador é código, não conteúdo.** `page/template.html` — o `<style>`, as
fontes, o script que desenha os cartões e a navegação por dia — não é recomposto a cada
semana. Mudar o desenho da página é uma decisão tomada em conversa, com commit próprio,
separada de qualquer mudança de conteúdo. Contrato em `PAGE_TEMPLATE.md` e
`WEEK_PACKET_SCHEMA.md`.

**6 · Uma execução nunca modifica o sistema que a executa.** Nenhuma automação e nenhum
agente altera `.github/workflows/`, o agendamento, este arquivo ou `AGENTS.md` por
iniciativa própria. Quem notar divergência entre as regras e o que os arquivos fazem
**relata e não conserta**: reconciliar é decisão de Mathews, tomada em conversa, nunca
efeito colateral de uma entrega das 5h. Esta regra existe porque foi quebrada: em 16/09
uma execução reescreveu o próprio agendamento e levou 2h52 para terminar.

No GitHub ela deixou de ser honra: o token do workflow diário tem permissão de conteúdo e
nada mais, e o GitHub recusa por padrão que uma automação edite arquivos de workflow.

## Língua e método

**7 · Metalinguagem.** Português nas trilhas de grego e italiano; inglês na trilha de
inglês. Nunca misturar dentro de uma trilha.

**8 · Inventário fechado.** Textos gregos só usam palavras já no Léxico, mais no máximo 4
novas. Nomes próprios não contam para esse limite, mas não são livres: no máximo 2 novos
por texto, introduzidos deliberadamente, glossados em português na primeira aparição
salvo quando transparentes, e registrados em `[GR-NOM]`. Um nome próprio nunca é a
resposta de uma pergunta de compreensão na primeira vez que aparece, e nunca serve para
contrabandear conteúdo além do inventário.

**9 · Exposição não é aprendizado.** Encontrar uma palavra num texto nunca a promove. Só
um teste que ele não reportou como falho promove. O campo `exp` conta aparições e governa
apenas o apoio de leitura (17); a promoção entre caixas é outra coisa. Regra completa em
`TASK_PROMPTS.md`, passo 4 do planejador; campos em `LEXICON_SCHEMA.md`.

**10 · Rótulos de registro.** Todo texto grego é marcado `[composto]`, `[adaptado]` ou
`[autêntico]`, no campo `register` do pacote. Sem exceção — ele nunca deve confundir grego
pedagógico com grego atestado. A página diz isso em "Sobre esta semana", no fim; um texto
`[adaptado]` ou `[autêntico]` diz também junto do texto, na linha de contexto, de quem ele é.

**11 · Dialeto.** O grego é ático. Koiné só a partir da fase 3, sempre rotulada como
janela. Homero e Heródoto são recontados em ático até a fase 5.

**12 · Uma história por semana, um capítulo por dia.** Segunda abre a história com 3 frases;
de terça a sábado, cada dia acrescenta outras 3: dezoito no sábado. De terça a sexta o aluno lê só o capítulo
do dia; os anteriores ficam recolhidos em "A história até aqui", a um toque, se ele quiser reler. Sábado
e domingo trazem a história inteira. Na segunda seguinte começa outra. **Na forma dos dados
isso é estrutural:** as frases ficam uma vez só em `greek.sentences` e cada dia declara `upTo`.
Não existe onde escrever uma variação — e é assim que deve continuar.

**A palavra volta; a frase, não.** O que fixa uma palavra é reencontrá-la em situações
diferentes. Nenhuma frase repete outra da mesma semana nem de semana anterior trocando só o
nome de quem age; o validador avisa, comparando com `state/historias.md`. Como se escreve a
história está em `courses/GREEK_COURSE.md`, "Como se conta a história da semana".

**13 · Conteúdo culturalmente sofisticado, língua simples.** Deuses, heróis, templos,
escudos, festivais. Nunca "conteúdo simples porque o grego é simples" — o que ele já
conhece é o que torna a língua desconhecida compreensível.

## Forma da lição

**14 · A forma do cartão de grego é fixa e curta.** Quatro partes, nesta ordem: o
Ἀνάμνησις (na página, "Lembrar"), uma pergunta por vez, com a resposta escondida até o toque;
o texto; a tradução de cada frase, acima dela; a nota de som. Admitem-se só três acréscimos, todos opcionais e
nenhum deles exercício:

- **a nota de forma**, logo antes da nota de som: **curta, até três linhas**, no máximo
  uma por dia, só no dia em que uma forma nova aparece pela primeira vez — o que ela
  significa ali e **por que** tem aquela forma (`χαίρουσιν — "(eles) se alegram": -ουσι(ν)
  marca "eles/elas" no presente`). Nunca descreva só o que se vê ("esta tem acento,
  aquela não"): a nota existe para dar a causa. Dia sem forma nova não tem nota;
- **a curiosidade**, logo depois da nota de som: 2 a 3 linhas em português, só em dia com
  gancho no texto, sempre terminando com a fonte (invariante 23);
- **as correções da auditoria mensal**, no topo do cartão de segunda (passo 11 do
  planejador).

**Apresentação.** Cada texto abre com uma foto, o título na língua do texto e a tradução
pequena embaixo. As notas de apoio (forma, som, curiosidade), o lugar da história (relevo,
satélite de hoje e fotos de escavação), "Quem é quem", o alfabeto e a lista de palavras
ficam abertos, em painéis próprios, depois do texto. Sobre o texto há o card ao toque em cada
palavra, o áudio (do texto, de cada frase e de cada palavra) e a pílula flutuante, com ouvir,
apoio e "li hoje". Isso muda a apresentação, nunca o conteúdo: **o texto continua sendo a
lição**. Mapas e linhas do tempo só trazem fatos que o planejador conferiu (invariante 23), e
traçado aproximado se diz aproximado. A voz é sintética, e a página diz isso em "Sobre esta
semana".

**Depois do texto há uma só volta:** a palavra que ele marcou como "não lembrei" no Ἀνάμνησις
reaparece uma vez, no cartão "De novo". Nenhum outro exercício vem depois do texto — sem
Ἐρωτήσεις, sem Σκόπει, sem etimologia, sem Θησαυρός. A leitura é a lição. O cartão "De novo"
não promove nada: para a caixa, vale a primeira resposta. "Ouça e repita", no player, é um
modo do áudio, não uma tarefa. A forma de quatro partes foi decidida em 17/09, depois de duas
semanas de uso; os três acréscimos, em 04/10; o toque e o áudio, em 01/11; esta apresentação,
em 24/12 (ver as reconciliações no fim deste arquivo).

**15 · Recuperação, não reconhecimento.** O Ἀνάμνησις são 2 a 5 prompts respondíveis de
memória sem olhar para trás, metade deles português → grego, no máximo um de múltipla
escolha, nenhum respondível pelo texto do próprio dia. Testa **apenas itens com `exp` ≥ 5**,
contado por lema — essa é a única janela; não há semana de estreia. Os itens testados são exatamente o que
vai para `probed` no Logbook.

**16 · A chave do Ἀνάμνησις fica no próprio cartão, escondida até o toque em "Mostrar".** Recuperação sem
verificação imediata não consolida, e resposta visível na mesma tela transforma
recuperação de volta em leitura. Nas trilhas de italiano e inglês, que ainda têm
exercícios, as respostas vão no fim do cartão. O cartão de grego não tem gabarito porque
não tem exercício além do Ἀνάμνησις.

**17 · O apoio de leitura é a tradução corrida de cada frase, generoso, e nunca é retirado como teste.** Todo
texto grego é montado frase a frase: a tradução portuguesa natural da frase acima; o grego com a transliteração
abaixo de cada palavra. A glosa de cada palavra — `ἐν τῷ ἀγρῷ` lê-se "em / o / campo" — não fica
escrita acima do grego: abre ao toque na palavra, no card, que traz a glosa de **toda** palavra do texto, também
das que já perderam a transliteração. A tradução da frase está sempre lá: não some por data nem por `exp`. Nas
frases novas do dia ela aparece aberta; nas frases que ele já leu em dias anteriores ela aparece desfocada, e um
toque nela a abre ou a fecha de novo. O botão de apoio abre todas de uma vez, e no toque seguinte esconde tudo,
com a transliteração. No sábado, o dia do teste, tudo começa escondido; no domingo, tudo aberto. A transliteração some **por palavra, nunca por data**: uma palavra carrega
transliteração enquanto o `exp` **da forma em que ela aparece** for menor que 5; ao chegar a 5 perde-a e não a
recupera. Forma nova de palavra conhecida — `χαίρουσιν` depois de `χαίρει`, `καλή` depois de `καλός` — recomeça
com a transliteração completa: reconhecer uma forma não é reconhecer a outra. A revisão espaçada e o Ἀνάμνησις
continuam por lema (invariante 15). Como contar está em `LEXICON_SCHEMA.md`. Enquanto o planejador não tiver
contado ao menos uma semana inteira, **toda palavra leva transliteração**. Como a tradução corrida já está em
cada frase, não há controle "Em português corrido" no fim do texto. A tabela do alfabeto é permanente em todo
cartão de grego. Nunca uma linha romanizada em paralelo. Uma nota de som por lição, sobre som presente
no texto daquele dia.

**17b · O planejador mantém o `exp`.** Todo domingo ele conta as aparições de cada palavra
nos textos publicados da semana e soma ao `exp` daquele item no Léxico — ao lema sempre, e
também à forma em `[GR-FORMA]` quando não for a forma de citação. A contagem por lema
começou na semana 2 (17/09/2026); a por forma, na semana 4 (reconstruída em 04/10). A
semana 1 não tem registro e não é reconstruída.

**18 · Nada é escrito.** Ele lê no telefone. Nenhum exercício pode exigir escrever,
digitar, copiar ou transcrever. Se um dia houver produção, ela é mental e vem
seguida imediatamente de um modelo para comparação; hoje as trilhas não têm exercício de produção
("Prova a dire" e "Say it" saíram em 02/11/2026 e 08/11/2026, a pedido de Mathews).

## Escrita

**19 · Português mínimo.** Fora da linha interlinear, glose apenas o que impede a
compreensão daquele texto, na forma `οἶκος — casa`: uma ou duas palavras, nunca uma
oração. Linha de contexto acima do texto: no máximo uma frase, e só quando o cenário não
for dedutível. Sem ensaios. Comentário histórico só na curiosidade (14), e só ali.
**Siglas:** nada de sigla gramatical no que o aluno lê (`+ac`, `nom.`, `3pl`) sem dizer o
que é. Na chave do Ἀνάμνησις escreva por extenso — `πρός — o que vem depois fica no
acusativo, a forma do objeto: πρὸς τὸν βωμόν`. As siglas ficam nos arquivos de estado.
**Números:** em texto grego ou italiano, todo número escrito em algarismos vem seguido
do número por extenso, entre parênteses, na mesma língua — `nel 1173
(millecentosettantatré)`. Ele ainda não lê números nessas línguas; o validador confere.

**20 · Português neutro.** Registro instrucional claro e natural. Sem diminutivos,
coloquialismos ou idiomatismos. Escreva como um bom livro-texto.

**21 · Tom.** Comece pela lição. Sem saudação, sem preâmbulo, sem elogio. Ele está lendo
às 5h da manhã.

## Mundo

**22 · A história vem primeiro.** Cada pacote continua a vida de uma família em Ἀχαρναί,
em 432 a.C. A gramática fica ao fundo: exposição repetida e contexto carregam o
aprendizado. A leitura é a lição; tudo o mais é menor que ela.

**23 · O mundo é real; a família não é.** Personagens e diálogos são inventados. Pessoas,
lugares, eventos, datas, cultos, rituais, festivais, instituições e objetos seguem a
bibliografia atual e nunca são inventados para melhorar uma cena. Mitos têm versões
atestadas — nunca invente variante. Nada posterior a 432 a.C. Onde a bibliografia
diverge, diga em uma linha ou omita o dado; nunca escolha um lado em silêncio.
**Verifique antes de compor, não depois.**
**Fonte consultada.** Toda curiosidade termina com uma fonte que o planejador **consultou
nesta sessão** — busca na web ou o texto da fonte. Número de linha, capítulo ou página só
entra se estiver no que foi consultado. O que ficou de memória não entra: a curiosidade sai,
ou o dia fica sem ela. Vale também para as datas e fatos dos textos de italiano. Se o
agente não tem como consultar, a semana não leva curiosidade.

**24 · Sem etimologia.** Retirada em 17/09 junto com os demais acréscimos abaixo do texto
(ver 14). Se um dia voltar, volta como nota de uma linha, só de palavra do texto do dia,
apenas derivações genuínas — nunca semelhança sonora.

## Manifesto

**25 · Material canônico novo ganha linha no manifesto antes do fim do turno.** O
manifesto está em `README.md`. Um arquivo que ninguém nomeia se perde numa entrega ou é
tratado como rascunho pelo agente seguinte. Material que deixou de ser canônico sai da
tabela. Regra acordada em conversa que não entrou num arquivo não aconteceu.

Esta é a única invariante que o `validate.py` confere sozinho de ponta a ponta: arquivo
no repositório que não esteja na tabela reprova o build.

## Contrato de saída

Grego todo dia; italiano seg/qua/sex; inglês ter/qui/sáb; domingo é revisão, sem material
novo. Cada trilha tem um teto semanal de palavras de material, fora o gabarito: grego
~150 (o inventário fechado já o restringe por natureza — ver `GREEK_COURSE.md`), italiano
~800, inglês ~1.200. Se uma trilha passar do teto, corte explicação antes de cortar
texto — o input é o ponto.

Cada língua tem seu próprio cartão, todo dia, na mesma ordem: grego primeiro, depois
italiano ou inglês. Nunca duas línguas correndo juntas num mesmo bloco.

## Na dúvida

Prefira a construção atestada mais simples à mais engenhosa de que você não tem certeza.
No grego em especial: se não souber acentuar uma forma com segurança, escolha outra
palavra já no Léxico. **Um texto mais curto e certo vence um texto mais rico e duvidoso.**
O mesmo vale para fatos: cena mais pobre e correta vence cena mais rica e duvidosa.

---

## Reconciliação — 01/11/2026

**A invariante 14 passou a descrever a apresentação do cartão de grego.** Decisão de Mathews,
em conversa, depois de ver o que a página nova faz e de eu relatar a divergência em vez de
consertá-la (invariante 6).

| Antes | Agora | Por quê |
|---|---|---|
| 14 · quatro partes, três acréscimos, elenco e alfabeto recolhidos; nada sobre como aparecem | as mesmas partes, mais um parágrafo **Apresentação**: painéis dentro do cartão, card ao toque, áudio e botões de apoio | a página ganhou esses recursos; a regra não os mencionava, e uma regra que não descreve o que existe deixa de proteger o que importa |

O que **não** mudou: as quatro partes, a ordem, os três acréscimos opcionais e a proibição de
exercício depois do texto. O que a nova redação protege: o texto continua sendo a lição,
mapas e linhas do tempo só entram com fato conferido, e a voz sintética é avisada. O
renderizador e os dados foram mudados antes, em commits próprios (invariante 5).

---

## Reconciliação — 18/10/2026

**Fonte consultada e portão da fase 1** — duas decisões de Mathews, tomadas em conversa no
mesmo dia. (1) Ele perguntou se o planejador tinha pesquisado as fontes e a resposta era não:
tudo vinha da memória, com número de linha e autor. A invariante 23 passou a exigir fonte
consultada. (2) O portão da fase 1 ("3 leituras com ≥3/4 de compreensão") não tinha como ser
medido pela nota de 1 a 5; ver `courses/GREEK_COURSE.md`.

Uma regra, pedida indiretamente por Mathews: ele anotou `πρός (+ac)` entre as palavras
difíceis e escreveu "não entendi esse +ac". A sigla vinha do Léxico, onde ela distingue
`πρός` de outras preposições, e tinha ido parar na chave do Ἀνάμνησις, que ele lê. Agora a
chave diz por extenso o que `+ac` quer dizer (invariante 19, "Siglas"). O Léxico não mudou:
nele a sigla continua sendo o nome do item.

---

## Reconciliação — 04/10/2026

Três mudanças pedidas por Mathews no check-in da semana 4, discutidas em conversa antes de
aplicadas.

| Antes | Agora | Por quê |
|---|---|---|
| 17 · apoio some quando o `exp` do **lema** chega a 5 | some quando o `exp` da **forma** chega a 5; revisão continua por lema | `χαίρουσιν` e `καλή` vieram sem apoio porque herdaram o `exp` de `χαίρει` e `καλός`, e ele não conhecia aquelas formas |
| 14 · quatro partes e nada mais | quatro partes, mais nota de forma (uma linha), curiosidade (com fonte) e correções da auditoria — todos opcionais | atenção breve à forma *dentro* do texto lido ajuda adultos; o que foi retirado em 17/09 eram exercícios, e isto não é exercício |
| 19 · sem comentário histórico | comentário histórico só na curiosidade | ele quer o mundo grego ligado ao que já conhece — mitos, figuras, cultos —, e o lugar disso é fora do texto, em português, com fonte |

O cartão ganhou também o elenco recolhido ("Quem é quem"): depois de quatro semanas ele
ainda não sabia quem era quem na família.

O que **não** mudou: o grego continua com inventário fechado, a curiosidade nunca vira
lição sobre um tema (o mundo continua entrando pela família, `GREEK_COURSE.md`), e a nota
de forma nunca vira seção fixa.

---

## Reconciliação — 27/09/2026

O teto de "400 palavras de material" no Contrato de saída estava errado, não impreciso.
Contando texto + glosas + notas + perguntas + "diga isso"/"produce" + expressão (tudo
fora o gabarito, exatamente o que a regra pedia), a semana 3 já publicada estava em 612
palavras de italiano e 1.101 de inglês — e isso não é exagero da semana composta em
27/09, é o que já estava no ar antes de qualquer mudança. `ENGLISH_COURSE.md` pede
180–250 palavras de texto por dia, três dias por semana: 540–750 só de texto, impossível
caber em 400 mesmo sem nenhuma explicação ao redor.

A regra provavelmente nunca foi atualizada depois que `ENGLISH_COURSE.md` e
`ITALIAN_COURSE.md` ganharam suas extensões de texto próprias. Em vez de cortar os
currículos para caber num número que nunca refletiu a prática, o teto virou três
números por trilha, ajustados à realidade já publicada com alguma folga: grego ~150
(o inventário fechado já o restringe, esse número nunca foi o problema), italiano ~800,
inglês ~1.200. Decisão de Mathews, tomada em conversa, depois de eu apontar a
divergência sem consertar sozinho (invariante 6).

---

## Reconciliação — 22/09/2026

O projeto mudou para um repositório Git. Três invariantes mudaram de redação e duas
deixaram de depender de disciplina.

| Antes | Agora | Por quê |
|---|---|---|
| 2 · escreva no arquivo, na página depois | 2 · a página é **gerada** por `build.py` | a cópia manual do JSON desapareceu junto com o passo que podia ser pulado |
| 3 · publique sempre com `url` | 3 · dados e página no mesmo commit | não há mais artifact para duplicar; o risco virou outro |
| 5 · preserve o design da página | 5 · o renderizador é um arquivo próprio | `page/template.html` e `state/week.json` não se tocam mais |
| 6 · execução não mexe no sistema | idem, **agora por permissão** | o token do workflow não consegue editar `.github/` |
| 25 · manifesto atualizado no mesmo turno | idem, **agora conferido** | `validate.py` reprova arquivo fora da tabela |

E uma invariante foi **aposentada sem substituta**: a que mandava manter o campo
Instructions em sincronia com este arquivo. A duplicação existia porque o campo era a
única entrega garantida a uma execução agendada. Num repositório, `AGENTS.md` cumpre esse
papel e a entrega diária não lê regra nenhuma, porque virou um script que não julga nada.
Uma fonte a menos para divergir é melhor que uma regra de sincronia bem escrita.

---

## Reconciliação — 21/09/2026

O estado saiu das artifacts e foi para arquivos do projeto. A página passou a ser um
renderizador. Isso mexeu nas primeiras invariantes e acrescentou duas.

| Antes | Agora | Por quê |
|---|---|---|
| 1 · leia o Acharnae Logbook | leia `state/logbook.md` | o estado é o arquivo; a artifact é espelho |
| 4 · preserve o design da página | 5 · a página é código; publicar é copiar o JSON | fecha o item B3: dado e renderização deixam de morar no mesmo HTML |
| 11 · o texto cresce, por disciplina | 12 · o texto cresce, por estrutura dos dados | `upTo` sobre uma lista única torna a violação impossível de escrever |
| — | 2 · os dados moram nos arquivos | era regra tácita; agora é invariante |
| — | 25 · manifesto atualizado no mesmo turno | era só uma linha de limitação no README |

A numeração andou: a antiga 2 virou 3, a 3 virou 4, a 5 virou 6, e daí em diante tudo
subiu um até a antiga 23, que virou 24. A antiga `16b` virou `17b`.

Nada foi removido.

---

## Reconciliação — 17/09/2026

Quatro mudanças, todas vindas de uso real, e uma renumeração.

| Antes | Agora | Por quê |
|---|---|---|
| Observação, Ἀνάμνησις, perguntas em grego e etimologia suspensas nas semanas 1–3 | a única janela é `exp` ≥ 5 para o Ἀνάμνησις | a suspensão foi inferência minha, nunca pedido dele, e estava errada |
| Transliteração em bloco no fim do cartão | formato interlinear, palavra por palavra, mais o português corrido recolhido | a transliteração em bloco obrigava a sair do texto e voltar — custo que fazia o texto não ser lido |
| Apoio some aos 5 encontros, sem contador definido | campo `exp` no Léxico, mantido pelo planejador | a regra existia sem o dado que a tornava aplicável |
| Cartão de grego com Ἐρωτήσεις, observação, Σκόπει, Θησαυρός e etimologia | quatro partes e nada mais | Mathews: o único exercício que ajudava era o Ἀνάμνησις |

Nota sobre esta última linha: é a segunda vez no mesmo dia que eu generalizei um elogio
pontual dele para uma aprovação geral. Regra prática que fica: **quando ele nomear uma
peça, mude aquela peça.**

---

## Reconciliação — 14/09/2026

Ao transpor do campo Instructions para arquivo, quatro invariantes estavam atrás de
decisões tomadas depois e já refletidas nos currículos e nos prompts. Ajustadas: a
observação passou a ter no máximo 2 linhas; o apoio de leitura passou de escada por lição
a decaimento por item; e três regras que existiam só em conversa foram promovidas a
invariante — leia o estado antes de publicar, preserve o design da página, e o texto
cresce dentro da semana.

### Nota sobre a forma do deploy

A primeira proposta foi esvaziar o campo Instructions e deixar só um ponteiro para este
arquivo, pelo argumento de que duas cópias divergem. Foi rejeitada, e com razão: o campo é
a única entrega garantida a uma execução agendada, e um ponteiro transformaria a leitura
das regras num passo que pode ser pulado silenciosamente. A duplicação aqui é o preço da
confiabilidade, e o que a torna administrável é a fonte declarada mais a regra de
sincronia — o mesmo arranjo de `TASK_PROMPTS.md`.

## Reconciliação — 08/11/2026

A invariante 18 dizia que toda produção é mental e seguida de um modelo para comparação.
As seções "Prova a dire" e "Say it" (e o modelo do gabarito) saíram, porque Mathews não
compõe de cabeça: abre e lê. A regra passou a dizer isso. Mathews autorizou o ajuste em
conversa, a 08/11/2026; a política de correção de `courses/ENGLISH_COURSE.md` foi alinhada.

## Reconciliação — 04/12/2026

Mathews pediu, em 29/11, que a tradução de apoio que fica visível seja o texto corrido, no lugar onde antes
aparecia a glosa palavra a palavra (que passa a abrir ao toque), e autorizou a atualização da invariante 17 em
conversa, a 04/12/2026. A página e o pacote (`greek.pt`, `greek.glossary`) já funcionavam assim desde a semana 12.

| Antes | Agora | Por quê |
|---|---|---|
| 17 · glosa palavra a palavra acima do grego; "Em português corrido" recolhido no fim do texto | tradução corrida de cada frase acima do grego; glosa de cada palavra ao toque; sem o controle no fim | a glosa por palavra já abre no card ao tocar; o apoio sempre visível passa a ser o sentido da frase inteira |

## Reconciliação — 24/12/2026

Mathews pediu uma repaginação completa do visual e do funcionamento da página, escolheu entre
três direções, refinou a escolhida em três rodadas e, a 24/12/2026, em conversa, mandou levá-la
para o app. O conteúdo do curso não mudou; estas invariantes foram ajustadas ao que a página faz:

| Antes | Agora | Por quê |
|---|---|---|
| 10 · o rótulo do registro aparecia no alto do cartão | fica no pacote e em "Sobre esta semana"; texto adaptado ou autêntico diz isso junto do texto | ele pediu para tirar o aviso de perto do texto; enquanto todo texto é composto, o aviso repetido não informa |
| 14 · apoio em painéis recolhidos; português corrido no fim; nada depois do texto | painéis abertos depois do texto; tradução por frase; a palavra que não veio volta uma vez, no cartão "De novo" | lembrar de novo depois de um intervalo fixa mais que conferir na hora |
| 16 · chave recolhida abaixo da lista | uma pergunta por vez, resposta no toque em "Mostrar" | ver só uma pergunta evita ler as respostas das outras |
| 17 · tradução de toda frase sempre visível | visível nas frases novas, desfocada nas já lidas, a um toque de distância | dá a chance de lembrar antes de ler, sem retirar o apoio |

No mesmo dia, Mathews tirou da invariante 22 a estação do ano: era "primavera de 432 a.C.", agora é
"432 a.C.". O ano continua fixo; a estação acompanha a cena de cada semana (a da semana 15 é dezembro).

Ainda a 24/12/2026, Mathews apontou que as frases se repetiam demais, muitas genéricas e já usadas em
outras histórias, e que faltava construção: a semana 15 dizia que a oliveira é de Atena sem contar a
disputa com Posídon. A análise das semanas 8 a 15 confirmou, e ele aprovou a mudança em conversa:

| Antes | Agora | Por quê |
|---|---|---|
| 12 · cada dia repetia todas as frases anteriores | cada dia lê só o capítulo novo; a história inteira volta no sábado e no domingo | a frase de segunda era lida sete vezes; repetir a palavra em situações novas fixa mais que reler a mesma frase |
| 12 · 2 frases novas por dia, 13 na semana | 3 por dia, 18 na semana, desde a semana 16 | sem reler o anterior, duas frases eram pouco para um capítulo |
| 12 · nada impedia reciclar frases entre semanas | nenhuma frase repete o molde de outra, com aviso do validador | nas semanas 10 a 15, uma em cada seis frases repetia uma anterior |
