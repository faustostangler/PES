# 01 — Definições e Conceitos Básicos

Quinze minutos de consulta num ambulatório brasileiro de glaucoma. Quatro sistemas eletrônicos registrando o mesmo paciente ao mesmo tempo. E os quatro discordam sobre o que existe dentro daquela sala.

Olha a cena que acontece ali na hora. O tonômetro de aplanação de Goldmann mede uma pressão intraocular de 24 milímetros de mercúrio e cola esse número em duas letras soltas, OD. No mesmo segundo, o setor de faturamento gera uma guia no padrão TISS presa à carteira do convênio. Enquanto isso, a farmácia dá baixa num frasco de maleato de timolol numa tabela isolada de estoque, e um agente de inteligência artificial lê o prontuário pelo protocolo MCP pra checar se o paciente pode entrar na cirurgia.

Para você ter uma ideia do tamanho desse enrosco, a gente tá falando de um país onde mais de 51 milhões de pessoas dependiam da saúde suplementar em 2024, segundo a Agência Nacional de Saúde Suplementar, a ANS, autarquia federal criada lá em 2000 pela Lei número 9.961.

Na ponta do lápis, isso dá um em cada quatro brasileiros exposto a prontuários que falam dialetos incompatíveis entre si. Quando nenhum banco de dados diz com clareza se OD é uma etiqueta descartável ou um órgão real do corpo, uma junção SQL desastrada mistura a medição do olho direito com um procedimento do olho esquerdo.

E o buraco vai bem além de um erro de digitação no balcão do hospital, tá? Equipes de tecnologia compram bancos de grafos velocíssimos ou camadas semânticas de Business Intelligence achando que resolveram o problema do significado na empresa.

Só que mais de 360 mil conceitos clínicos do catálogo SNOMED CT, exames do LOINC e guias TUSS continuam trancados em ilhas que máquina nenhuma consegue auditar. Se a tabela de alergias volta vazia na transferência de um paciente, o banco convencional assume em silêncio que o sujeito não tem alergia a nada. O sistema responde num piscar de olhos e erra justamente no que importa.

Mas espera aí: como é que uma consulta de quinze minutos ainda se quebra em quatro realidades diferentes mesmo com toda a computação moderna? E como um estudo nascido na filosofia grega, batizado lá em 1606, virou a matemática exata que separa um agente de inteligência artificial confiável de um programa capaz de confundir o olho direito com o esquerdo?

Vamos entrar nessa sala de glaucoma sem filtro nenhum pra ver onde a bagunça começa. O tonômetro grava 24 milímetros de mercúrio e as letras OD, mas não avisa se aquela medição é um evento com data e hora ou um campo fixo que o sistema vai sobrescrever na consulta seguinte.

O faturamento TISS, que significa Troca de Informações na Saúde Suplementar, emite o código TUSS, a Terminologia Unificada da Saúde Suplementar, da tonometria e da campimetria só pra cobrar o plano de saúde. A farmácia anota a saída do timolol no canto dela, e o agente conectado via MCP, o Model Context Protocol lançado aberto pela Anthropic em novembro de 2024 pra ligar modelos de linguagem a fontes externas, tenta juntar esses cacos antes da sala cirúrgica.

Sem um contrato formal dizendo o que conta como uma entidade de verdade, a integração produz um colapso ontológico silencioso. Chaves locais do prontuário e do faturamento duplicam a mesma pessoa física. As medições perdem a lateralidade, e um código de cobrança passa a ser tratado como se fosse um achado biológico. Nenhum servidor cai, nenhuma luz vermelha pisca no monitor, e o erro passa liso.

É bem aí que a computação reencontra a palavra grega ontos, que vem do verbo einai, ser. A pergunta, ela é muito direta: antes de escrever regra de negócio ou algoritmo de inteligência artificial, quais seres existem de fato dentro desse universo?

O nome composto ontologia apareceu na Europa moderna em 1606, cunhado por Jacob Lorhard, um pedagogo e filósofo alemão que publicou a obra Ogdoas Scholastica em São Galo, na Suíça. A autoria dele ficou esquecida por três séculos, e só voltou a circular no mundo no século 21 graças às pesquisas históricas de Peter Øhrstrøm, Jan Andersen e Henrik Schärfe, na Universidade de Aalborg.

Sete anos depois, em 1613, Rudolph Goclenius popularizou o termo no seu Lexicon Philosophicum. Ele era professor na Universidade de Marburgo, na Alemanha, cidade que guarda registros medievais da canonização de Isabel da Hungria em 1235, e já tinha ficado conhecido por lançar a palavra psicologia em 1590\. O nascimento da ontologia acompanhou bem de perto aquela virada científica do começo do século 17, junto com as observações telescópicas de Galileu Galilei em 1610 e o Novum Organum de Francis Bacon em 1620\.

Quase cem anos depois, em 1730, o iluminista alemão Christian Wolff consolidou o assunto como filosofia primeira no livro Philosophia Prima sive Ontologia. O sujeito passou por uma peleia política pesada antes disso: em 1723, o rei Frederico Guilherme primeiro da Prússia expulsou Wolff da Universidade de Halle, acusando o filósofo de determinismo depois que ele elogiou publicamente a ética confuciana. Mesmo perseguido, o tratado dele transformou o estudo do ser enquanto ser numa disciplina sistemática de categorização.

Só que filosofia de gabinete não roda em servidor de hospital, né? Quando essa ideia migrou pra ciência da computação, o conceito de ontos virou uma base de conhecimento dividida em duas caixas principais, apoiada nas Lógicas de Descrição, uma família de pedaços decidíveis da lógica de primeira ordem.

Essa linhagem amadureceu lá em 1977 com o sistema KL-ONE, criado por Ronald Brachman na Bolt, Beranek and Newman em Cambridge, Massachusetts, mesma região onde a fundação de Harvard em 1636 inaugurou o ensino superior na América do Norte britânica. Tudo isso desembocou na recomendação OWL 2 do World Wide Web Consortium, o W3C fundado em 1994 por Tim Berners-Lee no MIT, publicada em 27 de outubro de 2009 e revisada em 11 de dezembro de 2012\.

Pensa comigo em como a matemática corta a ambiguidade entre o texto escrito e o significado real. Tudo parte de uma interpretação que define um conjunto não vazio chamado domínio de discurso, onde moram todos os seres possíveis daquele universo. Em cima desse conjunto, uma função faz três ligações ao mesmo tempo: cada nome de indivíduo aponta pra um elemento único do domínio, cada conceito vira um subconjunto desses elementos, e cada propriedade vira uma relação ligando pares de elementos.

Com essa régua pronta, o conhecimento se separa em blocos bem limpos. A caixa de fatos, chamada de ABox, guarda acontecimentos concretos sobre indivíduos reais, tipo a medição de pressão do Seu Zé da Esquina hoje de manhã. Já a caixa terminológica, a TBox, guarda as leis gerais válidas pra classes inteiras, acompanhada pela RBox, que define hierarquias e regras das relações. O fato concreto fica num quarto, a lei geral fica no outro.

E é exatamente aqui que bate o primeiro choque com uma ferramenta queridinha do mercado: os grafos de propriedades rotulados, conhecidos como LPGs, que ficaram famosos a partir de 2007 com o Neo4j e a linguagem Cypher.

Aliás, pra você ter uma ideia da origem do Neo4j, ele nasceu lá no ano 2000 em Malmö, na Suécia, sem nenhuma pretensão filosófica: era só uma solução interna pra acelerar consultas hierárquicas num sistema corporativo de gestão de conteúdo, onde as junções recursivas do banco relacional estavam arregando em produção. Os LPGs fazem travessias rápidas por causa da adjacência livre de índice e são super gostosos de desenhar no quadro branco da equipe.

O detalhezinho que quase nunca aparece no slide comercial é estrutural. A especificação nativa de um LPG não traz semântica modelo-teórica padronizada. Lá dentro do grafo, o motor não distingue o que é um fato pontual sobre um paciente, o que é uma exigência clínica obrigatória e o que é uma lei universal de classificação. O sentido de cada rótulo acaba escondido fora do banco, espalhado no código da aplicação.

Por isso, escolher entre OWL e LPG responde a incentivos econômicos bem diferentes. Testes industriais mostram que os LPGs dão baile em bancos de triplas quando você precisa de consultas transacionais cheias de saltos e arestas mudando toda hora. Já as ontologias em OWL ganham de lavada quando o negócio exige inferência dedutiva auditável cruzando fontes independentes. A pressa pra colocar no ar costuma cobrar juros lá na frente na hora da governança.

Ainda nessa conversa sobre o que existe dentro do banco, duas grandes divisões definem o jeito como o software se comporta em produção. A primeira bota frente a frente os bancos relacionais clássicos e as Lógicas de Descrição por causa da Suposição de Nome Único, a UNA.

Desde o artigo clássico de Edgar Frank Codd em 1970, o matemático britânico da IBM em San Jose que pilotou aviões da Força Aérea Real na Segunda Guerra Mundial antes de criar o modelo relacional, todo banco SQL assume a UNA por padrão. Ou seja: duas chaves primárias diferentes significam obrigatoriamente duas coisas diferentes no mundo real.

A recomendação OWL do W3C rejeita essa suposição de propósito. Pensa na Web aberta ou numa rede de hospitais independentes: duas clínicas diferentes dão códigos distintos pro mesmo paciente ou pro mesmo colírio o tempo inteiro, certo? Por isso, dois identificadores globais diferentes, chamados de IRIs, padronizados pela IETF na RFC 3987 em 2005 como versão internacional das URIs, podem tranquilamente apontar pro mesmo ser do domínio. Eles só são tratados como coisas separadas se o modelador declarar explicitamente a diferença entre indivíduos ou a disjunção entre classes.

Já a segunda divisão mexe direto na filosofia do que tá sendo modelado e coloca grandes escolas de ontologias de topo disputando verba acadêmica, contratos de defesa e normas ISO. De um lado tá a escola realista da Basic Formal Ontology, a BFO, criada por Barry Smith e Werner Ceusters.

Smith, filósofo britânico da Universidade de Buffalo, cidade de Nova York que virou entreposto continental depois da abertura do Canal de Erie em 1825, ficou famoso até fora da computação quando liderou a carta aberta de 1992 tentando barrar o doutorado honoris causa de Jacques Derrida em Cambridge. Ceusters é um médico belga que fundou a empresa Language and Computing na Bélgica em 1993 antes de ir pra academia americana.

Pra BFO, uma ontologia científica representa universais reais e objetos concretos que existem independentemente da cabeça humana. Essa postura bate de frente com a falácia de uso e menção, aquela confusão bem comum em que o engenheiro mistura a doença biológica real, o glaucoma, com a ideia na mente do médico e com o código alfanumérico do convênio.

Na BFO, existe uma parede firme entre continuantes, que são coisas tridimensionais inteiras a cada instante como o cristalino ou o olho direito, e ocorrentes, que são processos desenrolados no tempo como uma facoemulsificação ou uma tomografia de coerência óptica.

Do outro lado tá a DOLCE, a Ontologia Descritiva para Engenharia Linguística e Cognitiva, criada em 2002 no projeto europeu WonderWeb pelo Laboratório de Ontologia Aplicada em Trento, a cidade italiana onde o Concílio de Trento entre 1545 e 1563 redesenhou a Contrarreforma.

A DOLCE segue uma pegada cognitiva e linguística, modelando categorias do jeito que elas aparecem na fala humana e nos papéis sociais. E correndo por fora, a tradição conceitualista aberta por Thomas Gruber em 1993 adota uma régua prática de engenharia: existe aquilo que você consegue declarar explicitamente numa especificação formal.

Para acomodar esse pluralismo filosófico sem impor um monopólio único, a norma internacional ISO IEC 21838 pra ontologias de topo foi quebrada em partes independentes. A Parte 1, de 2020, define os requisitos gerais; a Parte 2, de novembro de 2021, padronizou a BFO; a Parte 3, de 2023, padronizou a DOLCE; e a Parte 4, também de 2023, padronizou a TUpper.

E vale deixar claro: essa briga toda envolve modelos interpretativos concorrentes, com foco diferente. Na prática, o realismo da BFO venceu em consórcios biomédicos como a OBO Foundry, lançada em 2006, e em programas do Departamento de Defesa dos Estados Unidos porque corta ambiguidade em integrações científicas longas, mesmo exigindo mais suor pra modelar papéis jurídicos e guias de convênio.

No dia a dia do hospital oftalmológico, dar identidade real pro ontos significa distribuir IRIs globais em grafos RDF, o Resource Description Framework na versão 1.1 recomendada pelo W3C em 25 de fevereiro de 2014, escritos no formato Turtle. Na TBox, você declara que olho direito e olho esquerdo são classes disjuntas e que a lateralidade é uma propriedade funcional, aceitando apenas um valor.

Na ABox, a medição de pressão se liga ao SNOMED CT, mantido pela SNOMED International fundada em Londres em 2007 quando nove países compraram os direitos da nomenclatura do Colégio Americano de Patologistas, e ao LOINC, criado em 1994 pelo médico Clement McDonald no Instituto Regenstrief em Indianápolis. Aí a aferição registra o código LOINC 56844-4, o valor de 26 milímetros de mercúrio e o identificador exato do olho direito do paciente. A sigla OD para de flutuar como texto solto.

Só que abrir mão da Suposição de Nome Único esconde uma rasteira que pega de surpresa quem vem do mundo SQL. Imagina que uma carga bugada liga a mesma cirurgia, que só aceita uma lateralidade, a dois identificadores diferentes pro olho direito sem nenhum aviso prévio de que eles são distintos.

O raciocinador OWL não grita erro nenhum. Ele olha pro lado e pensa assim: bom, pra regra da propriedade funcional continuar de pé, esses dois códigos só podem ser a mesma coisa. E aí ele deduz em silêncio uma igualdade entre os dois identificadores.

Agora pensa no desastre quando essa fusão silenciosa acontece com identificadores de pacientes, em vez de códigos anatômicos. Dois prontuários se misturam num só. Além do risco médico imediato, esse vazamento atropela os controles de acesso da LGPD, a Lei Geral de Proteção de Dados, Lei número 13.709 sancionada em 14 de agosto de 2018 e em vigor desde 18 de setembro de 2020\.

E se a equipe quiser anotar método, horário e equipamento em cada medição sem pagar o preço da reificação padrão do RDF, que multiplica cada frase por quatro triplas extras e transforma um milhão de exames em quatro milhões de linhas, a saída é o RDF-star, incorporado ao padrão RDF 1.2 iniciado pelo W3C em 2022, permitindo pendurar o método de tonometria de Goldmann direto sobre a tripla da pressão.

Mesmo assim, converter arestas paralelas de grafos de propriedades pro RDF-star pode misturar atributos se faltarem identificadores de ocorrência. Por isso, hospitais separam as partições de cada paciente e toda a trilha de auditoria em grafos nomeados, os Named Graphs, marcados com o padrão de proveniência PROV-O recomendado pelo W3C em 30 de abril de 2013, gravando quem gerou cada dado e em qual horário antes de liberar qualquer resposta pra agentes MCP ou GraphRAG.

Beleza, o hospital resolveu direitinho quem é o paciente e qual olho tá sendo examinado. Só que uma segunda parede continua bem na frente da equipe. Como é que o computador descobre sozinho que o colírio parado na prateleira da farmácia pode disparar uma crise de asma no paciente da sala dois?

Imagina a seguinte situação na clínica. Prontuário, farmácia e faturamento finalmente concordaram sobre quem é a Dona Maria e qual é o olho direito dela. A farmácia anota no estoque um frasco de timolol a 0,5 por cento, o médico escreve a receita em texto corrido, o faturamento gera os códigos TISS e TUSS, e o agente de inteligência artificial precisa checar, antes da liberação, se esse colírio bloqueador beta-adrenérgico tem contraindicação pra alguém com asma brônquica ou bradicardia sinusal.

Sem um logos formal compartilhado, no sentido grego de discurso articulado e estudo sistemático das leis internas de um domínio, cada sistema esconde as regras médicas dentro de condicionais perdidos no meio do código-fonte. Esse jeito de programar impede a máquina de verificar heranças sozinha. O computador não consegue deduzir por conta própria que todo colírio de maleato de timolol pertence à família dos betabloqueadores e herda os alertas pulmonares dessa classe. A regra tá vivinha na cabeça do médico, mas evapora dentro do software.

Enquanto o ontos diz quais seres habitam o universo do banco, o logos estabelece as regras formais que decidem quais combinações fazem sentido. Na ciência da computação, essa exigência saiu de um projeto militar e industrial bem pé no chão: o DARPA Knowledge Sharing Effort, o KSE, tocado entre 1990 e 1994 com dinheiro da agência de pesquisa de defesa dos Estados Unidos, juntando Stanford, MIT, o instituto ISI da Universidade do Sul da Califórnia e a Enterprise Integration Technologies. O alvo era simples de entender: parar de queimar dinheiro reescrevendo bases de conhecimento incompatíveis entre os sistemas especialistas dos anos 80\.

Foi dentro desse esforço, na Universidade de Stanford, inaugurada em 1891 em Palo Alto no terreno da antiga fazenda onde Eadweard Muybridge fotografou o galope de um cavalo em 1878 pra provar que as quatro patas saíam do chão ao mesmo tempo, que Thomas Gruber desenhou o sistema Ontolingua.

Gruber, que mais tarde cofundou a Siri em 2007 e vendeu pra Apple em 2010, apoiou o Ontolingua no formato KIF, o Knowledge Interchange Format criado por Michael Genesereth e Richard Fikes em 1992\. E em 1993, no mesmo ano em que o navegador Mosaic abriu a Web pro público, Gruber soltou a frase que entrou em todo livro didático: ontologia é uma especificação explícita de uma conceitualização.

A definição pegou rápido, mas só aguentou dois anos sem precisar de conserto matemático. Em 1995, Nicola Guarino, pesquisador em Pádua, cidade italiana da universidade fundada em 1222 que guarda até hoje o teatro anatômico permanente mais antigo do mundo, de 1594, junto com Pierdaniele Giaretta, achou um furo lógico na base que Gruber tinha herdado do livro Logical Foundations of Artificial Intelligence, escrito em 1987 por Michael Genesereth e Nils Nilsson. Nilsson, aliás, foi um dos gigantes da inteligência artificial, coautor do algoritmo A estrela em 1968 e líder do robô móvel Shakey no SRI.

O defeito era bem fácil de enxergar, quer ver? Em 1987, uma conceitualização era tratada como uma foto instantânea, uma lista fixa de objetos e relações num único momento. Guarino e Giaretta usaram um exemplo de mesa de cozinha: imagina três blocos empilhados um em cima do outro.

Se você muda um bloco de lugar, a lista de pares da relação "estar sobre" muda inteira. Pela definição antiga de 1987, mexer um único bloco na mesa obrigaria você a inventar uma conceitualização nova, mesmo que o significado de "estar em cima de" continuasse exatamente o mesmo.

Em 1998, Guarino tapou esse buraco colocando na matemática um conjunto de mundos possíveis. A definição virou intensional: em vez de fotografar um estado único, ela mapeia o significado das relações através de todos os cenários possíveis.

Nessa leitura rigorosa, uma ontologia é uma teoria lógica feita de vocabulário e axiomas cuja função é podar as interpretações erradas até chegar o mais perto possível dos modelos pretendidos. Só que tem um limite conhecido na matemática: nenhuma lista finita de axiomas em primeira ordem elimina cem por cento dos modelos indesejados, uma consequência direta do teorema de Löwenheim-Skolem, provado entre 1915 e 1920\.

Quase na mesma época, em 1997, Willem Nico Borst defendeu sua tese na Universidade de Twente, fundada em 1961 em Enschede, na Holanda, cidade reconstruída depois do grande incêndio de 1862, e afinou a frase: ontologia é uma especificação formal e explícita de uma conceitualização compartilhada. Em 1998, Rudi Studer, Richard Benjamins e Dieter Fensel, ligados ao Instituto AIFB da Universidade de Karlsruhe e ao consórcio europeu On-To-Knowledge, cravaram essa fórmula de vez.

Cada palavra aí funciona como peneira: formal exige matemática que o computador consiga ler, explícita proíbe regra escondida no código, e compartilhada cobra acordo real de uma comunidade. Na escala de formalidade desenhada em 2001 por Ora Lassila e Deborah McGuinness, coeditora da OWL no W3C e veterana do sistema CLASSIC nos laboratórios da AT and T Bell Labs, é essa densidade de regras que separa listas soltas, taxonomias e tesauros das ontologias em Lógicas de Descrição, capazes de provar contradições e deduzir classificações sozinhas.

Agora, sendo bem sincero contigo, quem começa a ler material comercial de empresas de dados cai facinho na confusão mais rentável do mercado atual: achar que camada semântica e ontologia são a mesma coisa com nome diferente. Só que a história derruba esse truque rapidinho.

A expressão camada semântica, ou semantic layer, nasceu no mundo de Business Intelligence lá em 1990, quando os franceses Bernard Liautaud e Denis Payre fundaram a Business Objects em Paris e patentearam o conceito de Universe nos Estados Unidos, patente número 5.555.403 concedida em 1996\. A ideia era traduzir tabelas físicas e junções SQL complicadas em métricas amigáveis de negócio, a mesmíssima linhagem que hoje vive em ferramentas como dbt Semantic Layer, Cube e LookML.

Uma camada semântica tabular faz muito bem o serviço pro qual foi inventada: calcular receita líquida, margem e indicadores consistentes em cima de um data warehouse. Só que ela não tem raciocínio dedutivo sobre classes, nem sabe deduzir contraindicação de colírio no catálogo SNOMED CT. Por que, então, fornecedor de BI adora chamar isso de ontologia?

Segue o dinheiro, né? O vendedor chega na reunião e fala assim: a gente joga um arquivo YAML em cima do seu banco SQL e pronto, agora a sua empresa tem uma ontologia pronta pra inteligência artificial. O contrato fecha bem mais rápido, e o problema clínico do hospital continua sem solução.

Mas aí você pode perguntar: tá, professor, se a lógica formal resolve tudo isso, por que não liberar toda a expressividade matemática de uma vez dentro do hospital? Bah, aí a gente esbarra numa parede física da computação que Ronald Brachman e Hector Levesque já estudavam desde 1984: o cabo de guerra entre expressividade lógica e velocidade de cálculo.

Quanto mais recursos lógicos a linguagem permite, mais rápido o tempo de processamento explode. Tenta classificar mais de 360 mil conceitos ativos do SNOMED CT, um catálogo dez vezes maior que um dicionário médico de bolso, usando lógica sem freio: o servidor ia ficar dias pensando sem devolver a resposta pro oftalmologista.

Pra fugir dessa explosão ao definir regras clínicas exatas, como dizer que glaucoma primário de ângulo aberto equivale a uma neuropatia óptica glaucomatosa acompanhada de ângulo aberto, o W3C criou o perfil OWL 2 EL, nascido da lógica EL mais mais formalizada em 2005 por Franz Baader, Sebastian Brandt e Carsten Lutz na Universidade Técnica de Dresden.

Abrindo mão de propósito da negação geral de classes e da disjunção, o OWL 2 EL garante classificação em tempo polinomial. Tanto é que raciocinadores modernos como o ELK, criado em 2011 por Yevgeny Kazakov, Markus Krötzsch e František Simančík, conseguem classificar o SNOMED CT inteirinho em poucos segundos num computador comum.

Resta conectar esse motor clínico aos bancos relacionais antigos do prontuário e do faturamento TISS e TUSS. Nessa ponte, a engenharia hospitalar mede dois caminhos bem distintos. O primeiro é a virtualização via OBDA, acesso a dados baseado em ontologias, consolidada a partir de 2005 por Diego Calvanese, Giuseppe De Giacomo e Maurizio Lenzerini na Universidade Sapienza de Roma. Ela junta o perfil OWL 2 QL, da família DL-Lite, com mapeamentos declarativos no padrão W3C R2RML recomendado em 27 de setembro de 2012\.

Um motor como o Ontop intercepta uma consulta SPARQL, padrão do W3C de 2008 revisado pra versão 1.1 em 21 de março de 2013, expande a pergunta usando a TBox, traduz tudo pra SQL otimizado e consulta o banco original ao vivo. O ganho é ótimo: evita duplicar dados sensíveis sob a LGPD e entrega leitura na hora. O preço aparece quando a consulta cruza muitas relações clínicas ao mesmo tempo e dispara uma cascata pesada de junções no banco relacional.

O segundo caminho é a materialização usando RML, a linguagem de mapeamento criada em 2014 por Anastasia Dimou e colegas na Universidade de Ghent pra estender o R2RML a arquivos que não são tabelas SQL, junto com o RML-star. Eles puxam dados de fluxos JSON, como os recursos de observação do padrão HL7 FHIR iniciado em 2011 por Graham Grieve pela Health Level Seven International, além do XML das guias TISS e dos laudos de tomografia.

As triplas vão pra uma base dedicada e rodam inferências fora do horário de pico com regras OWL 2 RL num grafo nomeado separado. Você ganha velocidade previsível nas consultas de GraphRAG, mas precisa conviver com pequenas janelas de atraso entre uma atualização e outra.

E olha que pegadinha feia derruba equipes acostumadas com SQL em qualquer um desses caminhos: ler domínio e contradomínio do RDF Schema, padrão recomendado em 2004 e revisado em 2014, como se fossem barreiras de tipo de banco relacional. Na semântica aberta da OWL, domínio e contradomínio são regras de inferência, nunca porteiros que barram entrada errada.

Se uma importação defeituosa ligar a propriedade de lateralidade, cujo domínio é exame oftalmológico, a um frasco de colírio timolol, o raciocinador não rejeita o dado. Ele olha tranquilo pro registro, conclui que o frasco de colírio é um exame oftalmológico e contamina os relatórios do hospital inteiro.

Agora pensa comigo: se um simples erro de tipagem já transforma um frasco de colírio num exame sem acender um único alerta, o que acontece quando o banco de dados encara o silêncio completo de uma tabela vazia bem no meio de uma cirurgia?

Sai do ambulatório de glaucoma e entra comigo no centro cirúrgico de estrabismo. Um paciente transferido de uma clínica de fora chega pra corrigir um desvio ocular, e a consulta ao prontuário volta com zero linhas na tabela de alergias a medicamentos. No mesmo plantão, lá no ambulatório de retina, uma pesquisadora varre prontuários incompletos procurando pacientes com retinopatia diabética que comprovadamente não tenham edema macular.

Olha o dilema pesado que cai no colo do software. Se o programa ler aquela tabela vazia como prova de que o paciente não tem alergia nenhuma, o anestesista pode pingar um colírio midriático ou aplicar um anestésico capaz de disparar uma anafilaxia na mesa cirúrgica.

Por outro lado, se o sistema tratar qualquer campo em branco como dúvida eterna, o setor de faturamento TISS e a checagem pré-operatória nunca vão conseguir garantir se o termo de consentimento e o código TUSS obrigatório foram preenchidos antes de abrir a sala. Decidir o que significa existir, não existir ou simplesmente não saber dentro de um banco de dados é o ponto exato onde a engenharia de software esbarra de frente na metafísica clássica.

No Oxford Dictionary of Philosophy, organizado por Simon Blackburn em 1994, a ontologia aparece definida como o ramo da metafísica dedicado a estudar o ser enquanto ser e as categorias fundamentais daquilo que existe. Essa árvore genealógica começa lá no século 4 antes de Cristo, com Aristóteles.

Nascido em Estagira em 384 antes de Cristo, cidade macedônica arrasada por Filipe segundo em 348 antes de Cristo e reconstruída como pagamento por ele ter sido tutor de Alexandre Magno, Aristóteles fundou o Liceu em Atenas, cujas ruínas só foram reencontradas por acaso em 1996 durante escavações pra um museu de arte moderna. Nas obras Categorias e no Livro quatro da Metafísica, ele propôs uma grade de dez categorias fundamentais: substância, quantidade, qualidade, relação, lugar, tempo, posição, posse, ação e paixão.

Ali mesmo, Aristóteles separou a substância primeira, que é o indivíduo de carne e osso sentado na cadeira do consultório, da substância segunda, que são a espécie e o gênero universais. E pra definir qualquer conceito sem andar em círculos, criou o método do gênero próximo com a diferença específica: cada espécie nasce de um gênero maior somado a uma característica exclusiva que separa ela das outras.

Seis séculos depois, por volta de 270 depois de Cristo, o filósofo neoplatônico Porfírio colocou essa engrenagem em desenho na sua Isagoge, traduzida pro latim por Boécio lá por 510 depois de Cristo.

Natural de Tiro, a potência marítima fenícia na atual costa do Líbano que aguentou sete meses de cerco de Alexandre em 332 antes de Cristo, Porfírio também editou as Enéadas de Plotino e escreveu De Abstinentia, um tratado em defesa do vegetarianismo. Da Isagoge saiu a famosa Árvore de Porfírio, uma escada de cortes binários sucessivos: substância corpórea ou incorpórea, viva ou inanimada, sensível ou insensível, racional ou irracional.

Essa tradição atravessou a Idade Média, organizou a classificação binomial de Carl Linnaeus no Systema Naturae em 1735 e segue viva hoje na relação de subclasse das ontologias computacionais. Só que existe uma diferença geométrica que quase todo manual básico pula. A Árvore de Porfírio impõe herança única, onde cada espécie só pode ter um único gênero pai. Já as ontologias modernas em OWL funcionam como grafos acíclicos dirigidos com herança múltipla, onde uma doença pode herdar de várias famílias ao mesmo tempo.

Como mostrou Alan Rector em 2003 na Universidade de Manchester, o mesmo polo industrial inglês onde o computador Manchester Baby rodou em 21 de junho de 1948 o primeiro programa armazenado em memória eletrônica da história, manter na mão uma taxonomia cheia de herança múltipla vira um emaranhado combinatório impossível de cuidar.

A saída da engenharia ontológica é bem mais esperta, saca só: o humano escreve à mão apenas árvores simples e separadas, uma pra anatomia, outra pra causa, outra pra localização, e deixa o raciocinador lógico montar sozinho a rede clínica final usando axiomas de equivalência. O humano cuida das raízes; a máquina costura os galhos.

Beleza, mas como é que essa filosofia toda virou código executável dentro de um servidor? Essa ponte foi levantada em três degraus entre o fim do século 19 e a metade do século 20\. Primeiro, em 1879, Gottlob Frege, matemático da Universidade de Jena que morreu em 1925 convencido de que seu projeto logicista tinha fracassado por causa do paradoxo descoberto por Bertrand Russell em 1902, publicou a Begriffsschrift e inventou a lógica de predicados de primeira ordem com quantificadores ligados a variáveis.

Segundo, em 1905, o próprio Bertrand Russell lançou On Denoting, resolvendo a charada de como uma frase negativa sobre algo que não existe, tipo dizer que Pégaso não existe, pode ser verdadeira sem obrigar ninguém a inventar um mundo paralelo de seres imaginários.

O terceiro e decisivo degrau chegou em 1948, exatamente no mesmo ano em que vieram a público a teoria matemática da informação de Claude Shannon e a cibernética de Norbert Wiener. Na revista Review of Metaphysics, Willard Van Orman Quine, filósofo de Harvard que escreveu um manual de lógica usado por gerações de programadores e tinha tanta paixão por mapas que visitou mais de cem países, publicou o ensaio On What There Is.

Nesse texto, Quine resumiu o critério do compromisso ontológico numa frase curta que virou lei: ser é ser o valor de uma variável. Guarda essa frase porque ela explica muita coisa daqui pra frente, tá? Uma teoria ou um software não assume a existência de tudo o que aparece num rótulo solto de tela. Ele só se compromete de verdade com as entidades que suas variáveis ligadas por quantificadores existenciais precisam representar no domínio de discurso pra que as regras da base sejam verdadeiras.

Nas Lógicas de Descrição, a regra de Quine funciona ao pé da letra. Imagina um axioma dizendo que todo paciente de glaucoma precisa ter pelo menos um exame de campimetria. Quando o motor lógico lê essa regra diante do paciente 1042, ele é obrigado a assumir que existe pelo menos uma campimetria ligada a esse paciente no mundo real, mesmo que nenhum exame apareça digitado na caixa de fatos.

Por baixo dos panos, no algoritmo de tableaux de um raciocinador OWL, essa exigência faz o programa criar fisicamente um nó anônimo, chamado termo de Skolem, só pra testar se o grafo continua consistente.

É dessa mistura entre compromisso existencial e lógica monotônica que nasce a divisão mais pesada da engenharia de dados: a Hipótese do Mundo Aberto, a OWA, contra a Hipótese do Mundo Fechado, a CWA.

Embutida na OWL, a OWA diz o seguinte: se uma informação não tá no banco, isso significa apenas que o sistema ainda não sabe, nunca que aquilo é falso. E como a lógica é monotônica, se um exame chegar de fora amanhã, o motor apenas soma conclusões novas sem precisar apagar o que já tinha deduzido ontem.

Do outro lado da rua tá a CWA, formalizada em 1978 por Raymond Reiter, cientista da computação canadense da Universidade de Toronto que também criou a lógica de padrões em 1980 e ajudou a construir o cálculo situacional em robótica, no ensaio On Closed World Data Bases. No mesmo livro coletivo, chamado Logic and Data Bases, Keith Clark formalizou a Negação por Falha, a NAF, bem na época em que os bancos relacionais System R da IBM e Ingres de Berkeley estavam nascendo.

Sob a CWA, o banco presume que sabe tudo sobre o seu universo: o que não aparece gravado nas tabelas vira falso na hora. Por isso ela é não-monotônica: se uma linha de alergia entrar depois da transferência, o sistema precisa engolir em seco e desdizer o que garantiu duas horas atrás.

Só que a Hipótese do Mundo Aberto pura também tem seu custo, né? Lembra da pesquisadora de retina procurando pacientes diabéticos sem edema macular em prontuários esparsos? Na semântica padrão de respostas certas em mundo aberto, uma consulta só devolve um paciente se a resposta valer em todos os mundos possíveis compatíveis com o banco.

Como sempre existe um cenário possível onde o paciente sem exame anotado tem um edema que ninguém registrou ainda, as buscas com negação voltam vazias ou cortadas pela metade. Pra sair desse beco sem cair na imprudência do mundo fechado geral, pesquisadores criaram semânticas híbridas como a Minimal-World Semantics, que avalia negações sobre um modelo universal mínimo em tempo polinomial tratável.

Na rotina real do hospital oftalmológico, a convivência entre prudência médica e rigor de faturamento se resolve pelo Padrão de Fechamento Localizado. A ideia junta a OWL 2 na inferência clínica, sob mundo aberto, com a recomendação SHACL do W3C, a linguagem de restrições por formas publicada em 20 de julho de 2017, na mesma época do artigo Attention Is All You Need que abriu a era dos Transformers e da preparação do GDPR europeu de 2018, ou então a alternativa ShEx, proposta por Eric Prud'hommeaux e colegas em 2014\.

Funciona assim: enquanto a base clínica continua em mundo aberto pra impedir falsos negativos letais sobre alergias, a porta de entrada do hospital roda um conjunto de formas SHACL sob mundo fechado e nome único antes de qualquer dado encostar no repositório principal ou no agente MCP. Uma forma pra guia de cirurgia de catarata exige exatamente uma lateralidade, que só pode ser OD ou OE, e exatamente um código TUSS. Se vier faltando, o validador gera um relatório determinístico e despacha a guia capenga direto pra quarentena.

Esse porteiro na entrada desarma uma bomba da lógica clássica chamada princípio da explosão, conhecida em latim como ex falso quodlibet. Se um dado contraditório entra direto na base OWL e atropela uma regra de disjunção, a base inteira fica inconsistente e o raciocinador passa a conseguir provar qualquer absurdo. Por isso o hospital organiza tudo em fila certinha: validação SHACL na hora da entrada, carga das triplas aprovadas, cálculo das inferências OWL fora de pico num grafo nomeado separado e consulta controlada via SPARQL e MCP.

E se a equipe precisar rodar validação SHACL levando em conta a ontologia sem materializar tudo antes? Pesquisas recentes de reescrita ciente de ontologias, como o sistema ShacOWL e a análise formal publicada por Oudshoorn, Ortiz e Šimkus em 2026, cravam a conta exata: a complexidade combinada chega a exponencial completa, mas olhando só pro volume de dados ela fica em tempo polinomial. Na prática, isso permite auditar bases hospitalares gigantes desde que o esquema ontológico continue enxuto e bem cuidado.

Pois bem, agora que a filosofia por trás dos raciocinadores ficou clara, vem a pergunta histórica e prática: como a computação pegou essas ideias nos anos 90 e tirou tudo de dentro de projetos gigantescos e fechados pra criar padrões portáteis de software?

Volta pro ambulatório às nove da manhã. O médico de glaucoma mede a pressão intraocular e receita colírio hipotensor pro olho direito. No mesmo expediente, o especialista de retina encontra edema macular diabético no olho esquerdo numa tomografia de coerência óptica, a OCT. Quando o prontuário guarda tudo em colunas genéricas de uma tabela SQL, tipo código do exame, valor numérico e observação em texto, o significado médico fica trancado dentro do código das telinhas que gravam e leem o banco.

Nada na estrutura da tabela impede um relatório de somar a pressão do olho direito na ficha do olho esquerdo. Muito menos impede um agente de inteligência artificial de ler um texto solto dizendo "glaucoma suspeito" e tratar a suspeita como diagnóstico confirmado. Pra que sistemas diferentes processem esses dados sem chute, as regras que definem exame, lateralidade e receita precisam sair do código escondido e virar declaração explícita.

Foi justamente essa dor de portabilidade que levou Thomas Gruber, em junho de 1993, a publicar na revista Knowledge Acquisition o artigo sobre uma abordagem de tradução pra especificações portáteis de ontologias.

Pra medir o tamanho da virada que ele propôs, basta olhar pro gigante rival da década anterior: o projeto Cyc, iniciado em 1984 por Douglas Lenat na Microelectronics and Computer Technology Corporation, em Austin, no Texas, cidade fundada em 1839 como capital da então República do Texas. A ambição do Cyc era digitar na mão todo o senso comum humano dentro de uma única base gigantesca e proprietária.

A aposta de Gruber no Ontolingua, dentro do consórcio DARPA KSE, foi pro lado oposto. Em vez de tentar impor um único motor de inferência pro planeta inteiro, o Ontolingua traduzia ontologias modulares escritas em KIF pra vários sistemas diferentes que já existiam no mercado, como Loom, Epikit, Algernon e CLIPS. Menos megalomania centralizada, mais tradução entre peças independentes.

Dois anos depois, em 1995, Gruber transformou essa visão em engenharia auditável listando cinco critérios de projeto. Vamos passar por eles em escada, porque cada degrau segura o próximo. Primeiro vem a clareza: cada termo precisa comunicar seu significado por axiomas lógicos objetivos, apoiados por boa documentação em linguagem humana.

Mas clareza sozinha não segura contradição, então entra o segundo degrau, a coerência: o que o motor deduz precisa bater tanto com as fórmulas quanto com a documentação. O terceiro é a extensibilidade, garantindo que novos vocabulários encaixem por cima sem obrigar ninguém a reescrever a base original.

O quarto degrau é o viés mínimo de codificação, que proíbe modelar a realidade segundo limites bobos de tecnologia, como o tamanho máximo de uma coluna SQL ou o jeito de aninhar um arquivo JSON. E o quinto é o compromisso ontológico mínimo: declarar a teoria mais enxuta capaz de garantir a conversa entre sistemas, deixando espaço pros programas consumidores especializarem o resto.

Pensa na corda bamba desse quinto critério, sabe? Se o compromisso for frouxo demais, dois hospitais leem o mesmo termo de jeitos incompatíveis; se for apertado demais, ninguém consegue reaproveitar o vocabulário em outra especialidade médica.

Na formalização moderna do núcleo OWL 2 DL, apoiado na lógica SROIQ com tipos de dados sistematizada em 2006 por Ian Horrocks, Oliver Kutz e Ulrike Sattler, essa explicitação de Gruber aparece na divisão limpa entre TBox, RBox e ABox.

No hospital oftalmológico, isso significa aposentar códigos internos obscuros e usar IRIs globais, tipos numéricos XSD e unidades computáveis do UCUM, o Código Unificado para Unidades de Medida criado em 1999 por Gunther Schadow e Clement McDonald no Instituto Regenstrief. A medição de pressão passa a carregar explicitamente o exame de tonometria, o olho direito do paciente, o código LOINC 56844-4, o valor de 26 em decimal e a unidade oficial em milímetros de mercúrio.

Só que declarar axiomas em OWL 2 sem proteção na porta de entrada abre duas falhas pesadas ligadas ao mundo aberto e à ausência de nome único. Primeira: se uma guia cirúrgica chegar sem a lateralidade preenchida, o raciocinador OWL não reclama, porque em mundo aberto ele assume que a lateralidade existe em algum lugar ainda não avisado.

Segunda: se uma carga quebrada ligar dois pacientes diferentes, um do SUS e outro do convênio, à mesma cirurgia que só aceita um paciente, o motor deduz em silêncio que os dois são a mesma pessoa. E se houver uma regra dizendo que eles são diferentes, a colisão derruba a base inteira pelo princípio da explosão. Por isso o SHACL fica de sentinela na entrada exigindo contagem mínima um, contagem máxima um e unidade UCUM válida antes de liberar qualquer dado pro raciocinador ou pros agentes MCP.

Tudo certo até aqui dentro de um departamento. Só que um hospital não tem um departamento só, né? Tem farmácia, faturamento, centro cirúrgico e ambulatório. O que acontece quando cada setor resolve escrever sua própria ontologia explícita sem conversar com o vizinho?

A resposta aparece em qualquer manhã de faturamento hospitalar. O setor de contas médicas no padrão TISS codifica a facoemulsificação com implante de lente intraocular dobrável usando a Tabela 22 da TUSS pro ato médico e a Tabela 19 pra órteses, próteses e materiais especiais, as chamadas OPME.

No andar de baixo, a farmácia controla colírios análogos de prostaglandina por princípio ativo e lote da Anvisa, a Agência Nacional de Vigilância Sanitária criada em 1999 pela Lei número 9.782. O ambulatório de estrabismo mede desvios oculares em dioptrias prismáticas, enquanto o centro cirúrgico agenda microscópios e salas em planilhas separadas.

Se cada setor publicar sua própria especificação explícita com um vocabulário privado, batizando a mesma cirurgia ora de ProcedimentoFaco e ora de item da tabela TUSS, o hospital só trocou silos de banco de dados por silos de ontologias. O nome chique mudou, a torre de Babel continuou de pé, e o agente de inteligência artificial segue sem conseguir cruzar custo total, lente implantada e acuidade visual pós-operatória numa única consulta.

Curiosamente, a saída teórica pra esse beco não saiu de um departamento de filosofia, e sim da engenharia mecânica e de sistemas físicos. Em 1997, Willem Nico Borst defendeu na Universidade de Twente sua tese sobre ontologias de engenharia, orientado por Hans Akkermans e Jan Top.

O campo de testes dele era a ontologia PhysSys, feita pra sistemas físicos combinando três visões ligadas: partes e todo, conexões topológicas e teoria matemática de sistemas por grafos de ligação. Vendo que engenheiros mecânicos, elétricos e termodinâmicos só conseguiam reutilizar bibliotecas quando concordavam ao mesmo tempo na matemática formal e num vocabulário comum, Borst ajustou a definição de Gruber pros dois eixos que a gente viu: formal e compartilhada.

Um ano depois, em 1998, Rudi Studer, Richard Benjamins e Dieter Fensel consolidaram essa síntese na revista Data and Knowledge Engineering, costurando a escola europeia das metodologias KADS e CommonKADS, financiadas pela Comissão Europeia entre 1983 e 1998, com a Web Semântica que tava nascendo.

E por trás das cortinas rolou uma negociação geopolítica pesada. Entre 1999 e 2001, o consórcio europeu OIL, liderado por Dieter Fensel, Frank van Harmelen e Ian Horrocks sob programas da União Europeia, se fundiu ao programa americano DAML, chefiado por James Hendler na DARPA, parindo o padrão híbrido DAML mais OIL em 2001\.

Foi essa união transatlântica que serviu de base pro grupo WebOnt do W3C aprovar o OWL 1.0 em 10 de fevereiro de 2004\. Só que tinha um detalhe histórico curioso nessa peleia: entre 2001 e 2004, a briga entre a sintaxe RDF XML e as Lógicas de Descrição dividiu o grupo e gerou três espécies incompatíveis no OWL 1.0, chamadas Lite, DL e Full. Spoiler: o OWL Lite, que era pra ser levinho e polinomial, acabou se revelando exponencial completo na matemática.

Esse tropeço só foi consertado em 27 de outubro de 2009 com o OWL 2 e seus três perfis tratáveis oficiais: EL pra grandes taxonomias em tempo polinomial, QL pra acesso virtual a bancos SQL e RL pra raciocínio por regras, correndo longe do dialeto indecidível OWL 2 Full. Foi um pacto prático entre lógicos acadêmicos exigindo garantia matemática e fornecedores cobrando velocidade em bancos comerciais.

Na operação diária do hospital oftalmológico, o adjetivo compartilhado de Borst ganha vida quando padrões internacionais e regulatórios trabalham em cima do mesmo grafo. O LOINC entra com a pergunta normalizada em seis eixos formais: componente, propriedade, tempo, sistema, escala e método, cobrindo tonometria, OCT e campimetria. O SNOMED CT entrega a resposta clínica codificada em OWL 2 EL.

O RxNorm, mantido pela Biblioteca Nacional de Medicina dos Estados Unidos desde 2002, padroniza os colírios por ingrediente ativo, concentração e forma farmacêutica. Já os códigos TUSS se prendem ao evento clínico por estruturas de conceito codificável no HL7 FHIR ou pelos arquétipos clínicos de dois níveis do padrão openEHR, iniciado entre 1999 e 2003 por Thomas Beale e Sam Heard na Austrália e no Reino Unido pra separar o código do software do conhecimento clínico editável por médicos.

Pra manter toda essa base consensual auditável diante da LGPD, o hospital divide os subgrafos em Named Graphs de RDF 1.1 anotados com W3C PROV-O, registrando exatamente qual versão da ontologia e qual rotina gerou cada tripla. Na ligação com bancos relacionais antigos e arquivos JSON ou XML de aparelhos diagnósticos, a equipe coloca os dois caminhos na ponta do lápis.

Na virtualização via R2RML, motores como o Ontop exigem cuidado fino com expressões inversas e modelos de IRIs pra não disparar junções pesadas em tabelas sem índice. Na materialização fora de pico via RML, motores rápidos como o Morph-KGC, criado em 2022 por Julián Arenas-Guerrero e equipe na Universidade Politécnica de Madri, que particiona regras pra derrubar o uso de memória, já deixam grafos e inferências OWL 2 EL ou RL pré-calculados, aceitando janelas curtas de atualização.

E em qualquer um dos dois caminhos, quando agentes de inteligência artificial entram pra consultar esse grafo via GraphRAG e MCP, entra em cena a segurança de fronteira. O servidor MCP impõe controle de acesso baseado em papéis, o RBAC, higieniza campos sensíveis e libera apenas ferramentas somente leitura amarradas ao vocabulário compartilhado. Essa barreira fecha duas brechas feias em agentes autônomos: a injeção indireta de comandos escondida dentro de laudos médicos em texto livre, e a vulnerabilidade clássica do deputado confuso, o confused deputy.

Esse nome engraçado, deputado confuso, foi batizado em 1988 por Norm Hardy na empresa Key Logic, e o caso original parece até piada de tão concreto. Um compilador Fortran rodando no sistema operacional TYMCOM-X tinha permissão privilegiada pra gravar estatísticas num arquivo protegido de faturamento da empresa.

Um usuário comum, sem permissão nenhuma, descobriu que bastava mandar o compilador salvar o relatório de depuração exatamente no endereço desse arquivo de faturamento. O compilador obedecia e sobrescrevia a contabilidade inteira da firma. Num hospital com agente de inteligência artificial, a mesma brecha deixa uma instrução maliciosa induzir o agente privilegiado a vazar prontuários ou executar ações fora da alçada de quem fez o pedido.

Mesmo com padrões internacionais compartilhados e segurança trancada na porta do MCP, um único atalho de modelagem feito na pressa ainda consegue apagar seis meses de histórico cirúrgico do paciente. Como é que um erro tão bobo faz um estrago desse tamanho?

Antes de discutir sintaxe Turtle, perfil OWL 2 EL ou consultas Cypher, a equipe de engenharia clínica encara uma decisão bem mais básica: escolher quais seres existem no modelo e com qual grau de detalhe a realidade vai ser representada. Acompanha comigo o roteiro real de uma cirurgia de catarata.

O paciente faz a avaliação biométrica pré-operatória, recebe uma lente intraocular registrada na Anvisa no olho direito, implantada por um cirurgião junto com um anestesista na sala dois. Tudo isso gera ao mesmo tempo uma guia TISS com código TUSS e uma receita pós-operatória de colírios antibióticos e corticoides em RxNorm.

Agora imagina que o desenvolvedor tá atucanado com o prazo de sexta-feira e resolve encurtar caminho, pendurando o código TUSS e o modelo da lente direto como propriedades soltas no nó do paciente. Pronto, o sistema caiu no achatamento episódico.

Ele perde a capacidade de saber qual lente entrou em qual olho e em qual data. Pior: seis meses depois, quando o paciente voltar pra fazer a catarata do olho esquerdo, o registro novo vai passar por cima do histórico antigo sem deixar rastro nenhum. Um atalho de cinco minutos custou a memória clínica do paciente.

Tanto em Gruber em 1993 quanto em Borst em 1997, a conceitualização é justamente esse mapa simplificado de um pedaço do mundo, levantando conceitos, indivíduos, relações e restrições antes de escolher qualquer banco de dados ou formato de arquivo. Seguindo a correção intensional de Guarino e Giaretta em 1995 e de Guarino em 1998, esse desenho precisa continuar estável através de vários estados possíveis, definindo o que caracteriza uma cirurgia oftalmológica válida antes e depois de qualquer operação real acontecer.

Quando chega a hora de apoiar essa conceitualização em categorias de topo, três grandes tradições filosóficas e computacionais disputam espaço. A BFO, norma ISO IEC 21838 parte 2, aposta no realismo de universais independentes da mente e separa rigidamente continuantes, como cristalino, lente intraocular e colírio, de ocorrentes, como facoemulsificação e evolução pós-operatória, impedindo que uma doença vire sinônimo do procedimento que trata ela. A DOLCE, muito usada na versão enxuta chamada DOLCE com DnS Ultralite, ou DUL, modela categorias a partir da linguagem natural e das convenções sociais.

Ela traz o padrão Descriptions and Situations, criado por Aldo Gangemi e Peter Mika em 2003, que separa formalmente o protocolo clínico normativo, a descrição, do atendimento real que cumpre ou descumpre aquele protocolo, a situação. E correndo em paralelo tá a SUMO, criada em 2000 por Ian Niles e Adam Pease sob o grupo de ontologia de topo do IEEE e escrita em lógica de ordem superior, priorizando amplitude prática com logística, senso comum e ligação direta ao léxico WordNet.

Aí você pergunta: qual dessas três vence dentro do hospital oftalmológico? Olhando pra projetos biomédicos reais, a BFO entrega mais firmeza pra alinhar dados biológicos e anatômicos com o SNOMED CT e a OBO Foundry. Já o padrão Descriptions and Situations da DOLCE leva vantagem quando o centro do problema envolve versões conflitantes de protocolos regulatórios, regras de convênio e diagnósticos provisórios que mudam de status sem que a biologia do paciente tenha mudado um milímetro.

Na prática de produção, a qualidade da conceitualização aparece de verdade quando o grafo encara relações com vários participantes e mudanças ao longo do tempo. Uma cirurgia que junta paciente, cirurgião, anestesista, sala dois, lote da lente e lateralidade não cabe numa única tripla simples de sujeito, predicado e objeto, né? A engenharia de grafos trabalha com quatro saídas diferentes pra resolver isso, cada uma com a sua conta pra pagar.

Vamos subir essa escada uma por uma. A primeira saída é a reificação padrão do RDF, que multiplica por quatro o número de triplas de cada afirmação anotada e picota as consultas SPARQL em cadeias compridas de junções. Pra fugir dessa explosão de linhas, surgiu a segunda saída: as propriedades singleton, propostas em 2014 por Vinh Nguyen, Olivier Bodenreider e Amit Sheth pra dados biomédicos, criando um predicado único pra cada ocorrência. Só que isso infla a RBox e derruba a velocidade dos índices de predicados nos bancos comerciais.

Aí entra o terceiro caminho, que é o padrão de qualificação por classe de evento, usado nativamente no W3C PROV-O e nos grupos de relacionamento do SNOMED CT. Nele, a própria cirurgia vira um indivíduo de primeira classe ligado a cada participante por propriedades específicas. Ele acrescenta um salto na consulta, mas preserva integridade total em OWL 2 DL e acompanha ciclos de vida diferentes sem bagunça.

Por fim, o quarto caminho é o RDF-star, em padronização no RDF 1.2, onde você usa uma tripla inteira como sujeito de outra frase pra dizer, por exemplo, que a cirurgia 99 usou uma unidade daquela lente, gerado via RML-star no motor Morph-KGCstar e consultado com SPARQL-star.

Mesmo que o RDF-star lembre visualmente as propriedades em arestas dos grafos LPG, traduzir dados entre esses dois mundos carrega assimetrias bem conhecidas. Estratégias que preservam a topologia, chamadas de RPT, conseguem segurar metadados sobre valores literais transformando esses valores em nós próprios. Já estratégias orientadas a propriedades, as PGT, usadas por padrão em conectores como o Neosemantics do Neo4j, espremem atributos pra dentro dos nós e engasgam quando precisam pendurar qualificadores direto sobre valores literais.

Pra fechar a blindagem contra perda de histórico, uma conceitualização clínica séria bota mais duas camadas no bolo: tempo explícito e separação epistêmica. No tempo, entram Named Graphs bitemporais, separando o tempo em que o evento valeu no corpo do paciente do tempo em que foi digitado no sistema, distinção consolidada por Richard Snodgrass nos anos 80 e 90, ou Lógicas de Descrição temporais convexas onde doenças crônicas como o glaucoma correm em intervalos abertos enquanto medições de pressão valem só em janelas específicas.

Na camada epistêmica, entram as Unidades Semânticas, propostas por Lars Vogt entre 2023 e 2024 na biblioteca técnica TIB Hannover, encapsulando em subgrafos separados afirmações certas, existenciais, prototípicas e universais. Desse jeito, uma hipótese provisória como "suspeita de edema macular" convive do lado de leis médicas universais sem derrubar o raciocinador por contradição.

Com a abstração clínica de pé, chega o teste decisivo da computação: o que transforma esse modelo conceitual em algo realmente executável por máquina sem que o servidor entre em loop infinito bem no meio de uma prova?

Volta comigo pro ambulatório de glaucoma. O médico escreve em texto corrido no prontuário que o paciente tá com pressão intraocular alta no olho esquerdo, suspeita de dano glaucomatoso e indicação de colírio hipotensor, pedindo OCT e campimetria. Pra outro oftalmologista, a frase é cristalina. Pro software que precisa cruzar a receita com a farmácia, checar interações e montar a guia TISS e TUSS, aquele parágrafo é uma parede opaca.

Estudos em informática médica acumulados desde os anos 90 mostram bem isso: hospitais apoiados em texto livre ou tabelas caseiras de códigos locais impedem a máquina de computar o significado e tornam impossível qualquer auditoria dedutiva confiável. Tornar uma conceitualização formal quer dizer trocar essa parede opaca por uma matemática exata cuja sintaxe e semântica deixam programas ler, validar e tirar conclusões novas de forma determinística.

Na engenharia do conhecimento, o selo "formal" exige três garantias matemáticas funcionando juntas, beleza? A primeira é a correção: toda conclusão tirada pelo motor tem que ser semanticamente verdadeira nos modelos. A segunda é a completude: toda consequência lógica verdadeira precisa poder ser derivada. E a terceira é a terminação: o algoritmo tem que encerrar a conta num número finito de passos, sem ficar rodando até o fim dos tempos.

Juntas, essas três garantias formam a decidibilidade. Naquela escala de Lassila e McGuinness de 2001, que sobe de tags soltas, listas controladas, taxonomias e tesauros até ontologias em Lógicas de Descrição, a decidibilidade marca o degrau onde a máquina passa a provar consistência e herança por conta própria.

É bem essa fronteira que explica a divisão dentro do padrão OWL 2 do W3C entre o núcleo decidível OWL 2 DL e o dialeto sem freio OWL 2 Full. No pior caso, a lógica SROIQ do OWL 2 DL bate complexidade duplamente exponencial, algo que derreteria qualquer servidor real em bases grandes, e foi exatamente por isso que o padrão entregou os três perfis tratáveis: EL, QL e RL.

Já no OWL 2 Full, uma classe pode agir ao mesmo tempo como instância de outra classe e mexer no próprio vocabulário da linguagem. Essa autorreferência traz de volta pra engenharia o mesmo tipo de paradoxo que gerou os teoremas de incompletude e indecidibilidade na lógica do século 20, tornando matematicamente impossível escrever um raciocinador completo e que sempre termine pro dialeto inteiro. Liberdade total na lógica custa a garantia de resposta.

No chão de fábrica do hospital oftalmológico, a base matemática dessa formalização é o modelo RDF 1.1, onde toda afirmação vira uma tripla ordenada ligando sujeito, predicado e objeto. Nela entram IRIs globalmente únicos, nós em branco que funcionam como variáveis existenciais locais sem identidade fora do grafo, e literais tipados em XSD ou textos marcados com idioma.

Pra equilibrar leitura humana, compatibilidade com sistemas antigos e rigor de norma, o W3C padronizou cinco formatos equivalentes pro mesmo modelo. O formato Turtle, criado por Dave Beckett em 2004 e recomendado em 25 de fevereiro de 2014, ganhou o coração dos engenheiros por ser enxuto com seus prefixos.

O RDF XML seguiu como formato obrigatório de troca da OWL 2 por herança da pilha XML do fim dos anos 90, mesmo sendo verboso pra caramba. Completam a turma o OWL XML, a Sintaxe Funcional usada na gramática oficial da OWL 2, e a Sintaxe Manchester, desenhada em 2006 por Matthew Horridge e colegas na Universidade de Manchester pra que médicos e especialistas consigam auditar axiomas sem ter que decorar símbolos esquisitos de lógica.

Em Turtle, um diagnóstico de miopia no olho esquerdo separa bonitinho a classe universal do caso concreto: o paciente 4092 apresenta a condição de miopia no olho esquerdo, ligada ao código SNOMED CT 57190000, acometendo a instância do olho esquerdo que pertence à classe anatômica 1290040004, enquanto a tonometria se prende ao código LOINC 56844-4 e à unidade UCUM em milímetros de mercúrio.

Compara isso com um grafo LPG em Cypher: o LPG faz travessias velocíssimas e pendura chave e valor direto nos nós e arestas, mas sem IRIs globais, sem divisão nativa entre TBox e ABox e sem semântica lógica padronizada, a equipe acaba reescrevendo regras de herança e disjunção na mão dentro do código. E quando precisa anotar método ou autoria numa tripla sem sofrer a explosão quádrupla da reificação nem estragar índices com propriedades singleton, o RDF-star resolve a anotação, exigindo apenas olho vivo nas conversões RPT e PGT pra não fundir arestas paralelas nem perder tipos numéricos e marcadores de idioma pelo caminho.

Só que ter uma matemática impecável dentro de um único hospital resolve só metade do problema. O que acontece quando esse sistema certinho bate de frente com o padrão nacional de faturamento que regula milhões de consultas no Brasil?

Olha pro dia a dia administrativo de um hospital oftalmológico brasileiro. O ambulatório de estrabismo grava códigos internos herdados de versões antigas do prontuário. O centro cirúrgico controla lentes intraoculares em planilhas próprias. A farmácia anota colírios pelo nome comercial, e o faturamento preenche guias TISS com códigos TUSS pra mandar pros planos de saúde.

Quando um pesquisador ou um agente de inteligência artificial tenta montar a linha do tempo do paciente, da tonometria inicial ao resultado depois da cirurgia de catarata, a conta não fecha porque cada setor fala um dialeto particular.

Se a gente abre o padrão TISS XML brasileiro, estruturado pela Resolução Normativa da ANS número 305 de 2012, publicada em 9 de outubro de 2012 como revisão da padronização iniciada em 2005 e consolidada na Resolução Normativa número 501 de 2022, aparecem quatro fragilidades bem claras. Primeira: o isolamento do dado clínico. A guia TISS conta estritamente o que foi cobrado e auditado em dinheiro, deixando de fora o que aconteceu no corpo do paciente.

Isso reflete quem pagou pelo desenho do incentivo: operadoras de planos focadas em controlar sinistralidade e glosas, com pouca pressão econômica pela continuidade do tratamento. A lógica tácita do balcão é bem essa: a guia passou sem glosa e o pagamento caiu na conta, então o histórico médico que cada clínica guarde no seu computador.

Segunda fragilidade: o versionamento preso a resoluções regulatórias atrasa em anos a entrada de novos exames e tecnologias oftalmológicas. Terceira: ausência de semântica formal. Tabelas nacionais como a TUSS, a CBHPM, que é a Classificação Brasileira Hierarquizada de Procedimentos Médicos criada em 2003 pela Associação Médica Brasileira, e o BRASÍNDICE não têm mapeamento lógico nativo pro SNOMED CT, pro LOINC nem pra CID-10 e pra CID-11, a décima primeira revisão da Classificação Internacional de Doenças da Organização Mundial da Saúde que entrou em vigor no mundo todo em primeiro de janeiro de 2022\.

Quarta fragilidade: falta portabilidade semântica real pro paciente. A partir de 2020, o Ministério da Saúde tentou tapar esse buraco com a RNDS, a Rede Nacional de Dados em Saúde baseada em HL7 FHIR R4, mas a ponte entre a saúde suplementar do TISS e o prontuário nacional da RNDS continua fragmentada.

E vamos falar a verdade: quem já precisou trocar de médico no Brasil e sair carregando uma pasta de plástico cheia de exames impressos sente essa bagunça no próprio bolso, muito antes de ouvir falar em XML ou FHIR, né? É justamente pra atacar esse isolamento que o adjetivo compartilhado de Borst em 1997 e de Studer, Benjamins e Fensel em 1998 exige conhecimento validado por uma comunidade de especialistas, apoiado em ontologias de topo como BFO, DOLCE ou SUMO pra ninguém confundir doença biológica com código de tabela.

Só que a história prática da Web Semântica trouxe um paradoxo incômodo. Criar muitas ontologias especializadas independentes gera novos silos se faltar governança no alinhamento entre elas. Na primeira década do movimento Linked Open Data, a partir de 2006, as equipes saíram colando o predicado de igualdade sameAs da OWL em tudo pra conectar vocabulários diferentes. E o que aconteceu? Uma cascata de colapsos lógicos. Como essa igualdade é transitiva e simétrica, ligar dois conceitos só parecidos fundia entidades incompatíveis pela rede inteira.

Pra consertar esse estrago sem desistir da interoperabilidade, a comunidade biomédica lançou em 2022 o padrão SSSOM, um padrão simples pra compartilhar mapeamentos ontológicos coordenado por Nicolas Matentzoglu e colegas da OBO Foundry. Em vez de forçar identidade absoluta, o SSSOM usa graus graduados do vocabulário SKOS, dizendo se o casamento é exato, próximo ou mais amplo, exigindo justificativa explícita, grau de confiança estatística e proveniência auditável.

No hospital oftalmológico em produção, esse consenso compartilhado roda sobre uma TBox canônica única: SNOMED CT em OWL 2 EL pra achados e lateralidade, LOINC nos seis eixos pra exames, RxNorm pra colírios, TUSS pra procedimentos na Tabela 22 e OPME na Tabela 19, e HL7 FHIR ou openEHR na troca transacional.

Todas as unidades leem exatamente a mesma TBox, mas os fatos de cada ambulatório ficam separados em Named Graphs distintos, gravados no formato TriG, extensão do Turtle pra grafos nomeados padronizada pelo W3C em 25 de fevereiro de 2014\. Na prática, isso permite cumprir a LGPD sem ficar atucanado: revogação limpa de consentimento, quarentena física pra registros quebrados e rastreabilidade completa em PROV-O.

Na ponte com bancos relacionais antigos e arquivos JSON ou CSV de aparelhos de OCT e farmácia, a equipe segue calibrando a balança entre virtualização via R2RML no Ontop, deixando o dado na origem ao preço de junções pesadas, e materialização fora de pico via RML e RML-star com inferências pré-calculadas num grafo separado de inferências. Quando agentes de inteligência artificial consultam esse grafo via GraphRAG e MCP, servidores MCP somente leitura expõem apenas um cardápio fechado de ferramentas certificadas, como busca de termos, checagem de respondibilidade e consulta de proveniência, com validação rigorosa de esquema e controle de pontos de entrada, barrando injeção de comandos, deputado confuso e vazamento de dados de saúde.

Só que mesmo quando a formalização e o consenso estão bonitinhos no lugar, ainda sobra uma última armadilha escondida lá dentro do motor de consultas. Ela dispara no exato segundo em que uma variável vazia num filtro vira em silêncio uma mentira clínica.

Volta comigo pra cena do paciente transferido de outra clínica que entra no centro cirúrgico pra cirurgia de catarata enquanto o agente de inteligência artificial checa alergias a colírios midriáticos ou anestésicos locais. Em bancos relacionais comuns, zero linhas na tabela de alergias viram "sem alergia".

E isso não é papo teórico de sala de aula, capaz\! Auditorias hospitalares reais com verificadores baseados em Datalog já flagraram exatamente esse incidente: pacientes transferidos sem a importação prévia do histórico alérgico recebiam em silêncio o carimbo de "sem alergia" no lugar de "desconhecido", calando os alertas de segurança.

Do outro lado do corredor, porém, se uma guia TISS chegar ao faturamento sem código TUSS ou sem lateralidade, o software precisa barrar a guia na hora antes de mandar pro convênio. É esse cabo de guerra entre prudência clínica e bloqueio transacional que resume a briga entre Mundo Aberto e Mundo Fechado.

No Mundo Fechado formalizado por Raymond Reiter em 1978, o banco assume que conhece tudo sobre o seu universo: qualquer afirmação que ele não consegue provar vira falsa na hora pela Negação como Falha de Keith Clark, também de 1978, a mesma engrenagem do Prolog, do Datalog e do operador NOT EXISTS do SQL.

Além de ser não-monotônica, porque uma linha nova inserida depois derruba conclusões antigas, a Hipótese do Mundo Fechado ingênua quebra na matemática quando aparece uma disjunção. Pensa comigo: se o prontuário diz só que o paciente é alérgico ao anestésico A ou ao anestésico B, sem especificar qual dos dois, o motor não consegue provar alergia ao A sozinho e conclui que não tem alergia ao A. Faz o mesmo com o B e acaba contradizendo o próprio prontuário.

Pra segurar esse curto-circuito lógico sem abrir mão de raciocínio por omissão, a pesquisa em inteligência artificial criou três saídas clássicas entre os anos 80 e 90\. Em 1980, John McCarthy, o matemático que batizou o termo Inteligência Artificial na proposta de Dartmouth em 1955 e criou a linguagem Lisp no MIT em 1958, formulou a Circunscrição, usando lógica de segunda ordem pra assumir que um objeto é normal salvo prova contrária.

Em 1982, Jack Minker, pioneiro em bancos dedutivos na Universidade de Maryland, propôs a CWA Generalizada, onde um fato só vira falso se for falso em todos os modelos mínimos da teoria, salvando as disjunções. E entre 1994 e 1997, Oren Etzioni, Keith Golden e Daniel Weld, da Universidade de Washington, criaram a CWA Local, deixando você declarar completude apenas em fatias certas do domínio enquanto o resto continua aberto.

No lado oposto, o Mundo Aberto da OWL 2, defendido por Stefano Mazzocchi, engenheiro italiano criador do Apache Cocoon e pesquisador do projeto Simile no MIT nos debates fundadores da Web Semântica no começo dos anos 2000, parte de uma constatação simples: nenhum banco distribuído conhece o mundo inteiro. O ausente fica como desconhecido, preservando a monotonicidade.

Junto com a rejeição do nome único, porém, volta aquele efeito que a gente viu: se um erro ligar dois códigos de olho direito ao mesmo exame funcional sem declaração de diferença, o raciocinador deduz igualdade em silêncio em vez de avisar o erro; a contradição só aparece se existir axioma explícito de disjunção ou diferença.

Em produção no hospital, o Padrão de Fechamento Localizado bota OWL 2 sob mundo aberto e W3C SHACL ou ShEx sob mundo fechado pra trabalhar em turnos separados. Na porta de entrada, um grafo de formas SHACL em Turtle verifica contagem mínima um, contagem máxima um, tipo decimal e a lista fechada aceitando apenas OD ou OE, gerando um relatório de validação que manda dados defeituosos pra quarentena antes que encostem na ontologia.

Como provaram Oudshoorn, Ortiz e Šimkus em 2026, rodar validação SHACL junto com inferência OWL em tempo real puxa a complexidade combinada pra exponencial completa, segurando a complexidade de dados em tempo polinomial por reescrita sobre modelos universais mínimos. Por isso, na rotina hospitalar, o SHACL roda síncrono na entrada e o raciocínio OWL roda fora de pico, gravando as conclusões num grafo de inferências separado.

Mesmo assim, duas armadilhas discretas moram bem na costura entre mundo aberto e mundo fechado. A primeira tá dentro do avaliador de consultas SPARQL 1.1 e das regras SHACL-SPARQL. Quando uma variável vazia entra numa comparação numérica dentro de um filtro, a expressão gera um erro de tipo e o motor converte esse erro em silêncio pra falso, achatando o estado indeterminado em negação.

Sem checar explicitamente se a variável tá preenchida com a função BOUND dentro de blocos opcionais, pacientes sem exame registrado acabam classificados por engano como tendo pressão ocular normal. O filtro cala o erro e inventa um laudo.

A segunda armadilha é o fechamento condicional de predicados clínicos. O predicado de alergia nunca deve ser fechado pro hospital inteiro, mas apenas localmente pros pacientes cujo formulário de entrevista de admissão tenha confirmação explícita de conclusão, amarrando cada resposta negativa ao instante exato da consulta e à assinatura da rotina via PROV-O. Desse jeito, um prontuário incompleto jamais vira uma declaração biológica falsa.

Agora, antes de sair apontando o dedo pra hospitais, fornecedores de BI ou equipes de produto, vale fazer justiça aos incentivos reais de quem paga a conta todo mês. Por que quase todo hospital brasileiro ainda roda sobre tabelas SQL legadas e guias TISS, startups preferem grafos rápidos como o Neo4j e diretores de dados compram camadas semânticas em YAML?

Porque essas escolhas entregam retorno imediato no trimestre: pedem menos modelagem prévia, aproveitam engenheiros que já dominam SQL e JSON e resolvem o pagamento do convênio sem esperar um comitê médico debater BFO contra DOLCE. Manter uma pilha completa de OWL 2, SHACL, Named Graphs, SSSOM e PROV-O exige disciplina contínua, especialistas raros e uma governança chata que não aparece no gráfico de vendas do mês seguinte.

No final das contas, a gente volta praquela consulta de quinze minutos no ambulatório de glaucoma. Toda escolha de banco de dados carrega uma troca inevitável entre colocar o software no ar rápido hoje e pagar o preço da ambiguidade semântica amanhã.

Nenhum padrão do W3C apaga o erro humano nem multiplica o orçamento de tecnologia de um hospital, mas separar com clareza o que existe, o que é desconhecido e o que é obrigatório continua sendo a linha mínima entre um agente de inteligência artificial que ajuda o cirurgião e um sistema que decide no chute qual olho vai pra mesa.