São nove horas da manhã no ambulatório de glaucoma de um hospital oftalmológico. O paciente senta na cadeira do exame, faz uma tonometria de aplanação e o médico anota uma pressão intraocular, a PIO, de 24 milímetros de mercúrio no olho direito e 18 no olho esquerdo. Minutos depois, esse mesmo paciente atravessa o corredor, passa numa tomografia de coerência óptica, a OCT, do nervo óptico e faz uma campimetria computadorizada. Na saída, pega um colírio antiglaucomatoso na farmácia do hospital, enquanto o faturamento dispara a guia no padrão TISS com o código TUSS certinho.

Aí você me pergunta: tá, professor, se todos esses registros entraram nos computadores do mesmo hospital, na mesma manhã, então a inteligência artificial da clínica já enxerga tudo, né? Bah, quem dera fosse assim tão simples. Na prática, o computador continua completamente cego. Cada setor gravou a própria parte numa tabela isolada ou num campo de texto livre entupido de abreviações caseiras que só a recepcionista ou o plantonista entendem.

Pensa comigo no estrago silencioso que nasce dessa bagunça. Um agente de inteligência artificial até consegue ler os números soltos lá no banco, mas ele não consegue garantir que aqueles 24 milímetros de mercúrio aconteceram exatamente no mesmo olho que mostrou perda de fibras nervosas na OCT. Pior ainda: o sistema pode deixar a farmácia entregar um colírio betabloqueador pra um paciente asmático e perder o fio da meada entre o atendimento real e a cobrança mandada pro plano de saúde. Faz sentido para você?

E quando a diretoria resolve botar ordem nessa casa criando uma ontologia corporativa, aparece a segunda pegadinha. A equipe abre o editor de ontologias no primeiro dia, toda empolgada, jurando que vai transcrever o esquema inteiro do ERP do hospital e toda a anatomia ocular dos livros de medicina numa tacada só. Duas semanas depois tá todo mundo atucanado, brigando em reunião pra decidir até qual camada microscópica da retina vale desenhar, misturando regra passageira de plano de saúde com definição clínica permanente. No fim das contas, o projeto empaca e vira um diagrama bonito que morre esquecido numa pasta.

Então como é que a gente pega essa língua solta do dia a dia hospitalar e transforma em lógica verificável por máquina, sem cair na paralisia de querer modelar o universo inteiro? E o que separa uma ontologia que aguenta anos de lida em produção de um rascunho caríssimo que ninguém usa? Vamos desvendar essa engenharia passo a passo.

## A origem da engenharia ontológica

Pra entender como resolver a torre de Babel dentro de um hospital, a gente precisa voltar lá pro começo da década de 1990, em Palo Alto, na Califórnia. Naquela época, a Universidade de Stanford já tinha uma história pesada com inteligência artificial na medicina, vinda desde os anos 1970, quando Edward Shortliffe criou o lendário sistema MYCIN pra diagnosticar infecções bacterianas no sangue. Dentro do Laboratório de Sistemas de Conhecimento de Stanford, um cientista da computação formado em Massachusetts chamado Thomas Gruber enfrentava uma peleia milionária no programa de compartilhamento de conhecimento financiado pela agência americana DARPA.

Qual era o problema que tirava o sono do Gruber? Vários laboratórios universitários tavam construindo programas inteligentes cheios de conhecimento técnico, mas cada equipe inventava o seu próprio vocabulário interno. Quando um laboratório queria trocar informações com outro, o custo de tradução ficava quase igual ao custo de reescrever o sistema do zero. Era um baita desperdício de tempo e dinheiro.

Em 1993, Thomas Gruber publicou um artigo histórico propondo uma abordagem de tradução pra especificações portáteis de ontologias, e soltou a frase que virou pedra de toque da ciência da computação: uma ontologia é uma especificação explícita de uma conceitualização. Curiosidade boa pra você guardar: anos depois, lá em 2007, o mesmo Thomas Gruber ajudou a fundar a empresa Siri, levando essas ideias de representação de conhecimento pro bolso de milhões de pessoas quando a Apple comprou o projeto em 2010. Olha só como a teoria pesada acaba parando dentro do celular que a gente usa todo dia.

Só que a frase de 1993 ainda ganhou dois reforços decisivos do outro lado do Atlântico. Em 1997, o holandês Willem Nico Borst, na Universidade de Twente, acrescentou uma condição essencial: a conceitualização precisa ser compartilhada por uma comunidade, jamais inventada no segredo de uma sala fechada. E logo depois, em 1998, Rudi Studer, Richard Benjamins e Dieter Fensel bateram o martelo na definição clássica que atravessou gerações: uma ontologia é uma especificação formal e explícita de uma conceitualização compartilhada.

Guarda bem essas duas palavrinhas, tá? Formal significa escrita num formato lógico que a máquina consegue ler e verificar sem depender de interpretação humana. Compartilhada significa acordo coletivo de significado. É por isso que pesquisadores de peso como Riichiro Mizoguchi, Giancarlo Guizzardi e Seiji Isotani batem na mesma tecla há anos: uma ontologia é radicalmente diferente de um dicionário de rótulos soltos. Ela organiza o significado real dos conceitos e as leis lógicas que governam como esses conceitos se relacionam. Tá claro para você até aqui?

## Os quatro blocos da metodologia CRIA

Pois bem, como a gente tira essa definição bonita do papel e transforma num plano concreto de engenharia? Em 2006, lá em Sófia, na Bulgária, o engenheiro Atanas Kiryakov, fundador da Ontotext e uma das mentes por trás do motor semântico GraphDB, formalizou a estrutura que sustenta a metodologia CRIA. CRIA é uma sigla fácil de gravar que junta quatro peças: Classes, Relações, Instâncias e Axiomas.

Você deve estar pensando assim: professor, lá vem um monte de letrinha matemática pra complicar a minha vida, né? Capaz! Pensa na construção e no funcionamento de uma ala inteira do hospital oftalmológico, e você vai enxergar os quatro blocos na hora.

Primeiro, você define as grandes categorias do lugar: Paciente, Olho, Exame de Tonometria, Tomografia de Coerência Óptica, Colírio, Guia de Faturamento. Essas categorias gerais são as Classes, o bloco C. Depois, você define as conexões válidas entre essas categorias: um exame tem um paciente, mede a lateralidade de um olho, usa um código de exame e gera um item de faturamento. Essas ligações nomeadas são as Relações, o bloco R.

Aí o hospital abre as portas às oito da manhã e os casos de carne e osso entram na recepção. O Paciente 101, aquela aferição de número 9041 feita às nove horas, o frasco específico de colírio entregue no balcão da farmácia. Esses casos reais, com nome e endereço no mundo, são as Instâncias, o bloco I. Por fim, entra a peça que dá cérebro pro conjunto inteiro: as regras lógicas assumidas como verdades permanentes do domínio, como decretar que olho direito e olho esquerdo jamais podem ser a mesma coisa, ou que qualquer aferição de pressão acima de certo valor coloca o paciente no grupo de hipertensão ocular. Essas regras são os Axiomas, o bloco A.

Nas Lógicas de Descrição, que dão a base matemática pro raciocínio automático, esses quatro blocos se arrumam dentro de três caixas separadas. A primeira é a TBox, a caixa terminológica, onde moram as Classes, a hierarquia dizendo quem é subtipo de quem, as assinaturas das relações entre classes e as assinaturas dos atributos que ligam uma classe a um número ou a uma data. A segunda é a RBox, a caixa de papéis, que guarda a hierarquia das próprias relações e as propriedades algébricas delas, dizendo se uma ligação é transitiva, simétrica, funcional ou inversa de outra. A terceira é a ABox, a caixa de asserções, que registra os fatos concretos de cada indivíduo atendido no dia. Entendeu?

Agora presta atenção num detalhezinho que divide o mercado inteiro ao meio. Quando uma equipe concentra quase todo o trabalho só na árvore de classes e em algumas ligações simples, ela tá construindo uma ontologia leve, que funciona bem como catálogo organizado pra busca e navegação. Já quando a equipe mergulha de cabeça no bloco de Axiomas pra formalizar restrições lógicas rígidas e definições automáticas de pertencimento, ela entra no território das ontologias pesadas.

E aqui não tem ilusão: em 1996, num artigo clássico publicado na revista Knowledge Engineering Review, Mike Uschold, vindo da Universidade de Edimburgo e depois da Boeing, junto com Michael Grüninger, da Universidade de Toronto, avisaram com todas as letras que escrever axiomas formais é a etapa mais difícil de toda a engenharia ontológica. Por quê? Porque cada axioma novo dá mais poder de dedução pra máquina, mas também aumenta a chance de nascer uma contradição escondida e faz o tempo de processamento disparar. Essa conta matemática obrigou quem criou os padrões da Web a negociar direto com os limites do computador.

## A pilha W3C e perfis OWL

Mas como é que essa teoria saiu dos laboratórios fechados e virou padrão internacional? Entra em cena o World Wide Web Consortium, o W3C, o consórcio criado em 1994 no MIT por Tim Berners-Lee pra padronizar a Web aberta. A pilha técnica do W3C empilha linguagens em camadas bem claras.

No chão dessa pilha fica o Resource Description Framework, o RDF. Ele grava qualquer afirmação em forma de triplas direcionadas com sujeito, predicado e objeto, usando identificadores globais chamados IRIs, os Identificadores Internacionais de Recursos, pra garantir que um código de doença ou de paciente signifique a mesma coisa em Porto Alegre, em São Paulo ou em Tóquio. Logo em cima do RDF vem o RDF Schema, o RDFS, entregando as ferramentas mínimas pra declarar que uma classe é subclasse de outra, que uma propriedade especializa outra, e pra apontar o domínio e a imagem das ligações.

Só que pra escrever axiomas pesados no bloco A e na RBox, o RDFS fica curto demais. É aí que entra a Web Ontology Language, na sua segunda geração, a OWL 2, apoiada numa Lógica de Descrição decidível conhecida pela sigla SROIQ com tipos de dados. Só que tem um probleminha matemático gigante aí no meio, sabe? A expressividade completa da OWL 2 DL cobra um tempo de cálculo que, no pior caso, explode de forma duplamente exponencial. Se você soltar uma terminologia médica gigante num motor sem freio, o servidor passa horas pensando enquanto o paciente mofa na sala de espera.

Pra resolver essa peleia entre poder lógico e velocidade real, o W3C recortou a OWL 2 em três perfis tratáveis em tempo polinomial. Cada perfil faz uma troca consciente: abre mão de certos recursos lógicos pra entregar velocidade garantida num tipo específico de trabalho.

Vamos lá pro primeiro perfil, o OWL 2 EL. Ele nasceu em 2005 na Universidade Técnica de Dresden, na Alemanha, do trabalho de Franz Baader, Sebastian Brandt e Carsten Lutz sobre a família lógica EL mais mais. Esse perfil decide consistência, hierarquia de classes e checagem de instâncias em tempo polinomial. Qual foi o preço que ele pagou pra ficar tão rápido? Proibiu negação de classes, disjunção livre, quantificação universal e propriedades inversas.

Aí você pode pensar: tá, professor, cortou um monte de coisa, isso serve pra alguma aplicação séria de verdade? Barbaridade, serve pro maior vocabulário médico do planeta! A SNOMED CT, que é a terminologia clínica mais completa da medicina, começou lá em 1965 quando o Colégio de Patologistas Americanos criou a nomenclatura SNOP com quatro eixos pra classificar biópsias, fundiu-se em 1999 com os termos clínicos do serviço de saúde britânico e hoje soma mais de 360 mil conceitos ativos. Pra você ter uma ideia do tamanho desse bichão, se você escrevesse um conceito por linha de caderno, ia preencher mais de doze mil páginas sem pular linha. Pois usando OWL 2 EL, motores de raciocínio orientados a consequências como o ELK classificam todas essas 360 mil classes em poucos segundos.

Agora entra o segundo perfil, o OWL 2 QL. Esse nasceu também em 2005, na Itália, pelas mãos de Diego Calvanese, Giuseppe De Giacomo, Domenico Lembo, Maurizio Lenzerini e Riccardo Rosati entre Roma e Bozen-Bolzano, apoiado na família lógica DL-Lite. Ele restringe quantificadores existenciais complexos, igualdades e cadeias de propriedades pra entregar um truque valiosíssimo pro mundo corporativo: reescrever consultas feitas em SPARQL diretamente em SQL comum, rodando em cima dos bancos de dados relacionais que o hospital já tem funcionando há anos.

E tem ainda o terceiro perfil, o OWL 2 RL. Ele veio dos estudos de programas de lógica de descrição e linguagens de regras liderados em 2003 por Benjamin Grosof, Ian Horrocks, Raphael Volz e Stefan Decker. O OWL 2 RL proíbe axiomas existenciais que forçariam a máquina a inventar indivíduos anônimos que nem existem no banco, permitindo rodar motores de regras encadeadas pra frente em escala gigante. Percebe o padrão? Três perfis diferentes, três acordos calculados com a matemática pra ninguém ficar a pé em produção.

## Mundo aberto contra mundo fechado no hospital

Agora presta muita atenção, porque é exatamente aqui que a teoria lógica bate de frente com o chão real do hospital oftalmológico. Quando a gente leva a metodologia CRIA pra dentro da clínica, aparecem duas rupturas pesadas que derrubam até engenheiro experiente.

A primeira ruptura é o choque entre duas visões de mundo completamente opostas. Lá em 1978, na Universidade da Colúmbia Britânica, no Canadá, o cientista da computação Raymond Reiter formalizou a regra silenciosa que todo banco de dados relacional segue até hoje: a Suposição de Mundo Fechado, a CWA, baseada na Negação por Falha. Em 1980, o mesmo Reiter ainda fundaria a lógica de padrões. Num banco SQL clássico, a regra é seca: se um fato não tá escrito na tabela, ele é falso. E junto dela vem a Suposição de Nome Único, a UNA: dois códigos diferentes significam obrigatoriamente duas pessoas ou dois objetos diferentes.

Pois a OWL 2 chega e vira essa mesa inteira de ponta-cabeça. Como ela foi pensada pra Web aberta, onde nenhum computador detém todas as verdades do planeta ao mesmo tempo, a OWL 2 adota a Suposição de Mundo Aberto, a OWA, e rejeita a UNA. No mundo aberto, se uma informação não tá no grafo, o sistema nunca diz que ela é falsa; ele só diz que ainda não sabe. E sem nome único, dois códigos diferentes podem muito bem ser dois apelidos da mesma pessoa até alguém declarar explicitamente que eles são diferentes.

Você deve estar pensando assim: bah, professor, isso parece conversa filosófica de sala de aula, o que muda na prática do hospital? Olha o desastre que acontece se ninguém coloca defesa nesse ponto. Imagina que a integração entre o prontuário eletrônico e a agenda cirúrgica de catarata associou dois códigos diferentes, Paciente Maria e Paciente M Silva, ao mesmo leito do hospital, usando uma propriedade funcional que diz que cada leito só cabe um paciente por vez.

O que o programador acostumado com SQL acha que vai acontecer? Ele acha que o sistema vai apitar um erro vermelho na tela avisando que o leito tá ocupado em duplicidade. Só que o raciocinador OWL, sem uma regra dizendo que Maria e M Silva são pessoas diferentes, olha pro leito e pensa com a frieza de um lógico: se esse leito só comporta uma pessoa e os dois códigos tão deitados nele, então Maria e M Silva são a mesma mulher! Sem disparar um único alarme, o sistema infere equivalência de identidade entre os dois IRIs e funde dois prontuários de pessoas distintas num só. É de cair os butiá do bolso, né?

Agora vira a moeda pro outro extremo pra ver como o radicalismo oposto também mata. Imagina a farmácia do hospital aplicando uma suposição de mundo fechado ingênua em cima de uma tabela de alergias. A Dona Maria foi transferida às pressas de outra clínica, e na correria da admissão ninguém preencheu a ficha de alergias dela ainda. A tabela tá em branco. Se o sistema da farmácia usar mundo fechado cego, ele olha pro campo vazio e decreta: não tem registro, logo Dona Maria não tem alergia nenhuma! E libera na hora um colírio que pode desencadear uma crise pesada na paciente. Faz sentido para você como nenhum dos dois extremos resolve tudo sozinho?

## Relações múltiplas e a ontologia do olho

A segunda ruptura estrutural que aparece na metodologia CRIA é de geometria pura. Na OWL 2 e no RDF clássico, toda relação tem aridade estritamente binária. Em português bem claro: cada ligação só conecta dois pontos por vez, um sujeito de um lado e um objeto do outro. Só que um exame médico nunca tem só dois pedaços! Aquela aferição de PIO das nove da manhã amarra ao mesmo tempo o paciente, o olho direito ou esquerdo, o número 24,0, a unidade em milímetros de mercúrio, o aparelho de tonometria, o médico e o horário.

Tenta imaginar a cena comigo. Você tem seis peças espalhadas na mesa e só recebeu uns barbantes curtinhos que amarram duas pontas por vez. Como é que você junta as seis peças sem virar um nó cego? Você coloca uma argola no meio da mesa e amarra cada peça nessa argola central. Na engenharia de ontologias, essa argola tem um nome bonito: reificação por classe-evento. O próprio evento da aferição vira um nó de primeira classe no grafo, e daí puxa uma ligação direta pro paciente, outra pro olho, outra pro valor numérico, outra pro código do exame e outra pro item de faturamento.

Claro que a literatura oferece outros quatro caminhos pra resolver esse aperto, cada um com sua conta. A SNOMED CT usa grupos de relacionamento internos pra garantir que o achado clínico fique grudado no lado anatômico certo. A reificação padrão original do RDF cria um nó intermediário de declaração pra cada tripla, mas tem um defeito pesado: ela multiplica por quatro o volume de triplas do grafo. Pensa bem: mil exames simples viram um trambolho de quatro mil declarações extras que deixam as consultas lentas. Os Named Graphs botam um envelope em volta de um pacote inteiro de triplas. E o RDF 1.2 com o RDF-star deixam você citar uma tripla inteira dentro de outra, chegando bem perto dos chamados Labeled Property Graphs, os LPGs, como o banco Neo4j, onde cada aresta carrega pares chave-valor direto no traço. Mesmo assim, traduzir dados entre RDF 1.2 e LPGs exige algoritmos dedicados conhecidos como Structural, Direct ou Fold, sempre com alguma expansão de nós ou perda controlada de estrutura.

Agora vamos ver como essa engrenagem ganha carne e osso na produção do nosso hospital oftalmológico. Na hora de montar as Classes, o bloco C, a equipe não sai inventando categorias do vento. Ela alinha o modelo a uma ontologia de topo consolidada na biomedicina: a Basic Formal Ontology, a BFO, adotada pelo consórcio OBO Foundry e pela Ontology for General Medical Science, a OGMS. Essa escolha se diferencia de escolas de pegada cognitivo-linguística como a DOLCE ou de ontologias amplas de senso comum como a SUMO.

Por que a BFO é tão querida na medicina? Porque ela risca uma linha dura no chão entre dois tipos de existência: Continuant e Occurrent. Continuant é tudo aquilo que existe por inteiro em qualquer instante que você tirar uma foto, como o paciente, o cristalino, o nervo óptico e o frasco de colírio. Occurrent é tudo aquilo que acontece e se desenrola ao longo do tempo em fases, como uma cirurgia de facoemulsificação no centro cirúrgico ou uma sessão de campimetria. Misturar uma cirurgia com uma lente intraocular na mesma gaveta vira uma bagunça danada nas consultas históricas do prontuário. Com a BFO, essa confusão morre na raiz.

Em cima dessa fundação, os códigos da SNOMED CT, do LOINC (criado lá em 1994 pelo Instituto Regenstrief em Indianápolis sob liderança de Clement McDonald pra organizar exames em seis eixos rigorosos de componente, propriedade, tempo, sistema, escala e método), do RxNorm da Biblioteca Nacional de Medicina americana e das tabelas TUSS da ANS param de ser textos mortos jogados numa coluna. Eles viram recursos de primeira classe ligados por propriedades de objeto. E quando o hospital conversa com servidores terminológicos no padrão HL7 FHIR, três engrenagens trabalham em conjunto: o CodeSystem guarda os códigos oficiais, o ValueSet recorta listas válidas filtradas pela linguagem de restrição ECL da SNOMED CT, e o ConceptMap traduz códigos entre padrões diferentes usando a operação padronizada de tradução.

Na sintaxe Turtle, aquela reificação por classe-evento fica limpinha de ler. A gente cria a instância Aferição PIO 9041 do tipo Tonometria de Aplanação e liga direto nela o Paciente 101, a lateralidade Olho Direito, o valor decimal 24,0, a unidade milímetros de mercúrio, o código LOINC de tonometria e o item de faturamento TUSS da consulta oftalmológica. E nos Axiomas, o bloco A, entra o verdadeiro pulo do gato da lógica: separar condição apenas necessária de condição necessária e suficiente.

Olha só a diferença na prática. Se eu digo que todo paciente com hipertensão ocular é um paciente, isso é só condição necessária; o computador não descobre ninguém sozinho. Mas se eu declaro por equivalência de classe que paciente com hipertensão ocular equivale a todo paciente que possui alguma aferição de PIO elevada, na hora que a aferição de 24 milímetros de mercúrio entra no grafo, raciocinadores como o ELK ou o HermiT classificam o Paciente 101 automaticamente na fila prioritária do glaucoma! Já em Cypher sobre um banco LPG, você escreve aquela ligação entre paciente e tonometria botando lateralidade e valor direto na aresta. Fica curtinho e gostoso de enxergar, tá? Só que você abre mão da inferência taxonômica nativa da OWL 2 e dos IRIs globais da Web.

## O padrão de fechamento localizado na prática

Então como é que a engenharia hospitalar doma ao mesmo tempo o perigo de fundir Maria com M Silva no mundo aberto e o perigo de liberar colírio pra asmática num mundo fechado apressado? Aplicando o Padrão de Fechamento Localizado numa fila sequencial rígida.

Funciona exatamente como a triagem na porta de um hospital bem gerido. Os dados que saem dos bancos relacionais legados, seja virtualizados ao vivo como Virtual Knowledge Graphs, os VKGs, usando mapeamento R2RML no motor Ontop sob OWL 2 QL, seja materializados em lote usando RML e RML-star a partir dos arquivos JSON e XML dos aparelhos de OCT, não entram direto no grafo clínico principal. Primeiro, toda tripla bate obrigatoriamente num portão fechado escrito em SHACL, a linguagem de validação recomendada pelo W3C em 2017.

Imagina o segurança da portaria segurando um checklist de ferro na mão. A forma SHACL da tonometria de aplanação olha pra cada aferição que tenta passar e exige duas coisas sem conversa: contagem mínima de um e máxima de um pra lateralidade, aceitando exclusivamente olho direito ou olho esquerdo, e pelo menos um valor de PIO obrigatoriamente tipado como número decimal. Chegou um exame sem marcação de olho direito ou olho esquerdo? O portão barra na hora e desvia o registro pra uma quarentena humana.

Só depois que os dados passam limpos pelo crivo da SHACL é que eles entram no grafo clínico principal. E aí, fora da linha de atendimento em tempo real, um raciocinador OWL como ELK, HermiT ou RDFox roda quietinho em modo offline e grava todas as conclusões deduzidas num Named Graph separado só pra inferências.

Pensa nos três ganhos que essa fila sequencial entrega de uma vez só. Primeiro, o médico no consultório nunca fica esperando o raciocinador pensar enquanto atende o paciente. Segundo, você evita aquelas explosões malucas de nós em branco criadas por restrições existenciais em ciclo. Terceiro, você escapa de uma muralha pesada da teoria da computação: tentar validar SHACL misturado ao mesmo tempo com inferência OWL sobre fragmentos expressivos como Horn ALCHIQ empurra o problema pra complexidade EXPTIME completa na carga combinada e PTIME completa em dados, congestionamento certo se não houver reescrita prévia das restrições. O portão fechado limpa a entrada; a lógica aberta trabalha tranquila lá dentro. Beleza?

Só que ter a estrutura CRIA bonitinha e o portão de fechamento localizado no papel ainda não resolve o maior motivo pelo qual projetos de ontologia morrem nas empresas. Porque na segunda-feira de manhã, com quatro ambulatórios diferentes pedindo coisas ao mesmo tempo, por onde diabos a equipe começa sem enlouquecer?

## Metodologia 101 e recorte de escopo

Para ser bem sincero, quem já sentou numa reunião pra unificar dados de vários setores de uma mesma instituição conhece aquela vontade maluca que dá no primeiro dia. O pessoal do glaucoma, do estrabismo, da retina, da catarata, do centro cirúrgico, da farmácia e do faturamento TISS e TUSS senta na mesma mesa querendo alimentar painéis gerenciais e agentes de GraphRAG. E qual é o primeiro impulso? Abrir o editor e tentar modelar o hospital inteiro de cabo a rabo de uma vez só. É receita garantida pro desastre.

A área de engenharia de ontologias levou uma década inteira levando pancada até sistematizar como escapar dessa paralisia. Em 1995, lá na Universidade de Toronto, Michael Grüninger e Mark Fox criaram no projeto TOVE, o Toronto Virtual Enterprise, uma sacada simples que mudou o jogo: antes de desenhar uma única classe, escreva as questões de competência. São perguntas concretas, em linguagem natural, que definem o contrato exato do que a ontologia tem obrigação de responder.

Dois anos depois, em 1997, na Universidade Politécnica de Madrid, Mariano Fernández-López, Asunción Gómez-Pérez e Natalia Juristo lançaram a METHONTOLOGY, trazendo da engenharia de software um ciclo de vida organizado com especificação, conceitualização, formalização, implementação, avaliação e manutenção. Então, em março de 2001, no relatório técnico KSL zero um traço zero cinco da Universidade de Stanford, Natalya Noy e Deborah McGuinness empacotaram toda essa sabedoria prática num manual que educou o mundo inteiro: a Metodologia 101.

Aproveita e guarda uma correção histórica tri boa pra você nunca escorregar numa roda de conversa técnica. Muita gente jura de pé junto que o guia 101 de Stanford usava a famosa Ontologia de Pizzas como exemplo. Capaz! O guia 101 de Noy e McGuinness em 2001 usava vinhos e harmonização de comida como domínio didático pra modelagem baseada em quadros. A celebérrima Ontologia de Pizzas só nasceu três anos depois, em 2004, lá na Universidade de Manchester, na Inglaterra, criada por Matthew Horridge, Robert Stevens, Nick Drummond e a turma do projeto CO-ODE pra ensinar OWL e Lógicas de Descrição no Protégé. Cada uma no seu lugar certinho.

Mais tarde, essa família metodológica ganhou ainda dois reforços de peso. Em 2012, Mari Carmen Suárez-Figueroa publicou em Madrid a Metodologia NeOn, especializada em montar redes colaborativas de ontologias reaproveitáveis. E em 2014, aqui no Brasil, lá na Universidade Federal do Espírito Santo, em Vitória, Ricardo de Almeida Falbo, trabalhando no mesmo polo brilhante de Giancarlo Guizzardi, criador da ontologia de fundamentação UFO e da linguagem OntoUML, lançou o método SABiO. A grande sacada do SABiO é separar nitidamente a ontologia de referência, desenhada pra humanos entenderem o domínio com fidelidade total, da ontologia operacional em OWL, otimizada pra máquina rodar rápido.

Mas voltando pra Metodologia 101 de Noy e McGuinness: ela se apoia em três princípios que derrubam qualquer perfeccionismo acadêmico. Primeiro, não existe uma única forma certa de modelar um domínio; o melhor desenho depende sempre da aplicação e das perguntas que você quer responder. Segundo, construir ontologia é sempre iterativo, começando por um protótipo enxuto e testável que evolui em ciclos curtos entre engenheiros e oftalmologistas. Terceiro, classes e relações devem espelhar objetos e ações de verdade no vocabulário da clínica: os substantivos do dia a dia viram classes, e os verbos viram relações. Faz sentido?

## Sete passos e armadilha RDFS

Na prática, a Metodologia 101 anda por uma escada clara de sete passos. Vamos subir cada degrau olhando pro nosso hospital oftalmológico.

O primeiro passo é delimitar domínio e escopo. E repara num pontinho que quase todo mundo esquece: tão importante quanto escrever o que entra no modelo é assinar embaixo do que fica expressamente fora. No nosso hospital, entram eventos clínicos oftalmológicos, lateralidade olho direito e olho esquerdo, prescrições de colírios, alocação de salas cirúrgicas e vinculação TISS e TUSS. Ficam fora, por escrito, a contabilidade patrimonial do prédio e a pesquisa de genômica molecular.

E como é que você testa se o escopo fechou? Transformando cada questão de competência num teste executável de verdade. Pega esta pergunta real de segurança clínica: quais pacientes do ambulatório de glaucoma com PIO maior ou igual a 21 milímetros de mercúrio em olho direito ou esquerdo nos últimos 90 dias receberam prescrição de colírio betabloqueador apesar de terem histórico de asma? Essa pergunta sai do papel e vira na hora uma consulta SPARQL com comando SELECT e filtro FILTER verificando se a pressão é maior ou igual a 21. Se a consulta não roda limpo ou precisa de malabarismo, o defeito tá no esquema da ontologia.

O segundo passo da escada é sagrado: reutilize o que já existe antes de sair inventando vocabulário próprio. Na saúde, isso quer dizer abraçar SNOMED CT, LOINC, RxNorm e adotar a modelagem em dois níveis da norma ISO 13606 e do padrão openEHR, idealizado por Thomas Beale e Sam Heard. O openEHR faz uma jogada genial pra vencer o chamado impedance mismatch, aquele atrito chato entre bancos relacionais engessados e modelos clínicos que mudam toda hora: ele separa um modelo técnico de referência bem estável lá embaixo de arquétipos clínicos mantidos pelos próprios médicos no repositório colaborativo Clinical Knowledge Manager, o CKM.

Daí a gente avança pros passos três, quatro e cinco. No terceiro passo, você enumera todos os termos relevantes do domínio sem ficar censurando ou organizando ainda. No quarto, você monta a hierarquia de classes, escolhendo ir de cima pra baixo, de baixo pra cima ou do meio pra fora, começando pelos conceitos mais vivos da rotina como consulta, exame e prescrição. E olho vivo pra dois tombos clássicos nesse quarto passo: evitar herança múltipla bagunçada e nunca confundir relação de subtipo com relação de parte e todo. A córnea é parte do globo ocular; ela jamais é um tipo de globo ocular. Você está entendendo essa diferença?

No quinto passo entram as propriedades: atributos próprios do objeto, atributos trazidos pelo contexto, partes estruturais e vínculos entre indivíduos. No sexto passo, a equipe especifica as facetas de cada propriedade, como cardinalidade, tipo de dado, domínio e imagem. E no sétimo passo, bota instâncias reais do hospital dentro do esquema pra ver se tudo encaixa sem ranger.

Agora segura esse detalhezinho do sexto passo porque ele já derrubou muita gente boa vinda do SQL. Muita equipe configura domínio e imagem no RDFS esperando que o sistema funcione como um fiscal de preenchimento e rejeite dados errados. Só que sob mundo aberto, acontece o oposto! Imagina que um bug na farmácia amarre a propriedade de lateralidade ocular num frasco de colírio. O raciocinador não rejeita o dado. Ele olha pra regra de domínio com a maior cara de pau e conclui: bom, se a lateralidade pertence à classe Aferição de PIO e esse frasco de colírio tem lateralidade, então esse colírio também é uma aferição de pressão intraocular! E polui todo o grafo sem piscar. Por isso, qualquer checagem estrutural de integridade fica separada em arquivos SHACL fora da ontologia lógica.

## Governança FAIR e quarentena em produção

Aí você me diz: tá, professor, passei pelos sete passos, publiquei a versão um no Protégé, agora posso ir pra casa descansar, né? Ih, rapaz, quem dera! A versão um é só o aquecimento da peleia. Num hospital vivo, os protocolos mudam todo trimestre, a SNOMED CT lança atualização todo mês e a ANS revisa a tabela TUSS periodicamente. Se não existir governança contínua, a sua ontologia vira um puxadinho perigoso em menos de um ano.

É por isso que a engenharia moderna junta a Metodologia 101 com os princípios FAIR, sigla pra Encontrável, Acessível, Interoperável e Reutilizável, consolidados em 2016 por Mark Wilkinson e um consórcio internacional na revista Scientific Data. Hospitais e empresas maduras partem a ontologia em duas camadas com ritmos diferentes.

No centro mora a ontologia núcleo compartilhada, cercada de metadados rigorosos: quem escreveu, qual a licença, quem é o responsável técnico, quem é o dono de negócio e controle explícito de versões na OWL, registrando identificador de versão, versão anterior, o que mantém compatibilidade retroativa, o que quebra compatibilidade e quais termos ficaram obsoletos. Nas bordas rodam ontologias locais de casos de uso específicos, que evoluem rápido até que os pedaços maduros passem por revisão formal e subam pro núcleo.

Essa governança separa com régua firme o que é evolução aditiva inofensiva, tipo incluir uma nova classe diagnóstica ou uma propriedade opcional, do que é mudança disruptiva, como renomear conceito já publicado, mudar o sentido de uma relação ou apagar propriedade que outros sistemas já consultam. Toda atualização passa por esteiras automatizadas de liberação. Se um portão devolver o veredito de rejeição, a publicação fica barrada na hora.

E o que esses portões rodam nos bastidores? Primeiro, checagem completa de consistência lógica. Segundo, um pente-fino automático de antipadrões usando o Ontology Pitfall Scanner, o famoso OOPS, criado em 2014 por María Poveda-Villalón, Asunción Gómez-Pérez e Mari Carmen Suárez-Figueroa lá em Madrid, que vasculha a ontologia contra um catálogo de 41 armadilhas conhecidas, desde criar sinônimos duplicados como classes irmãs até esquecer propriedades inversas, separadas por gravidade crítica, importante e menor. Terceiro, geração automática de documentação limpa via WIDOCO, ferramenta criada por Daniel Garijo em 2017, somada à visualização gráfica no WebVOWL.

Agora olha o que acontece nos quatro ambulatórios quando entram os grandes modelos de linguagem pra ajudar a ler protocolos clínicos escritos em texto corrido. Se você soltar um modelo de linguagem sem coleira, na segunda-feira ele lê um documento e inventa a relação trata; na terça-feira ele lê outro protocolo e inventa a relação indicadaPara pro mesmíssimo vínculo clínico. Em duas semanas, o modelo recriou a bagunça lexical que você passou meses limpando!

A solução em produção chama-se indução incremental com fila de quarentena. O comando enviado ao modelo de linguagem restringe a extração estritamente ao vocabulário já aprovado. Se o modelo topa com uma relação realmente nova no texto médico, ele manda a sugestão com justificativa direto pra fila de quarentena. Ali, curadores humanos olham com calma, fundem sinônimos, promovem novas ligações legítimas ou rebaixam o termo pra um simples atributo de nó, até o vocabulário atingir saturação semântica.

Já nos sistemas transacionais relacionais do hospital, como a agenda cirúrgica, o estoque da farmácia e as guias TISS, o papel da inteligência artificial fica ainda mais contido: o modelo só entra na fase de projeto sugerindo mapeamentos dentro da quarentena. Assim que a equipe aprova o mapeamento R2RML, a IA sai completamente de cena e o duto determinístico converte cada novo registro do hospital em triplas em poucos milissegundos. Sem surpresa e sem custo de token por paciente.

Por fim, pra garantir que diretrizes clínicas divergentes, prontuários vivos e sugestões em quarentena nunca se misturem, cada contexto fica isolado no seu próprio Named Graph com semântica isolada. E cada alteração ou síntese ganha uma trilha de auditoria completa no padrão W3C PROV-O, mapeado pro recurso de proveniência do HL7 FHIR com entidades, atividades, agentes, associações qualificadas, planos de execução, especializações, alternâncias e pacotes assinados.

Lá na ponta final dessa cadeia, os agentes de inteligência artificial conectados por servidor MCP recebem apenas ferramentas somente leitura, como checar se uma pergunta é respondível e executar consultas, ficando posicionados sempre depois das barreiras SHACL e da materialização OWL versionada em integração contínua. Qualquer mudança na TBox roda a checagem de consistência de novo, rematerializa inteiro o grafo de inferências e liga o monitoramento de anomalias antes de liberar um único dado pro consultório. Tá claro para você como o método segura a engenharia de pé?

Só que desenhar toda essa disciplina metodológica puxa imediatamente a próxima pergunta prática: quais ferramentas reais colocam essa máquina pra girar no computador do engenheiro, como surgiu o editor que domina a área há quase quarenta anos e o que acontece agora que gigantes da inteligência artificial decidiram desafiar toda a pilha clássica do W3C? É pra essa arena que a gente vai agora.

## O editor nascido na quimioterapia de Stanford

Volta comigo lá pro corredor entre os ambulatórios de glaucoma, retina, estrabismo e catarata do nosso hospital oftalmológico. O plano metodológico da CRIA e da Metodologia 101 tá redondinho no papel, mas na hora de transformar desenho conceitual em software rodando em produção, estoura um entrevero imediato. Cada máquina e cada departamento do hospital falam uma língua completamente diferente.

Olha só a salada que existe ali dentro. O tomógrafo de coerência óptica, o OCT, exporta um rótulo criptografado de fábrica dizendo afinamento da camada de fibras nervosas no olho direito. O prontuário eletrônico do paciente, o PEP, grava o diagnóstico em texto solto como glaucoma primário de ângulo aberto no olho direito. A farmácia hospitalar amarra o colírio Latanoprosta na concentração de 0,05 miligrama por mililitro a um código interno de prateleira. E o setor de faturamento dispara guias de tonometria de aplanação sem nem diferenciar olho direito de olho esquerdo.

Aí você me pergunta: tá, professor, e se eu jogar uma consulta analítica ou um agente de inteligência artificial direto em cima desses nomes crus de tabela? Vai pro vinagre na primeira hora! O sistema soma medição do olho direito com medição do olho esquerdo ou simplesmente pula exames que tavam arquivados com outro rótulo. Pra sair dessa enrascada sem gastar rios de dinheiro escrevendo código manual infinito, a engenharia precisa de ferramentas de autoria e integração que aguentem o tirão.

E a história da ferramenta mais usada no mundo pra essa lida não começou na oftalmologia, não. Ela nasceu numa ala de oncologia da Universidade de Stanford lá na década de 1980. Na década anterior, Edward Shortliffe e Bruce Buchanan tinham chamado a atenção da computação médica mundial com o MYCIN, um programa com cerca de 600 regras que diagnosticava infecções bacterianas no sangue com precisão parecida com a de médicos especialistas. Ele só não entrou na rotina dos hospitais porque naquela época digitar tudo em terminais lentos tomava tempo demais e ninguém tinha resolvido a responsabilidade jurídica do diagnóstico automatizado.

Pois nos anos 1980 surgiu o sucessor do MYCIN, um sistema especialista chamado ONCOCIN, feito pra ajudar oncologistas a seguir protocolos pesados de quimioterapia contra o câncer. O ONCOCIN funcionava muito bem na clínica, só que escondia um gargalo sufocante. Toda vez que a oncologia mudava um protocolo de tratamento, engenheiros do conhecimento precisavam passar semanas entrevistando médicos pra traduzir cada regra nova pra código simbólico na unha.

Foi no meio dessa peleia que apareceu Mark Musen, um médico formado pela Universidade Brown que tava fazendo doutorado em informática médica em Stanford sob orientação do próprio Shortliffe. Em 1987, Musen construiu um software chamado OPAL, um editor gráfico sob medida pra oncologia. Em vez de ficar esperando programador, o próprio médico preenchia formulários visuais com os termos que já usava no consultório, e o OPAL traduzia tudo sozinho pra base lógica do ONCOCIN.

Só que logo caiu a ficha pro Musen: imagina ter que programar um editor exclusivo igual ao OPAL pra cardiologia, depois outro pra pneumologia, depois outro pra oftalmologia? Não ia dar conta nunca! Então, entre 1987 e 1989, ele generalizou a ideia e criou o primeiro Protégé, pensado na origem como uma metaferramenta capaz de gerar editores visuais sob medida pra qualquer área da medicina. Hoje, quase quarenta anos depois, mantido pelo Centro de Pesquisa em Informática Biomédica de Stanford, o Protégé passou de trezentos mil usuários registrados pelo mundo inteiro, atendendo hospitais, bancos, indústria aeroespacial e governos. Baita trajetória, né?

### Do Protégé 5 à OWLAPI e aos raciocinadores

Pra aguentar quase quatro décadas sem virar peça de museu, o Protégé trocou de motor três vezes. No fim dos anos 1990, foi reescrito em Java como Protégé 2000, rodando de forma aberta em Windows, macOS e GNU Linux com base em quadros, exatamente o ambiente que alimentou a Metodologia 101 de Noy e McGuinness em 2001. Entre 2003 e 2004, quando o W3C tava prestes a oficializar a OWL, o engenheiro Holger Knublauch escreveu o plugin Protégé OWL e puxou a ferramenta pra dentro das Lógicas de Descrição.

Na geração moderna da série 5, exemplificada pelo Protégé 5.6.4 lançado em abril de 2024 e estudado por Sanches e Gomes, toda a engrenagem interna de manipulação de axiomas apoia-se na biblioteca Java OWLAPI na versão 4.5.29. A OWLAPI nasceu na Universidade de Manchester, na Inglaterra, pelas mãos de Matthew Horridge e Sean Bechhofer, consolidada em 2011 a partir do projeto europeu WonderWeb iniciado em 2003. Ela implementa inteiro o modelo estrutural da recomendação W3C OWL 2 de 2012 e já entrega leitores e escritores nativos pra Sintaxe Funcional, RDF em XML, OWL em XML, Turtle e Sintaxe Manchester.

Por que essa separação entre tela e biblioteca importa tanto? Porque o engenheiro consegue editar TBox, RBox e ABox ao mesmo tempo mantendo raciocinadores de Lógica de Descrição plugados direto na memória do computador. Dependendo do tamanho e da dureza lógica do projeto, você troca o motor ali dentro em dois cliques.

Tem o ELK, desenvolvido na Universidade de Oxford por Yevgeny Kazakov, Markus Krötzsch e František Simančík, que usa saturação orientada a consequências em tempo polinomial pro perfil OWL 2 EL. Tem o HermiT, também criado em Oxford por Rob Shearer, Boris Motik e Ian Horrocks, que usa o cálculo de hypertableau pra encarar a OWL 2 DL inteira sem estourar a memória tão fácil quanto os algoritmos antigos. E tem ainda o FaCT mais mais, criado em Manchester por Dmitry Tsarkov e Ian Horrocks, e o Pellet, nascido na Universidade de Maryland com Evren Sirin, Bijan Parsia e Bernardo Cuenca Grau.

Olha só como esse raciocinador plugado durante a edição livra o hospital oftalmológico de um tombo feio. Suponha que numa importação defeituosa da campimetria a propriedade funcional de lateralidade acabe apontando pra dois IRIs diferentes pro olho direito. Por causa da OWA e da ausência de UNA, sem um aviso explícito o raciocinador não apita erro nenhum; ele funde os dois códigos como se fossem a mesma coisa. Mas quando o modelador crava na TBox que olho direito e olho esquerdo são classes disjuntas, ou marca os indivíduos como diferentes, a colisão com a propriedade funcional explode a consistência na hora.

Pensa num prédio onde uma única rachadura numa viga principal derruba todos os andares de uma vez. Na lógica formal, esse desabamento tem um nome em latim que assusta até estudante veterano: ex falso quodlibet. Quer dizer que, se uma única contradição ficar escondida dentro da sua base lógica, a máquina passa a conseguir provar qualquer absurdo como verdadeiro, desde que um colírio cura perna quebrada até que olho esquerdo equivale a olho direito. Pra barrar esse caos, o serviço de explicação do Protégé, aprimorado na versão 5.6.4 com seleção flexível de justificativas, aponta exatamente o conjuntinho mínimo de axiomas que gerou a briga. Você conserta a raiz do problema em minutos. Faz sentido para você?

## Plugins, colaboração global e a CID-11 da OMS

Só que um editor instalado no notebook de um único engenheiro, por melhor que seja, não dá conta de governar um hospital inteiro nem de conversar sozinho com bancos transacionais pesados. É aí que o ecossistema de plugins em volta do Protégé vira o verdadeiro diferencial.

Começa por uma cena que todo mundo conhece: como você valida uma ontologia cheia de axiomas formais com um oftalmologista que nunca estudou Lógica de Descrição na vida? Se você mostrar código na tela pro médico, ele levanta da cadeira em cinco minutos. Pra resolver isso entram o plugin ProtégéVOWL e a versão web WebVOWL, criados por Steffen Lohmann e colegas em 2014 e 2015 e melhorados junto com Vitalis Wiens e Sören Auer em 2018. Eles desenham classes e propriedades na notação visual VOWL em grafos interativos orientados por força, que o médico entende batendo o olho. Ao mesmo tempo, utilitários como o OWLDoc e o LODE, criado em 2012 por Silvio Peroni, David Shotton e Fabio Vitali, geram documentação navegável em HTML direto das anotações de rótulo, comentário e fonte gravadas na ontologia.

Agora pensa no desafio seguinte: dezenas ou centenas de especialistas espalhados por unidades e países diferentes precisando editar a mesma ontologia juntos. Pra isso, Tania Tudorache, Jennifer Vendetti e Natalya Noy lançaram em Stanford o WebProtégé em 2008 e expandiram a plataforma em 2010. Ele leva a autoria direto pro navegador, com histórico de versões, discussões encadeadas presas em cada classe e um conector pronto pra API REST do repositório biomédico NCBO BioPortal. Com esse conector, a equipe puxa conceitos anatômicos da SNOMED CT ou medicamentos trazendo proveniência e conjuntos restritos de valores, seguindo diretrizes modulares como o protocolo MIREOT automatizado por ferramentas como o OntoFox, pra não importar trezentas mil classes quando o hospital só precisa de duzentas.

E se você acha que o WebProtégé serve só pra projetinho de laboratório, olha o teste de fogo que ele encarou em Genebra. Quando a Organização Mundial da Saúde decidiu construir a décima primeira revisão da Classificação Internacional de Doenças, a CID-11, aprovada em 2019 e vigente desde janeiro de 2022, ela adotou o ambiente iCAT, uma adaptação do WebProtégé montada pela equipe da Tania Tudorache e do Mark Musen em Stanford.

Para você ter uma ideia do tamanho dessa lida, a CID-11 reúne cerca de 17 mil categorias diagnósticas únicas, mais de 120 mil termos codificáveis e uma fundação ontológica digital com aproximadamente 85 mil entidades, capazes de combinar códigos pra descrever mais de 1 milhão e 600 mil situações clínicas diferentes. Antigamente, revisões assim rodavam em planilhas soltas e reuniões presenciais que levavam anos pra consolidar. No iCAT, médicos do planeta inteiro editaram juntos sobre o mesmo grafo rastreável.

E quando o hospital precisa de regras condicionais que estouram o limite expressivo da OWL DL, tipo cláusulas de Horn amarrando eventos clínicos e localizações entre vocabulários diferentes? Aí entra o SWRL Editor, estudado por Orlando e Silva em 2012, que traz realce sintático, tradução da regra pra frase legível em texto comum, agrupamento por algoritmo K-means e árvores de decisão pra impedir que a equipe escreva condições antecedentes repetidas. Tudo bonitinho no lugar, certo?

## Virtualizar ao vivo ou materializar o grafo inteiro

Pois bem, a ontologia tá redonda no Protégé e validada com os oftalmologistas. Agora chega o momento da verdade na camada de produção do hospital: como conectar esse modelo formal às tabelas relacionais gigantes do prontuário, da farmácia e do faturamento TISS e TUSS? Aqui todo líder técnico enfrenta uma encruzilhada bem cara entre dois caminhos: virtualização ou materialização.

Vamos olhar primeiro pra virtualização. Usando o plugin Ontop, criado pela turma do Diego Calvanese lá na Universidade Livre de Bozen-Bolzano, na Itália, o Protégé vira uma bancada de Virtual Knowledge Graph, o VKG, também conhecido pelo nome clássico de Ontology-Based Data Access, ou OBDA.

Imagina um tradutor simultâneo sentado numa cabine de vidro entre o médico e o banco relacional antigo do hospital. Em vez de copiar milhões de linhas cheias de dados médicos sensíveis protegidos pela LGPD pra dentro de um banco de grafos separado, o engenheiro liga uma TBox enxuta no perfil tratável OWL 2 QL a mapeamentos declarativos no padrão W3C R2RML de 2012. Esse mapeamento explica certinho qual tabela lógica vira sujeito, quais colunas viram predicado e objeto e quais chaves fazem a junção entre tabelas.

Aí um pesquisador dispara uma consulta SPARQL procurando todos os pacientes que fizeram facoemulsificação com implante de lente intraocular e desenvolveram edema macular cistoide no OCT pós-operatório. O que o Ontop faz em milissegundos? Reescreve aquela pergunta SPARQL numa consulta SQL otimizada e roda ao vivo direto no SGBD relacional original do hospital!

Você deve estar pensando assim: bah, professor, então virtualizar é perfeito, né? Dados frescos na hora, zero cópia extra pra preocupar o jurídico da LGPD e zero custo de servidor novo! Calma aí que tem o outro lado da moeda. Pra conseguir reescrever SPARQL em SQL na hora, a ontologia fica presa dentro do perfil DL-Lite, o que impede usar cadeias transitivas arbitrárias ou axiomas mais ricos da OWL 2 DL. Além disso, se a pergunta analítica exigir muitas junções SQL simultâneas num banco transacional lotado de atendimento, a latência dispara e o banco começa a suar frio.

Aí entra o segundo caminho: a materialização offline. Nesse desenho, dutos de ETL apoiados em R2RML e na extensão RML, que lê fontes variadas usando fontes lógicas, iteradores e expressões JSONPath e XPath pra mastigar tanto laudos JSON do tomógrafo OCT quanto guias XML do TISS, transformam os dados em lote e gravam as triplas dentro de bancos nativos de grafos como GraphDB, Stardog ou Apache Jena.

Qual é a vantagem de materializar? Agora você pode rodar o perfil OWL 2 EL, classificado pelo ELK em cima dos mais de 360 mil conceitos da SNOMED CT, ou o perfil OWL 2 RL, gravando todas as inferências num Named Graph separado com rastreabilidade completa em PROV-O marcando entidade, atividade, agente, hora de início e hora de fim. As consultas com vários saltos voam com velocidade previsível. Em compensação, você aceita consistência eventual: entre uma carga noturna ou periódica e a próxima, o grafo pode ficar alguns minutos ou horas atrás do banco transacional. Escolher entre virtualizar e materializar depende sempre de qual dor pesa mais pro hospital. Entendeu?

### Barreiras SHACL, Python clínico e integração contínua

Agora guarda um detalhezinho que vale ouro: não importa se você escolheu virtualizar no Ontop ou materializar no GraphDB, nenhum raciocinador OWL dentro do Protégé substitui a conferência fechada de completude. Sob OWA, se alguém registra uma aplicação intravítrea de anti-VEGF sem marcar se foi no olho direito ou no olho esquerdo, ou manda um ato cirúrgico pro faturamento sem código TUSS da Tabela 22 e sem código da lente intraocular da Tabela 19, o raciocinador só pensa que a informação ainda vai chegar um dia.

Por isso entra o Padrão de Fechamento Localizado com a recomendação W3C SHACL de 2017 barrando a porta antes da inferência. Separado fisicamente do grafo de dados num arquivo Turtle próprio, o grafo de formas define uma forma de nó apontada pra classe de aplicação intravítrea exigindo contagem mínima de um e máxima de um pra lateralidade, restrita só a olho direito ou olho esquerdo. Também exige número decimal pra pressão intraocular em milímetros de mercúrio ligada ao código LOINC 56844-4 e ainda faz checagem temporal garantindo que o pedido pré-operatório veio antes da data do procedimento cirúrgico.

Se o registro tropeçar em qualquer regra dessas, validadores como pySHACL, TopBraid SHACL API ou Apache Jena geram um relatório estruturado de validação e mandam o prontuário direto pra quarentena, antes de contaminar o raciocinador ou qualquer agente conectado por MCP.

E se a equipe de farmácia clínica desenvolve seus alertas em Python, checando contraindicações de colírios betabloqueadores em asmáticos cruzando SNOMED CT e RxNorm? Aí brilha a biblioteca Owlready2, criada em 2017 pelo pesquisador francês Jean-Baptiste Lamy no laboratório LIMICS da Universidade Sorbonne Paris Nord. O Owlready2 mapeia classes OWL direto pra objetos Python comuns rodando sobre um banco SQLite3 acoplado ao HermiT, sem estourar a memória RAM. E ainda traz a função close world, que fecha o mundo de maneira seletiva só em cima das contraindicações clinicamente conhecidas, simulando restrições universais locais sem bagunçar o resto da ontologia.

Por fim, pensa na manutenção mensal disso tudo. Todo mês a SNOMED CT solta atualização; a ANS mexe na tabela TUSS; os protocolos mudam. Fazer teste na mão dentro da tela do Protégé uma vez por mês vira convite pro erro humano. Pra blindar a evolução contínua, as equipes conectam a autoria no Protégé a esteiras de integração contínua usando duas ferramentas abertas de peso: o ROBOT, lançado em 2019 por Rebecca Jackson e colegas em cima da mesma OWLAPI, e o Ontology Development Kit, o ODK, formalizado em 2022 por Nicolas Matentzoglu e colaboradores na OBO Foundry usando GNU Make.

Toda vez que alguém propõe uma edição na ontologia, a esteira roda sozinha: extrai módulos, bloqueia versões inconsistentes usando HermiT ou ELK, verifica impacto conservativo com consultas SPARQL CONSTRUCT e comparação estrutural do ROBOT, e resolve dependências locais lendo o arquivo de catálogo XML. Se quebrou uma vírgula lógica, o build não sobe pra produção. Simples assim.

## LLMs e NVIDIA Auto Ontology

Para ser bem honesto com você, depois de olhar pra essa engrenagem toda de Protégé, Ontop, SHACL, Owlready2, ROBOT e ODK, quase todo diretor de tecnologia de hospital faz a mesma cara preocupada e solta a mesma pergunta: tá, professor, lindo demais no papel, mas onde é que eu vou achar gente suficiente que domine Lógica de Descrição, terminologia médica e trezentas tabelas legadas do ERP ao mesmo tempo? Pois é, não acha fácil mesmo!

Esse gargalo antigo da aquisição de conhecimento, exatamente o mesmo que atormentava Stanford em 1987 no tempo do ONCOCIN, disparou a onda atual dos fluxos automatizados com Grandes Modelos de Linguagem, os LLMs. E em 2026, essa corrida se partiu claramente em duas escolas técnicas bem diferentes.

A primeira escola olha pro mundo corporativo de engenharia de dados e decide jogar fora toda a pilha clássica do W3C. O maior símbolo dessa vertente é o NVIDIA Auto Ontology, lançado sob licença aberta Apache 2.0 no fim de 2026 e evoluído da versão 1.3.0 pra versão 1.4.0. Ele dispensa de propósito OWL, RDF, Turtle, SPARQL e SHACL, apostando numa estrutura leve e autocontida erguida sobre PostgreSQL 17 com extensão vetorial pgvector, backend em FastAPI com LangChain, serviço assíncrono de ingestão e interface web em Next.js.

Olha como a lógica dele muda o ponto de partida. Em vez de tentar minerar triplas de textos médicos desestruturados, o NVIDIA Auto Ontology conecta direto nos bancos SQL e data warehouses onde a empresa já guarda tudo: PostgreSQL, MySQL, Oracle, Databricks, Snowflake, ClickHouse, Trino, BigQuery, DuckDB e SQLite. Ele perfila esquemas, chaves e amostras de linhas reais, com opção de proteger ou não reter dados pessoais identificáveis por causa de leis como a LGPD.

Por trás dos panos, o sistema coordena quatro papéis de modelos configuráveis. No arranjo padrão via NVIDIA NIM, combina um modelo ágil de 30 bilhões de parâmetros da família Nemotron 3.5 pra raciocínio e etapas rápidas, um modelo de 1 bilhão de parâmetros pra indexação vetorial em pgvector e um modelo de reordenação de 8 bilhões de parâmetros pra ligar tabelas-ponte. Também aceita endpoints compatíveis com o padrão OpenAI, com uma regrinha de ouro: você precisa manter exatamente o mesmo modelo de vetorização na hora de compilar e na hora de consultar, senão os vetores perdem o alinhamento.

E o que esse compilador entrega pronto pra revisão? Um rascunho organizado em seis dimensões bem claras: Conceito, que é o termo de negócio; Mapeamento, que liga o termo aos atributos de coluna; Relacionamento, descobrindo chaves estrangeiras semânticas validadas empiricamente contra linhas reais da tabela; Métrica, guardando expressões SQL com SELECT já revisadas; Linhagem; e Certificação humana.

Todo esse catálogo pode ser exportado e importado num formato portável chamado Apache Ossie YAML. E tem uma proteção esperta ali dentro: se houver conflito de identidade na hora de importar, o servidor devolve erro HTTP 409 de conflito de importação de modelo e recusa fazer fusão silenciosa só porque dois conceitos tinham nomes parecidos.

Na versão 1.3.0, a engenharia da NVIDIA deu ainda uma enxugada pesada no motor de perguntas: trocou o antigo grafo multiagente em LangGraph por um único laço ReAct curto e limitado com três passos fixos, recuperar contexto, rodar SQL e devolver a resposta. Esse motor expõe nove ferramentas exclusivamente de leitura através de um servidor FastMCP: verificar prontidão, buscar termos, pegar detalhes de um termo, ver as colunas de um termo, ver os atributos SQL de um termo, descrever tabela, checar se a pergunta é respondível e responder à pergunta, além de interface de linha de comando e API REST.

E pra ninguém dizer que é só propaganda bonita, o projeto acompanha um ambiente separado de testes chamado auto ontology eval rodando sobre o NeMo Gym. Ali, eles colocam o gerador de SQL olhando só pro esquema nu das tabelas pra competir contra o gerador equipado com o Auto Ontology em baterias pesadas de benchmark como o BIRD, que reúne 12.751 pares de perguntas e consultas SQL espalhados por 95 bancos de dados reais e ruidosos de 37 setores, somando mais de 33 gigabytes, além de BIRD-Interact, BEAVER e FDABench-Lite. Tá claro para você por que equipes de dados corporativos ficam encantadas com essa velocidade?

### Limites do catálogo no risco clínico

Só que na hora de trazer o NVIDIA Auto Ontology pra dentro do nosso hospital oftalmológico, calma lá! Em 2026, vozes pesadas da engenharia e da Web Semântica, incluindo Kingsley Uyi Idehen, fundador da OpenLink Software, Rod Johnson, criador do ecossistema Spring, e análises técnicas da plataforma AtScale, colocaram o dedo em três feridas técnicas bem reais desse modelo.

Pensa comigo no que o NVIDIA Auto Ontology realmente faz debaixo do capô. Ele brilha como um catálogo semântico governado pra traduzir linguagem natural em SQL. Mas ele não faz raciocínio lógico dedutivo por subsunção taxonômica igual a um motor OWL no Protégé. Segundo ponto: ele trabalha em cima de uma conexão de banco de dados por vez, sem federação nativa simultânea juntando cinco sistemas heterogêneos na mesma consulta.

E o terceiro ponto é o que mais arrepia quem trabalha em saúde. Os caminhos de junção cadastrados ali funcionam como dicas contextuais entregues pro modelo de linguagem na hora de escrever o SQL, e jamais como um plano de execução estritamente determinístico. Traduzindo pro português direto: se um médico faz a pergunta de um jeito às nove da manhã e outro médico faz a mesma pergunta trocando duas palavras às dez, o modelo de linguagem ainda pode gerar duas consultas SQL diferentes com números divergentes!

Num painel gerencial olhando faturamento trimestral de varejo, uma variação pequena pode até passar por revisão humana depois. Agora, num ambulatório de glaucoma checando contraindicação de colírio betabloqueador ou auditando guia de cirurgia, contar com a sorte da formulação da frase é um risco que nenhum hospital sério pode assumir. Percebe o padrão?

## Pipelines neurosimbólicos e o retorno da lógica formal

Foi exatamente pra juntar a velocidade absurda dos modelos de linguagem com a segurança matemática da pilha W3C que nasceu a segunda escola automatizada: os pipelines agênticos neurosimbólicos compatíveis com OWL, Protégé, OWLAPI, SNOMED CT, LOINC e RxNorm.

Um retrato bem claro dessa escola é o OntoCurator, apresentado por Shahmohammadi em 2026 como uma máquina de estados em LangGraph com salvamento contínuo de estado em PostgreSQL. Em vez de pedir pra um único LLM inventar uma ontologia inteira num golpe só, o OntoCurator divide a tarefa entre quatro agentes especializados numa linha de montagem auditável.

O primeiro é o agente extrator de entidades: ele lê evoluções clínicas obrigando a saída a obedecer esquemas rígidos em Pydantic e carimba a posição exata de cada termo no texto original, pra nenhum dado surgir do nada. O segundo é o agente mapeador ontológico: ele consulta em paralelo as APIs do BioPortal e do serviço europeu EBI OLS4 usando chamadas assíncronas simultâneas, e ranqueia os candidatos combinando Conteúdo Informacional com similaridade semântica medida pelo modelo biomédico PubMedBERT ajustado em MS-MARCO. Por que todo esse cuidado? Pra varrer do mapa os CURIEs alucinados, aqueles códigos médicos falsos que modelos de linguagem adoram inventar com cara de verdadeiros.

O terceiro é o agente detector de conflitos: ele aciona o Owlready2 em cima de um cache OWL local pra dedurar na hora sinônimos escondidos e homônimos perigosos entre sistemas diferentes. E o quarto é o agente roteador de governança: ele aprova no automático apenas correspondências com nível de confiança igual ou superior a 0,92, mandando qualquer dúvida abaixo disso direto pra mesa dos curadores humanos. Olha a diferença entre deixar a IA chutar sozinha e botar a IA dentro de trilhos determinísticos!

Em volta desse desenho neurosimbólico, quatro projetos abertos verificados atacam justamente os pedaços mais cansativos da modelagem manual. Lá no Laboratório Nacional Lawrence Berkeley, na Califórnia, a equipe ligada a Christopher Mungall lançou duas ferramentas de peso em 2024: o DRAGON-AI, liderado por Sabrina Toro no Journal of Biomedical Semantics, que junta geração aumentada por recuperação, o RAG, com LLMs pra rascunhar definições e axiomas OWL ancorados em ontologias vizinhas; e o SPIRES, publicado por Harry Caufield na revista Bioinformatics dentro do pacote OntoGPT, rodando extração recursiva sem exemplos prévios guiada rigidamente por esquemas formais.

Na Europa vieram mais duas peças que completam o tabuleiro. Na conferência ESWC de 2024, Bohui Zhang e pesquisadores do King's College London apresentaram o OntoChat, que conduz conversas guiadas com especialistas pra extrair questões de competência sem sofrimento. E lá na Alemanha, no centro TIB Leibniz em Hannover, Hamed Babaei Giglou, Jennifer D'Souza e Sören Auer inauguraram na conferência ISWC de 2023 o LLMs4OL, avaliando com régua dura até onde grandes modelos de linguagem acertam tipagem de termos e descoberta de hierarquias taxonômicas.

No final das contas, o duelo entre essas duas escolas deixa um recado tri claro pra qualquer engenheiro. Os fluxos modernos com LLMs são aceleradores espetaculares de primeira passagem pra ler tabelas legadas, descobrir termos e sugerir mapeamentos. Mas eles não aposentam o Protégé, a OWLAPI, a governança humana nem as barreiras SHACL. A IA rascunha rápido; a lógica determinística e o especialista garantem que ninguém saia machucado em produção. Faz sentido para você?

Agora falta abrir a terceira e última caixa-preta dessa engenharia. Porque depois que o modelo sai da tela do Protégé e começa a trafegar entre o tomógrafo OCT, o prontuário, a farmácia e o faturamento TISS, como exatamente esses dados são escritos, identificados e validados bit a bit nas linguagens oficiais da Web? Vamos descer pro alicerce do RDF, do RDFS, da OWL 2 e da SHACL.

## A parede das tabelas isoladas

Assim que a equipe do hospital oftalmológico sai da prancheta da Metodologia 101 e fecha os primeiros protótipos no Protégé ou no NVIDIA Auto Ontology, ela dá de cara com uma parede física e silenciosa. Os dados reais do hospital não moram dentro de ontologias bonitas. Eles nascem trancados em silos antigos que seguem o modelo de esquema rígido na escrita, o chamado schema-on-write.

Olha só o tamanho da bagunça no chão de fábrica. O ambulatório de glaucoma grava medições seriadas de pressão intraocular, a nossa PIO, por tonometria em tabelas relacionais locais. Do outro lado do corredor, os aparelhos de Tomografia de Coerência Óptica, o OCT, e a campimetria do setor de retina cospem laudos em JSON e XML usando códigos privados do fabricante.

A farmácia ainda controla o estoque de colírios em planilhas CSV. E o faturamento empacota lotes XML no padrão TISS usando os códigos da Terminologia Unificada da Saúde Suplementar, a TUSS. Em cada cantinho desses, o paciente 1042 é um número inteiro solitário que só significa alguma coisa dentro daquela tabela específica.

Muda o nome de uma coluna na planilha da farmácia pra você ver o que acontece. Meia dúzia de junções SQL quebram no meio do expediente e o sistema vai pro vinagre! Quando cada módulo guarda pacientes, olhos avaliados e procedimentos atrás de chaves primárias inteiras que não conversam lá fora, juntar o histórico clínico vira uma peleia sem fim.

Foi pra curar exatamente essa miopia de chaves locais que o W3C criou dois padrões fundamentais: o Resource Description Framework, o RDF, acompanhado do RDF Schema, o RDFS. E a origem desse modelo mostra como padrões gigantes nascem de dores reais de engenharia, muito antes de virarem capítulo de livro acadêmico.

Puxa a linha do tempo lá pra segunda metade da década de 1990. Em 1995 na Apple e depois em 1997 na Netscape, um cientista da computação indiano chamado Ramanathan Guha estava tentando organizar metadados sobre páginas e recursos digitais em formato de grafo. Guha tinha se formado pelo Instituto Indiano de Tecnologia em Madras, feito doutorado em Stanford e participado do famoso projeto Cyc de inteligência artificial simbólica.

Ali ele criou o Meta Content Framework, o MCF. Só que a história dele não parou nos navegadores dos anos 90, tá? Em 2011, esse mesmo Guha lideraria o lançamento do Schema.org lá no Google. Isso mostra a linha direta entre aqueles primeiros grafos da Web Semântica e os dados estruturados que hoje alimentam os grandes buscadores do planeta.

No fim dos anos 90, a semente do MCF se encontrou com a visão de Web Semântica de Tim Berners-Lee. Ora Lassila, do centro de pesquisa da Nokia, e Ralph Swick, do W3C no MIT, pegaram essa ideia e editaram a primeira recomendação oficial do RDF, publicada em fevereiro de 1999. Depois o padrão ganhou revisão como RDF 1.0 em 2004, foi modernizado para RDF 1.1 em fevereiro de 2014 e recebeu sua grande extensão com o RDF 1.2 em 2026.

## Triplas, IRIs e nós anônimos

Aí você me pergunta: tá, professor, mas como é que esse tal de RDF substitui as tabelas rígidas sem virar um caos? A resposta é de uma elegância quase teimosa. O RDF modela qualquer conhecimento como um grafo rotulado e direcionado formado por um conjunto finito de frases mínimas chamadas triplas atômicas.

Imagina um fichário onde toda frase que você escreve precisa ter exatamente três peças, nem mais nem menos. A primeira peça é o sujeito, que diz de quem você está falando. A segunda é o predicado, que funciona como a etiqueta direcionada da ligação. A terceira é o objeto, que é o alvo daquela ligação.

Todas essas peças saem de três caixas separadas, contáveis infinitas e estritamente disjuntas duas a dois, quer dizer, nenhum elemento pula de uma caixa pra outra. A primeira caixa guarda os IRIs, os Identificadores Internacionais de Recursos com escopo mundial. A segunda guarda os nós em branco, conhecidos em inglês como blank nodes, que são marcadores anônimos usados pra afirmar que algo existe sem dar a ele um endereço permanente.

A terceira caixa guarda os literais. Literais são valores concretos do mundo real, tipo o número decimal 24,0 ou um texto com etiqueta de idioma, como "Glaucoma primário de ângulo aberto" marcado em português do Brasil. Agora repara bem na regra de posição de cada peça.

O sujeito aceita um IRI ou um nó em branco. O predicado é exigente: ele obriga você a usar sempre um IRI nomeando a aresta direcionada. Já o objeto é o mais aberto dos três e aceita IRI, nó em branco ou literal. Faz sentido para você?

Essa regra simples divide todas as declarações do grafo em dois grupos práticos. Quando o objeto aponta pra outro recurso ou pra um nó em branco, a gente tem uma declaração de propriedade de objeto. Já quando o objeto carrega um valor literal, temos uma declaração de propriedade de tipo de dado. Esse valor pode vir tipado pelo XML Schema, como o tipo decimal do XSD ou data e hora do XSD, ou marcado com idioma do RDF.

E segura um detalhezinho matemático que muita gente esquece no começo. Como o grafo RDF clássico segue a definição rigorosa de um conjunto puro, ele não forma um multigrafo verdadeiro pro mesmo predicado ligando os mesmos dois vértices. Em português claro: o grafo não guarda duas cópias idênticas da mesma seta com o mesmo nome saindo do mesmo sujeito pro mesmo objeto.

É nos IRIs que mora o poder brutal de unificação desse modelo. Como um IRI tem escopo global por definição, qualquer sistema reconhece exatamente a mesma entidade. Se o ambulatório de glaucoma e o faturamento usam o mesmo IRI pro Paciente 1042, juntar os dois arquivos mescla todo o histórico no automático. Sem colisão de nomes e sem ninguém mantendo tabela intermediária na mão.

Só que nem tudo são flores nessa lida. Os nós em branco, aqueles marcadores anônimos que parecem tão inofensivos, costumam virar uma baita dor de cabeça em produção hospitalar. Eles aparecem direto em estruturas aninhadas e em listas encadeadas do RDF, aquelas listas montadas apontando pro primeiro elemento, pro restante da fila e pro marcador nulo no final.

Qual é o probleminha deles? Como um nó em branco não tem identidade fixa, ele muda de rótulo interno toda vez que você recarrega o arquivo no banco! Tenta comparar duas versões de um grafo pra fazer um diff, ou tenta calcular uma assinatura criptográfica por hash pra auditoria clínica, quando metade dos nós troca de apelido a cada carga.

Barbaridade, o engenheiro fica atucanado na mesma hora! Pra resolver esse entrevero, a literatura criou três saídas pesadas. A primeira é extrair subgrafos mínimos autocontidos, os Minimum Self-Contained Graphs, técnica proposta por Giovanni Tummarello e colaboradores.

A segunda é rodar algoritmos de rotulagem canônica em tempo quase linear, na casa de n vezes log de n, como formalizou Jeremy Carroll. E a terceira, cada vez mais querida em produção, é acabar com o anonimato de vez: você converte cada nó em branco num IRI determinístico e fixo por meio da chamada skolemização. Simples assim.

### Turtle, RDFS e a armadilha SQL

Mas espera aí, professor, se o RDF era tão bom desde 1999, por que tanta gente fugiu dele nos primeiros anos? Boa pergunta! Nos primórdios da Web Semântica, o formato obrigatório oficial de escrita era o RDF em XML, uma sintaxe tão verbosa e cheia de etiquetas que cansava a vista até do programador mais paciente.

O RDF quase morreu na praia por causa dessa verborragia. Quem salvou a pátria foi um engenheiro britânico chamado Dave Beckett, em 2004, quando ele trabalhava no Instituto de Tecnologia para Aprendizagem e Pesquisa da Universidade de Bristol, na Inglaterra. Inspirado pela notação experimental Notation3 que Tim Berners-Lee tinha desenhado lá em 1998, Beckett criou a sintaxe Turtle, sigla para Terse RDF Triple Language.

O W3C oficializou o Turtle em fevereiro de 2014, ao lado de outros formatos úteis como o JSON-LD. E o impacto prático do Beckett foi gigantesco: a biblioteca em linguagem C que ele escreveu, chamada Raptor, virou um dos analisadores sintáticos de RDF mais difundidos em softwares abertos pelo mundo inteiro. O cara tirou o RDF do cativeiro do XML!

Como é que o Turtle deixa a escrita legível pra gente ler sem sofrer? Ele usa quatro atalhos muito espertos. Primeiro, você declara diretivas de prefixo e de base lá no topo do arquivo, pra não ter que repetir endereços quilométricos em cada linha.

Segundo, você usa a letrinha "a" sozinha como atalho pro predicado de tipo do RDF, declarando a classe de um recurso num instante. Terceiro, o ponto e vírgula encadeia vários predicados falando do mesmo sujeito sem repetir o nome dele. E quarto, a vírgula lista vários objetos pendurados na mesma relação. Fica bonitinho, limpo e direto ao ponto, né?

Em cima desse chão de triplas entra o RDFS, o RDF Schema, coeditado por Dan Brickley e pelo mesmo Ramanathan Guha, com revisões em 2004 e 2014. O RDFS entrega uma camada ontológica enxuta com quatro tijolos básicos na Web. Ele traz a relação de subclasse do RDFS, a subpropriedade do RDFS, a declaração de domínio do RDFS e a declaração de imagem do RDFS.

Agora presta atenção, porque aqui tem uma pegadinha que já apareceu lá na Metodologia 101 e continua derrubando desenvolvedor experiente todo santo dia. Você deve estar pensando assim: ah, professor, então se eu declarar domínio e imagem no RDFS, o banco vai barrar quem cadastrar dado errado, igual chave estrangeira no SQL, certo?

Capaz, não funciona assim nem de longe. No RDFS, domínio e imagem nunca bloqueiam nada na entrada; eles funcionam estritamente como axiomas geradores de inferência dedutiva. Imagina que você diga que o domínio de uma propriedade clínica é exame de pressão, e alguém pendura essa propriedade num frasco de colírio. O motor lógico não recusa o dado: ele passa a deduzir que aquele frasco de colírio virou um exame de pressão! Tá claro para você?

## O dilema de qualificar fatos

Beleza, a economia enxuta das triplas de três peças é uma maravilha pra ligar entidades soltas. Só que assim que o sistema entra no consultório real, aparece uma pergunta que não dá pra varrer pra debaixo do tapete. Como é que você anota um fato sobre outro fato?

Imagina a cena comigo. Você quer registrar no grafo que o Paciente 1042 apresentou afinamento da camada de fibras nervosas no exame de OCT. Até aí, uma tripla resolve. Mas o médico auditor chega na sua mesa cobrando contexto. Ele quer saber o grau de confiança desse achado, qual equipamento gerou a imagem, o modelo do tonômetro da consulta e qual oftalmologista assinou o laudo!

E agora? Numa tripla pura de sujeito, predicado e objeto, não tem gaveta sobrando pra pendurar esses metadados contextuais em cima da seta. Na literatura e na indústria de grafos, quatro técnicas entraram nessa peleia, e cada uma cobra uma conta bem diferente.

Vamos subir essa escada passo a passo. A primeira técnica é a reificação padrão original do próprio RDF. Pra falar sobre uma tripla, ela cria um nó intermediário do tipo declaração ligado separadamente ao sujeito, ao predicado e ao objeto originais.

Qual é o preço desse jeitinho? Ele quadruplica na hora o número de triplas no banco! Pior ainda: obriga toda consulta SPARQL a dar saltos indiretos pulando por cima de nós em branco, derrubando a velocidade quando o hospital acumula milhões de exames.

Aí em 2014, Vinh Nguyen e colaboradores tentaram contornar esse peso com a segunda técnica: as propriedades singleton. A ideia era cunhar um IRI de predicado exclusivo pra cada fato individual, amarrado depois à propriedade genérica original. Os nós intermediários somem, ótimo, mas nasce outro monstro: a explosão de predicados distintos dentro da RBox destrói o desempenho dos índices nos bancos de triplas!

A terceira saída chegou antes, lá em 2005, quando Jeremy Carroll, Christian Bizer, Pat Hayes e Patrick Stickler formalizaram os Named Graphs, serializados em formatos como TriG e N-Quads. Em vez de três peças, você soma um quarto identificador de grafo e transforma a tripla numa quádrupla: sujeito, predicado, objeto e grafo.

Os Named Graphs são tri bons como envelope lógico pra isolar blocos inteiros, separando por exemplo os dados do ambulatório de glaucoma, o estoque da farmácia e a fila de quarentena. Mas se você quiser qualificar uma única frase clínica isolada, criar um grafo nomeado inteiro pra cada afirmação vira uma marreta pra pregar um preguinho. Entendeu?

E aí entra a quarta técnica, que realmente mudou o jogo: o RDF-star. Ele nasceu do trabalho de Olaf Hartig e Bryan Thompson em 2014 e foi incorporado oficialmente ao padrão RDF 1.2. O RDF-star permite aninhar uma tripla citada inteira, chamada de quoted triple ou triple term, diretamente na posição de sujeito ou de objeto de outra tripla!

Olha que recurso esperto pra medicina. O RDF-star roda em dois modos diferentes. No modo de asserção separada, você cita uma tripla como referência ou hipótese clínica sem afirmá-la automaticamente como verdade consolidada no grafo. Já no modo de grafo de propriedades, a tripla citada entra implicitamente afirmada como fato junto com os seus metadados.

Só guarda um limite sutil pra não se iludir: mesmo o RDF-star clássico ainda colapsa múltiplas ocorrências idênticas da mesma ligação entre o mesmo par de nós se você não diferenciar as instâncias do evento. Mesmo assim, esse salto aproximou demais o mundo RDF do grande vizinho da indústria: os Labeled Property Graphs, os famosos LPGs.

### Grafos de propriedades e traduções

Você já deve ter esbarrado nos LPGs por aí, representados por bancos muito populares como o Neo4j, consultado em Cypher, ou pelo novo padrão internacional ISO e IEC 39075, o GQL, sigla para Graph Query Language. Para você ter uma ideia do marco histórico disso, o GQL foi publicado oficialmente em abril de 2024 pela Organização Internacional de Normalização. Ele virou a primeira nova linguagem internacional de consulta a bancos de dados padronizada pela ISO desde o SQL lá em 1987!

Os LPGs entregam duas vantagens que deixam qualquer engenheiro de desempenho de olho brilhando. Primeiro, eles entregam travessias rapidíssimas graças à adjacência sem índice, que permite pular de um nó pro vizinho direto na memória sem consultar tabelas de índice pesadas. Segundo, eles aceitam pares chave-valor nativos tanto nos nós quanto em cima das arestas.

Só que nada vem de graça nessa vida, tá? Os bancos LPG não nascem com IRIs de escopo global nem trazem inferência lógica formal embutida. E quando uma equipe decide traduzir grafos de um mundo pro outro, esbarra em limites bem concretos.

Em 2022, dois estudos comparativos independentes mediram exatamente essas perdas: um conduzido por Shahrzad Khayatbashi, Sebastián Ferrada e Olaf Hartig, e outro em paralelo por Ghadeer Abuoda e colaboradores. Eles mostraram que existem duas rotas principais de conversão, e nenhuma escapa do trade-off.

A primeira é a rota PGT, de Property Graph Transformation, adotada por padrão na extensão Neosemantics do Neo4j. Ela pega as declarações de tipo de dado do RDF e transforma os valores literais em atributos internos bonitinhos dentro do nó. Parece limpo, só que ela joga fora etiquetas de idioma, perde tipos numéricos estritos do XSD e falha redondamente ao tentar traduzir triplas citadas em RDF-star sobre literais!

Por quê? Porque bancos LPG não aceitam pendurar propriedades em cima de outras propriedades. Aí entra a segunda rota, a RPT, de RDF-topology Preserving Transformation. Ela preserva a topologia ontológica materializando cada literal como um vértice separado ligado por aresta, pagando a conta em mais saltos nas consultas e menos concisão visual. Percebe o padrão?

## Do FHIR enxuto aos dutos determinísticos

Vamos aterrissar tudo isso no chão de fábrica do nosso hospital oftalmológico pra enxergar as peças trabalhando juntas. Quando uma enfermeira mede a pressão ocular no ambulatório de glaucoma, a serialização em Turtle ancora cada detalhezinho em terminologias canônicas por meio de IRIs persistentes, sem deixar espaço pra abreviação ambígua.

Olha como fica o retrato completo dessa observação de pressão intraocular número 8841 do Paciente 1042. Ela recebe o tipo de recurso de observação do padrão HL7 FHIR junto com a classe oftalmológica de tonometria de aplanação. A lateralidade do olho direito vem amarrada ao código 24028007 da SNOMED CT.

O exame carrega o código LOINC 56844-4, articulando os seis eixos padronizados para observações instrumentais. O valor numérico 24,0 vem gravado como tipo decimal do XSD acompanhado da unidade padronizada UCUM em milímetros de mercúrio. Os colírios prescritos entram normalizados pelo vocabulário RxNorm. Já as lentes intraoculares e órteses vêm da Tabela 19 e os procedimentos cirúrgicos vêm da Tabela 22 da TUSS, amarrados aos recursos de guia de cobrança do FHIR com seus conceitos codificáveis.

Só que quando esses registros chegam prontos em mensagens HL7 FHIR, a equipe enfrenta um dilema quantitativo que pega muita gente de surpresa. A própria HL7 publicou uma serialização RDF normativa oficial conhecida como o formato fhir ponto ttl. A promessa dela é sedutora: garantir reversibilidade total de ida e volta com os arquivos JSON e XML originais, bit por bit.

Mas espera aí, qual é o truque escondido pra conseguir essa reversibilidade perfeita? O formato normativo enterra cada número simples de pressão ocular debaixo de camadas profundas de nós em branco e elementos polimórficos de escolha. Em vez de ir direto do exame pro valor 24,0, a consulta precisa descer uma escadinha burocrática de nós intermediários!

O preço dessa fidelidade documental é salgado. As consultas SPARQL ficam lentas. E os agentes de inteligência artificial encarregados de traduzir perguntas humanas pra SPARQL, os fluxos chamados NL2SPARQL, erram com muito mais frequência porque se perdem no labirinto de nós anônimos.

A saída pragmática que ganha espaço em produção chama-se ontologização direta. A equipe promove os valores escalares terminais direto pra propriedades ligadas ao nó da observação. E olha os números medidos dessa limpeza pra você ter uma ideia da diferença.

O total de nós no grafo despenca cerca de 80 por cento, e o total de arestas encolhe perto de 53 por cento! Traduzindo pra uma escala palpável: um bloco clínico que ocupava mil nós e mil arestas cai pra cerca de duzentos nós e menos de quinhentas arestas. A velocidade dispara e os agentes param de tropeçar, pagando o preço consciente de abrir mão da reconversão automática exata pro documento XML original.

### Materializar em lote ou virtualizar ao vivo

Aí você me pergunta: tá, professor, e como é que eu abasteço esse grafo todo dia a partir do SQL legado e dos arquivos JSON e XML dos tomógrafos OCT sem falir pagando LLM ao vivo? Resposta direta: você tira o LLM da linha de produção!

O modelo de linguagem trabalha apenas em fase de projeto, ajudando a sugerir alinhamentos que ficam estacionados na quarentena pra revisão humana. Quando o hospital abre as portas às sete da manhã, quem carrega o piano são dutos 100 por cento determinísticos. Eles rodam em R2RML, padronizado pelo W3C em 2012, e na família estendida RML junto com o RML-star.

O R2RML mapeia tabelas relacionais declarando mapas de triplas, tabelas lógicas, moldes de endereço pro sujeito, pares de predicado e objeto e condições de junção. Já o RML e o RML-star estendem essa lógica pra ler fontes heterogêneas via JSONPath nos laudos dos tomógrafos e XPath nas guias XML do TISS. Eles chegam até ao detalhe de separar mapas de triplas citadas afirmadas e mapas de triplas citadas não afirmadas no RDF 1.2.

Nessa engrenagem de ingestão, o engenheiro escolhe entre duas estradas bem definidas. De um lado fica a materialização em lote, usando motores de alto desempenho como o Morph-KGC ou o SDM-RDFizer pra despejar as triplas prontas em bancos especializados como o GraphDB, o Apache Jena ou o Oxigraph. Você ganha consultas multi-salto rápidas e previsíveis, aceitando trabalhar sob consistência eventual até a próxima carga.

Do outro lado fica a virtualização ao vivo por meio de OBDA e VKG, com motores como o Ontop ou o Mastro. Eles traduzem cada consulta SPARQL em SQL otimizado na hora, usando expressões inversas direto sobre o banco relacional original. Você mantém frescor imediato de segundo em segundo e evita multiplicar cópias de prontuários sensíveis sob a LGPD, mas sofre quando a pergunta exige junções SQL pesadas demais.

Independentemente da estrada escolhida, existe um cinto de segurança obrigatório: isolar as partições em Named Graphs anotados com a ontologia de proveniência PROV-O, registrando cada entidade, atividade, agente e origem da geração. Esse isolamento separa o grafo clínico auditado da fila de quarentena e barra dois acidentes clássicos que derrubam hospitais em produção.

O primeiro acidente são as triplas fantasma fabricadas quando valores nulos, os famosos NULL de tabelas relacionais, escorregam por junções externas mal protegidas no RML. O segundo são as glosas financeiras pesadas que a operadora aplica quando um código TUSS vencido ou desativado entra na guia sem passar por conferência. Tá vendo como cada camada resolve um risco concreto?

## A aliança que deu origem à OWL

Agora vira a chave comigo e acompanha o paciente saindo do ambulatório direto pro centro cirúrgico. Imagina uma cirurgia de facoemulsificação com implante de lente intraocular em um paciente que acumula glaucoma e catarata ao mesmo tempo, tudo acompanhado por agentes GraphRAG conectados ao prontuário via MCP.

Nessa hora, o RDFS sozinho simplesmente não aguenta o tranco. Ele é raso demais pra proteger a sala de cirurgia! O RDFS não consegue declarar que olho direito e olho esquerdo são classes mutuamente exclusivas. Também não obriga a guia a trazer exatamente uma lateralidade, nem apita quando faltou o exame pré-operatório de pressão intraocular.

E olha que tentar improvisar validação usando axiomas dedutivos puros consegue ser ainda pior. Diante de uma guia sem lateralidade ou de um prontuário incompleto, um raciocinador lógico não bate o martelo reprovando o formulário. Pelo contrário: ele pode presumir que o dado existe em outra base ou até fundir dois cadastros diferentes na mesma pessoa! Era preciso uma linguagem com músculo matemático pesado pra dedução, separada depois por uma barreira rígida de auditoria.

A história de como nasceu a OWL, a Web Ontology Language, guarda uma das alianças mais raras da computação moderna. No ano 2000, dois grandes projetos corriam em paralelo em lados opostos do Atlântico. Nos Estados Unidos, James Hendler, hoje professor no Instituto Politécnico Rensselaer, era gerente de programa na agência DARPA. Ali ele lançou o programa DAML, sigla para DARPA Agent Markup Language, tentando dar vocabulário legível por máquina para agentes na Web.

Só um parêntese histórico tri importante sobre o Hendler: no ano seguinte, em maio de 2001, ele coassinou com Tim Berners-Lee e Ora Lassila o célebre artigo The Semantic Web na revista Scientific American. Foi aquele texto que apresentou o sonho das ontologias na Web pro grande público e acendeu a fogueira de uma geração inteira de pesquisadores!

Enquanto o pessoal da DARPA tocava a DAML nos Estados Unidos, um time de peso na Europa erguia a OIL, sigla para Ontology Inference Layer. Eram nomes como Dieter Fensel, Frank van Harmelen, Ian Horrocks, Deborah McGuinness e Peter Patel-Schneider. Diferente de formatos soltos da Web, a OIL fincava os dois pés no rigor matemático das Lógicas de Descrição.

Pensa no estrago se americanos e europeus tivessem entrado numa guerra de padrões pra ver quem dominava a Web Semântica. Pois em vez de rachar o mercado ao meio, os dois grupos sentaram à mesma mesa num comitê conjunto e fundiram tudo em 2001 na linguagem híbrida DAML mais OIL.

Dessa fusão transatlântica, o grupo WebOnt do W3C oficializou a OWL 1.0 em fevereiro de 2004. Ela nasceu fatiada em três sabores: a OWL Lite na lógica SHIF com tipos de dados, a OWL DL na lógica SHOIN com tipos de dados e a OWL Full. E até a sigla guarda uma história de bastidor que virou folclore na área, sabe?

Se você olhar pro nome em inglês, Web Ontology Language, as iniciais certas seriam WOL, né? Segundo relato público do coeditor Guus Schreiber e de colegas do grupo WebOnt, o comitê inverteu as letras de propósito para OWL. O nome soava melhor, evocava a coruja da sabedoria e evitava conflito com um projeto anterior chamado Web Ontology da Universidade de Maryland. De quebra, ainda fazia uma piscadela pro personagem Corujão, o Owl das histórias do Ursinho Pooh escritas por Alan Alexander Milne, que nos livros assinava o próprio nome ao contrário como WOL!

Cinco anos depois dessa estreia, em outubro de 2009, o W3C entregou a evolução madura que usamos hoje: a OWL 2. O padrão ganhou sua consolidação em segunda edição em dezembro de 2012 e segue como referência central da Web Semântica.

### Semântica direta, punning e indecidibilidade

Agora vamos abrir o capô matemático da OWL 2 sem medo de jargão, tá? A OWL 2 se ancora nas Lógicas de Descrição, as DLs, que são fragmentos decidíveis da Lógica de Primeira Ordem, a FOL. Elas usam uma semântica baseada em teoria de modelos que liga cada classe a um subconjunto de indivíduos do domínio e cada propriedade a pares ordenados, dividindo tudo entre a TBox, a RBox e a ABox.

Só que o padrão OWL 2 oferece duas semânticas oficiais com compromissos opostos entre liberdade estrutural e garantia de que o computador vai conseguir terminar a conta. A primeira é a Semântica Direta, que define a OWL 2 DL e corresponde à lógica chamada SROIQ com tipos de dados.

Cada letrinha dessa sigla SROIQ entrega uma ferramenta concreta na mão do engenheiro. Partindo da base ALC, que traz negação e quantificadores, o S adiciona propriedades transitivas e o R traz hierarquias e cadeias regulares de propriedades. O O libera nominais pra apontar indivíduos específicos e o I entrega propriedades inversas. Por fim, o Q habilita contagens numéricas qualificadas de cardinalidade e o D amarra tipos de dados concretos como decimais e datas.

Mas aí você me pergunta: professor, por que eu não posso misturar todas essas ferramentas juntas do jeito que eu quiser? Porque se você soltar a coleira completamente, o raciocinador pode entrar num loop infinito sem nunca devolver uma resposta!

Pra segurar a decidibilidade matemática, a OWL 2 DL impõe restrições sintáticas globais sobre os chamados papéis não simples, em inglês non-simple roles. Pensa numa propriedade que é transitiva ou nasce do lado direito de uma cadeia de propriedades. Você fica proibido de declará-la ao mesmo tempo como funcional, inversa funcional, irreflexiva, assimétrica ou de usá-la em contagens de cardinalidade.

Ao mesmo tempo, o comitê da OWL 2 DL sacou um incômodo real do dia a dia e criou um truque elegante chamado punning controlado. Em vez de proibir tudo a ferro e fogo, o punning deixa o mesmo IRI funcionar em contextos sintaticamente separados. Ora ele age como uma classe de protocolo clínico, ora como uma instância descritiva carregando metadados de autoria ou revisão, sem derrubar a decidibilidade do motor.

Do lado oposto mora a segunda semântica oficial: a Semântica Baseada em RDF, que define a OWL 2 Full. A OWL 2 Full aceita qualquer grafo RDF sem nenhuma barreira sintática, deixando uma classe agir livremente como instância dela mesma à vontade. Só que essa liberdade absoluta cobra um preço implacável: o raciocínio se torna matematicamente indecidível!

Nenhuma máquina do universo consegue garantir que vai terminar a dedução em OWL 2 Full. E pra fechar o kit de autoria, a OWL 2 vai bem além do formato obrigatório em RDF em XML e da escrita limpa em Turtle. Ela também padroniza a Sintaxe Funcional, o OWL em XML e a Sintaxe Manchester, desenhada pra humanos lerem axiomas no Protégé sem perder a sanidade. Beleza?

### Perfis polinomiais, limites e SWRL

Mesmo quando você fica comportadinho dentro da OWL 2 DL decidível, a matemática ainda pesa no servidor. No pior caso, raciocinar na lógica SROIQ completa atinge complexidade duplamente exponencial não determinística, conhecida como N2ExpTime. Tenta rodar isso sem filtro sobre um hospital inteiro com centenas de milhares de conceitos médicos e você vai ver a memória do servidor chorar!

Claro que a pesquisa lógica fez milagres pra domar esse bicho em bases médias. Boris Motik, Rob Shearer e Ian Horrocks desenvolveram na Universidade de Oxford o algoritmo hypertableau do HermiT. Ele cortou drasticamente o espaço de busca não determinístico comparado aos tableaux clássicos, como os do Pellet. Graças a isso, ontologias biomédicas que antes consumiam horas ou estouravam a memória dos servidores passaram a ser classificadas em segundos!

Ainda assim, pra escalas colossais ou consultas em tempo real, a recomendação OWL 2 consagrou três perfis tratáveis que rodam em tempo polinomial, o famoso PTime. O primeiro é o OWL 2 EL, nascido das famílias EL mais mais e ELH com fundo. Ele conserva conjunção, quantificação existencial, nominais e cadeias de propriedades, abrindo mão de disjunção, negação, quantificação universal e propriedades inversas.

Olha o ganho real dessa troca na prática clínica. É esse perfil que permite à SNOMED CT, com mais de 350 mil conceitos ativos, ser classificada em poucos segundos por motores orientados a consequências como o ELK ou o Snorocket! O segundo perfil é o OWL 2 QL, ancorado na família DL-Lite de Calvanese e colaboradores, feito sob medida pra reescrever SPARQL em SQL na virtualização OBDA.

E o terceiro é o OWL 2 RL, inspirado nos programas de lógica de descrição e desenhado pra materialização escalável por regras forward-chaining em motores como o GraphDB e o RDFox. Só que existe um limite geométrico sutil escondido em todas essas Lógicas de Descrição, e quase ninguém explica isso de jeito simples.

O segredo que mantém as Lógicas de Descrição decidíveis chama-se propriedade de modelo em árvore, a tree-model property. Por causa dessa geometria em árvore, a linguagem se embanana pra expressar certas relações triangulares n-árias fechadas em ciclo e comparações aritméticas livres. Pensa num alerta dinâmico disparando quando a PIO passa de 21 milímetros de mercúrio combinada a múltiplos fatores clínicos ao mesmo tempo!

Quando o hospital precisa escrever esse tipo de cláusula condicional de Horn, entra em cena a extensão SWRL. Mas tem um detalhezinho vital pra não jogar a decidibilidade pela janela: a engenharia precisa restringir obrigatoriamente a execução às chamadas regras DL-safe. Elas só incidem sobre indivíduos explicitamente nomeados dentro da ABox, mantendo o motor lógico firme dentro da zona segura e decidível. Faz sentido para você?

## O duelo entre OWL 2 e SHACL

Agora chegamos no maior choque cultural da engenharia de grafos clínicos. Por mais poderosa que a OWL 2 seja pra deduzir conhecimento novo, durante mais de uma década equipes corporativas tentaram forçá-la a fazer um serviço pro qual ela nunca foi criada: validar formulários de entrada!

E toda vez que alguém tentava usar OWL como catraca de validação, batia de frente na parede da Suposição de Mundo Aberto, a OWA, e da ausência da Suposição de Nome Único, a UNA. Repara no que acontece de verdade no hospital oftalmológico quando você ignora isso.

Suponha que você declare um axioma na OWL dizendo que toda cirurgia tem no máximo uma lateralidade. Aí numa importação torta, o sistema associa dois códigos diferentes, um dizendo olho direito abreviado e outro escrito por extenso, ao mesmo ato cirúrgico. Sem UNA, o raciocinador não rejeita o dado errado! Pra manter a paz lógica, ele deduz silenciosamente que os dois IRIs são a mesma entidade usando a propriedade de igualdade sameAs da OWL.

Agora olha o extremo oposto. Se você declara na TBox que olho direito e olho esquerdo são classes disjuntas, e um erro de integração marca o mesmo recurso com as duas etiquetas ao mesmo tempo, explode uma contradição explícita. Na lógica clássica, isso aciona o temido princípio ex falso quodlibet. A ontologia inteira fica inconsistente e o raciocinador passa a provar qualquer proposição absurda, tipo dizer que todo paciente tem catarata e asma ao mesmo tempo!

Depois de mais de dez anos vendo empresas tropeçarem nesse mesmo buraco, o W3C resolveu botar ordem na casa. Entre 2014 e 2017, o consórcio convocou o grupo de trabalho de RDF Data Shapes pra padronizar a validação fechada de grafos. E ali dentro rolou uma disputa técnica fascinante entre duas visões bem claras.

De um lado estava Holger Knublauch, da TopQuadrant, trazendo anos de estrada prática com o SPIN baseado em regras SPARQL, lado a lado com Dimitris Kontokostas, do grupo AKSW da Universidade de Leipzig. Eles desenharam e entregaram a recomendação oficial SHACL, sigla para Shapes Constraint Language, aprovada em julho de 2017, descrevendo as regras de validação como formas escritas no próprio grafo RDF.

Do outro lado estava a escola gramatical da ShEx, sigla para Shape Expressions, impulsionada por Eric Prud'hommeaux, Jose Emilio Labra Gayo e Iovka Boneva. A ShEx lembra muito expressões regulares aplicadas a grafos, com uma leitura super limpa pra documentar estruturas abertas.

Tanto é que a Wikidata, lançada pela Fundação Wikimedia em outubro de 2012 em Berlim, adotou formalmente a ShEx em vez da SHACL. Por meio dos seus EntitySchemas, ela virou a principal ferramenta comunitária pra documentar e validar mais de cem milhões de itens editados colaborativamente em centenas de idiomas pelo planeta inteiro!

### A catraca determinística em mundo fechado

A SHACL vira a chave filosófica completamente. Enquanto a OWL deduz em mundo aberto, a SHACL audita em mundo fechado sob a Suposição de Mundo Fechado, a CWA, e assume a UNA por padrão. Lembra que essa lógica de mundo fechado foi formalizada por Raymond Reiter lá em 1978 por meio da Negação por Falha? Pois é exatamente ela que entra em campo agora.

Pra não misturar alhos com bugalhos, a SHACL separa fisicamente dois arquivos distintos. De um lado fica o grafo de dados, o data graph, onde moram os prontuários. Do outro fica o grafo de formas, o shapes graph, montado com formas de nó e formas de propriedade.

Na prática, validadores como o pySHACL, o Apache Jena e o TopBraid passam um pente fino rigoroso em cada registro. Eles conferem cardinalidade mínima e máxima, tipos de dados do XSD, listas fechadas de valores permitidos e intervalos numéricos inclusivos. Chegam até a comparar duas propriedades do mesmo registro, confirmando se a data do pedido pré-operatório veio antes da data da cirurgia.

E o mais bonito disso tudo? O validador confere tudo isso sem alterar uma única tripla do seu banco e sem nunca detonar o princípio ex falso quodlibet! Se um prontuário chega faltando campo ou com número fora da faixa, o motor cospe um relatório de validação determinístico apontando linha por linha qual nó falhou e qual regra foi quebrada. Você está entendendo como essa divisão tira o peso das costas da OWL?

## Fechamento localizado e três armadilhas

No centro cirúrgico do hospital oftalmológico, o Padrão de Fechamento Localizado coloca OWL e SHACL dividindo o palco com precisão de relógio suíço. Vamos olhar cada peça no seu devido lugar.

Na TBox escrita em Turtle, ficam preservadas em mundo aberto as definições clínicas e a disjunção anatômica entre olho direito e olho esquerdo. Ali entra também o punning controlado quando um identificador precisa agir ora como classe de protocolo, ora como instância descritiva. Na RBox moram as cadeias de propriedades: se uma prescrição gera a dispensação de um medicamento contendo certo princípio ativo, o motor conecta a prescrição direto àquele princípio ativo.

Só que lá na porta de entrada da ABox, antes que qualquer raciocinador coloque os olhos num único registro, mora a catraca fechada da SHACL. Uma forma de nó voltada às cirurgias oftalmológicas exige contagem mínima de um e máxima de um pra lateralidade, restrita à lista fechada de olho direito ou olho esquerdo. E exige também exatamente um código TUSS em formato textual do XSD.

Faltou a lateralidade ou o código veio vazio? Prontuário barrado na hora e desviado pro Named Graph de quarentena! Só os registros aprovados cruzam a catraca e entram no Named Graph clínico. É apenas sobre essa base limpa que raciocinadores adequados ao perfil, como o ELK ou o RDFox, materializam deduções em lote dentro de um terceiro grafo dedicado às inferências.

Essa separação mata dois coelhos de uma cajadada só. Primeiro, poupa o médico no consultório de esperar a latência pesada de algoritmos de tableaux como HermiT ou Pellet durante consultas SPARQL interativas ao vivo. Segundo, protege o hospital de um desastre silencioso muito famoso na Web de Dados Ligados: a explosão quadrática de n ao quadrado causada pela materialização ingênua da propriedade de igualdade sameAs da OWL!

Para você ter uma ideia do estrago real disso, estudos empíricos na nuvem Linked Open Data mostraram casos em que ligações descuidadas de equivalência entre repositórios saíram fundindo cidades, municípios e instituições inteiras por transitividade! Imagina no hospital: se cem referências se ligarem entre si sem filtro por equivalência transitiva, as combinações cruzadas saltam de cem pra dez mil triplas redundantes num piscar de olhos!

Por isso, grandes provedores passaram a tratar a equivalência forte com extremo cuidado, trocando essa ligação muitas vezes por predicados de mapeamento mais fracos como os do vocabulário SKOS. Quando você precisa mesmo percorrer equivalências em consulta SPARQL, a engenharia madura usa caminhos de propriedade com proteção explícita. A consulta aplica uma cláusula FILTER pra descartar autorreferências, garantindo que sujeito e destino não sejam o mesmo recurso, e outro filtro confirmando que ambos os lados são IRIs válidos.

### As três falhas da fronteira aberta

Beleza, professor, então se eu montar esse Padrão de Fechamento Localizado com OWL de um lado e SHACL do outro, posso dormir tranquilo pra sempre? Bah, quem dera! Mesmo com a fronteira montada direitinho, existem três armadilhas severas nessa costura que exigem vigilância permanente de qualquer engenheiro em produção.

A primeira armadilha é computacional, e foi medida recentemente na fronteira da pesquisa. Em 2026, Oudshoorn, Ortiz e Šimkus demonstraram o custo de validar formas SHACL ao mesmo tempo que axiomas OWL sobre fragmentos expressivos como o Horn-ALCHIQ. O problema explode para complexidade EXPTIME-completa na carga combinada e PTIME-completa na complexidade de dados!

Traduzindo pro dia a dia do plantão: tentar misturar validação fechada e inferência aberta ao vivo na mesma tacada engasga o servidor e derruba o atendimento. A saída madura segue três caminhos claros. Você pode manter a execução sequencial isolada, ou aplicar reescrita consciente de OWL como o algoritmo ShacOWL pro fragmento OWL EL menos. Ou ainda usar fechamento seletivo sobre classes críticas de contraindicação farmacológica com a função close world no Owlready2.

A segunda armadilha é sorrateira demais e mora na lógica de três valores escondida dentro das regras avançadas em SHACL-SPARQL. Presta atenção nesse detalhezinho técnico porque ele já derrubou muita gente experiente.

Imagina um engenheiro escrevendo uma regra avançada com negação por ausência, o comando NOT EXISTS, ou com um filtro numérico, mas esquecendo a guarda explícita de vinculação, a cláusula BOUND. Aí acontece uma mágica bem perigosa. Um campo ausente, cujo estado lógico deveria resultar em INDETERMINATE, colapsa silenciosamente para FALSE! Resultado: o registro corrompido passa sorrindo pela catraca do validador sem disparar um único alarme!

E a terceira armadilha é a mais grave de todas, porque mexe direto com a vida do paciente. Imagina a triagem num plantão corrido de sexta-feira à noite. O sistema grava uma negação fechada dizendo que o paciente não tem alergias, mas o desenvolvedor esqueceu de anexar os carimbos temporais e a trilha completa de proveniência em PROV-O.

Ninguém registrou quem preencheu aquela ficha, em que hora preencheu e se os dados vieram de uma transferência incompleta de outro hospital. Meses depois, um agente de inteligência artificial conectado via MCP lê aquela afirmação seca e converte uma simples lacuna documental daquela noite numa certeza médica eterna! É o ciclo fechado do erro mais perigoso da engenharia semântica em saúde. Faz sentido para você?

## A linha humana entre abrir e fechar

Pra ser bem sincero contigo, quando a gente olha de longe, toda essa engenharia de ontologias parece uma guerra interminável de siglas. CRIA, TOVE, METHONTOLOGY, Metodologia 101, SABiO, Protégé, OWLAPI, Ontop, ROBOT, ODK, NVIDIA Auto Ontology, OntoCurator, RDF, Turtle, R2RML, RML, OWL 2, SHACL, ShEx, PROV-O. Dá até canseira só de tomar fôlego pra falar tudo isso em sequência, né?

Mas baixa a poeira das siglas por um segundo e volta lá pro começo da nossa história, pro paciente sentado no ambulatório de glaucoma às nove da manhã. Quando você enxerga aquele prontuário real, percebe que quase quarenta anos de computação, lógica matemática e engenharia de software giraram ao redor de uma única tensão profundamente humana.

Grandes modelos de linguagem, bancos relacionais e raciocinadores polinomiais entregam velocidade, escala e memória que nenhum cérebro biológico jamais vai alcançar. Só que nenhuma máquina sabe decidir por conta própria onde termina o território aberto do que ainda precisamos investigar e onde começa a catraca fechada que impede um erro cadastral de virar um erro médico.

Desenhar essa fronteira com método, prova formal e rastreabilidade continua sendo o trabalho mais exigente dessa área. Saber exatamente quando deixar a lógica deduzir em liberdade e quando fechar a porta na quarentena é a responsabilidade mais humana de quem coloca conhecimento formal para trabalhar no mundo real.
