Imagina a cena. Você entra num ambulatório de glaucoma só pra medir a pressão dos olhos. Consulta rápida, coisa rotineira, né? Pois bem, assim que esse único atendimento encosta nos computadores do hospital, ele se parte em quatro versões diferentes que mal conversam entre si.

O aparelho de tonometria grava 24 milímetros de mercúrio colado nas letrinhas OD dentro do prontuário eletrônico. Ao mesmo tempo, o setor de faturamento emite uma guia no padrão TISS com os códigos TUSS da tonometria e da campimetria, amarrados só na carteira do seu convênio. E no corredor ao lado, a farmácia dá baixa num colírio hipotensor numa tabela completamente isolada de estoque.

Como se já não bastasse esse entrevero, hoje ainda entra um quarto personagem na história. Um agente de inteligência artificial, conectado ao hospital por meio do Model Context Protocol, o famoso MCP, tenta ler tudo isso pra confirmar se o paciente tá apto a entrar no centro cirúrgico.

Pra ser bem sincero com você, da última vez que saí de uma consulta oftalmológica com aquela folha cheia de siglas como OD, OE e PIO, eu dobrei o papel e guardei no bolso achando que tava tudo integrado no servidor da clínica. Capaz, né? Por dentro do software, muitas vezes o computador nem sabe dizer se OD é um órgão humano vivo ou um rabisco solto de texto.

Para você ter uma ideia do tamanho desse buraco, olha só os números. A terminologia clínica internacional SNOMED CT já passa de 360 mil conceitos ativos, e o padrão LOINC supera 100 mil códigos só pra exames laboratoriais e clínicos. Enquanto isso, aqui no Brasil, a troca eletrônica de dados da saúde suplementar, criada pela Resolução Normativa da ANS número 305 de 2012, padronizou a conta médica com precisão de centavos e deixou a realidade clínica do lado de fora.

Na prática, a máquina sabe cobrar cada procedimento direitinho, mas ignora o que realmente aconteceu com o olho do paciente. Então você deve estar se perguntando: por que bancos de dados que movimentam bilhões ainda fundem prontuários em silêncio ou confundem uma tabela vazia com saúde perfeita? E se nem os painéis modernos de dados resolvem essa cegueira, qual é a engrenagem matemática que separa um sistema confiável de uma bomba-relógio silenciosa?

Vamos destrinchar essa história inteira, passo a passo, porque o buraco é bem mais fundo do que parece.

## Cegueira de coluna nos prontuários

Olha de perto praquela sigla OD gravada ao lado da pressão intraocular de 24 milímetros de mercúrio. Pro oftalmologista que tá segurando o prontuário, o sentido bate na hora. Ele sabe que é o olho direito de uma pessoa real, medido naquela manhã.

Já pra uma tabela relacional comum de banco de dados, OD é só uma dupla de caracteres dentro de uma coluna de texto. O banco não enxerga olho, não enxerga pessoa e não enxerga tempo.

Esse probleminha nasce de uma regra dura da engenharia de informação que quase ninguém admite em voz alta. Todo software carrega uma aposta silenciosa sobre o que existe no mundo, mesmo quando o programador jura que tá mexendo só com tabelas administrativas. Quando você esmaga um órgão físico, um evento datado e uma sigla numa mesma coluna plana, surge o que a gente pode chamar de cegueira de coluna.

O banco de dados, ele se livra do trabalho de interpretar a realidade e joga a conta inteira nas costas da memória do médico ou em centenas de regrinhas espalhadas pelo código. E aí começa um ciclo vicioso caro pra caramba. Quanto mais ambíguo o modelo nasce lá na origem, mais puxadinhos e exceções vão aparecendo nos módulos da farmácia, da enfermagem e do faturamento.

Cada atualização de software empurra um setor pra mais longe do outro, até que integrar dois sistemas do mesmo prédio custa uma fortuna. É bem nessa hora que a palavra grega ontos, que vem do verbo einai e designa o ser ou aquilo que existe, deixa de ser papo de biblioteca e vira requisito concreto de segurança hospitalar.

Antes de ensinar qualquer máquina a consultar dados ou fazer deduções, alguém precisa responder a três perguntas bem diretas sobre o inventário daquele atendimento. Primeiro, OD é um rótulo solto ou um indivíduo anatômico que continua existindo no tempo com lateralidade própria? Segundo, aquela medição de 24 milímetros de mercúrio é um evento que aconteceu às nove da manhã ou um atributo fixo colado no paciente? Terceiro, os registros do ambulatório e do faturamento apontam de fato pra mesma pessoa física?

Na ciência da computação, essa separação ganhou forma matemática com as Lógicas de Descrição, conhecidas pela sigla DL. Elas são fragmentos decidíveis da lógica de primeira ordem que dão sustentação ao padrão OWL 2 do consórcio W3C, a Web Ontology Language versão 2, oficializada em 2009 e revisada em 2012, bem no mesmo ciclo em que grafos industriais como o Google Knowledge Graph saíram da academia e foram pra produção.

Mas calma, não precisa se assustar com a matemática. Pensa numa base de conhecimento dividida em duas grandes partes, uma caixa terminológica e uma caixa de afirmações, apoiadas numa interpretação que mapeia os nomes pro mundo real. Essa interpretação reúne num grande conjunto todos os entes possíveis daquele universo, como pacientes, olhos, exames e colírios.

Uma função liga cada nome individual a um elemento real desse universo, liga cada classe a um subconjunto de elementos e liga cada relação a pares de elementos. Com isso, o sistema separa em três caixas bem claras o que antes vivia misturado. Na ABox, a caixa de afirmações, moram os fatos particulares do dia a dia, tipo o exame da Dona Maria.

Na TBox, a caixa terminológica, moram as leis universais das classes, dizendo quem é subclasse de quem ou quais definições são equivalentes. E na RBox, a caixa de papéis, ficam as regras sobre as relações entre essas coisas. Em resumo, o catálogo de fatos fica separado da lei geral. Tá claro para você até aqui?

### Ontologias contra grafos de propriedades

Muita equipe de tecnologia só descobre o peso dessa divisão tarde demais, quando tenta comparar ontologias OWL com grafos de propriedades rotulados, os chamados LPGs. Um baita exemplo famoso desse lado é o Neo4j, criado em 2007 lá em Malmö, na Suécia, a mesma cidade portuária que lá no século 16 sediou a casa da moeda da coroa dinamarquesa.

O Neo4j foi construído pelos engenheiros Emil Eifrem, Johan Svensson e Peter Neubauer, e hoje é consultado com a linguagem Cypher ou sob a norma ISO IEC 39075, a linguagem GQL, lançada em 2024 como o primeiro padrão ISO de consulta em grafos desde o SQL lá de 1987. E olha, esses grafos de propriedades são rápidos e muito intuitivos.

Por causa de uma técnica chamada adjacência livre de índice, eles pulam de um nó pro outro com latência baixíssima e ainda deixam você pendurar pares de chave e valor direto nas arestas. Só que tem um detalhezinho que muita gente esquece na hora do entusiasmo. Dentro da própria estrutura do grafo, um LPG não tem semântica formal padronizada pra separar um fato particular, uma regra existencial e uma lei universal.

A diferença acaba ficando escondida na documentação ou só na cabeça do desenvolvedor que montou aquilo. Já numa ontologia OWL, a lei mora na TBox e o fato particular mora na ABox. Um raciocinador lógico lê as duas camadas, deduz relações novas sozinho e aponta contradições sem depender de dezenas de regras escritas à mão.

Mas bah, essa liberdade toda cobra um preço que costuma pegar de surpresa quem veio do mundo SQL.

### O perigo da fusão silenciosa

Bancos relacionais tradicionais funcionam sob a Suposição de Nome Único, a chamada UNA. Nela, a regra é simples: se existem duas chaves primárias diferentes, existem duas coisas diferentes no mundo. Ponto final.

Só que o padrão OWL do W3C rejeita essa suposição de propósito. Por quê? Porque na Web distribuída, dois identificadores globais diferentes, os chamados IRIs, podem muito bem apontar pro mesmo paciente ou pro mesmo exame. O raciocinador só trata dois nomes como coisas distintas se você escrever explicitamente uma regra dizendo que os indivíduos são diferentes, via owl differentFrom, ou que as classes são disjuntas, via owl disjointWith.

Agora olha o estrago silencioso que isso apronta em produção. Imagina o nosso hospital oftalmológico. A equipe declara direitinho na TBox que olho direito e olho esquerdo são classes disjuntas, nada pode ser os dois ao mesmo tempo, e declara que a propriedade de lateralidade é funcional, ou seja, cada exame admite no máximo uma lateralidade.

Na ABox, a aferição de pressão intraocular entra toda bonitinha, amarrada ao SNOMED CT e ao código LOINC 56844-4, marcando 26 milímetros de mercúrio no olho direito do paciente. Tudo lindo, né? Agora imagina uma carga de dados mal higienizada que associa uma cirurgia com lateralidade funcional a dois identificadores distintos, tipo OD e olho direito abreviado de outro jeito, sem nenhum axioma avisando que eles são diferentes.

Se fosse um banco SQL, ele disparava um erro de chave na mesma hora e parava a importação. O raciocinador OWL faz exatamente o oposto. Pra manter a lógica de pé, ele olha pros dois identificadores, pensa consigo mesmo "ah, essa cirurgia só pode ter uma lateralidade, então esses dois nomes só podem ser a mesma coisa", e deduz caladinho uma equivalência owl sameAs.

Ele funde duas entidades em uma só, corrompendo controle de acesso, privacidade e faturamento, sem levantar um único alerta na tela. Faz sentido para você o tamanho do risco?

E não para por aí. Mesmo quando a equipe decide qualificar um dado clínico com o método usado ou quem fez o exame, aparece outra bifurcação técnica chata. Usar a reificação padrão do RDF, via rdf Statement, quadruplica o número de triplas pra cada metadado anexado. Aquilo que cabia numa linha vira quatro linhas no disco.

A saída moderna pra isso é o RDF 1.2, também conhecido como RDF-star, que nasceu das pesquisas de Olaf Hartig a partir de 2014. Ele permite anotar uma tripla inteira como sujeito de outra, dizendo de forma bem enxuta que aquela pressão de 26 milímetros de mercúrio foi medida por tonometria de aplanação de Goldmann.

Ainda assim, se alguém importar múltiplas arestas de um grafo de propriedades pro RDF-star sem cuidado, atributos de arestas diferentes que compartilham o mesmo sujeito, predicado e objeto podem se misturar em silêncio. Pra evitar esse rolo, o hospital precisa isolar os dados por paciente em partições chamadas Named Graphs, com trilha de auditoria no padrão W3C PROV-O registrando quem gerou o dado e em que instante, antes de liberar qualquer informação pra agentes via MCP e GraphRAG.

### A disputa filosófica das ontologias

Você deve estar pensando assim: "Tá, professor, isso aí é tudo detalhe técnico de banco de dados, né?". Então, não é bem assim, não. Por baixo dessas escolhas de código existe uma briga filosófica bem real que muda completamente o jeito como o hospital enxerga a medicina.

De um lado tá a Basic Formal Ontology, a BFO, que virou norma internacional ISO IEC 21838 parte 2 em 2021. Ela é defendida por Barry Smith, filósofo britânico da Universidade de Buffalo que reformou a OBO Foundry depois de começar a carreira estudando Franz Brentano e Edmund Husserl, e por Werner Ceusters, médico belga que criou o Referent Tracking justamente pra dar identificadores únicos a particulares clínicos.

Pra essa escola realista da BFO, a ontologia modela universais reais e particulares concretos que existem independentemente da nossa cabeça. Isso bate de frente com a falácia de uso e menção, aquele erro clássico em que o analista confunde a doença real dentro do olho do paciente com a ideia mental da doença ou com o código gravado no computador.

A BFO também levanta um muro bem firme entre duas grandes categorias. De um lado ficam os continuantes, que são entidades tridimensionais que persistem inteiras ao longo do tempo, como o olho direito, o cristalino ou uma lente intraocular. Do outro ficam os ocorrentes, ou processos, que são entidades quadridimensionais com partes temporais, como uma cirurgia de facoemulsificação ou uma sessão de tomografia de coerência óptica, a OCT.

Já em outra direção caminha a DOLCE, a Descriptive Ontology for Linguistic and Cognitive Engineering, criada no instituto ISTC-CNR lá em Trento, na Itália, a cidade histórica do Concílio de Trento entre 1545 e 1563. A DOLCE foca nas categorias do jeito que a percepção humana e a linguagem natural organizam o mundo.

E tem ainda a SUMO, a Suggested Upper Merged Ontology, iniciada por Ian Niles e Adam Pease em 2001 com patrocínio do IEEE pra integração prática com o léxico WordNet, além da tradição conceitualista de Thomas Gruber, lá de 1993, pra quem dentro de um computador existir equivale àquilo que pode ser formalmente representado.

Aqui vale separar bem o que é especificação verificável, como as normas ISO IEC 21838 parte 2 e W3C OWL 2, daquilo que é escolha de escola filosófica. E repara como essa divisão acompanha até o dinheiro que financiou cada turma: a BFO cresceu embalada por consórcios biomédicos dos Estados Unidos e verba de defesa, enquanto a DOLCE nasceu no projeto europeu WonderWeb, voltado pra Web Semântica multilíngue.

Só que antes de qualquer consórcio do século 21 discutir se uma doença é continuante ou processo, dois mil anos de filosofia já tinham desenhado a espinha dorsal de toda essa lógica.

## De Aristóteles ao lógico da guerra

Vamos voltar pro plantão no centro cirúrgico oftalmológico. Imagina que chega um paciente transferido de outra unidade pra fazer uma cirurgia de correção de estrabismo. O sistema consulta o prontuário eletrônico e devolve zero linhas na tabela de alergias medicamentosas.

No mesmo turno, lá no ambulatório de retina, um pesquisador tá filtrando prontuários esparsos tentando encontrar pacientes com retinopatia diabética sem envolvimento macular. A pergunta que aparece pros dois parece boba, mas derruba sistemas inteiros: zero linhas na tabela de alergias quer dizer que o paciente não tem alergia nenhuma ou quer dizer que simplesmente ninguém perguntou?

Pensa comigo no perigo disso. Se um agente de apoio à decisão tratar aquele vazio como tolerância universal, a equipe pode pingar um colírio midriático ou aplicar um anestésico capaz de disparar uma anafilaxia grave na sala. Por outro lado, se o sistema tratar todo campo vazio como eternamente desconhecido, o centro cirúrgico e o setor de faturamento TISS perdem a barreira pra impedir a entrada na sala de alguém sem termo de consentimento ou sem código TUSS preenchido.

Resolver o estatuto lógico do que existe, do que não existe e do que a gente simplesmente desconhece é o ponto exato onde a engenharia de software bate de frente com a metafísica clássica. Como resume o Oxford Dictionary of Philosophy, editado por Simon Blackburn e revisado aqui no Brasil por Danilo Marcondes, a ontologia estuda o ser enquanto ser e as categorias fundamentais daquilo que existe.

Muita gente acha que a palavra ontologia já existia na Grécia Antiga, mas ela só apareceu mesmo no início do século 17. Os primeiros a usar o termo latino foram os escolásticos protestantes Jacob Lorhard, na obra Ogdoas Scholastica de 1606, e Rudolf Göckel, o Goclenius, no Lexicon Philosophicum de 1613, onde a palavra surge numa nota de margem como filosofia do ente. Quem popularizou o nome de vez foi Christian Wolff, em 1730, com o tratado Philosophia Prima sive Ontologia, dividindo a disciplina entre metafísica geral e metafísica especial, o que influenciou Kant diretamente.

Só que a engrenagem lógica por trás disso nasceu muito antes. Lá no século 4 antes de Cristo, em obras como Categorias e a Metafísica, Aristóteles, nascido em Estagira na Macedônia, fundador do Liceu em Atenas por volta de 335 antes de Cristo e catalogador de mais de 500 espécies animais na sua Historia Animalium, organizou tudo o que existe em dez categorias supremas. E criou o método de definir coisas por gênero próximo e diferença específica, a famosa differentia.

Seis séculos depois, no século 3 depois de Cristo, o filósofo neoplatônico Porfírio de Tiro, discípulo e editor das Enéadas de Plotino, escreveu sua introdução durante uma crise de melancolia lá na Sicília. Nessa obra chamada Isagoge, ele pegou o método de Aristóteles e montou a célebre Árvore de Porfírio.

A árvore ia descendo da substância geral até o indivíduo humano por meio de cortes binários em sequência: corpóreo ou incorpóreo, animado ou inanimado, sensível ou insensível, racional ou irracional. Essa escada lógica atravessou toda a Idade Média, serviu de esqueleto pro sueco Carl Lineu classificar os seres vivos no Systema Naturae em 1735 e, pasme, vive hoje praticamente intacta na instrução rdfs subClassOf, que faz propriedades serem herdadas de modo monotônico dentro das ontologias computacionais. Você está entendendo como uma ideia de dois mil anos ainda roda dentro do servidor?

Mas o grande salto pra computação moderna aconteceu mesmo em 1948, pelas mãos do lógico americano Willard Van Orman Quine. Professor de Harvard que serviu na Marinha dos Estados Unidos durante a Segunda Guerra Mundial decifrando códigos navais alemães, antes de demolir a distinção entre verdades analíticas e sintéticas em 1951, Quine publicou um ensaio curtinho e explosivo chamado On What There Is, na revista The Review of Metaphysics.

Ali, ele tirou a ontologia da especulação vaga sobre essências e amarrou o assunto direto à estrutura lógica das teorias científicas, criando o critério do compromisso ontológico. Quine resumiu tudo numa frase célebre: ser é ser o valor de uma variável ligada.

O raciocínio dele é afiado. Nomes próprios podem ser contornados por descrições definidas, como Bertrand Russell já tinha mostrado antes. O que realmente entrega aquilo com que uma teoria se compromete são os objetos que as variáveis presas a quantificadores existenciais precisam percorrer no domínio pra que as sentenças sejam verdadeiras.

Na matemática das Lógicas de Descrição, essa regra de Quine vira código literal. Quando o hospital escreve a regra dizendo que todo paciente de glaucoma tem pelo menos um exame de campimetria, qualquer interpretação válida do sistema assume o compromisso existencial de que existe ao menos um objeto da classe campimetria ligado àquele paciente, mesmo que ninguém tenha digitado o número do exame na ABox ainda. O computador passa a saber que o exame existe antes mesmo de o papel chegar na recepção.

Guarda essa ideia porque ela abre a encruzilhada entre a Hipótese do Mundo Aberto, onde ausência significa desconhecimento, e a Hipótese do Mundo Fechado, onde ausência vira falsidade. A gente vai voltar nessa peleia na reta final. Antes disso, porém, vale entender como essa filosofia precisou sobreviver a um fiasco bilionário da inteligência artificial nos anos 1980 pra ganhar de vez o nome de ontologia dentro da computação.

## O fiasco dos anos 80

Mesmo quando todos os sistemas do hospital concordam sobre quem é o paciente e qual olho tá sendo examinado, o sentido clínico das relações continua preso em ilhas de texto. Olha uma cena banal de corredor: a farmácia grava Timolol 0,5 por cento, o prontuário guarda uma prescrição em texto corrido, o faturamento TISS e TUSS enxerga só o ato cobrável e um agente de IA precisa decidir se esse colírio betabloqueador traz risco sério pra um paciente com asma brônquica, já que a absorção pelo canal nasolacrimal pode disparar um broncoespasmo sistêmico.

Sem um logos compartilhado, e lembra que logos em grego junta discurso racional, palavra articulada e estudo sistemático das leis internas de um domínio, cada software esconde as regras clínicas dentro de código procedural. Nenhuma máquina consegue checar sozinha se uma classe terapêutica pertence a outra ou se dois vocabulários do mesmo hospital tão falando do mesmo remédio.

E olha, esse problema custou caro pra caramba antes de ganhar solução. Durante a década de 1980, no auge e na queda dos chamados sistemas especialistas, aquele episódio conhecido como o segundo inverno da inteligência artificial, cada laboratório construía bases de conhecimento do zero em linguagens fechadas que conversavam só consigo mesmas, como LOOM, CLASSIC, KL-ONE e Epikit. Reaproveitar uma base custava quase o mesmo que reescrever tudo do zero, queimando milhões de dólares de verba pública em retrabalho.

Pra estancar essa sangria, a agência americana DARPA financiou entre 1990 e 1994 o consórcio Knowledge Sharing Effort, o KSE, liderado por Robert Neches, Richard Fikes, Tim Finin, Ramesh Patil, Ted Senator e William Swartout, reunindo pesquisadores de Stanford, da Universidade do Sul da Califórnia e da Universidade de Maryland. O manifesto que eles publicaram em 1991 foi direto ao ponto: era preciso descolar o conhecimento do motor de inferência.

O consórcio dividiu essa lida em quatro frentes que se completavam. O Interlingua Working Group criou o formato KIF, o Knowledge Interchange Format, desenhado por Michael Genesereth e Richard Fikes pra servir de língua comum. O grupo KRSS cuidou da padronização das Lógicas de Descrição, enquanto o External Interfaces Working Group desenvolveu a linguagem KQML pra troca de mensagens entre agentes, e o quarto grupo focou em bases de conhecimento compartilhadas e reutilizáveis.

Foi bem dentro desse último grupo, no Knowledge Systems Laboratory de Stanford fundado sob liderança de Edward Feigenbaum, que Thomas Gruber, o mesmo cientista da computação que quinze anos mais tarde cofundaria a startup da assistente Siri, comprada pela Apple em 2010, construiu o sistema Ontolingua. Em 1993, no artigo A translation approach to portable ontology specifications, publicado na revista Knowledge Acquisition, Gruber cravou a definição que virou marco na computação: uma ontologia é uma especificação explícita de uma conceitualização.

A palavra explícita proibia regras escondidas na memória da equipe ou perdidas em linhas soltas de código. Cada nome no universo do discurso precisava vir acompanhado de texto legível por humanos e de axiomas formais restringindo como aquele termo podia ser usado. Tudo parecia resolvido, né? Só que dois anos depois, dois pesquisadores italianos acharam um defeito sutil bem no alicerce da frase de Gruber.

Em 1995, Nicola Guarino, pesquisador do ISTC-CNR que também criou a metodologia OntoClean, apoiada em metapropriedades filosóficas como rigidez, identidade e unidade, junto com Pierdaniele Giaretta, mostraram uma pegadinha. Gruber tinha herdado a noção de conceitualização do manual de inteligência artificial de Michael Genesereth e Nils Nilsson, de 1987. Naquele manual, uma conceitualização era tratada de modo puramente extensional, ou seja, como uma fotografia congelada das afirmações verdadeiras num único instante.

Pensa no absurdo prático disso. Se uma conceitualização fosse uma foto fixa, toda vez que a pressão intraocular do Seu Zé subisse de 16 pra 26 milímetros de mercúrio, ou toda vez que alguém mudasse dois blocos de lugar em cima de uma mesa, o sistema teria que declarar uma conceitualização inteiramente nova. A base perdia estabilidade a cada segundo!

Em 1998, Guarino consertou a matemática definindo a conceitualização intensional como uma tripla: o domínio de entidades, o conjunto de mundos possíveis ao longo do tempo e o mapeamento que diz quais relações valem em cada mundo. Com isso, a ontologia passa a ser uma teoria lógica cujos axiomas cercam o conjunto de modelos pretendidos através de todos esses estados possíveis. Entendeu a sacada?

A definição ganhou seu acabamento final entre 1997 e 1998. Em 1997, na tese de doutorado Construction of engineering ontologies for knowledge sharing and reuse, defendida na Universidade de Twente, fundada em 1961 em Enschede na Holanda, onde desenvolveu a ontologia de engenharia física PhysSys, Willem Nico Borst adicionou dois parafusos decisivos. E em 1998, Rudi Studer da Universidade de Karlsruhe, junto com V. Richard Benjamins e Dieter Fensel, consolidou a síntese na revista Data and Knowledge Engineering: uma ontologia é uma especificação formal e explícita de uma conceitualização compartilhada.

Cada palavrinha aí cobra uma exigência concreta. Formal exige sintaxe e semântica matemáticas processáveis por máquina sem ambiguidade. É isso que traça, no chamado espectro ontológico de Deborah McGuinness e Ora Lassila de 2001, bem no mesmo ano em que Tim Berners-Lee, James Hendler e Lassila publicaram o manifesto da Web Semântica na revista Scientific American, a fronteira entre simples glossários, taxonomias e tesauros frente às ontologias com disjunções e restrições em Lógicas de Descrição.

Explícita exige transparência declarativa. E compartilhada exige consenso de uma comunidade de especialistas, derrubando aqueles vocabulários particulares que só o programador da casa entende.

A engrenagem estava prontinha no papel. Mas enquanto a pesquisa europeia e americana refinava a lógica formal, o mercado de software corporativo pegou um nome parecido pra vender outra coisa completamente diferente.

## Camada semântica contra ontologia formal

Se você conversar hoje com vendedores de plataformas analíticas, vai ouvir toda hora que a camada semântica do produto já entrega uma ontologia corporativa pronta. A frase soa tri bonita numa reunião de diretoria, né? Só que ela embaralha duas linhagens técnicas que nasceram em cidades, décadas e problemas completamente distintos.

A expressão camada semântica, ou semantic layer, nasceu em Paris lá em 1990, quando Bernard Liautaud e Denis Payre fundaram a Business Objects e patentearam o conceito de Universe, patente americana número 5.555.403 concedida em 1996. Pra quem acompanha o mercado, essa empresa acabou comprada pela SAP em 2007 por 6,8 bilhões de dólares. O objetivo do Universe era direto e super legítimo: poupar diretores e analistas financeiros de escrever SQL pesado, traduzindo tabelas físicas, chaves estrangeiras e junções em dimensões e métricas de negócio já prontas.

Os descendentes modernos dessa linhagem, como LookML ou dbt Semantic Layer, fazem muito bem o serviço de calcular receita mensal, ticket médio ou volume de exames faturados em cubos dimensionais. O limite aparece no segundo em que o hospital tenta usar uma camada semântica tabular pra raciocinar sobre medicina.

Uma camada de BI soma valores em colunas, beleza? Ela não tem TBox, RBox e ABox pra lidar com exceções clínicas condicionais, lateralidade anatômica, herança taxonômica ou dedução automática sobre 360 mil conceitos do SNOMED CT. Planilha bonita continua sendo planilha.

Essa diferença fica escancarada quando a gente acompanha um procedimento real do começo ao fim. Imagina uma cirurgia de catarata no hospital oftalmológico. O paciente passa pela avaliação pré-operatória, entra na sala cirúrgica 02 com um cirurgião, um anestesista e um microscópio, recebe o implante de uma lente intraocular, que é uma OPME registrada na Anvisa, no olho direito, gera uma guia TISS com código TUSS e sai com receita pós-operatória de colírios antibióticos e corticoides normalizados no padrão RxNorm.

Agora imagina o estrago se a conceitualização for preguiçosa e colar o código TUSS e o modelo da lente direto como propriedades planas na ficha do paciente. Cinco meses depois, quando a mesma pessoa volta pra fazer a catarata no olho esquerdo, o novo registro passa por cima do anterior. O prontuário perde o rastro de qual lente foi parar em qual olho e em qual cirurgia.

Pra evitar esse apagamento, a escolha da ontologia de topo faz diferença concreta desde o primeiro dia. Na BFO, a norma ISO IEC 21838 parte 2, o cristalino, a lente intraocular e o colírio são continuantes, enquanto a facoemulsificação e o curso temporal de uma uveíte são ocorrentes. Isso impede que a doença se misture com o procedimento ou com o papel da guia.

Já na versão leve da escola cognitiva, a DOLCE mais DnS Ultralite, conhecida como DUL, o padrão Descriptions and Situations separa formalmente um protocolo clínico normativo, uma Description, do atendimento real que cumpre aquele protocolo na terça-feira de manhã, uma Situation. E a SUMO busca integração direta com léxicos pragmáticos.

### Relações múltiplas e o fator tempo

Mesmo acertando a conceitualização, o ato cirúrgico derruba a simplicidade das triplas binárias comuns, aquelas de sujeito, predicado e objeto. Por quê? Porque uma cirurgia reúne sete ou oito participantes ao mesmo tempo. A gente chama isso de relação enária, e existem quatro caminhos conhecidos na engenharia de grafos pra resolver essa peleia, cada um com sua conta técnica.

O primeiro caminho é a reificação padrão do RDF, usando rdf Statement com sujeito, predicado e objeto explícitos. Ela funciona, mas multiplica por quatro cada afirmação no banco e transforma consultas SPARQL em correntes lentas de junções.

Pra tentar fugir desse inchaço, surgiu o segundo caminho: as propriedades singleton, propostas por Vinh Nguyen e colaboradores em 2014. A ideia cria um predicado exclusivo pra cada instância de relação. Só que o tiro sai pela culatra porque isso incha a RBox e degrada os índices de bancos projetados sob a premissa de poucos predicados.

Aí entra o terceiro caminho, que é a qualificação por classe de evento, muito usada no padrão W3C PROV-O e nos grupos de relacionamento do SNOMED CT. Nele, você cria um nó explícito de processo, tipo Cirurgia 2026 número 88, e liga esse nó por propriedades funcionais dedicadas ao cirurgião, ao anestesista, à sala, ao olho e ao lote da lente.

E o quarto caminho é a extensão RDF-star, ou RDF 1.2, que permite embutir uma tripla inteira dentro de outra de forma enxuta, dizendo direto que aquela cirurgia usou uma unidade da lente X. Isso pode ser gerado de modo declarativo com RML-star em motores como o Morph-KGCstar e consultado via SPARQL-star. Percebe a escada de evolução de um modelo pro outro?

Mas calma que ainda tem uma armadilha pouco comentada quando alguém tenta converter automaticamente grafos de propriedades, como o Neo4j, pra RDF-star e vice-versa. Estratégias que preservam a topologia, chamadas de RPT, transformam valores literais em nós separados só pra conseguir pendurar metadados sobre eles.

Já estratégias orientadas a propriedades, as PGT, como nas configurações padrão do conector Neosemantics pro Neo4j, achatam os literais como atributos internos dos nós. O resultado? Você perde a capacidade de anexar unidade, data ou fonte a um número, e ainda apaga silenciosamente tipos de dados XSD e marcadores de idioma no meio da migração.

E falta o fator tempo, que é onde a medicina acontece de verdade. Pra não sobrescrever a história clínica a cada retorno do paciente, sistemas firmes combinam Named Graphs versionados bitemporalmente, separando o tempo válido do evento clínico do tempo em que a transação entrou no servidor, com Lógicas de Descrição temporais convexas como a T EL. Nela, diagnósticos crônicos como o glaucoma primário de ângulo aberto continuam válidos ao longo de intervalos contínuos, enquanto medições pontuais de pressão intraocular só admitem interpolação dentro de janelas clínicas seguras.

Em complemento, existe ainda a divisão em Unidades Semânticas, proposta por Lars Vogt e colaboradores a partir de 2023. Ela separa o repositório conforme o estatuto lógico de cada subgrafo, mantendo afirmações factuais, existenciais, prototípicas e universais em compartimentos distintos. Assim, uma hipótese provisória como glaucoma suspeito convive em paz no mesmo banco com as leis universais do SNOMED CT sem disparar uma contradição lógica.

Você deve estar pensando assim: "Mas professor, se todas essas ferramentas já existem, por que o padrão oficial que move bilhões na saúde privada brasileira continua cego pra quase tudo isso?". Excelente pergunta. Vamos olhar bem de perto pro que acontece aqui dentro.

## Por que o TISS ignora o paciente

Volta comigo pro corredor daquele hospital oftalmológico e repara em como cada setor escreve o mesmo dia de trabalho. O ambulatório de estrabismo registra cirurgias com códigos internos herdados de sistemas antigos e anota desvios oculares em dioptrias prismáticas. O centro cirúrgico controla lentes intraoculares em planilhas próprias.

A farmácia dá saída em colírios prostaglandínicos pelo nome comercial e pelo lote registrado na Anvisa, autarquia criada pela Lei número 9.782 de 1999. E o setor de faturamento preenche guias TISS com códigos TUSS pra cobrar os planos de saúde.

Quando um médico ou um agente de IA tenta reconstruir a trajetória inteira de um paciente, da tonometria inicial até o pós-operatório da catarata, a busca dá de cara na parede. Pro hospital, o procedimento pode se chamar ProcedimentoFaco. Pra guia, vira um item TUSS na Tabela 22 de procedimentos, tipo o código 30306027, e outro código na Tabela 19 de materiais especiais. Cada sala fala um dialeto particular.

O padrão TISS em XML, instituído pela Resolução Normativa da ANS número 305 de 2012, sendo a ANS a Agência Nacional de Saúde Suplementar criada em 2000 com sede no Rio de Janeiro, foi organizado em cinco componentes: organizacional, de conteúdo e estrutura, de representação de conceitos em saúde, de segurança e privacidade e de comunicação. A tabela TUSS ocupa exatamente esse componente de representação de conceitos.

Só que quando você olha a regra de perto, aparecem quatro limites estruturais pesados. Primeiro, a guia TISS descreve aquilo que foi cobrado do plano de saúde, deixando de fora o que aconteceu clinicamente com o paciente. Segundo, o versionamento depende de resoluções administrativas lentas, andando sempre atrás da prática médica.

Terceiro, tabelas nacionais como a TUSS, a CBHPM, que é a Classificação Brasileira Hierarquizada de Procedimentos Médicos mantida pela Associação Médica Brasileira, e o BRASÍNDICE, aquele guia farmacêutico de preços de medicamentos e materiais, não têm mapeamento axiomático nativo pra padrões internacionais como SNOMED CT, LOINC ou a CID da Organização Mundial da Saúde. E quarto, o beneficiário fica sem portabilidade semântica real do próprio histórico clínico.

Agora vale fazer aquela pergunta pragmática de incentivos, o clássico cui bono, quem se beneficia disso? E combinar com a Análise de Hipóteses Concorrentes, a ACH, método sistematizado pelo analista da CIA Richards Heuer Júnior em 1999 justamente pra frear vieses de confirmação. Por que o padrão TISS segue sem semântica clínica mais de uma década depois da resolução de 2012?

Três hipóteses disputam essa resposta. A primeira culpa a complexidade matemática das Lógicas de Descrição e o custo de licenciar e manter o SNOMED CT. A segunda aponta pro modelo de remuneração por procedimento, o chamado fee-for-service: pra planos de saúde e auditorias de contas médicas, o retorno financeiro imediato tá em padronizar cobranças, calcular risco atuarial e automatizar glosas, enquanto a interoperabilidade clínica longitudinal exige um gasto pesado cujo benefício acaba se espalhando entre hospitais concorrentes.

Já a terceira hipótese aponta o medo jurídico sob a LGPD, a Lei número 13.709 de 2018, que faz hospitais segurarem grafos clínicos detalhados por receio de responsabilização solidária caso aconteça um vazamento.

Quando a gente cruza as três hipóteses com os fatos, a primeira perde força sozinha. Por quê? Porque o próprio Ministério da Saúde já implantou HL7 FHIR e SNOMED CT na Rede Nacional de Dados em Saúde, a RNDS, a partir de 2020, provando que o obstáculo técnico tem solução.

A segunda hipótese entrega o maior poder explicativo pro contraste escancarado nas Tabelas 19 e 22 da TUSS, ajustadinhas nos mínimos detalhes pra auditar glosas enquanto a camada clínica continua muda, com a terceira hipótese atuando como um freio secundário. No final das contas, o sistema mede com exatidão o que gera receita, e o resto fica em texto solto. Faz sentido para você?

### Os quatro pilares clínicos internacionais

No padrão internacional usado em redes clínicas integradas, essa divisão de tarefas funciona sobre uma TBox canônica única composta por quatro pilares que se completam. O primeiro é o SNOMED CT, nascido em 2002 da fusão entre o SNOMED RT do Colégio de Patologistas Americanos e os Clinical Terms versão 3 do sistema britânico NHS, mantido desde 2007 pela SNOMED International em Londres com mais de 360 mil conceitos formalizados em OWL 2 EL. Ele responde pelos diagnósticos, estruturas anatômicas com lateralidade e procedimentos.

O segundo pilar é o LOINC, iniciado em 1994 por Clement McDonald no Regenstrief Institute em Indianápolis, com mais de 100 mil termos organizados em seis eixos: Componente, Propriedade, Tempo, Sistema, Escala e Método. Ele funciona como a pergunta padronizada pra exames como a tonometria de aplanação de Goldmann, código 56844-4.

Completando o conjunto, entra o terceiro pilar, o RxNorm, mantido pela National Library of Medicine dos Estados Unidos desde 2001, que normaliza colírios e fármacos pela tríade ingrediente ativo, concentração e forma farmacêutica. E o quarto pilar é o UCUM, desenvolvido por Gunther Schadow e Clement McDonald no Regenstrief Institute a partir de 1999, que fixa unidades físicas como milímetros de mercúrio sem margem pra erro de conversão dimensional.

Em cima desse núcleo, modelos como o HL7 FHIR, com recursos como Observation e CodeableConcept, e arquétipos openEHR cuidam da troca transacional, enquanto a TUSS fica no seu lugar correto: amarrada ao evento clínico apenas pra fins de cobrança.

Mas colocar 360 mil conceitos clínicos dentro de um motor lógico traz um novo probleminha que a maioria dos tutoriais esconde: o teto matemático da computação.

## O teto matemático da inferência

Quando um oftalmologista escreve em texto livre no prontuário que o paciente apresenta pressão intraocular elevada no olho esquerdo, suspeita de dano glaucomatoso e indicação de colírio hipotensor, pedindo OCT e campimetria, outro médico entende a frase em três segundos. Pro software de apoio à decisão encarregado de checar estoque, interações medicamentosas e guia TISS e TUSS, esse parágrafo é um bloco opaco.

Pra tirar o texto dessa escuridão, a camada de produção se apoia no modelo RDF 1.1 do W3C, cuja primeira versão saiu em 1999 e foi revisada em 2004 e 2014. Nele, toda declaração vira uma tripla ordenada de sujeito, predicado e objeto, combinando identificadores globais, os IRIs, nós em branco, que funcionam como variáveis existenciais sem nome global, e literais tipados em XSD, como números decimais, datas com horário e marcadores de idioma como português do Brasil.

Um diagnóstico de miopia no olho esquerdo, por exemplo, ganha forma legível por máquina em sintaxe Turtle. O grafo liga o paciente 4092 à condição de miopia no olho esquerdo, que por sua vez instancia o código SNOMED 57190000, traz a lateralidade OE, aponta pro órgão olho esquerdo com código SNOMED 1290040004 e registra a pressão na unidade padronizada pelo UCUM.

E esse mesmo grafo abstrato pode ser gravado em cinco formatos intercambiáveis, conforme quem vai mexer nele. Tem a sintaxe Turtle, ótima pra leitura humana e versionamento em Git. Tem o RDF em XML, que é o único formato de suporte obrigatório na norma W3C OWL 2.

Tem também o OWL em XML pras ferramentas XML corporativas, a Sintaxe Funcional usada pra definir a semântica oficial do padrão, e a Sintaxe Manchester, criada pelo grupo de bioinformática da Universidade de Manchester pro editor Protégé, facilitando a leitura por médicos e especialistas de domínio.

Só que formalizar dados em triplas coloca o engenheiro cara a cara com uma lei física da computação demonstrada por Hector Levesque e Ronald Brachman em 1987. Quanto mais expressiva a lógica que você libera pro modelo, mais explode o tempo que o computador precisa pra provar se uma classe pertence a outra. O padrão OWL 2 resolve esse dilema oferecendo cinco perfis distintos, cada um calibrado pra um teto de custo.

No topo da liberdade tá o dialeto irrestrito OWL 2 Full, que deixa classes atuarem ao mesmo tempo como indivíduos sob semântica baseada em RDF. Mas o preço é salgado: ele perde totalmente a decidibilidade, num reflexo direto dos limites da lógica de primeira ordem provados por Alonzo Church e Alan Turing em 1936.

Descendo um degrau, o OWL 2 DL, baseado na lógica SROIQ com tipos de dados, recupera a decidibilidade usando raciocinadores de tableau. Só que carrega complexidade de pior caso N2ExpTime completo, o que fica inviável em tempo real pra terminologias gigantes.

Aí entra em cena o OWL 2 EL, baseado na lógica EL mais mais, que é o motor que consegue escalar o SNOMED CT dentro do hospital. Ele abre mão de disjunções universais e negações arbitrárias pra classificar centenas de milhares de classes em tempo polinomial, PTime completo, por meio de regras de saturação em motores paralelos como o ELK. É nesse perfil que vive uma definição necessária e suficiente de glaucoma primário de ângulo aberto, combinando neuropatia óptica glaucomatosa com estado de ângulo aberto.

Pra consultas rápidas sobre bancos relacionais, o OWL 2 QL, da família DL-Lite, derruba a complexidade de dados pra AC zero, permitindo reescrever consultas SPARQL direto em SQL. E fechando a escada, o OWL 2 RL entrega inferência baseada em regras tipo Datalog em tempo polinomial sobre bancos de triplas corporativos. Tá claro para você como cada perfil negocia poder lógico contra velocidade?

### Virtualizar ou materializar os dados

Na prática, conectar essa ontologia às tabelas legadas de prontuário e faturamento TISS obriga a equipe a escolher entre dois regimes de engenharia com contas opostas. O primeiro é a virtualização via OBDA, acesso a dados baseado em ontologia, também chamada de Virtual Knowledge Graphs, ou VKG.

Esse regime se apoia em OWL 2 QL e em mapeamentos declarativos W3C R2RML, norma de 2012 que usa estruturas como TriplesMap e inverseExpression. Motores como o Ontop, desenvolvido na Universidade Livre de Bozen-Bolzano sob liderança de Diego Calvanese, traduzem consultas SPARQL em SQL na hora usando uma técnica chamada tree-witness rewriting. A vantagem pra LGPD é enorme: os dados sensíveis continuam quietinhos no banco original sem duplicação. O preço aparece quando uma consulta clínica mais funda se desdobra em dezenas de junções SQL e faz o tempo de resposta disparar.

O segundo regime é a materialização offline com RML e RML-star, rodando em motores como o Morph-KGC. Ele puxa fluxos heterogêneos em JSON, como recursos Observation do HL7 FHIR, em XML das guias TISS e em arquivos CSV de aparelhos de OCT e da farmácia, jogando tudo numa triplestore.

Ali, todas as unidades do hospital compartilham a mesma TBox canônica, enquanto os dados factuais da ABox de cada ambulatório ficam segregados em Named Graphs separados, serializados em formato TriG, com proveniência W3C PROV-O registrando entidade, atividade, agente e origem. Isso garante revogação atômica de consentimento sob a LGPD e mantém dados validados bem separados de registros em quarentena. As inferências em OWL 2 EL ou RL rodam previamente num grafo inferido separado, entregando latência mínima pra consultas de múltiplos saltos em GraphRAG, ao custo de janelas periódicas de atualização.

E presta atenção num tropeço bem comum que costuma envenenar grafos inteiros logo nas primeiras semanas. Engenheiros vindos do mundo SQL escrevem axiomas de rdfs domain e rdfs range achando que funcionam como barreiras de validação de formulário. Sob a lógica aberta do OWL, eles fazem exatamente o contrário!

Se alguém associar por engano a propriedade de lateralidade a um colírio em vez de um exame oftalmológico, o motor não rejeita a linha. Ele olha praquilo, pensa "bom, se tem lateralidade, então deve ser exame", conclui em silêncio que o colírio é um exame oftalmológico e espalha o erro por todas as deduções seguintes. Barbaridade, né?

E quando o hospital expõe esse grafo a agentes de inteligência artificial via GraphRAG e MCP, a fronteira precisa ser ainda mais rígida. Servidores MCP estritamente somente leitura oferecem ferramentas tipadas e certificadas, como busca de termos, checagem de respondibilidade e consulta de proveniência, sob controle de acesso baseado em papéis, o RBAC, higienização de dados sensíveis e controle estrito de pontos de entrada. Isso barra ataques de prompt injection, escalada de privilégios por confused deputy e alucinações relacionais.

Mesmo com toda essa blindagem, porém, resta o impasse mais perigoso da medicina digital: o que fazer quando a tabela está simplesmente vazia?

## Quando o silêncio vira risco cirúrgico

Lembra daquele paciente transferido de outra clínica que a gente deixou aguardando na sala de preparo pra uma cirurgia de catarata ou correção de estrabismo? O agente de IA consulta o prontuário atrás de alergia a colírios midriáticos ou anestésicos locais, e o banco relacional devolve zero linhas.

E olha, esse cenário não é exercício teórico de sala de aula, não. Auditorias hospitalares reais com verificadores clínicos escritos em Datalog já flagraram exatamente esse defeito. Pacientes transferidos cujo histórico alérgico ainda não tinha sido importado recebiam silenciosamente a etiqueta de sem alergia no lugar de desconhecido, desligando alertas vitais de prescrição.

A lógica muda do sistema parece quase cínica quando você coloca em voz alta. É como se o banco de dados falasse: "Não tem nenhuma linha na tabela de alergias? Ótimo, então o paciente tolera qualquer anestésico".

O nome técnico desse comportamento é Hipótese do Mundo Fechado, a CWA, formalizada pelo cientista da computação canadense Raymond Reiter em 1978 no artigo On Closed World Data Bases, publicado na coletânea Logic and Data Bases organizada por Hervé Gallaire e Jack Minker em Toulouse, um marco dos bancos de dados dedutivos. Na CWA, o banco presume saber tudo sobre os predicados que guarda. Se uma busca finita não consegue provar um fato, o sistema assume a negação desse fato como verdade por meio da Negação por Falha, a NAF, o mesmo mecanismo da resolução SLDNF em Prolog e Datalog e do operador NOT EXISTS em SQL.

Só que a CWA simples carrega dois defeitos sérios. Primeiro, ela é não monotônica: se chega depois um prontuário avisando que o paciente tem alergia a atropina, o sistema é obrigado a desdizer o que já tinha afirmado antes. Segundo, ela quebra diante de incerteza disjuntiva.

Imagina que o médico registra que o paciente tem alergia ao fármaco A ou ao fármaco B, sem saber ainda qual dos dois. Como nenhum dos dois fatos isolados é provável sozinho, a CWA ingênua deduz ao mesmo tempo que não há alergia a A e que não há alergia a B, contradizendo a própria informação de entrada!

Esse impasse gerou extensões formais ao longo dos anos 1980, como a Generalized CWA, de Jack Minker em 1982, a Local CWA e a Circunscrição em lógica de segunda ordem, criada em 1980 por John McCarthy, o mesmo pesquisador que cunhou o termo Inteligência Artificial na conferência de Dartmouth em 1956 e inventou a linguagem Lisp em 1958. Mais recentemente, propostas como a Minimal-World Semantics pra lógica ELH com falsidade explícita passaram a responder consultas com negação sobre um modelo universal mínimo mantendo tempo polinomial.

No extremo oposto fica a Hipótese do Mundo Aberto, a OWA, adotada pelo W3C OWL 2 e defendida por Stefano Mazzocchi nos debates fundadores da Web Semântica. Sob a OWA, ausência na tabela significa apenas desconhecimento. Isso preserva a monotonicidade lógica, permitindo que novos dados de outras clínicas ampliem o conhecimento sem derrubar conclusões antigas.

Só que aí aparece o efeito espelho. Somada à ausência de Suposição de Nome Único, a OWA impede o raciocinador de rejeitar uma guia cirúrgica sem lateralidade. Pior: se um erro de carga ligar o Paciente SUS 01 e o Paciente Convênio 01 ao mesmo ato cirúrgico sob uma propriedade funcional, o OWL funde os dois pacientes em silêncio via owl sameAs.

E você pode estar pensando: "Então é só encher o banco de regras dizendo que todo mundo é diferente, né?". Pois é, se você colocar axiomas de diferença ou disjunção sem filtrar a entrada antes, estoura uma contradição global que dispara o princípio clássico ex falso quodlibet, no qual uma única contradição na base torna qualquer afirmação logicamente derivável. O sistema inteiro vai pro vinagre.

### O padrão de fechamento localizado

Então como é que um hospital de verdade sobrevive entre dois extremos capazes de derrubar o sistema ou machucar o paciente? A solução consolidada na engenharia é o Padrão de Fechamento Localizado. Ele divide o trabalho: o OWL 2 continua aberto no núcleo clínico, enquanto a linguagem W3C SHACL, a Shapes Constraint Language padronizada em 2017, ou sua alternativa ShEx, atua sob mundo fechado e nome único estritos bem na porta de entrada dos dados.

Antes que qualquer registro chegue perto do raciocinador ou do agente MCP, um grafo de formas em Turtle audita o lote de modo determinístico. Uma forma pra guia de cirurgia de catarata, por exemplo, checa se o campo de lateralidade existe exatamente uma vez e está dentro da lista permitida de OD ou OE, checa se o código TUSS existe exatamente uma vez, e verifica se as tonometrias chegam mesmo como número decimal.

O que falha gera um relatório de validação, um ValidationReport, e vai direto pra uma fila de quarentena, sem contaminar o grafo clínico nem disparar ex falso quodlibet.

Essa separação entre entrada síncrona e inferência assíncrona ganhou respaldo matemático recente. Em 2026, os pesquisadores Oudshoorn, Ortiz e Šimkus demonstraram, em estudos sobre validação SHACL ciente de ontologias, como o ShacOWL sobre OWL EL reduzido e reescrita sobre Horn ALCHIQ, que misturar restrições fechadas com inferência aberta ao mesmo tempo faz a complexidade combinada saltar pra EXPTIME completo, mesmo que a complexidade de dados continue PTime completo mediante reescrita sobre modelos universais mínimos.

Por isso, uma esteira de produção que aguenta o tirão segue uma ordem rígida: validação SHACL síncrona na entrada, carga das triplas explícitas, materialização OWL assíncrona no grafo inferido e exposição final controlada via SPARQL e MCP.

Ainda assim, dois deslizes de código conseguem furar essa blindagem se ninguém ficar de olho. O primeiro mora em consultas SPARQL e regras SHACL-SPARQL: quando uma variável não ligada entra num filtro numérico, o motor gera um erro de tipo que vira silenciosamente falso, convertendo um dado ausente e indeterminado em negação absoluta se o engenheiro esquecer de proteger o bloco OPTIONAL com a função BOUND.

O segundo deslize tá no fechamento seletivo de predicados críticos. O predicado de alergia só pode ser fechado localmente pra pacientes cuja entrevista de admissão clínica conste explicitamente como concluída no prontuário, amarrando qualquer resposta negativa ao instante exato, ao snapshot temporal, e à consulta registrada com metadados W3C PROV-O. Sem entrevista encerrada, o vazio continua sendo vazio. Entendeu o cuidado que isso exige?

Pra ser bem justo com quem toca a tecnologia de um hospital no mundo real, ninguém acorda de manhã querendo construir sistemas cegos. Clínicas e hospitais trabalham sob margens apertadas, prazos regulatórios curtos da ANS, bancos legados de vinte anos e tetos reais de computação que tornam inviável reescrever tudo do zero. Entre entregar a guia de faturamento que paga a folha salarial no fim do mês e desenhar uma TBox alinhada à norma ISO IEC 21838 parte 2, o boleto vence quase todas as reuniões de orçamento.

Da próxima vez que você sair de um consultório oftalmológico com aquela folha dobrada no bolso marcando OD, 24 milímetros de mercúrio e um código TUSS no rodapé, lembra do que separa um papel burocrático de um sistema clínico confiável. O computador nunca entende o seu olho por mágica. Ele só enxerga aquilo que alguém teve a disciplina lógica de definir, separar e validar antes que o silêncio da tabela decidisse por você.
