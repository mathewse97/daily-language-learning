# TASK_PROMPTS — os dois procedimentos

O sistema tem dois procedimentos, e eles são de naturezas diferentes. Tratar os dois como
"tarefa agendada" foi um erro do arranjo anterior, e é o que este arquivo corrige.

| | Quando | O que é | Precisa de modelo |
|---|---|---|---|
| **Entrega diária** | todo dia, ~04:40 | `daily.py`, rodado pelo Actions | não |
| **Planejamento semanal** | domingo | conversa com um agente | sim, sempre |

---

## 1 · Entrega diária — é código, não prompt

Não há prompt. O procedimento está em `daily.py` e o agendamento em
`.github/workflows/daily.yml`. O que ele faz, na ordem:

1. valida o repositório (`validate.py`) **antes** de tocar em qualquer coisa;
2. acha em `state/week.json` o dia da semana de hoje;
3. atualiza `state/logbook.md`: `UPDATED`, `DAY`, `probed` e o `dia N/7` da lição;
4. roda `build.py`, que regera `docs/index.html`;
5. valida de novo, **depois** de mexer;
6. commita `state/` e `docs/` — e só commita se algo mudou.

Se o pacote da semana não tiver o dia de hoje, o script **falha e não altera nada**. Isso
é o comportamento certo: significa que o planejador não compôs a semana, e inventar um
dia seria pior que não entregar.

Isso só é possível porque o conteúdo é dado. Enquanto a lição era HTML escrito à mão, a
entrega diária precisava de um modelo — e um modelo que escreve HTML todo dia é um modelo
que um dia reescreve o desenho da página por engano.

---

## 2 · Planejamento semanal — é conversa

Domingo. Abra uma sessão com um agente que tenha acesso ao repositório e use o texto
abaixo. Ele é a fonte do procedimento: se o jeito de planejar mudar, muda aqui.

```
Planeje e componha a semana que vem neste repositório, e audite a que acabou.

VOCÊ NÃO MODIFICA O QUE TE EXECUTA. Não altere .github/workflows/, o agendamento,
RULES.md ou AGENTS.md. Se notar divergência entre as regras e o que os arquivos
fazem, relate e não conserte.

1. Leia RULES.md, state/logbook.md, state/lexicon.md, state/week.json (ainda a
   semana que acabou) e state/checkin_log.md.

2. Pergunte a Mathews as três notas da semana (a página de domingo, ao fim da semana, monta um resumo
   com notas, dias lidos, frases do sábado e palavras marcadas que ele pode colar na conversa), de 1 a 5, uma por trilha, e quais
   palavras não vieram — as respostas do Ἀνάμνησις (e do Ripasso) que ele não conseguiu
   lembrar antes de tocar em "Mostrar". Se ele não anotou, não adivinhe: trate como
   check-in sem misses utilizáveis (regra conservadora do passo 4). Pergunte também,
   enquanto a fase 1 durar, **quantas das frases (18; eram 13 até a semana 15) ele entendeu no sábado, com o apoio
   escondido** (o teste do portão, em `courses/GREEK_COURSE.md`). Acrescente uma linha a
   state/checkin_log.md no formato `data | gr | it | en | misses | frases` (`frases` é um
   número de 0 a 18, ou `—`). Se ele não quiser dar as notas, siga sem elas
   e use a regra conservadora do passo 4.

   1-2  desacelere — sem avanço de fase, metade dos itens novos, repita estruturas
   3    mantenha o ritmo
   4    progressão normal
   5    acelere — itens novos no topo da faixa da fase, antecipe o portão

3. Calcule o que vence: todo item do léxico com `due` até o sábado que vem. São
   restrição de geração, não lista — têm de aparecer tecidos nos textos.

4. Atualize state/lexicon.md. EXPOSIÇÃO NÃO É APRENDIZADO:
   - palavra nova entra como `seen`, caixa 1, exp 0;
   - só itens nomeados em `probed` no logbook podem se mover;
   - nomeados em `misses` → `missed`, caixa 1. Não nomeados → `recalled`, caixa +1;
   - dois `recalled` distintos antes de entrar na caixa 4;
   - sem check-in: só a caixa 1 avança para a 2, o resto segura;
   - trilha com nota 1-2: nada promove, e o quarto mais recente cai para a caixa 1.
   Caixas: 1=+1d 2=+3d 3=+7d 4=+21d 5=+60d.

4a. Atualize a coluna `exp`. Para cada palavra grega da semana que acabou, conte as
   aparições nos dias em que a frase estava à vista: o dia em que entrou, o
   sábado e o domingo (3 vezes; a de sábado, 2). Até a semana 15 valia a regra
   antiga: todos os dias desde que entrou. Vai somando sob o lema; o artigo não é item de léxico. Some também
   à forma, em [GR-FORMA], toda aparição que não for a forma de citação (regra em
   LEXICON_SCHEMA.md). `exp` governa apoio de leitura e elegibilidade para teste,
   nunca promoção de caixa.

4b. Rode `python3 build.py --arquivar`: guarda a história que acabou em state/historias.md,
   antes de week.json ser reescrito. Leia as histórias anteriores para não repetir.

5. Escreva o enredo da semana em português, em cinco linhas, seguindo "Como se conta a
   história da semana" em courses/GREEK_COURSE.md. Só depois componha a semana como DADOS e escreva em state/week.json, seguindo
   WEEK_PACKET_SCHEMA.md. Você escreve JSON, nunca HTML.
   Grego todo dia · italiano seg/qua/sex · inglês ter/qui/sáb · domingo só revisão.
   Siga os currículos em courses/.

   As frases gregas da semana vão UMA VEZ SÓ em greek.sentences, e cada dia declara
   só `upTo`: 3, 6, 9, 12, 15, 18, 18. Não existe outro lugar onde escrever texto
   grego, e é isso que torna a invariante 12 impossível de violar. Palavra cuja
   FORMA tem exp ≥ 5 leva null no lugar da glosa e da transliteração; forma nova de
   palavra conhecida leva apoio completo (LEXICON_SCHEMA.md).
   Preencha greek.cast com o elenco, nome e quem é.

   O CARTÃO DE GREGO TEM QUATRO PARTES: Ἀνάμνησις, texto interlinear, português
   corrido de cada frase, nota de som. Admite só três acréscimos, todos opcionais:
   `form` — até três linhas, com o PORQUÊ da forma, nunca só o que se vê; só no dia
   em que uma forma nova aparece pela primeira vez;
   `curio` — 2 a 3 linhas, só em dia com gancho, sempre terminando com a fonte;
   `fix` — as correções do passo 11, só na segunda. Sem Ἐρωτήσεις, sem Σκόπει, sem
   Θησαυρός, sem etimologia, sem gabarito: foram retirados de propósito.

   Toda semana tem pelo menos um gancho conhecido — mito, figura, lugar, culto —
   entrando pela família (GREEK_COURSE.md, "Ganchos e curiosidades"). No italiano,
   a mesma ideia: uma história de verdade, de preferência ligada a um monumento ou
   lugar conhecido (ITALIAN_COURSE.md, "O que prende o interesse").
   Número em algarismos no grego ou no italiano vem sempre seguido do extenso entre
   parênteses, na mesma língua: `nel 1173 (millecentosettantatré)`.

   O Ἀνάμνησις testa SÓ itens com exp ≥ 5. Se nenhum qualificar, omita `recall`
   naquele dia. Nomeie os itens testados em `recall.probed`, escritos exatamente
   como estão no léxico.

6. Confira o seu próprio grego antes de commitar: toda palavra no léxico ou entre as
   ≤4 novas; no máximo 2 nomes próprios novos, glossados; acentuação politônica
   completa; aumento correto inclusive em compostos; aspecto deliberado; nada além
   da fase atual; Κλεισθένης, Ἡρακλῆς e Ζεύς só em nominativo ou vocativo até a
   fase 2. Na dúvida sobre uma forma, troque a palavra.
   Depois confira os fatos ANTES de compor, não depois: consulte a fonte de cada
   fato e de cada curiosidade (busca na web) e cite só o que consultou — o que ficou
   de memória não entra (invariante 23). Nada posterior a 432 a.C. no enredo.
   Onde a bibliografia diverge, diga em uma linha ou omita.

6a. Mídia e card ao toque (campos opcionais, WEEK_PACKET_SCHEMA.md). Com o texto final:
   · glossário: `greek.glossary` com TODA forma do texto; `greek.notes` (dica de uma linha,
     "ver mais" curto, nunca repetir a glosa) e, quando houver fonte consultada,
     `greek.family` (onde a palavra chegou ao português, em palavras e nomes, com fonte consultada na sessão, para toda palavra que tiver um uso assim); `greek.lemma` (a forma de dicionário e a classe de TODA forma do glossário: `πονεῖ` → `πονέω`); `greek.pt` (a tradução corrida de cada frase); `tap` nos cartões de italiano e inglês, com **glosa de toda palavra do
     texto** (o validador reprova a que faltar) e expressões e nomes inteiros em `tap.p`; `viz` com mapas e linhas do tempo (dados, não SVG);
   · fotos: toda palavra que possa ser representada por uma imagem leva foto ao toque (substantivos,
     em especial), em grego, italiano e inglês; a imagem que remete à cultura (achado arqueológico,
     vaso, estatueta) vence a genérica. Busque no Met com `python3 tools/foto.py met-folha "grego:donkey" ...`
     (folha de contato com os candidatos) e baixe com `met <id> <chave>`; ou `commons "<arquivo>" <chave>`. E
     escreva `alt` e `expl` — o que é o objeto e por que está ali, dizendo quando é de outra
     época ou lugar. Só objetos com domínio público e licenças CC0/CC BY/CC BY-SA, e o
     crédito vem da própria ferramenta. Para italiano e inglês use `commons-busca "<termo>"` (lista título,
     licença e autor; as miniaturas da Wikimedia falham muito) e confira a imagem baixada antes de escrever
     o `alt`. Uma `p` vence a palavra solta: se a palavra de `tap.f` cai dentro de uma `p`, ponha a chave da
     foto no 3º item da `p` (o validador reprova se faltar);
   · abertura: `head` e `cover` em `greek` e em cada texto de italiano e inglês, e
     `python3 tools/foto.py capa <chave> <tom>` em cada foto de abertura; `greek.place` com as fotos
     do lugar, se houver uma nova;
   · recorte: `python3 tools/foto.py recorte <pasta do modelo> <chave> ...` em toda foto de objeto sobre
     fundo liso (peça de museu). A ferramenta recusa cenas, que ficam com a foto inteira. Confira o
     resultado com os olhos antes de publicar;
   · áudio: `python3 tools/audio.py --modelos <pasta>` (precisa do Kokoro; pedir
     autorização a Mathews se for a primeira vez na sessão; uns dois minutos). Ele grava `audio` no
     pacote.
   Rode o áudio por último: ele reescreve `state/week.json`.

7. Atualize state/logbook.md: avance de fase só se o portão do currículo tiver sido
   cumprido — diga qual portão e por quê. Na fase 1, olhe a coluna `frases` do
   checkin_log: três quartos ou mais (10 de 13; 14 de 18), três semanas seguidas, cumpre o portão. Limpe `probed`. Escreva LAST_REPORT com a
   data e as três notas que você consumiu.

8. Rode `python3 validate.py` e `python3 build.py`. Se o validador reprovar,
   conserte antes de commitar — ele confere estrutura, e estrutura errada quebra a
   página do aluno amanhã de manhã.

9. Commite state/ e docs/ juntos, com uma mensagem que diga a semana e o arco.

<!-- MÓDULO:FALA início -->
9a. SE a pasta speaking/ existir — ela é um módulo opcional e pode ter sido
    removida; se não existir, pule este passo inteiro sem comentar.
    Se existir, leia o bloco "Estado" de speaking/SPEAKING.md. Se disser
    `ESTADO: dormente`, pule o resto deste passo e diga só, no passo 10:
    "módulo de fala dormente — para ativar, peça 'ative o módulo de fala'".

    Se estiver ativo: leia speaking/log.md. Trate a coluna `não produzi` das linhas da semana que
    acabou como entrada adicional de `misses` no passo 4: o que ele tentou dizer
    e não conseguiu é evidência de item não recordado, tão boa quanto o check-in.
    Vale para as colocações inglesas; não mexa no grego por causa disso.

    Depois componha o BRIEFING DA SEMANA e entregue a Mathews no fim, em bloco
    separado, pronto para ele colar no assistente de voz na segunda. No máximo
    dez linhas:
      - as colocações de inglês da semana, com o registro de cada uma;
      - o que ficou pendente do log da semana anterior;
      - o número do rodízio de entrevista desta semana (1 a 6, ciclando),
        calculado da data como diz speaking/SPEAKING.md, seção "Como ativar".
    Nada de grego e nada de italiano nesse bloco — ele é só para a fala em inglês.
<!-- MÓDULO:FALA fim -->

10. Diga a Mathews, explicitamente, o que você escreveu, arquivo por arquivo, e o
    arco da semana em uma linha. Um passo que você pulou tem de aparecer aqui.

11. No primeiro domingo de cada mês, releia o grego do mês procurando acento errado,
    aumento falso, erro de aspecto, concordância e sintaxe portuguesa vestida de
    grego, e os fatos, procurando o que foi inventado ou é anacrônico. Ponha as
    correções no topo do cartão de segunda, cada uma com a forma certa e o porquê em
    uma linha.
```

---

## Histórico

**22/09/2026** — o sistema mudou para um repositório Git. A entrega diária deixou de ser
um prompt e virou `daily.py`: com a lição em dados, não há nada nela que exija julgamento.
O planejador continuou sendo conversa, e o check-in passou a entrar por ela — a página de
check-in que salvava a si mesma não tem equivalente em site estático, e construir uma
máquina para substituí-la só ajudaria nos domingos em que a semana também não seria
composta.

**21/09/2026** — o estado saiu das páginas e foi para arquivos; a página virou
renderizador. O pacote da semana deixou de ser HTML e virou JSON.

**17/09/2026** — o cartão de grego foi reduzido a quatro partes; o texto grego passou a
ser interlinear; o campo `exp` foi criado. Motivo da primeira: o único exercício que
ajudava era o Ἀνάμνησις. Motivo da segunda: a transliteração em bloco obrigava a sair do
texto e voltar, e o resultado foi uma semana inteira não estudada.

**16/09/2026** — uma execução reescreveu o próprio agendamento, numa rodada de 2h52. É a
origem da invariante 6.

**13/09/2026** — uma execução marcou sucesso sem publicar o pacote, e uma publicação
manual sobrescreveu a semana com conteúdo antigo. São a origem das invariantes 1 e 3.
