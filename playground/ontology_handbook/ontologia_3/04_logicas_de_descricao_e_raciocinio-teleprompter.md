Uma única gota de colírio de maleato de timolol parece a coisa mais inofensiva do mundo perto de um comprimido de tarja preta, né? Só que até 80 por cento do volume dessa gotinha escorre pelos pontos lacrimais direto pra mucosa do nariz. De lá, cai na circulação venosa sem passar pelo fígado e pode disparar um broncoespasmo grave num paciente asmático ou derrubar os batimentos cardíacos de quem tem bloqueio atrioventricular.

Agora repara no que acontece dentro de um hospital oftalmológico movimentado. O diagnóstico de glaucoma tá lá no sistema do ambulatório. O histórico de asma repousa num módulo separado do prontuário. O timolol sai pelo balcão da farmácia, e o agendamento de catarata nasce na guia de faturamento do padrão TISS e TUSS.

Para um banco de dados relacional tradicional, esses quatro registros são apenas linhas de texto em tabelas separadas que jamais conversam entre si. O computador guarda tudo bonitinho, mas não faz a menor ideia do perigo que tá se formando na frente dele.

E esse problema tá longe de ser teórico. Em 2007, John W. Simon e colaboradores publicaram um levantamento na revista Archives of Ophthalmology, que hoje se chama JAMA Ophthalmology, documentando dezenas de cirurgias feitas no olho errado ou com lente intraocular de grau incorreto. Isso aconteceu mesmo depois de a The Joint Commission implantar o Universal Protocol em 2004.

Por que esses erros continuam passando? Porque a semelhança visual entre as siglas OD, de olho direito, e OE, de olho esquerdo, somada à replicação assíncrona entre a biometria óptica, o prontuário e a agenda cirúrgica, deixa brechas abertas o tempo todo. Enquanto isso, a edição internacional do SNOMED CT, a maior terminologia clínica do planeta, já ultrapassa 360 mil conceitos ativos e 830 mil relações clínicas. Nenhum conjunto manual de filtros SQL consegue vigiar esse mar de informação sem começar a se contradizer.

Aí você me pergunta: como é que as Lógicas de Descrição estruturam todo esse conhecimento em três camadas matemáticas pra que o computador deduza riscos e barre incompatibilidades antes da sala de cirurgia? E mais: por que tentar resolver o hospital inteiro com um único motor lógico costuma derrubar o servidor ou, pior ainda, fundir o olho direito com o olho esquerdo em completo silêncio? É isso que a gente vai destrinchar agora.

## A TBox e o limite lógico

Vamos começar pelo começo, lá no dia a dia dos ambulatórios de glaucoma, retina e catarata. Quando um sistema de apoio à decisão entra em campo, o primeiro obstáculo que aparece é o que a gente pode chamar de amnésia taxonômica. Um médico registra glaucoma primário de ângulo aberto no ambulatório. No dia seguinte, chega um laudo externo marcado como glaucoma pseudoexfoliativo, ou trazendo apenas um código do SNOMED CT pra neuropatia óptica glaucomatosa.

Paralelamente, a farmácia entrega o colírio de timolol e o faturamento carimba os códigos procedimentais no padrão TISS e TUSS, que foi instituído pela Agência Nacional de Saúde Suplementar, a ANS, a partir de 2005 para padronizar a troca de informações na saúde suplementar. Só que sem uma camada dedicada a declarar que toda neuropatia óptica glaucomatosa de ângulo aberto pertence a uma mesma família e que olho direito e olho esquerdo se excluem mutuamente, o computador enxerga só palavras soltas. Ele lê o prontuário inteiro, mas o sentido clínico escapa pelos dedos. Faz sentido para você?

### Das redes semânticas ao KL-ONE

Pois bem, essa peleia pra ensinar significado às máquinas é antiga na computação. Lá em 1968, Ross Quillian propôs as redes semânticas tentando imitar o jeito como a memória humana associa conceitos. Seis anos depois, em 1974, Marvin Minsky criou os frames. Curiosidade boa aqui: além de ser um dos grandes cientistas cognitivos do MIT, o próprio Minsky também patenteou em 1957 o microscópio confocal, equipamento hoje indispensável justamente pra fotografar a córnea na oftalmologia.

Só que tanto as redes semânticas quanto os frames sofriam de ambiguidade crônica. O significado de cada nó dependia do código que o programador de plantão tinha escrito naquela semana, o que gerava conclusões imprevisíveis.

Em 1977, fazendo o doutorado em Harvard e trabalhando na Bolt, Beranek and Newman, a BBN, que foi a mesma empresa que construiu os roteadores IMP da ARPANET, Ronald Brachman criou o sistema KL-ONE pra separar de vez o que é definição conceitual do que é fato individual. Mais tarde, o Brachman ainda chefiaria a ciência da computação na AT e T Bell Labs e dirigiria o escritório de tecnologia da DARPA entre 2002 e 2005.

A empolgação com o KL-ONE durou doze anos, até bater de frente numa parede matemática. Em 1989, Manfred Schmidt-Schauß, da Universidade Goethe de Frankfurt, instituição fundada em 1914 com doações de cidadãos sem verba estatal inicial, provou que o problema da subsunção no KL-ONE era indecidível. O culpado eram os chamados mapas de igualdade de papéis. Em português claro: nenhum algoritmo no universo conseguiria garantir uma resposta em tempo finito pra todas as perguntas feitas naquela linguagem.

Essa pancada consolidou o grande compromisso da área, enunciado por Hector Levesque e pelo próprio Brachman entre 1985 e 1987: o equilíbrio entre expressividade e tratabilidade. Cada recurso lógico que você adiciona à linguagem deixa o modelo descrever nuances mais ricas, só que cobra um pedágio exponencial no tempo de cálculo da máquina. A elegância semântica custa caro no processador, e é bom guardar essa ideia porque ela vai voltar já já quando a gente falar dos servidores do hospital.

### Conjuntos e regras na TBox

Para domar esse equilíbrio, as Lógicas de Descrição modernas dividem uma base de conhecimento em três caixas complementares: a TBox, a RBox e a ABox. A primeira é a TBox, a caixa terminológica, que guarda os conceitos do vocabulário e as leis universais do domínio.

Pensa comigo numa comparação bem direta. A TBox funciona como o código de leis de um tribunal, enquanto os pacientes atendidos no dia são os processos protocolados no cartório. As regras definem o que caracteriza um glaucoma de ângulo aberto independentemente de ter zero ou dez mil pessoas esperando na recepção.

Na recomendação oficial do W3C chamada OWL 2 Direct Semantics, publicada em 27 de outubro de 2009 e atualizada em 11 de dezembro de 2012, exatamente na mesma onda em que o HITECH Act de 2009 acelerou os prontuários eletrônicos nos Estados Unidos, essa lógica repousa sobre teoria de conjuntos. Uma interpretação pega um universo não vazio de elementos e associa cada conceito atômico a um subconjunto desse universo. Nessa matemática, existe o conceito topo, que abraça todos os indivíduos concebíveis, e existe o conceito fundo, o conjunto vazio, que marca a contradição absoluta onde ninguém pode morar.

Em cima desses blocos básicos, a TBox monta expressões compostas com regras exatas. A conjunção faz a interseção de dois conjuntos. A disjunção faz a união. O complemento recorta tudo aquilo que tá fora de uma classe. Já os quantificadores ligam conceitos através de relações binárias: a restrição existencial reúne todo indivíduo ligado por uma relação a pelo menos um elemento de determinada classe, enquanto a restrição universal exige que absolutamente todos os elementos ligados por aquela relação pertençam àquela classe.

Com essas peças na mão, a TBox escreve três tipos de sentenças formais. Primeiro, os Axiomas Gerais de Inclusão de Conceitos, que dizem que todo membro de uma classe também pertence a outra. Segundo, as equivalências definicionais, que valem nos dois sentidos como uma definição exata. E terceiro, os axiomas de disjunção, que jogam a interseção de duas classes no conjunto vazio, proibindo qualquer indivíduo de pertencer às duas ao mesmo tempo. Tá claro para você até aqui?

A fronteira exata do que um computador consegue decidir ficou nítida em 1991. Naquele ano, Schmidt-Schauß e Gert Smolka, trabalhando no DFKI, o Centro Alemão de Pesquisa em Inteligência Artificial em Saarbrücken, cidade de fronteira cuja soberania alternou entre França e Alemanha até o referendo de 1955, lançaram a lógica ALC, a Linguagem de Conceitos Atributivos com Complementos. No mesmo ano, na conferência IJCAI, Klaus Schild provou que a lógica ALC equivale sintática e semanticamente à lógica modal multimodal chamada K índice m, onde cada relação vira um caminho de acessibilidade, o quantificador existencial corresponde à possibilidade e o universal corresponde à necessidade.

Esse achado foi um baita atalho científico, porque importou décadas de teoremas prontos sobre decidibilidade, propriedade de modelo finito e bisimulação direto pra engenharia de ontologias. Além disso, toda TBox escrita em ALC cabe dentro do fragmento de duas variáveis da Lógica de Primeira Ordem, escapando da indecidibilidade geral demonstrada por Alonzo Church e Alan Turing lá em 1936. Ainda assim, testar consistência em ALC com inclusões arbitrárias já tem complexidade exponencial completa.

### Perfis OWL 2 na rotina clínica

É justamente esse teto de complexidade que explica a divisão de perfis do padrão OWL 2 do W3C. O OWL 2 Full abandona as restrições sintáticas e cai direto na indecidibilidade.

Já o OWL 2 DL, ancorado na lógica SROIQ com tipos de dados formalizada em 2006 por Ian Horrocks, Oliver Kutz e Ulrike Sattler, preserva a decidibilidade, mas exige motores de tableaux, como o Fact Plus Plus e seu porte em Java chamado JFact, ou motores de hypertableau, como o HermiT, criado em Oxford por Rob Shearer, Boris Motik e Ian Horrocks. Mesmo sendo decidíveis, esses motores ainda sofrem com explosões combinatórias em bases muito densas.

Para garantir velocidade em tempo polinomial, nasceu o perfil OWL 2 EL, baseado nas lógicas EL mais mais e ELH com contradição, propostas em 2005 por Franz Baader, da Universidade Técnica de Dresden, cidade onde Leibniz planejou academias científicas e que se reergueu depois de 1945, junto com Sebastian Brandt e Carsten Lutz.

Esse perfil faz uma poda deliberada: corta a disjunção arbitrária, a negação geral, a quantificação universal e as relações inversas. Ficam a conjunção, a restrição existencial e a disjunção via contradição. Essa limpeza exata permite que raciocinadores baseados em consequências, como o ELK, criado por Yevgeny Kazakov, Markus Krötzsch e František Simančík, classifiquem centenas de milhares de classes em paralelo em poucos segundos.

Na rotina real do hospital oftalmológico, a TBox vive em grafos RDF escritos na sintaxe Turtle e alinhados à ontologia superior BFO, a Basic Formal Ontology, que é norma ISO IEC 21838 parte 2 desde 2021. Para a taxonomia clínica ligada ao SNOMED CT, a TBox roda em OWL 2 EL e passa por classificação em lote no ELK.

Aliás, pra você ter uma ideia das raízes desse vocabulário, o SNOMED CT nasceu em 1965 como SNOP no College of American Pathologists nos Estados Unidos, se fundiu entre 1999 e 2002 aos Read Codes do NHS britânico e desde 2007 é mantido pela SNOMED International em Londres, a mesma cidade onde o pioneiro Moorfields Eye Hospital abriu as portas em 1805, durante as guerras napoleônicas, pra conter o tracoma trazido do Egito.

Em sintaxe Turtle, essa camada declara subsunções diretas, dizendo por exemplo que o glaucoma primário de ângulo aberto é uma subclasse de glaucoma. Mas ela também declara equivalências completas: define que um paciente de risco glaucomatoso é exatamente todo paciente que possui diagnóstico de glaucoma e possui aferição de pressão intraocular elevada. Com isso, assim que o prontuário acumula esses dois fatos, o motor coloca a pessoa no protocolo de alto risco sem depender da memória de ninguém.

Em paralelo, o módulo de regras do centro cirúrgico e da farmácia tem poucas centenas de classes, só que precisa de negações e disjunções pra barrar o timolol em asmáticos ou separar insumos incompatíveis. Por isso, esse módulo usa OWL 2 DL verificado pelo HermiT nas esteiras de integração contínua, gravando regras claras de que olho direito e olho esquerdo são classes totalmente disjuntas, e de que colírio tópico jamais pode ser uma lente intraocular.

Agora presta atenção, porque três modos de falha vigiam essa camada o tempo inteiro. O primeiro é o princípio clássico conhecido em latim como ex falso quodlibet, o princípio da explosão. Basta uma única contradição na TBox, tipo classificar o mesmo indivíduo em duas classes disjuntas, pra que a base inteira fique inconsistente e qualquer absurdo passe a ser logicamente derivável. Por isso a checagem na esteira de integração contínua é obrigatória antes de publicar qualquer versão nova.

O segundo risco é a latência. Chamar um raciocinador DL ao vivo durante uma consulta SPARQL de balcão pode congelar a tela do médico bem na frente do paciente. A saída prática é materializar as inferências offline, de modo assíncrono, gravando o resultado num grafo nomeado dedicado apenas aos dados inferidos.

E o terceiro risco nasce da confusão entre a Suposição de Mundo Aberto da OWL, onde um campo vazio significa simplesmente que o sistema ainda não sabe aquele dado, e a validação rígida exigida em guias TISS e TUSS ou laudos LOINC, padrão iniciado em 1994 pelo Regenstrief Institute em Indianápolis. Para resolver esse entrevero, a equipe tira da OWL a obrigação de cobrar campo preenchido e passa essa tarefa pra regras SHACL, recomendação do W3C de 20 de julho de 2017, que trabalha em Suposição de Mundo Fechado.

Só que uma TBox impecável ainda deixa um ponto cego perigoso, viu? Se o exame de tomografia aponta uma lesão na mácula do olho esquerdo, a anatomia diz que a mácula faz parte da retina esquerda e a farmácia libera um colírio de timolol, como é que o computador conecta esses elos sem se perder no caminho? Você já deve imaginar que falta a segunda caixa.

## RBox e a fusão silenciosa

Olha só o trajeto de um dado clínico dentro do hospital. Um paciente faz uma tomografia de coerência óptica, o exame de OCT, focado na mácula esquerda. O catálogo anatômico sabe que essa mácula integra a retina esquerda. Enquanto isso, a farmácia registra a saída de um frasco cujo princípio ativo é o timolol, catalogado no padrão RxNorm, que é mantido desde 2002 pela National Library of Medicine em Bethesda, subúrbio de Washington batizado em 1871 em referência ao tanque bíblico de cura.

Sem regras formais pra compor essas relações, o motor fica mudo. Ele não consegue deduzir que o exame avaliou o segmento posterior do olho esquerdo, nem cruzar a cadeia que liga prescrição, entrega do frasco e princípio ativo ao histórico de asma anotado em outra tela.

Quem resolve essa trama é a RBox, a caixa relacional, o segundo pilar da tríade. Ela governa as relações binárias entre objetos, aquelas propriedades que ligam um indivíduo a outro formando pares ordenados. Nessa álgebra, Axiomas de Inclusão de Papéis permitem especializar relações, tipo dizer que realizar um exame de OCT é um caso específico de realizar um exame oftalmológico.

Sobre essa base entram propriedades inversas, transitividade, que leva a letra S em homenagem à lógica modal S4 de Clarence Irving Lewis, além de simetria, assimetria, reflexividade, irreflexividade, disjunção de papéis e funcionalidade. Na propriedade funcional, se um elemento tá ligado a dois destinos pela mesma relação, a matemática obriga que esses dois destinos sejam a mesma coisa. Guarda esse detalhezinho sobre funcionalidade, tá? Porque daqui a dois minutos ele vai causar o maior susto desse capítulo.

### Cadeias de propriedades e regularidade

O verdadeiro salto de poder na RBox vem das cadeias de propriedades, a famosa letra R da lógica SROIQ. Elas aplicam a lógica do amigo do meu amigo direto na anatomia humana. Se um achado aparece numa subestrutura e essa subestrutura faz parte de um órgão maior, o achado se projeta automaticamente sobre o órgão inteiro.

Só que esse poder todo esbarra num precipício matemático. Em 2006, Horrocks, Kutz e Sattler mostraram que misturar cadeias de propriedades sem restrição junto com restrições de cardinalidade permite codificar grades bidimensionais infinitas equivalentes ao problema do ladrilhamento de dominó de Hao Wang, lá de 1961. E quando isso acontece, a lógica despenca na indecidibilidade.

Para manter o OWL 2 DL decidível, a norma do W3C impõe regras globais de regularidade que proíbem ciclos arbitrários nas cadeias. Mais importante ainda: ela limita restrições de cardinalidade, irreflexividade e disjunção exclusivamente aos chamados papéis simples, que são propriedades que não são transitivas nem aparecem no resultado de uma cadeia.

Em produção, a equipe do hospital escreve essa RBox em Turtle com todo cuidado do mundo. O sistema declara que realizar OCT é subpropriedade de realizar exame oftalmológico, marca a relação de parte anatômica como propriedade transitiva e encadeia exame, estrutura avaliada e parte anatômica pra derivar onde o achado clínico mora. Assim, uma lesão macular vista no OCT sobe direto pra retina e pro globo ocular.

Ao mesmo tempo, a equipe proíbe a transitividade em relações associativas simétricas, como a relação de interação entre medicamentos. Pensa comigo no desastre que seria se a interação medicamentosa fosse transitiva. O colírio A interage com o remédio B, e o remédio B interage com o remédio C. Se o computador concluísse que A interage com C, ia disparar um monte de alarme falso na tela. Em poucos dias, os médicos começariam a fechar todos os alertas sem ler por pura fadiga. Entendeu por que essa escolha importa tanto?

### Propriedades funcionais sem nome único

Mas bah, a armadilha mais traiçoeira da RBox mora na colisão entre propriedades funcionais e a ausência da Premissa de Nome Único na OWL. Num banco SQL comum, dois códigos primários diferentes sempre apontam pra dois objetos diferentes. Na OWL, não é assim. Duas identificações distintas podem muito bem ser apenas dois apelidos pra mesma coisa no mundo real.

Agora imagina o estrago prático disso no centro cirúrgico. Cirurgias em sítio errado envolvendo a simetria entre olho direito e olho esquerdo estão entre os eventos sentinela mais vigiados pela The Joint Commission e pela American Academy of Ophthalmology, a AAO, fundada em 1896. Suponha que a propriedade que liga a cirurgia ao olho seja declarada como funcional, porque cada cirurgia incide sobre um único olho. Aí um erro de digitação associa o mesmo agendamento tanto ao olho direito quanto ao olho esquerdo do paciente 409.

Você deve estar pensando assim: tá, professor, mas nesse caso o sistema acende uma tela vermelha gigante e bloqueia a cirurgia, né? Então, não é bem assim não. Um engenheiro acostumado a bancos relacionais esperaria exatamente essa tela de erro. Só que o raciocinador OWL obedece à matemática ao pé da letra e conclui em silêncio: olha, se a cirurgia só tem um olho e vocês me passaram dois nomes, então o olho direito e o olho esquerdo do paciente 409 são a mesma coisa.

Ele aplica a relação de igualdade sameAs e funde os dois olhos do paciente num único indivíduo lógico sem avisar absolutamente ninguém. A regra matemática continua intacta, só que o paciente vai pro vinagre. Para transformar essa fusão ocular silenciosa num erro bloqueante capturado pelo HermiT ou pelo Fact Plus Plus, o modelo precisa declarar explicitamente que essas instâncias são diferentes entre si ou que as classes de lateralidade são disjuntas.

Existe ainda um segundo gargalo físico na RBox, que é o custo de armazenamento. Materializar todas as conexões de propriedades transitivas e de grupos de equivalência cresce de forma quadrática. Em escala humana, um bloco de 10 mil estruturas ou eventos ligados entre si explode pra até 100 milhões de pares gravados em disco, sufocando os índices do banco. Por isso, sistemas em produção costumam calcular essas travessias sob demanda usando os caminhos de propriedade do SPARQL 1.1, recomendação do W3C publicada em 21 de março de 2013.

### Eventos clínicos e grafos de propriedades

Para fechar o quadro da RBox, aparece um atrito de formato bem concreto. Propriedades em OWL ligam sempre dois elementos por vez, enquanto um evento clínico real carrega várias informações juntas. Uma única medição de tonometria traz o paciente, o olho direito ou esquerdo, o valor em milímetros de mercúrio, o código LOINC do método de aplanação e a hora exata da coleta.

É justamente aqui que entra a disputa com os chamados Labeled Property Graphs, os bancos de grafos de propriedades, popularizados desde 2007 pela sueca Neo4j, nascida em Malmö, cidade conectada a Copenhague pela ponte do Øresund desde o ano 2000, com o banco Neo4j e a linguagem Cypher. Para ser bem sincero, quem já programou um protótipo rápido em grafo sabe como é tentador pendurar pares de chave e valor direto na aresta no Neo4j e resolver a consulta em cinco minutos.

Só que essa facilidade cobra seu preço quando o hospital cresce. Os grafos de propriedades abrem mão de semântica teórico-modelo padronizada e de inferência taxonômica nativa em OWL 2, acabando por prender regras médicas dentro de consultas proprietárias.

No ecossistema RDF e OWL, a engenharia foge de dois extremos ruins. O primeiro é a reificação clássica de declarações, que multiplica por quatro o número de triplas pra cada dado anotado, transformando 1 milhão de registros em 4 milhões. O segundo são as propriedades unitárias, conhecidas como singleton properties, que inventam um predicado exclusivo pra cada linha e estilhaçam os índices de busca.

O caminho limpo é o padrão de qualificação por classe de evento. Você cria um recurso explícito pra medição de tonometria, alinhado à ontologia de proveniência PROV-O, padronizada pelo W3C em 30 de abril de 2013, sempre que o raciocinador OWL precisar enxergar aquele evento. Já o RDF-star, em padronização pelo grupo RDF 1.2 do W3C desde 2022, fica reservado pra pendurar metadados de origem, fonte documental e escore de confiança quando não há necessidade de inferência OWL clássica sobre as triplas citadas.

Com a TBox e a RBox de pé, o hospital já tem leis rigorosas e conexões seguras. Só que nenhuma regra salva ninguém no papel até bater de frente com os milhões de prontuários incompletos que chegam todo santo dia na terceira caixa.

## ABox entre mundo aberto e fechado

É na ABox, a caixa assertórica, que a matemática encontra o corredor do hospital. Ali moram os indivíduos nomeados e os eventos datados do dia a dia. É onde tá a paciente 4821, o olho direito e o olho esquerdo dela, a tonometria 901 registrando 24 milímetros de mercúrio no olho direito às nove e quinze da manhã, o exame de OCT 104 com código LOINC, a retirada do colírio de latanoprosta, que é um análogo de prostaglandina no RxNorm, e a guia TISS com o código TUSS 30306027 pronta pro centro cirúrgico.

Formalmente, a ABox reúne um conjunto finito de afirmações sobre indivíduos nomeados, divididas entre afirmações de conceito, dizendo a qual classe alguém pertence, e afirmações de papel, ligando dois indivíduos por uma relação. Em cima da tríade completa de TBox, RBox e ABox, os motores verificam a consistência global, checam instâncias, fazem a classificação mais específica de cada indivíduo e respondem a consultas mediadas por ontologias.

Agora olha só o verdadeiro choque cultural dessa camada: a diferença entre o mundo aberto das ontologias e o mundo fechado dos bancos corporativos. Em 1978, o canadense Raymond Reiter, nascido em Toronto em 1939, doutor pela Universidade de Michigan em 1967 e criador também da lógica de defaults e do cálculo de situações, formalizou a Hipótese do Mundo Fechado num artigo clássico sobre bancos de dados.

Sob a Hipótese do Mundo Fechado, tudo o que não aparece no banco é considerado falso. Numa companhia aérea, isso faz todo sentido do mundo: se não existe nenhuma linha reservando o assento 14A na tabela SQL, a poltrona tá livre e pronto. Só que num pronto-socorro, essa mesma premissa mata.

Se um paciente transferido de outra clínica chega com a tabela de alergias em branco, a Suposição de Mundo Aberto da ABox impede o sistema de assumir que ele não tem alergia a nenhum remédio. O dado ausente continua sendo exatamente o que ele é na realidade: desconhecido. Em contrapartida, na hora de liberar uma cirurgia de catarata ou mandar uma guia TISS e TUSS pro convênio, o hospital precisa exatamente do oposto. Sem a lateralidade de olho direito ou esquerdo preenchida e sem termo de consentimento assinado, o fluxo precisa parar na porta sob regime de mundo fechado. Percebe o padrão dessa tensão?

### Dados esparsos e tempo clínico

Como se esse cabo de guerra já não desse trabalho suficiente, doenças oculares crônicas como o glaucoma geram dados muito esparsos no tempo. Um paciente mede a pressão intraocular hoje no consultório e só volta quatro meses depois, deixando 120 dias inteiros sem nenhuma observação direta.

Para acompanhar a progressão clínica nesse intervalo sem explodir o custo computacional, Lógicas de Descrição temporais leves, como a família T ELH com contradição, usam a chamada semântica de mundo mínimo combinada a conectivos convexos sobre intervalos temporais. Esse recurso interpola a persistência do quadro crônico entre uma consulta e outra, mantendo a complexidade de dados em tempo polinomial.

### Virtualização ou materialização no hospital

Na prática, cada evento entra na ABox em Turtle carregando sua identidade completa: o tipo da tonometria de aplanação, a paciente, a lateralidade, o código LOINC 56844-4, o valor decimal de 24 milímetros de mercúrio e o carimbo de data e hora de proveniência. Só que pra puxar milhões desses registros dos bancos relacionais legados e das mensagens assistenciais, a engenharia precisa escolher entre dois caminhos bem distintos, ditados por desempenho e legislação.

O primeiro caminho é a virtualização, usando acesso a dados baseado em ontologias e grafos virtuais de conhecimento, conhecidos pelas siglas OBDA e VKG. Aqui entram mapeamentos declarativos no padrão W3C R2RML, publicado em 27 de setembro de 2012, rodando em motores como o Ontop. O Ontop nasceu na Universidade Livre de Bozen-Bolzano, no Tirol do Sul italiano, região alpina bilíngue redesenhada pelo Tratado de Saint-Germain em 1919, e ganhou suporte comercial pela empresa Ontopic em 2019.

Por dentro, o Ontop pega a consulta SPARQL e reescreve ela usando os axiomas da TBox em OWL 2 QL através de uma técnica chamada reescrita por testemunhas de árvore. Isso gera uma união de consultas conjuntivas que se desdobra via R2RML num SQL enxuto, cortando junções redundantes com a ajuda das chaves estrangeiras do banco original.

A grande vantagem aparece na conformidade com a Lei Geral de Proteção de Dados, a LGPD, Lei 13.709 de 2018. Nenhum dado sensível do paciente é copiado pra fora do banco primário, o armazenamento não duplica e o faturamento enxerga os números em tempo real. O limite fica no teto expressivo da família DL-Lite e no peso das junções SQL quando a consulta exige muitos saltos entre tabelas.

O segundo caminho é a materialização determinística via especificações RML ou RML-star, executadas por motores como o Morph-KGC, criado em Madri pelo grupo de Engenharia Ontológica da Universidade Politécnica, que particiona os mapeamentos pra gastar menos memória RAM. Ele converte arquivos JSON no padrão HL7 FHIR, cuja primeira versão de teste surgiu em 2014, e guias XML do padrão TISS em triplas gravadas fisicamente em bancos de triplas como o GraphDB ou o RDFox, rodando sob OWL 2 RL ou EL.

Aliás, o GraphDB é feito pela empresa Ontotext, fundada no ano 2000 em Sófia, na Bulgária, cidade onde as ruínas romanas de Sérdica descansam logo abaixo das estações do metrô. Nesse caminho, a consulta multi-salto entrega latência baixa e previsível; em troca, o hospital convive com uma janela controlada de consistência eventual entre o banco transacional e o grafo semântico.

### Portão SHACL e agentes de IA

Independentemente de escolher virtualização ou materialização, nenhuma tripla entra no raciocinador sem cruzar um portão de validação SHACL guiado pelo padrão de fechamento localizado. As regras de formato exigem cardinalidade exata de no mínimo um e no máximo um valor, tipo numérico decimal rigoroso e lateralidade presa estritamente ao par olho direito ou olho esquerdo. Qualquer registro defeituoso cai na hora num grafo separado de quarentena, impedindo que lixo cadastral dispare contradições globais ou aquelas fusões silenciosas por igualdade.

E repara bem: essa separação vai muito além de capricho de engenharia. É uma questão de sobrevivência matemática. Entre 2018 e 2024, pesquisadores como Julien Corman, Juan Reutter, Ognjen Savković e Shqiponja Ahmetaj provaram que validar regras SHACL recursivas junto com axiomas OWL eleva a complexidade combinada pra tempo exponencial completo, mesmo em fragmentos leves. O culpado é o quantificador existencial, que gera indivíduos anônimos interagindo sem parar com as checagens fechadas do SHACL.

Para driblar esse muro, o hospital materializa as inferências da ABox aprovada offline num grafo dedicado de inferências com trilha completa em PROV-O, registrando atividade e agente gerador, ou recorre a compiladores como o ShacOWL pra fragmentos leves da OWL, que embutem os axiomas da TBox direto nos caminhos do SHACL.

Na ponta final dessa estrutura, agentes de inteligência artificial conectados por servidores MCP, o Model Context Protocol, só enxergam esses grafos validados através de ferramentas tipadas de leitura. Mesmo que um modelo de linguagem alucine na hora de montar uma pergunta, ele não tem permissão nem canal pra contaminar a tríade de TBox, RBox e ABox. Você está entendendo como cada portão protege o próximo?

Só que saber onde guardar e validar os fatos ainda é metade da história. Quando o prontuário acusa pressão ocular alta, afinamento de fibras nervosas e um erro na guia cirúrgica ao mesmo tempo, o que é que o raciocinador faz por dentro pra acusar o perigo e convencer o médico de que o alerta é real?

## Por dentro de um raciocinador

Até aqui, TBox, RBox e ABox formam um conjunto estático parado no disco. Quem coloca essa engrenagem inteira pra girar é o raciocinador.

Imagina uma manhã comum no ambulatório de glaucoma. O prontuário registra uma tonometria de aplanação com pressão intraocular de 26 milímetros de mercúrio no olho direito. O exame de OCT aponta afinamento da camada de fibras nervosas da retina no mesmo olho, e a farmácia libera maleato de timolol. Ao mesmo tempo, uma guia TISS paralela agenda uma facoemulsificação com código TUSS ligado, por um erro de digitação, tanto ao olho direito quanto ao olho esquerdo juntos.

Um banco SQL tradicional ou um grafo RDF sem motor lógico jamais deduz que esse paciente pertence à classe de alto risco glaucomatoso se ninguém digitou esse rótulo na mão. Do mesmo jeito, ele deixa aquele conflito anatômico de lateralidade dupla caminhar tranquilo até a porta do centro cirúrgico.

Na semântica oficial do W3C OWL 2, uma base de conhecimento é consistente quando admite pelo menos um modelo capaz de satisfazer todos os axiomas ao mesmo tempo. E um axioma é logicamente implicado quando se mostra verdadeiro em absolutamente todos os modelos possíveis daquela base.

### Os cinco serviços dedutivos padrão

Sobre essa base formal, um raciocinador executa cinco serviços dedutivos padrão. Em lógicas expressivas com negação plena, como ALC e SROIQ com tipos de dados, todos esses cinco serviços se reduzem matematicamente a provas por refutação.

Vamos lá, o primeiro serviço é a verificação de consistência, que testa se existe pelo menos um modelo válido pra base inteira. O segundo é a satisfatibilidade de conceito, que checa se uma classe pode ter algum membro sem gerar contradição. O terceiro é a subsunção, que decide se toda instância de uma classe também pertence a outra, testando se a interseção da primeira com a negação da segunda fica insatisfatível.

O quarto serviço é a classificação automática, que calcula toda a poli-hierarquia entre classes nomeadas, revela sinônimos lógicos e denuncia classes que ficaram vazias por acidente. E o quinto reúne a verificação de instância, checando se um indivíduo específico pertence a uma classe, junto com a realização, que aponta as classes mais específicas de cada pessoa no prontuário. Já em fragmentos leves sem negação geral, como ELH com contradição, regras de completamento e saturação substituem a refutação em tempo polinomial, disparando erro assim que surge uma inclusão degenerada ligando o conjunto universo ao conjunto vazio.

### Justificação e reparo na clínica

Só que em medicina, um computador que apenas acende uma luz vermelha na tela sem dizer o porquê gera desconfiança na hora e traz um baita risco jurídico. Aí você me diz: tá, professor, mas se o alerta tá certo, o médico não devia só aceitar? Capaz! Nenhum cirurgião vai cancelar um procedimento porque uma caixa preta piscou vermelho sem explicar a conta. Por isso, a auditoria clínica exige quatro serviços não padrão.

O mais importante deles é a explicação de implicações, também chamada de justificação, formalizada entre 2008 e 2011 por Matthew Horridge, Bijan Parsia e Ulrike Sattler na Universidade de Manchester, a mesma cidade inglesa onde a primeira ferrovia interurbana de passageiros do mundo, ligando Manchester a Liverpool, começou a rodar em 1830. A justificação isola o subconjunto mínimo de axiomas capaz de gerar aquele alerta. Em vez de mandar o oftalmologista caçar a causa no meio de 360 mil sentenças, o sistema mostra exatamente os três ou quatro axiomas que dispararam a contraindicação. O alerta explica a própria conta.

Ao lado da justificação trabalham outros três serviços vitais. O reparo de ABox encontra o maior subconjunto consistente ou os cortes mínimos pra remover fatos conflitantes sem apagar o resto do prontuário. A abdução sugere hipóteses clínicas faltantes pra explicar os sinais observados no paciente. E a extração de módulos por localidade sintática, formalizada por Bernardo Cuenca Grau e colaboradores entre 2007 e 2008, recorta uma fatia autocontida do SNOMED CT focada apenas em oftalmologia, preservando 100 por cento das implicações lógicas daquele vocabulário.

Agora presta atenção num detalhezinho de sintaxe em Turtle que costuma pegar até engenheiro experiente com cara de tacho: a diferença entre condição apenas necessária, escrita como subclasse, e condição necessária e suficiente, escrita como classe equivalente. Se o modelador declara apenas que paciente de risco glaucomatoso é subclasse de quem tem pressão alta e OCT alterado, a seta lógica só aponta pra cima. O motor deduz que quem já foi carimbado como paciente de risco tem pressão alta e exame alterado, mas jamais classifica um paciente novo a partir dos exames dele.

Quando você troca pra classe equivalente, o caminho abre nos dois sentidos. Qualquer prontuário com tonometria elevada e OCT alterado ganha automaticamente o rótulo de paciente de risco glaucomatoso. Junto disso, a cadeia de propriedades carrega a lateralidade do exame de OCT direto pro achado clínico, enquanto as declarações de disjunção entre olho direito e olho esquerdo, e entre colírio tópico e lente intraocular, vigiam as contradições.

Esse mesmo cuidado vale pra propriedades funcionais como ocupar uma sala cirúrgica: sem declarar explicitamente que duas instâncias são diferentes entre si, duas identificações jogadas na mesma sala se fundem em silêncio por igualdade. E sem SHACL na entrada exigindo pelo menos um valor pra lateralidade e código TUSS, ou sem reescrita consciente de OWL como o ShacOWL, ou sem materialização offline num grafo de inferências rastreado em PROV-O pra abastecer pipelines de GraphRAG e agentes MCP, o sistema cai no risco de explosão lógica ou de lentidão insuportável. Faz sentido para você?

### Três rotas para decisão médica

Vale parar um segundo e comparar com honestidade as três rotas concorrentes pra essa camada de decisão clínica. A primeira aposta em bancos SQL puros cercados por regras escritas no código das aplicações. Quando o hospital precisa lidar com poli-hierarquias biomédicas de centenas de milhares de termos e expressões pós-coordenadas do SNOMED CT, essas regras espalhadas em vários microsserviços começam a se contradizer em silêncio, até o erro aparecer no paciente.

A segunda rota aposta num banco de grafos de propriedades puro consultado via Cypher. As travessias sobre eventos com vários atributos rodam rápido, só que a verificação formal de consistência e a subsunção automática somem do mapa, jogando no colo do desenvolvedor a lida manual de reprogramar cada regra taxonômica.

A terceira rota combina OWL 2 particionado, SHACL e PROV-O. Ela vence de lavada no quesito de raciocínio dedutivo auditável, mas exige franqueza sobre dois limites bem reais. O primeiro é o gargalo de aquisição de conhecimento: manter os axiomas da TBox alinhados a protocolos oftalmológicos que mudam todo ano consome um tempo raro de médicos e ontologistas.

O segundo limite é a natureza bivalente das Lógicas de Descrição clássicas, que trabalham com verdadeiro ou falso. Quando o médico precisa calcular a probabilidade gradual de uma hipertensão ocular virar glaucoma em cinco anos, precisam entrar modelos probabilísticos, redes bayesianas ou extensões nebulosas trabalhando ao lado do motor dedutivo.

Ainda resta uma pergunta prática que derruba metade dos projetos semânticos logo no primeiro mês. Você já deve estar pensando nela: se o OWL 2 DL é tão expressivo, por que o hospital simplesmente não liga o SNOMED CT inteiro dentro de um único raciocinador DL e encerra o assunto?

## ELK, Fact Plus Plus e HermiT

Faz o teste na sua cabeça agora. Tenta carregar a edição completa do SNOMED CT junto com a ontologia departamental do hospital pra classificar expressões pós-coordenadas, tipo um glaucoma secundário a uveíte anterior no olho esquerdo combinado com edema macular cistoide, dentro de um raciocinador genérico de tableaux. O servidor devora dezenas de gigabytes de memória RAM e morre por tempo esgotado muito antes de terminar a árvore de classes.

Agora faz o experimento inverso. Pega um classificador ultrarrápido feito pra taxonomias gigantes e joga nele as regras do centro cirúrgico cheias de disjunções, negações explícitas e cardinalidades qualificadas. O motor rejeita ou ignora em silêncio exatamente as barreiras que impediam o erro médico. O mesmo algoritmo que acelera o catálogo acaba cegando o bloqueio cirúrgico.

A razão pra isso tá gravada na teoria da complexidade. O OWL 2 Full é indecidível. O OWL 2 DL, baseado em SROIQ com tipos de dados, mantém a decidibilidade ao isolar papéis não simples longe de cardinalidade, irreflexividade e funcionalidade, só que o preço no pior caso assusta: em 2008, Yevgeny Kazakov provou que o raciocínio em SROIQ pleno tem complexidade duplamente exponencial não determinística completa. Numa base com milhões de triplas, o relógio simplesmente não fecha.

### Os três perfis tratáveis do W3C

Para resolver esse impasse sem jogar fora a lógica formal, Boris Motik, Bernardo Cuenca Grau, Ian Horrocks, Zhe Wu, Achille Fokoue, Carsten Lutz e o grupo de trabalho do W3C padronizaram em 2009 três perfis tratáveis em tempo polinomial.

O primeiro é o OWL 2 EL, baseado nas lógicas EL, EL mais mais e ELH com contradição, propostas por Baader, Brandt e Lutz em 2005. Ele mantém conjunções, existenciais, nominais, hierarquias e cadeias de papéis, além de disjunção via contradição, mas exclui negação arbitrária, união, quantificação universal e papéis inversos. Com isso, resolve classificação e verificação de instância em tempo polinomial, sustentando o SNOMED CT com folga.

O segundo é o OWL 2 QL, apoiado na família DL-Lite criada a partir de 2005 por Diego Calvanese, Giuseppe De Giacomo, Domenico Lembo, Maurizio Lenzerini e Riccardo Rosati entre a Universidade Sapienza de Roma, fundada em 1303 pelo papa Bonifácio oitavo, e a Universidade de Bozen-Bolzano. Ele restringe existenciais do lado esquerdo e cadeias de papéis pra garantir reescritibilidade em primeira ordem com complexidade de dados ultrabaixa, de classe AC zero, permitindo traduzir consultas SPARQL direto pra SQL sobre bancos relacionais no modelo de virtualização.

O terceiro é o OWL 2 RL, inspirado nos Programas de Lógica de Descrição de Benjamin Grosof, Ian Horrocks, Raphael Volz e Stefan Decker de 2003, e na semântica pD estrela de Herman ter Horst de 2005. Ele escreve um subconjunto do OWL 2 como regras de Horn, permitindo encadeamento pra frente em tempo polinomial dentro de motores Datalog e bancos de triplas, com avaliação seminaïve e manutenção incremental por algoritmos como o DRed, de apagar e rederivar. Tá claro para você como cada perfil negocia um pedaço da expressividade pra ganhar velocidade?

### Como cada motor calcula por dentro

Cada um dos três raciocinadores clássicos da literatura foi desenhado em cima de uma engrenagem algorítmica bem diferente pra atender esses perfis.

Começando pelo ELK, escrito em Java em Oxford entre 2011 e 2014 por Yevgeny Kazakov, Markus Krötzsch e František Simančík. Ele atende exclusivamente ao OWL 2 EL. Em vez de montar modelos explícitos por tableaux, o ELK normaliza os axiomas em seis formatos elementares e aplica regras baseadas em consequências em filas concorrentes sem bloqueio espalhadas por todos os núcleos do processador.

O resultado prático impressiona: ele classifica todo o SNOMED CT e suas extensões, mais de 360 mil conceitos e 830 mil relações, em cerca de dez segundos. A contrapartida é seca: qualquer construtor fora de EL mais mais fica de fora, e ele não faz completação arbitrária de ABoxes OWL 2 DL pela OWL API.

No extremo oposto tá o Fact Plus Plus, programado em C mais mais em Manchester em 2006 por Dmitry Tsarkov e Ian Horrocks, com aquele porte em Java chamado JFact. Ele representa a terceira geração de motores OWL 2 DL usando tableaux analíticos: passa conceitos pra forma normal negativa, abre conjunções no mesmo nó, cria nós sucessores pra restrições existenciais, propaga restrições universais pelas arestas e abre ramificações não determinísticas a cada disjunção, até encontrar um choque contraditório ou parar por bloqueio em pares em TBoxes cíclicas.

Ele suporta todo o SROIQ com tipos de dados, só que essa ramificação cega provoca explosões combinatórias pesadas. Em baterias densas de validação de OWL e SHACL, o Fact Plus Plus chega a estagnar em cerca de 40 por cento dos casos.

Para domar essas ramificações, o HermiT, escrito em Java em Oxford entre 2008 e 2014 por Rob Shearer, Boris Motik, Ian Horrocks e Birte Glimm, abriu a quarta geração de motores OWL 2 DL trocando os tableaux clássicos pelo cálculo de hypertableau com bloqueio em qualquer lugar. Ele transforma a TBox em cláusulas lógicas e só dispara regras de hiper-resolução quando todos os átomos do antecedente já estão no modelo, cortando milhões de ramos especulativos inúteis. Ao mesmo tempo, o bloqueio em qualquer lugar interrompe a expansão de um nó assim que qualquer outro nó anterior no grafo inteiro exibe o mesmo rótulo conceitual.

Assim, o HermiT resolve ontologias complexas onde tanto o Fact Plus Plus quanto o Pellet estouram o tempo limite, ainda que continue sofrendo custo exponencial diante de ABoxes gigantescas. Para quem não lembra, o Pellet foi o motor Java pioneiro do grupo Mindswap da Universidade de Maryland, criado por James Hendler e Evren Sirin, depois levado pra Clark e Parsia e pra Stardog Union.

As competições empíricas ORE, sigla pra OWL Reasoner Evaluation, realizadas todo ano entre 2013 e 2015 sobre milhares de ontologias reais do BioPortal e do OBO Foundry, bateram o martelo de vez: nenhum motor aguenta o tirão em todas as faixas. O ELK dominou as taxonomias EL massivas, enquanto o HermiT e motores híbridos como o Konclude, da Universidade de Ulm, ao lado de competidores como o Trowl, lideraram as ontologias DL expressivas.

Aí bate aquela dúvida inevitável: se a matemática tá madura desde 2009 e os motores provaram seu valor nas baterias da ORE até 2015, por que a maioria dos hospitais ainda convive com sistemas cegos que não conversam entre si?

## Particionando o hospital na prática

Basta olhar pro mapa das universidades por trás do OWL 2 pra entender como o mercado se formou. O eixo Manchester, Oxford, Dresden, Roma e Bozen-Bolzano concentrou os autores da norma do W3C e gerou empresas derivadas pra levar esse raciocínio à escala industrial. A Oxford Semantic Technologies surgiu em 2017, fundada por Ian Horrocks, Boris Motik e Peter Crocker pra comercializar o RDFox, e a Ontopic nasceu em 2019 em Bozen-Bolzano pra sustentar o Ontop em ambiente corporativo.

Na saúde, porém, os incentivos econômicos puxam pro lado contrário. Fornecedores tradicionais de prontuários eletrônicos proprietários lucram justamente mantendo os dados clínicos trancados em esquemas relacionais fechados que encarecem qualquer troca de fornecedor. Enquanto isso, reguladores como a ANS no Brasil e consórcios como o HL7 FHIR concentram esforços em padronizar a casca sintática da troca de documentos. Sobra pras equipes de engenharia clínica e informática médica construir a camada semântica que liga esses silos sem ficar refém de monopólios de software.

### As quatro fatias em produção

Em produção, o hospital oftalmológico abandona de vez o sonho de um motor único e particiona a infraestrutura pelo perfil matemático de cada tarefa.

Na primeira fatia fica o módulo terminológico clínico, responsável por alinhar diagnósticos de glaucoma, retinopatia diabética, catarata e pós-coordenações de olho direito e olho esquerdo ao SNOMED CT. Ele roda estritamente em OWL 2 EL com classificação paralela no ELK, disparada pela OWL API ou pela ferramenta de linha de comando ROBOT, padronizada pelo consórcio OBO Foundry, dentro da esteira de integração contínua.

Na segunda fatia entra o módulo de regras do centro cirúrgico e da farmácia hospitalar. Como a TBox aqui é enxuta, com algumas centenas de classes, mas exige disjunções entre cirurgia eletiva e cirurgia de urgência, cardinalidade qualificada garantindo exatamente um implante de lente intraocular e negações pra incompatibilidades de colírios no RxNorm, ele roda em OWL 2 DL auditado pelo HermiT na esteira antes de qualquer publicação.

A equipe pode até prototipar essas regras em Python com a biblioteca Owlready2, criada por Jean-Baptiste Lamy na Universidade Sorbonne Paris Nord, mantendo a disciplina férrea de deixar papéis transitivos anatômicos fora de qualquer restrição de cardinalidade pra não escorregar sem querer pro OWL 2 Full.

Na terceira fatia tá o volume pesado do prontuário e do faturamento TISS e TUSS: milhões de aferições de pressão intraocular, códigos LOINC e guias repousando em PostgreSQL, num patamar onde o HermiT e o Fact Plus Plus ficam inviáveis. Aqui a escolha se divide entre duas rotas escaláveis.

A rota de virtualização usa OWL 2 QL com Ontop ou Mastro, que é o sistema pioneiro da Sapienza de Roma, reescrevendo SPARQL em SQL sobre mapeamentos R2RML e protegendo dados sensíveis sob a LGPD sem duplicação, ao preço dos limites de DL-Lite e de junções mais pesadas. A outra rota é a materialização em lote com Morph-KGC sobre RML e RML-star combinado com regras incrementais OWL 2 RL em GraphDB ou RDFox, gravando as triplas inferidas num grafo nomeado dedicado com latência determinística e aceitando uma pequena janela de consistência eventual.

Para ser sincero com você, quem olha pra essa divisão de quatro perfis, validação SHACL em quarentena e trilha PROV-O logo percebe que não existe mágica barata na informática médica. Manter uma TBox fiel aos protocolos clínicos exige médicos sentados ao lado de engenheiros revisando axiomas a cada nova diretriz, e nenhum raciocinador lógico substitui um modelo estatístico quando o risco é probabilístico e gradual.

No fim das contas, voltar àquela gotinha de colírio de timolol e à guia de catarata com olho direito e olho esquerdo trocados coloca tudo no devido lugar. Um único motor lógico tentando abraçar o hospital inteiro ou congela na sala de espera ou funde os dois olhos em silêncio. Já a separação disciplinada entre OWL 2 EL, QL, RL, DL e SHACL garante que cada peça faça exatamente o trabalho que a matemática permite concluir a tempo, antes de o paciente cruzar a porta do centro cirúrgico.
