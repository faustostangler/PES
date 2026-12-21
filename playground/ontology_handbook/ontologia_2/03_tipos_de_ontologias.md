# 03 — Tipos de Ontologias

Imagina a cena às nove e quinze da manhã num hospital oftalmológico comum. O ambulatório de glaucoma mede a pressão intraocular no olho direito de um paciente. Minutos depois, o tomógrafo de coerência óptica cospe um arquivo estruturado do olho esquerdo, a farmácia dá baixa num frasco de colírio por lote, o centro cirúrgico agenda uma facoemulsificação e o faturamento dispara uma guia TISS e TUSS pro plano de saúde. Tudo informatizado, caro e rodando em servidores novinhos.

Só que, na hora em que um agente de inteligência artificial ou um sistema de apoio à decisão tenta responder a uma pergunta bem básica, o castelo inteiro desaba em silêncio. Ele precisa cruzar se a pressão baixou depois da troca do colírio, conferir se houve dano no exame de imagem e auditar se a cirurgia foi cobrada no olho certo.

O problema é que a farmácia trata o colírio como item parado na prateleira, o tomógrafo enxerga o exame como um arquivo binário datado e o prontuário mistura doença, tecido e procedimento debaixo dos mesmos rótulos ambíguos.

Na prática, o buraco é bem mais embaixo, né? Mesmo quando o hospital gasta milhões adotando padrões consagrados como a SNOMED CT, que passa de 360 mil conceitos clínicos, a LOINC, com mais de 86 mil códigos de exames, e o HL7 FHIR, cada vocabulário carrega suposições invisíveis que brigam entre si. Conectar mais um módulo sem disciplina de categorias gera remendos manuais que quebram na primeira atualização de protocolo.

Então fica a pergunta que vai guiar a nossa conversa hoje: por que hospitais, bancos e sistemas de inteligência artificial continuam tropeçando na própria base de dados mesmo com tantos padrões internacionais prontos? E como dividir o conhecimento em quatro tipos de ontologias impede que um único erro lógico transforme um grafo inteiro numa fábrica de respostas inventadas?

Pra ser bem sincero, durante muito tempo muita gente achou que o problema dos sistemas de saúde era falta de padronização de tela ou preguiça de preencher formulário. Você entra no consultório, vê cinco abas abertas no monitor do médico e presume que tudo tá conversando nos bastidores. Capaz que tá\! Não conversa nada.

Quando cada setor cria o próprio dicionário local, acontece um fenômeno previsível que a gente pode chamar de entropia de tradução local. Quanto mais módulos você conecta ponto a ponto, mais rápido o significado dos dados vai se degradando.

Sem uma espinha dorsal que fique acima dos departamentos, o computador perde a capacidade de separar o que é um objeto físico que dura no tempo, como o globo ocular ou o frasco de colírio, do que é um processo que acontece ao longo de minutos ou semanas, como a cirurgia ou a consulta.

Ele também mistura isso com o que é uma qualidade mensurável, tipo a pressão em milímetros de mercúrio, e com o que é um documento de informação, como o laudo de campimetria ou a guia TUSS. Sem essa separação, a máquina soma maçãs com consultas e entrega um número redondinho sem nem piscar. É o tipo de erro silencioso que deixa qualquer gestor de cabelo em pé.

Mas como é que alguém pensou numa saída pra essa bagunça? Olha só, o remédio já é conhecido faz quase três décadas. Em 1998, durante a primeira conferência internacional Formal Ontology in Information Systems, realizada em Trento, na Itália, a mesma cidade alpina que sediou o Concílio de Trento em 1545 pra reorganizar a doutrina católica, o pesquisador italiano Nicola Guarino propôs uma divisão funcional em quatro degraus.

Guarino trabalhava no Laboratory for Applied Ontology e, antes de entrar na representação do conhecimento, tinha passado por processamento de linguagem natural e robótica. Essa experiência prática vacinou o pesquisador contra abstrações inúteis, tá? Ele separou as ontologias pelo grau de generalidade e pelo compromisso lógico em quatro camadas bem definidas: ontologias superiores, também chamadas de topo ou fundacionais, ontologias de domínio, ontologias de tarefa e ontologias de aplicação.

Essa divisão, ela não brotou do nada em 1998\. Ela descende direto do DARPA Knowledge Sharing Effort, um programa lançado nos Estados Unidos em 1991 por Robert Neches, Richard Fikes, Ramesh Patil e Thomas Gruber.

O momento histórico explica o dinheiro na mesa: com o fim da União Soviética, o financiamento militar americano redirecionou verbas de inteligência artificial simbólica pra infraestruturas compartilháveis de dados. Curiosidade de bastidor: esse mesmo Thomas Gruber, de Stanford, cofundaria em 2007 a startup que criou a assistente virtual Siri, vendida pra Apple em 2010\.

Foi justamente Gruber quem, em 1993, cravou a definição clássica de ontologia como uma especificação explícita de uma conceitualização. Quatro anos depois, em 1997, Willem Nico Borst refinou essa ideia na tese dele na Universidade de Twente, exigindo que a conceitualização fosse compartilhada e formal, fórmula consolidada em 1998 por Rudi Studer, Richard Benjamins e Dieter Fensel.

Se a gente puxar esse fio ainda mais longe, antes mesmo de existir silício, essa busca por categorias transversais já aparecia nas Categorias de Aristóteles, lá por volta de 350 antes de Cristo.

Poucos séculos depois, por volta de 270 depois de Cristo, Porfírio escreveu o tratado Isagoge como introdução a Aristóteles e desenhou a famosa Árvore de Porfírio, inaugurando a classificação dicotômica por gênero próximo e diferença específica. Guarda esse detalhe, porque essa árvore antiga inspirou direto a regra de herança única adotada quase dois milênios depois na biomedicina moderna, beleza?

Já na virada do século 20, em 1900 e 1901, Edmund Husserl publicou as Investigações Lógicas, separando a ontologia formal, que trata de relações gerais de parte e todo, dependência e identidade, das ontologias materiais ligadas a campos específicos.

Só que aí entra uma pergunta incômoda que a literatura técnica costuma pular. Se a solução existe desde 1998, por que os silos continuam de pé dentro dos hospitais? Pensa comigo nos incentivos financeiros. Fabricantes de prontuários eletrônicos proprietários ganham dinheiro justamente com a opacidade das próprias tabelas internas.

Quanto mais difícil migrar o histórico clínico, maior o aprisionamento do cliente, o famoso vendor lock-in, e mais contratos recorrentes de consultoria pingam no caixa a cada integração nova. É quase como se o fornecedor chegasse sorrindo e dissesse: seu banco de dados é super flexível, só precisa de mais duzentas horas de consultoria nossa pra conversar com a farmácia.

No Brasil, essa conta fica ainda mais salgada na saúde suplementar regulada pela Agência Nacional de Saúde Suplementar, a ANS, criada pela Lei número 9.961 no ano 2000\. Como o código administrativo de cobrança vive separado do registro clínico detalhado, nasce uma assimetria de informação que alimenta glosas técnicas e segura capital de giro nas operadoras durante meses de recurso administrativo.

Adotar uma ontologia superior aberta e auditável mexe direto nesse tabuleiro de poder: tira a autoridade sobre o significado dos dados do código fechado do fornecedor e entrega esse controle pro hospital num contrato lógico explícito.

A fronteira de atuação de uma ontologia superior é bem seca e objetiva. Ela oferece o núcleo de axiomas transversais, dizendo o que é entidade, processo, qualidade e papel, sem se meter em leis empíricas de uma ciência particular, como a dinâmica do humor aquoso no olho, nem em regras passageiras de software, como o prazo de validade de uma guia.

Retomando o que já vimos nos capítulos anteriores e preparando o terreno pra mecânica de TBox, RBox e ABox em lógica descritiva SROIQ com tipos de dados sob a W3C OWL 2, recomendação publicada em 2009 pelo consórcio fundado por Tim Berners-Lee em 1994 no MIT, o alvo imediato dessa primeira camada é estancar os silos ontológicos.

Estudos empíricos de Stefan Schulz e colaboradores em 2023, somados aos levantamentos de Shaker El-Sappagh e colegas em 2018, mostram o estrago de construir vocabulários clínicos de baixo pra cima. Eles acumulam o que James Pustejovsky e Pierrette Bouillon batizaram em 1995 de dot objects, palavras camaleônicas que mudam de categoria sem avisar ninguém. No prontuário, o termo glaucoma ou inflamação hora designa um processo patológico acontecendo agora, hora uma disposição biológica latente, hora uma lesão anatômica, hora o próprio registro escrito no papel.

A ontologia superior corta essa ambiguidade na raiz usando axiomas de disjunção e restrições de domínio e alcance nas propriedades. Sem essa barreira antes de fundir os grafos, surgem classes insatisfatíveis e dispara um pesadelo lógico conhecido como ex falso quodlibet. Na prática, basta uma única contradição silenciosa na base pro raciocinador conseguir provar qualquer absurdo. Uma contradição contamina tudo.

Só que você deve estar pensando aí: tá, professor, bota essa lógica toda pra rodar no hospital amanhã de manhã e pronto, né? Então, não é bem assim não. Colocar esse rigor matemático pra girar num hospital de verdade esbarra num muro computacional brutal: quanto mais inteligente você tenta deixar a ontologia, mais rápido o servidor congela.

Lá em 1985, Hector Levesque e Ronald Brachman formularam uma lei de ferro da representação do conhecimento que ninguém conseguiu driblar até hoje. Existe um trade-off direto entre poder expressivo e tratabilidade computacional. Quanto mais construtores lógicos pesados você libera na TBox, tipo negação plena, disjunção arbitrária e restrições numéricas qualificadas, mais depressa o cálculo salta de tempo polinomial pra tempo exponencial ou indecidibilidade pura. É a física da computação cobrando pedágio.

Pra fazer o hospital rodar sem congelamentos de tela, a engenharia divide o trabalho entre perfis distintos da especificação W3C OWL 2\. No estrato terminológico, a TBox clínica apoiada na ontologia superior escolhe o perfil OWL 2 EL, baseado na lógica EL mais mais, cuja tratabilidade polinomial foi provada por Franz Baader, Sebastian Brandt e Carsten Lutz em 2005\.

Ao proibir disjunções arbitrárias e quantificação universal irrestrita, esse perfil permite que raciocinadores orientados a consequências, como o ELK ou o Snorocket, sigam uma sequência mecânica direta: normalizam os axiomas em formas simples e aplicam regras de completamento sobre conjuntos de superclasses até atingir um ponto fixo, sem jamais precisar montar árvores gigantes de modelos de indivíduos.

Vamos converter isso pra escala humana, pra você ter uma ideia do tamanho da diferença. A terminologia clínica SNOMED CT reúne mais de 360 mil conceitos ativos, quase três vezes o vocabulário inteiro de um dicionário grande da língua portuguesa.

Com o perfil OWL 2 EL e o motor ELK, o servidor classifica toda essa massa em poucos segundos. Se a equipe tentar jogar a mesma base num raciocinador tableau completo de OWL 2 DL, como o HermiT ou o Pellet, a ramificação exponencial estoura a memória RAM antes de terminar o café.

Acontece que o hospital também precisa cruzar esse grafo com tabelas SQL antigas de faturamento TISS e TUSS e de agenda cirúrgica, sem sair copiando dados sensíveis de pacientes pra dez bancos diferentes. No Brasil, duplicar prontuários à toa abre flanco direto contra a Lei Geral de Proteção de Dados, a LGPD, Lei número 13.709 de 2018, inspirada no regulamento europeu GDPR.

A saída técnica aqui é a virtualização via Acesso a Dados Baseado em Ontologias, o OBDA, sob o perfil OWL 2 QL, apoiado na família DL-Lite formalizada por Diego Calvanese e colaboradores em 2007, com complexidade de dados na classe AC zero.

Nesse modelo, um motor como o Ontop dispensa mágica e trabalha em três passos encadeados. Primeiro, ele recebe uma consulta SPARQL escrita com os termos limpos da ontologia superior e de domínio. Segundo, expande a consulta usando os axiomas da TBox por meio de uma técnica chamada reescrita de testemunhas em árvore. Terceiro, traduz tudo em comandos SQL otimizados usando mapeamentos declarativos R2RML, recomendação do W3C de 2012 que organiza mapas de triplas, tabelas lógicas, sujeitos e predicados.

Já os arquivos semiestruturados em JSON, XML e CSV vindos dos tomógrafos de OCT e das mensagens HL7 FHIR passam por mapeamentos RML, que varrem essas estruturas com iteradores JSONPath ou XPath. Essa virtualização poupa trabalho pesado de carga de dados e reduz a superfície de exposição da LGPD, certo? Mas cobra o preço na outra ponta: consultas analíticas muito profundas viram cadeias enormes de junções em SQL que derrubam a vazão transacional do banco.

Como se não bastasse, surge um segundo choque bem no coração da OWL. A OWL nasceu sob a Suposição de Mundo Aberto e sem a Suposição de Nome Único. Pra um auditor hospitalar, isso beira o surreal.

Sob Mundo Aberto, se o agendamento de uma cirurgia de catarata chegar sem dizer se o procedimento é no olho direito ou no olho esquerdo, o raciocinador OWL não acusa erro nenhum. Ele meio que dá de ombros e conclui: bom, ainda não descobri qual é o olho, quem sabe alguém me conta depois.

Pior que isso: sem Suposição de Nome Único, se dois cadastros diferentes de pacientes caírem numa propriedade funcional, o motor pode fundir os dois registros silenciosamente dizendo que são a mesma pessoa, em vez de tocar o alarme. Imagina o estrago se o sistema juntar o prontuário do Seu Zé da Esquina com o da Dona Maria só porque um identificador bateu errado.

A solução pragmática em produção chama-se padrão de fechamento localizado. A TBox ancorada na ontologia superior roda inferência offline e grava as triplas deduzidas num grafo nomeado separado. Enquanto isso, a ABox passa por uma catraca determinística sob Suposição de Mundo Fechado construída em SHACL, a linguagem de restrições de forma recomendada pelo W3C em 2017, bem na porta de entrada.

Na prática, a separação fica cristalina: a gente declara que continuantes e ocorrentes são estritamente disjuntos, coloca o globo ocular como continuante e a tonometria como ocorrente, e na porta de entrada uma forma fechada SHACL exige que toda tonometria tenha exatamente uma lateralidade válida, olho direito ou olho esquerdo. Chegou registro manco sem olho definido? Vai direto pra quarentena antes de sujar o grafo principal. E pra impedir fusões silenciosas, instâncias distintas de pacientes e lateralidades recebem declarações explícitas de diferença.

Vale comparar essa engrenagem RDF com os bancos de grafos de propriedades rotuladas consultados em Cypher, como o Neo4j. Esses bancos brilham em travessias locais ultrarrápidas graças à adjacência livre de índice e aceitam atributos direto nas arestas, mas não trazem identificadores globais persistentes, inferência taxonômica padronizada nem um validador declarativo nativo equivalente ao SHACL.

No mundo RDF, a velha dor de cabeça da reificação clássica, que exigia cinco triplas pra anotar um único metadado numa afirmação, foi resolvida pelo RDF 1.2 e pelo RDF-star: seus termos de tripla penduram proveniência PROV-O, recomendação do W3C de 2013, direto na aresta sem multiplicar nós artificiais.

Quando esse grafo limpo alimenta agentes de inteligência artificial por meio de GraphRAG e servidores MCP, o Model Context Protocol lançado pela Anthropic em 2024 pra ligar modelos de linguagem a fontes externas, o ganho aparece nas medições.

Avaliações como o benchmark auto-ontology-eval da NVIDIA documentam quedas bruscas nas alucinações típicas de consultas que traduzem texto em SQL sobre colunas relacionais opacas. Pra fechar brechas de segurança em cadeias multiagente, partições sensíveis ficam isoladas em grafos nomeados com controle separado entre a permissão de entrada no nó inicial e a permissão de leitura no nó alcançado.

Antes de sair vendendo ontologia superior como bala de prata, vamos testar três hipóteses concorrentes usando o método sistematizado em 1999 por Richards Heuer Júnior, analista veterano da CIA, no livro Psychology of Intelligence Analysis. Primeira hipótese: toda instituição de saúde deveria adotar uma ontologia superior realista logo no primeiro dia. Falsa na prática. Clínicas pequenas de especialidade única, sem troca de dados com terceiros, gastam tanta energia discutindo axiomas filosóficos que caem em paralisia de modelagem.

Segunda hipótese: minimalismo absoluto, zero ontologia superior, resolvendo tudo em esquemas locais leves. Essa falha assim que o hospital integra clínica, imagem, farmácia, faturamento e pesquisa ou passa por fusões, quando a entropia de tradução local explode. Terceira hipótese, a única que aguenta o tranco dos fatos: a ontologia superior entrega retorno líquido positivo depois que o hospital domina suas questões de competência e enfrenta interoperabilidade multissetorial ou entre instituições. Ela funciona como um seguro contra a deriva semântica.

Só que, se você decide contratar esse seguro, logo descobre uma peleia curiosa: o mercado de ontologias superiores parece um congresso de filosofia com quatro escolas brigando pela mesma cadeira. Qual delas aguenta o batente de um hospital real?

Vamos pegar um caso concreto lá no ambulatório de estrabismo e retina do nosso hospital oftalmológico. O médico digita no prontuário: descolamento regmatogênico de retina em olho direito. Pro cirurgião vítreo-retiniano, essa frase aponta pra uma ruptura física no tecido ocular. Pro setor de agendamento, significa um pedido de vitrectomia posterior com reserva de sala.

Pra pesquisa clínica, essa mesma frase descreve um processo patológico que evolui ao longo de semanas. E pro faturamento TISS e TUSS, é uma linha codificada numa guia eletrônica. Se o modelo de dados classificar esse registro ao mesmo tempo como estrutura anatômica e como evento no tempo, contas bem triviais quebram.

Somar o tempo gasto nas salas do centro cirúrgico ou contar quantos órgãos foram afetados numa coorte devolve números absurdos sem levantar um único erro de sintaxe. É exatamente aí que as duas grandes escolas de ontologias superiores, BFO e DOLCE, escolhem caminhos opostos.

A Basic Formal Ontology, a BFO, entra em campo com uma postura de realismo científico de cima pra baixo. Ela nasceu em 2002 na Universidade de Buffalo, cidade às margens do lago Erie que ficou marcada em 1901 pela Exposição Pan-Americana onde o presidente William McKinley foi assassinado, e foi formalizada em livro em 2015 por Robert Arp, Barry Smith e Andrew Spear. Tanto é que em 2021 a BFO virou norma internacional sob o código ISO IEC 21838 parte 2\.

Antes de liderar a ontologia biomédica, Barry Smith, filósofo britânico formado em Oxford, era um dos principais estudiosos da filosofia austríaca de Franz Brentano e Edmund Husserl.

A linhagem intelectual da BFO recua direto a Roman Ingarden, discípulo polonês de Husserl que em 1947 publicou A Controvérsia sobre a Existência do Mundo separando objetos persistentes de eventos, e ao Institute for Formal Ontology and Medical Information Science, criado em 2002 em Leipzig com verba da Fundação Alexander von Humboldt antes de migrar pra Saarbrücken e fechar alianças nos Estados Unidos.

O tamanho da BFO surpreende quem espera um calhamaço gigante. Seu núcleo taxonômico tem apenas 36 classes, chegando a 122 classes e propriedades na especificação BFO 2020\. Pra você ter uma ideia, você consegue imprimir a espinha dorsal inteira da BFO numa única folha A4 e colar na parede do laboratório.

Essa enxutez é proposital, tá? Na BFO, os termos designam universais reais instanciados por particulares concretos no mundo físico, cortando a chamada confusão entre uso e menção, que mistura a ideia na cabeça do médico, o código no banco e a lesão real no corpo do paciente.

Lembram daquela Árvore de Porfírio lá de 270 depois de Cristo? Pois é, a BFO herda exatamente aquela disciplina de herança única estrita, onde cada universal tem no máximo um pai imediato, e crava uma parede intransponível no topo: a interseção entre continuante e ocorrente é vazia, ou seja, nada pode ser as duas coisas ao mesmo tempo.

Vamos traduzir esses dois nomes bonitos pro português de todo dia. Continuantes são entidades tridimensionais que existem inteiras em cada instante, sem partes temporais, mantendo identidade mesmo quando mudam, como o globo ocular, a córnea, o frasco de latanoprosta ou a qualidade da pressão intraocular.

Eles se dividem em continuantes independentes, que englobam entidades materiais e também entidades imateriais como cavidades anatômicas e fronteiras espaciais, continuantes especificamente dependentes, que cobrem qualidades, disposições e papéis que precisam de um portador concreto pra existir, e continuantes genericamente dependentes, que cobrem padrões copiáveis como laudos e arquivos DICOM de tomografia ocular.

Já os ocorrentes são entidades quadridimensionais que se desenrolam no tempo por meio de fases temporais inseparáveis do todo, como uma trabeculectomia, uma campimetria ou a cicatrização pós-cirúrgica. O limite é seco: entidades fictícias, meros construtos linguísticos sem referente físico e regras administrativas arbitrárias ficam do lado de fora da BFO.

Mas por que a BFO dominou a biomedicina? Olha pro dinheiro e pro efeito de rede. Desde 2007, ela sustenta o consórcio OBO Foundry, que unifica mais de duzentas ontologias biomédicas abertas com revisão por pares, além da Ontology for General Medical Science e da Information Artifact Ontology.

Nos Estados Unidos, recebeu apoio dos Institutos Nacionais de Saúde e acabou adotada pelo Departamento de Defesa e pela Comunidade de Inteligência por meio das Common Core Ontologies, criadas pela empresa CUBRC em Buffalo e oficializadas como referência em 2024\. Quem escolhe BFO ganha interoperabilidade barata com centenas de ontologias científicas públicas, pagando em troca uma rigidez filosófica que nem sempre aceita zonas cinzentas de negócio.

Na rotina biomédica do hospital, a BFO amarra a SNOMED CT e o padrão de proveniência PROV-O.

Como a hierarquia de achados clínicos da SNOMED CT cresceu de baixo pra cima acumulando mais de 100 mil classes com herança múltipla e grupos de papéis que misturam disposições contínuas e processos, os trabalhos de Stefan Schulz em 2023 e de Shaker El-Sappagh em 2018 resolvem a tensão reinterpretando achados clínicos como ocorrentes clínicos e mapeando cada grupo de papel pra relação reflexiva e transitiva de parte ocorrente, mantendo tudo tratável em OWL 2 EL no motor ELK.

Do mesmo modo, o alinhamento entre PROV-O e BFO publicado por Tim Prudhomme e colaboradores em 2025 equivale uma atividade de proveniência a um processo da BFO e subordina as relações de geração e associação às relações de participação física, vetando a liberdade informal do PROV-O de deixar um agente virar atividade ao mesmo tempo.

No banco do hospital, o registro fica limpo e auditável: o olho direito do paciente 104 entra como entidade material que participa da tonometria número um, a tonometria entra como processo associado ao doutor Silva, e o laudo de pressão entra como artefato de informação gerado por essa tonometria, levando o código LOINC 56844 traço 4, o valor numérico 24 e a unidade de milímetros de mercúrio. Rastreabilidade ponta a ponta pra agentes MCP e GraphRAG.

Só que a vida hospitalar tem cantos onde o realismo duro da BFO range os dentes, sabe? Imagina uma pressão intraocular de 23 milímetros de mercúrio sem dano visível no nervo óptico. Sob o protocolo do ambulatório de glaucoma, esse número configura uma situação de risco monitorável.

Na guia TISS e TUSS do plano de saúde, entra sob outro critério contratual de elegibilidade. Na vigilância epidemiológica, se cinco pacientes apresentarem o mesmo pico depois de passar pela sala 02, vira sinal de alerta sanitário. Tentar espremer essas três leituras institucionais numa única verdade física gera atrito diário entre médicos, gestores e auditores.

É nesse território que entra a segunda escola: a Descriptive Ontology for Linguistic and Cognitive Engineering, a DOLCE.

Concebida em 2002 dentro do projeto europeu WonderWeb, financiado pelo Quinto Programa-Quadro da União Europeia enquanto o W3C finalizava a primeira versão da OWL, publicada em 2004, a DOLCE nasceu no Laboratory for Applied Ontology em Trento pelas mãos de Stefano Borgo, Claudio Masolo, Nicola Guarino, Aldo Gangemi, que viria a presidir a Semantic Web Science Association e se tornar o grande nome dos padrões de design ontológico, e Alessandro Oltramari.

Inspirada na filosofia descritiva de Peter Frederick Strawson no livro Individuals, de 1959, a DOLCE recusa o papel de juiz da realidade física independente do observador. Ela formaliza as categorias cognitivas e linguísticas que seres humanos usam pra dar sentido ao mundo. Sua versão enxuta pra Web Semântica em OWL, chamada DOLCE com DnS Ultralite, ou DUL, mantém a divisão entre endurantes, parecidos com continuantes, e perdurantes, parecidos com ocorrentes, somando uma camada rica pra qualidades, regiões abstratas de valor e objetos sociais.

O segredo de engenharia da DOLCE em ambientes cheios de normas e contratos é o padrão Descriptions and Situations, o DnS, criado por Aldo Gangemi e Peter Mika em 2003\. Mika, cientista da computação húngaro, lideraria anos depois pesquisas de Web Semântica no Yahoo Research e no eBay. O DnS separa uma descrição normativa, como um protocolo de glaucoma ou um plano cirúrgico de catarata, da situação fática que a cumpre, articulando eventos, ações, intervalos de tempo e lugares com papéis contextuais.

Três relações tipadas fecham esse circuito: a descrição define conceitos e parâmetros, esses conceitos classificam entidades concretas observadas, e a situação satisfaz a descrição. Resultado prático: a mesma pressão de 23 milímetros de mercúrio participa de duas situações paralelas, uma clínica e outra atuarial, sem gerar nenhuma contradição na ABox.

Quando combinada em produção com ontologias de sensores como SOSA e SSN, recomendação conjunta do W3C e do OGC de 2017, ou com o Event-Model-F, a DUL absorve múltiplas interpretações com facilidade. Em contrapartida, essa liberdade cobra o preço.

Como a DOLCE aceita conceitualizações paralelas, duas equipes que estendam a DUL sem conversar acabam gerando grafos sintaticamente perfeitos, mas incompatíveis entre si, fenômeno que podemos chamar de deriva interpretativa autorizada. Por isso, jamais se alinha DUL com BFO ou SUMO por equivalência direta de classes; usam-se visões de ponte com mudança de compromisso ontológico, mantendo a carga filosófica pesada longe do raciocínio em tempo real.

E quando o hospital precisa sair do consultório e conectar o grafo à cadeia de suprimentos, aos contratos de lentes intraoculares e à manutenção predial? Aí a BFO fica estreita, a DOLCE fica genérica demais e entra em cena uma enciclopédia lógica pesada que costuma derrubar servidores desavisados.

Sai da sala de exames e desce comigo pro almoxarifado. O hospital precisa saber se o atraso de um lote de lentes intraoculares dobráveis, classificadas como órteses, próteses e materiais especiais na Tabela 19 da TUSS, compromete a grade da sala 03 na terça-feira, calculando ao mesmo tempo multas contratuais do fornecedor e normas sanitárias de esterilização. Ontologias focadas só em biologia e clínica não têm vocabulário pra cláusulas comerciais, transporte rodoviário ou engenharia elétrica do centro cirúrgico.

Pra cobrir esse mundo amplo nasceu em 2001 a Suggested Upper Merged Ontology, a SUMO, sob o guarda-chuva do grupo IEEE Standard Upper Ontology, do Instituto de Engenheiros Eletricistas e Eletrônicos, fundado em 1963 na fusão do AIEE com o IRE. Seus principais autores, Ian Niles e Adam Pease, ligado à Teknowledge Corporation e fundador da Articulate Software, mantenedor da SUMO e do provador de teoremas Sigma KEE por mais de duas décadas, seguiram um caminho pragmático e combinatório.

Em vez de partir de um único tratado filosófico, eles costuraram vocabulários públicos que já existiam: o núcleo da ontologia superior de Sowa, trechos do cálculo temporal de Allen, o léxico WordNet, criado em Princeton em 1985 pelo psicólogo cognitivo George Miller, e partes de alto nível do projeto Cyc.

Pra quem não conhece essa história, o projeto Cyc foi iniciado por Douglas Lenat em 1984 em Austin, no Texas, e consumiu décadas codificando manualmente regras de senso comum em lógica de ordem superior. Ele serviu ao mesmo tempo de inspiração e de alerta econômico pra toda a área sobre o custo exponencial de tentar formalizar todo o conhecimento humano numa base única monolítica.

Compara as escalas comigo pra sentir a diferença de peso. A BFO tem 36 classes no núcleo. A SUMO, escrita originalmente em lógica de primeira ordem na linguagem SUO-KIF, ultrapassa 20 mil termos quando somada às suas ontologias intermediárias como a MILO, carregando dezenas de milhares de axiomas densos.

Bah, é a diferença entre carregar um canivete suíço no bolso e tentar estacionar um caminhão de mudança dentro do ambulatório. Projetos como a SmartWeb Integrated Ontology, analisada por Daniel Oberle e colaboradores em 2006, mostraram que dá pra articular um núcleo descritivo como a DOLCE com módulos enciclopédicos, desde que com rédea curta.

O erro clássico de iniciante em produção é tentar importar a SUMO inteira pra dentro de um motor OWL 2 DL. Como a SUMO usa lógica de primeira ordem, com predicados de mais de dois argumentos, quantificação sobre funções e axiomas temporais pesados, ela extrapola os limites decidíveis da OWL 2\.

Mesmo traduções aproximadas arrastam raciocinadores tableau como HermiT e Pellet pra lentidão extrema ou explodem em inconsistência imediata se fundidas sem filtro com a BFO. Estudos de certificação de hubs ontológicos comprovam: juntar duas ontologias superiores incompatíveis torna o núcleo lógico inconsistente antes mesmo de carregar o primeiro paciente na ABox.

A saída madura é manter os axiomas da SUMO fora do raciocinador clínico. O hospital referencia a SUMO por pontes fundacionais explícitas, módulos de localidade sintática ou projeções controladas via consultas SPARQL CONSTRUCT e SSSOM, o padrão comunitário firmado a partir de 2021 pra troca auditável de mapeamentos ontológicos. Assim, a lente intraocular mantém sua tipagem clínica impecável em BFO e SNOMED CT no prontuário, enquanto projeta correspondências limpas pras categorias comerciais da SUMO no sistema administrativo. Zero contaminação no pronto-socorro.

Só que antes de discutir metafísica, processos clínicos ou contratos de lentes, existe uma pergunta bem mais pé no chão que derruba projetos inteiros de dados: quem criou esse arquivo OWL, em que data ele foi revisado, qual licença vale pra dados anonimizados e onde tá a versão anterior? Sem essa etiqueta básica na capa, até o grafo mais sofisticado vira uma caixa-preta inútil pra curadores e scripts automatizados.

Quem resolve essa quarta frente transversal de catalogação é o Dublin Core, mantido pela Dublin Core Metadata Initiative e padronizado pela norma ISO 15836 nas edições de 2003, 2009 e 2017\. A origem dele tem cheiro de pragmatismo puro. Em março de 1995, um workshop organizado pela cooperativa bibliotecária OCLC, fundada em 1967, e pelo NCSA, berço do navegador Mosaic, reuniu apenas 52 participantes em Dublin, Ohio, cidade batizada em 1810 em homenagem à capital irlandesa por sugestão do agrimensor John Shields.

Sob coordenação de Stuart Weibel, pesquisador sênior do OCLC, aqueles 52 bibliotecários, arquivistas e pioneiros da Web definiram 15 elementos mínimos, firmando a regra prática de que todos seriam opcionais e repetíveis justamente pra vencer a preguiça e a resistência inicial à catalogação na internet nascente.

Entre as ontologias superiores, o Dublin Core ocupa o polo de compromisso ontológico mínimo. Ele foca no recurso com propriedades diretas como título, criador, colaborador, data de criação, data de modificação, licença, descrição, fonte e citação bibliográfica. Em vez de impor grafos causais densos como o PROV-O ou o modelo museológico CIDOC CRM, da norma ISO 21127, o Dublin Core aposta na simplicidade pra ser adotado em massa.

E quando a auditoria científica exige rastreabilidade causal completa, entra a ponte do W3C chamada PROV-DC, formalizada por Daniel Garijo e Kai Eckert em 2013, ligando cada atributo do Dublin Core à tríade entidade, atividade e agente do PROV-O.

No hospital oftalmológico, o Dublin Core trabalha em duas frentes. Primeiro, documenta o cabeçalho da ontologia e os termos da TBox junto com o identificador de versão, a versão anterior, rótulos já nascendo bilíngues em português do Brasil e inglês, e comentários explicativos. Isso permite que ferramentas como WIDOCO e WebVOWL gerem documentação HTML navegável e que o servidor faça negociação de conteúdo HTTP via redirecionamento 303, entregando página legível pra humanos e código Turtle puro pra máquinas.

Segundo, casa-se com o DCAT, o Vocabulário de Catálogo de Dados recomendado pelo W3C em 2014 e revisto em 2020 e 2024, e com PROV-O em modelos como o MEDS-OWL pra rastrear lotes de carga de dados e cumprir os princípios FAIR, sigla em inglês pra encontrável, acessível, interoperável e reutilizável, formulados por Mark Wilkinson e colegas em 2016 na revista Scientific Data.

Claro que o Dublin Core não faz milagre sozinho, beleza? Sem axiomas de disjunção, semântica temporal ou relações de parte e todo, ele não pega inconsistências clínicas nem valida campos obrigatórios sem ajuda do SHACL. Numa estrutura madura, as quatro ontologias superiores dividem o terreno sem pisar no pé uma da outra: BFO ou DOLCE seguram o núcleo causal e situacional da clínica, SUMO conversa com a logística por pontes auditadas e Dublin Core garante catálogo, licença e citabilidade FAIR sobre o grafo inteiro.

Só que mesmo com essa fundação impecável no lugar, tenta fazer uma pergunta clínica de verdade pro sistema amanhã de manhã. Você vai descobrir bem rápido que a ontologia superior conhece o que é processo e o que é qualidade, mas não faz a menor ideia do que seja um glaucoma de ângulo aberto.

Imagina que a diretoria médica peça um relatório aparentemente simples na segunda-feira de manhã: listar todos os pacientes com glaucoma primário de ângulo aberto cuja pressão intraocular continuou acima do alvo depois de 30 dias de terapia tópica máxima no olho direito. A ontologia superior já tá lá, separando bonitinho continuantes de ocorrentes. Mesmo assim, a consulta fracassa.

O motivo é bem prosaico. As tabelas SQL da farmácia guardam nomes comerciais abreviados de colírios, o tomógrafo de OCT e o campímetro cospem arquivos JSON com etiquetas proprietárias de cada fabricante, o prontuário eletrônico mistura PIO, tonometria de aplanação e pressão ocular em texto livre, e o módulo TISS e TUSS separa o código cirúrgico da anatomia do olho.

A ontologia superior é abstrata demais pra saber que PIO e pressão ocular apontam pra mesma grandeza, ou pra impedir que um exame no olho esquerdo seja cruzado com uma cirurgia no olho direito.

Na divisão de quatro estratos proposta por Nicola Guarino em 1998, esse vão é preenchido pela ontologia de domínio. Ela mora abaixo das ontologias superiores, que são universais, e acima das ontologias de tarefa, que cuidam de processos abstratos como triagem e diagnóstico, e das ontologias de aplicação, amarradas a um software específico.

A fronteira dela é nítida: a ontologia de domínio formaliza a oftalmologia como campo científico e clínico reutilizável em qualquer hospital do mundo, sem se importar com a cor do botão na tela ou com o banco de dados do fornecedor.

Voltando à definição de Thomas Gruber de 1993, refinada por Willem Nico Borst em 1997 e consolidada por Rudi Studer e colegas em 1998, tem um detalhe fino demonstrado por Nicola Guarino e Pierdaniele Giaretta em 1995 que separa engenheiros experientes de amadores. Uma ontologia de domínio, ela é uma rede conceitual intensional, formada por predicados lógicos governados por axiomas que restringem o significado válido de cada termo, e nunca um simples retrato fotográfico das linhas que hoje existem numa tabela SQL.

Na pilha do W3C, ela especializa as categorias de topo em classes, propriedades de objeto, propriedades de dados e axiomas na TBox e na RBox, escolhendo com cuidado qual perfil da OWL 2 atende cada módulo. Usa OWL 2 EL, da lógica EL mais mais, pra classificar centenas de milhares de termos em tempo polinomial.

Usa OWL 2 QL, da família DL-Lite, pra reescrever consultas sobre bancos SQL legados. Usa OWL 2 RL pra materializar inferências por encadeamento direto de regras. E guarda a OWL 2 DL, em lógica SROIQ com tipos de dados, apenas pra núcleos normativos densos e pequenos.

Essa camada também herda a briga filosófica lá de cima, com efeitos bem concretos na segurança do paciente. Quem ancora o domínio na BFO precisa manter herança única estrita e disjunção rígida entre continuantes e ocorrentes, bloqueando a confusão entre uso e menção. Quem ancora na DOLCE com DnS Ultralite ganha flexibilidade pra sustentar leituras clínicas e administrativas paralelas sobre o mesmo episódio.

Seja qual for a escola, misturar as duas por equivalência direta de classes é atalho garantido pro colapso lógico do ex falso quodlibet. E, como a OWL segue em Mundo Aberto e sem Nome Único, a ontologia de domínio também precisa da catraca em Mundo Fechado em SHACL na entrada pra barrar cirurgias sem lateralidade e evitar fusões silenciosas de pacientes.

Olha só como essa engrenagem ganha forma real na produção do hospital oftalmológico. Na TBox clínica, a gente crava que olho direito e olho esquerdo são disjuntos, declara que a propriedade de lateralidade é funcional e define formalmente o glaucoma primário de ângulo aberto como uma neuropatia óptica glaucomatosa que possui o estado de ângulo aberto. Já na RBox, uma cadeia de propriedades propaga sozinha a lateralidade de um exame de OCT ou campimetria pro achado diagnóstico correspondente, coisa que vamos destrinchar no próximo capítulo.

Pra alimentar a ABox sem derrubar o pronto-socorro, a engenharia escolhe entre dois trilhos. Um trilho é a virtualização via OBDA, com o Ontop traduzindo SPARQL em SQL sobre R2RML em tempo real, preservando a residência de dados sob a LGPD ao custo de junções pesadas. O outro trilho é a materialização em lote via RML pra laudos JSON e XML, rodando inferência offline numa triplestore como GraphDB ou Apache Jena dentro de um grafo nomeado dedicado.

Na porta de ingestão, uma forma SHACL barra qualquer aferição de pressão sem olho definido ou sem a unidade UCUM de milímetros de mercúrio. E pra anotar que o método usado foi a tonometria de Goldmann sem explodir o banco em quatro triplas artificiais, entra o RDF-star pendurando o método direto sobre a própria declaração do valor 24\.

Quando o hospital precisa de travessias analíticas ultrarrápidas em memória com complexidade proporcional ao número de conexões do nó via Cypher no Neo4j, conectores como o Neosemantics, configurados pra não converter tipos de classe diretamente em rótulos soltos, preservam o vínculo dos nós às classes de domínio. E quando agentes de inteligência artificial chegam via MCP e GraphRAG, eles recebem ferramentas tipadas somente-leitura, validação estrita na borda da API, separação entre permissão de entrada e leitura e trilha imutável em PROV-O.

Só que montar a casa pra ontologia de domínio logo revela uma verdade dura, né? Nenhum vocabulário médico sozinho dá conta de tudo. Tentar usar código de cobrança pra raciocínio clínico ou ontologia genética pra controle de estoque gera perda de detalhe e falhas silenciosas. Na prática, a saúde moderna depende de um consórcio especializado de gigantes que dividem o trabalho.

Se você abrir o prontuário de um paciente de glaucoma, vai encontrar três perguntas diferentes acontecendo ao mesmo tempo: qual é o diagnóstico e o procedimento, qual exame foi medido e com qual equipamento, e qual remédio exato foi pingado no olho.

Tentar responder às três com um único código administrativo da CID-10, cheio de gavetas residuais do tipo outros transtornos oculares, é receita certa pra cegar qualquer sistema de apoio à decisão. É por isso que a informática médica dividiu o território entre três padrões complementares: SNOMED CT, LOINC e RxNorm.

Vamos começar pelo peso-pesado clínico: a SNOMED CT, nomenclatura sistematizada de termos clínicos de medicina mantida pela SNOMED International, nascida como IHTSDO. Ela não apareceu pronta da noite pro dia, não. Carrega quase sessenta anos de costura institucional. Em 1965, o Colégio Americano de Patologistas publicou a nomenclatura SNOP, que virou SNOMED em 1974 e SNOMED RT em 2000\.

Do outro lado do Atlântico, em 1982, o clínico geral britânico James Read criou em Loughborough os Read Codes pra informatizar consultórios de atenção primária. Em 1990, o governo britânico, por meio do NHS, comprou o sistema do médico, transformando uma taxonomia individual na espinha dorsal da saúde pública britânica e lapidando tudo até a versão CTV3. Em 2002, americanos e britânicos fundiram a SNOMED RT com a CTV3 pra criar a SNOMED CT.

Cinco anos depois, em 2007, nove países fundaram a IHTSDO em Copenhague e compraram os direitos globais do colégio americano por cerca de 8,5 milhões de dólares, uma pechincha se comparada ao custo anual de erros de prontuário num único sistema nacional de saúde. Nos Estados Unidos, a adoção decolou em 2009 com o HITECH Act e o programa Meaningful Use, que exigiram SNOMED CT nos prontuários certificados.

Aqui vale olhar pro bolso e pra geopolítica dos dados. A SNOMED International sustenta sua curadoria cobrando anuidades de países-membros. No Brasil, longos períodos sem adesão nacional permanente ao consórcio levaram hospitais privados, grupos de pesquisa e o próprio Ministério da Saúde a alternar licenças de afiliados, mapeamentos parciais pra CID-10 e vocabulários locais. Esse histórico criou um fosso entre centros de ponta e a rede pública periférica, elevando muito o peso estratégico da interoperabilidade via HL7 FHIR na Rede Nacional de Dados em Saúde, a RNDS.

Em números, a SNOMED CT reúne entre 350 mil e 360 mil conceitos ativos espalhados por 19 hierarquias em formato poli-hierárquico Release Format 2\.

Seu desenho segue os doze Desiderata formulados entre 1998 e 2001 por James Cimino, informático médico da Universidade Columbia e depois diretor de desenvolvimento na Biblioteca Nacional de Medicina e nos Institutos Nacionais de Saúde, que baniu categorias vagas do tipo não classificado em outro lugar e adotou identificadores numéricos de 64 bits, de 6 a 18 dígitos, sem significado embutido no número. Formalmente, sua gramática de pós-coordenação roda em OWL 2 EL, justamente pra que ELK e Snorocket classifiquem tudo em segundos.

Em produção no hospital oftalmológico, uma facoemulsificação se liga ao sítio direto na estrutura do cristalino por meio de uma restrição existencial, enquanto a lateralidade direita e a tonometria encaixam direto em recursos FHIR de condição e procedimento ou em arquétipos openEHR da norma ISO 13606 parte 2\.

Servidores terminológicos como o Ontoserver expõem a operação de subsunção e filtros dinâmicos em Expression Constraint Language, a ECL, pra puxar todas as neuropatias ópticas via API. Dois tropeços costumam derrubar equipes novatas aqui: jogar a SNOMED CT inteira em raciocinadores tableau como HermiT ou Pellet em tempo de consulta, gerando congelamentos imediatos, ou importar atualizações mensais sem rematerializar os tipos inferidos, deixando o grafo cheio de classificações velhas.

Só que a SNOMED CT foi feita pra diagnósticos e procedimentos, nunca pra padronizar cada parâmetro de equipamento ou exame laboratorial. Quando o tomógrafo, o campímetro e o tonômetro gravam siglas caseiras como PIO AP, TONO OD ou IOP GOLD, fica impossível comparar séries históricas ou cruzar a pressão ocular com a hemoglobina glicada de um paciente com retinopatia diabética.

Entra em cena o segundo pilar: a LOINC, sigla pra identificadores lógicos de observações, nomes e códigos. Ela foi criada em 1994 no Regenstrief Institute, em Indianápolis, capital planejada de Indiana desde 1821 onde os filantropos Sam e Myrtie Regenstrief fundaram o instituto em 1969\.

A LOINC foi liderada por Clem McDonald, médico pioneiro que já em 1972 havia construído um dos primeiros prontuários eletrônicos do mundo antes de dirigir o centro Lister Hill na Biblioteca Nacional de Medicina americana. Gratuita e atualizada a cada seis meses, a LOINC ultrapassa 86 mil termos organizados em seis eixos: componente analisado, propriedade medida, aspecto temporal, sistema ou espécime, tipo de escala e método de medição.

Desde o acordo de cooperação assinado em 2013 entre o Regenstrief Institute e a SNOMED International, que gerou a LOINC Ontology, a divisão de tarefas ficou cristalina: a LOINC codifica a pergunta, como o código 56844 traço 4 pra pressão intraocular e o código 4548 traço 4 pra hemoglobina A1c, e a SNOMED CT codifica a resposta categórica.

No hospital, cada medição vira um recurso de observação FHIR pareando o código LOINC à unidade UCUM de milímetros de mercúrio, também mantida pelo Regenstrief, separando sem margem de erro tonometria de aplanação de tonometria de sopro.

Agora presta atenção numa armadilha de desempenho pouco comentada, tá? O formato RDF oficial do HL7 foi desenhado pra ida e volta perfeita com JSON e XML. O preço disso é encher o grafo de nós anônimos e estruturas de escolha múltipla que deixam consultas SPARQL lentas e fazem agentes que traduzem linguagem natural pra SPARQL errarem feio.

Quando a equipe faz uma ontologização pragmática, promovendo valores finais a propriedades diretas de dados, o número de nós despenca cerca de 80 por cento e o de arestas cai aproximadamente 53 por cento.

Pra você ter uma ideia em escala humana: de cada dez nós que o banco precisava percorrer antes, oito desaparecem do caminho. Você abre mão da reversibilidade automática de formato, mas ganha consultas de salto único e faturamento limpo, usando conceitos codificáveis no recurso de cobrança pra casar o código TUSS das Tabelas 22 e 19 da ANS com o código LOINC do exame e reduzir glosas.

Falta o terceiro pilar: o frasco de colírio. Na farmácia hospitalar, o médico receita o nome comercial, o estoque controla o frasco fracionado por mililitro e o banco de interações medicamentosas só entende o princípio ativo. Sem ponte entre esses três mundos, nenhum agente consegue avisar que o colírio de maleato de timolol pode descompensar um paciente com contraindicação cardiológica registrada no pré-anestésico.

Quem resolve isso é a RxNorm, lançada em 2002 pela Biblioteca Nacional de Medicina dos Estados Unidos em Bethesda, Maryland, descendente da Biblioteca do Cirurgião-Geral do Exército de 1836 e hoje a maior biblioteca biomédica do planeta, como braço operacional do Sistema Unificado de Linguagem Médica iniciado em 1986 sob Donald Lindberg.

O motivo econômico da RxNorm foi direto: quebrar o monopólio de tradução das bases comerciais pagas de medicamentos, como First Databank e Medi-Span. Ela distribui identificadores conceituais permanentes, os CUIs, que nunca são reciclados mesmo se o remédio sair de linha, organizando cada fármaco em formas normais centradas na tríade ingrediente, incluindo sais e ésteres, concentração e forma farmacêutica, somada ao fator de quantidade.

No grafo do hospital, um frasco de timolol instanciado na ABox herda por materialização em OWL 2 RL as classes de colírio antiglaucomatoso e medicamento oftálmico, ligado ao CUI da RxNorm e compatível com o modelo comum OMOP da rede OHDSI e com os recursos FHIR de medicação e prescrição. Mas atenção às fronteiras, certo?

A RxNorm não cobre indicações clínicas nem preços, papel do MED-RT e da classificação ATC da Organização Mundial da Saúde, e ignora dispositivos médicos como lentes intraoculares dobráveis ou válvulas de drenagem. Esses insumos vão direto pra Tabela 19 de órteses, próteses e materiais especiais da TUSS e registros da Anvisa, criada pela Lei número 9.782 de 1999, guardados por uma forma SHACL que exige pelo menos uma via de administração, mas deixa a aresta de contraindicação opcional pra não barrar prescrições válidas sem contraindicação registrada.

Diagnóstico, exame e colírio resolvidos. Só que um hospital não vive apenas de prontuário e farmácia: ele assina contratos bilionários com operadoras de saúde e, na outra ponta do corredor, trata doenças genéticas raras da retina. Pra esses dois extremos, entram em cena duas ontologias de domínio que nasceram em mundos completamente diferentes: a quebra de Wall Street em 2008 e os laboratórios de moscas-da-fruta em Cambridge.

Todo hospital privado ou filantrópico é também uma empresa financeira bem complexa. Ele assina contratos cheios de exceções com planos de saúde, controla garantias, reconhece receitas sob normas contábeis como a ASC 606, consolida filiais jurídicas e disputa glosas médicas milionárias. Quando o departamento financeiro tenta representar contratos, obrigações e contas a receber dentro de tabelas SQL isoladas ou vocabulários clínicos, as regras de elegibilidade contratual desaparecem no meio de código aplicativo que ninguém audita.

A ontologia que nasceu pra estancar esse tipo de cegueira corporativa veio de um desastre histórico: a FIBO, a Ontologia de Negócios da Indústria Financeira conduzida pelo Enterprise Data Management Council, associação criada em 2005 por grandes instituições financeiras.

Em 15 de setembro de 2008, quando o banco de investimentos Lehman Brothers pediu falência, reguladores e bancos rivais descobriram um detalhe assustador: ninguém conseguia somar quanto dinheiro estava exposto ao banco quebrado em tempo hábil. Subsidiárias, derivativos e garantias usavam códigos e definições contratuais incompatíveis entre sistemas internos. O pânico tomou conta do mercado antes que as planilhas fechassem a conta.

A reação regulatória mudou o jogo inteiro. O G20 e o Conselho de Estabilidade Financeira empurraram a criação do Identificador de Entidade Jurídica, o LEI, norma ISO 17442 de 2012 gerida pela fundação GLEIF desde 2014, e os princípios BCBS 239 do Comitê de Basileia de 2013 pra agregação de dados de risco.

A FIBO surfou exatamente essa onda. Bancos gigantes financiam e implantam a FIBO pra escapar de multas pesadas e automatizar relatórios de Basileia 3, embora o custo alto de adoção crie um degrau de entrada que favorece grandes conglomerados em relação a instituições menores.

Em termos técnicos, a FIBO em OWL formaliza pessoas jurídicas alinhadas ao LEI, instrumentos financeiros, contratos, garantias, empréstimos e eventos de mercado. Ao contrário da SNOMED CT, que evita construtores pesados pra classificar 360 mil conceitos em segundos sob OWL 2 EL, a FIBO abusa de equivalências de classe, propriedades inversas e cadeias de controle societário em OWL 2 RL ou OWL 2 DL. Isso permite deduzir automaticamente que um contrato novo adicionado à ABox entra em certa faixa de risco sem precisar reescrever a carga de dados.

Em produção, porém, rodar inferência em tempo de consulta sobre modelos alinhados à FIBO cobra segundos por requisição, o que mata qualquer tela de faturamento de alto volume. A regra de sobrevivência é dividir o trabalho: validação cadastral em SHACL na porta de entrada e materialização offline por regras em motores como RDFox ou GraphDB-RL, ou ELK pros módulos compatíveis, isolando tudo num grafo nomeado financeiro separado do grafo clínico.

No hospital oftalmológico, essa parede impede que cláusulas de operadoras contaminem o raciocinador médico, mantendo a ligação entre a guia TISS e TUSS e o contrato corporativo por consultas SPARQL federadas ou pontes explícitas.

Agora atravessa o hospital comigo até o ambulatório de retina e glaucoma congênito. Ali, casos de distrofias retinianas hereditárias, como retinose pigmentar ou amaurose congênita de Leber, e síndromes oculogenéticas obrigam a equipe a ligar o que o médico vê no fundo de olho e no OCT às variantes genômicas e proteínas das células fotorreceptoras. Sem uma ontologia biológica compartilhada, descobertas feitas em camundongos ou moscas ficam ilhadas da clínica humana.

Foi pra quebrar esse muro que surgiu, no ano 2000, na revista Nature Genetics, a Gene Ontology, a GO, liderada por Michael Ashburner, geneticista de moscas-da-fruta em Cambridge e cofundador do Instituto Europeu de Bioinformática em Hinxton, junto com Judith Blake e Suzanna Lewis.

Ashburner ficou famoso no meio científico por uma tirada bem seca: "Biólogos preferem compartilhar a escova de dentes a compartilhar nomenclaturas de genes." Ele juntou três bancos de organismos-modelo, os de mosca, camundongo e levedura, numa ontologia agnóstica à espécie, válida pra toda a árvore da vida.

De cerca de 4 mil termos no ano 2000, a Gene Ontology saltou pra mais de 40 mil termos ativos e milhões de anotações. E tem um peso econômico pouco lembrado nessa história, viu? Publicar a GO sob licença aberta dentro do consórcio OBO Foundry impediu que empresas privadas, no auge da disputa entre o Projeto Genoma Humano público e a Celera Genomics em 2000, fechassem sob patente a anotação funcional do genoma humano.

A Gene Ontology divide a biologia celular em três sub-ontologias estritamente disjuntas: Função Molecular, que cobre atividades bioquímicas elementares como atividade de proteína quinase ou ligação a DNA, Componente Celular, que marca o compartimento ou complexo onde a molécula atua, e Processo Biológico, que reúne programas coordenados como reparo de DNA ou transdução de sinal visual.

Tudo se organiza num grafo acíclico dirigido com relações de subtipo e de parte, compatível com a lógica descritiva EL, alinhado à BFO e integrado às ontologias de sequência, genótipo, fenótipo humano e evidência e conclusão, a ECO. Mais recentemente, os modelos GO-CAM passaram a encadear funções moleculares em vias causais formais.

Na estrutura do hospital, a Gene Ontology fica longe do fluxo transacional do pronto-socorro, isolada num grafo nomeado de medicina de precisão classificado em OWL 2 EL pelo motor ELK. Cada gene ligado a uma distrofia retiniana carrega obrigatoriamente um código ECO de evidência e referência bibliográfica. Assim, qualquer consulta SPARQL ou agente GraphRAG separa na hora um dado confirmado por ensaio experimental curado por humanos de uma previsão eletrônica automática sem revisão. Rigor científico no código.

Mesmo com todas essas ontologias de domínio no lugar, o hospital tropeça num terceiro problema silencioso. Você já sabe descrever o olho, o exame, o colírio, o contrato e o gene, mas toda vez que abre um ambulatório novo precisa reprogramar do zero a lógica de triagem, diagnóstico e agendamento. Por quê?

Acompanha um paciente comum entrando no ambulatório de glaucoma com queixa de perda de visão periférica. Ele passa pela triagem de enfermagem pra medir a pressão intraocular nos dois olhos, vai pro OCT e pra campimetria, recebe uma hipótese diagnóstica que orienta a cirurgia ou a receita de colírio na farmácia e termina na fila de faturamento TISS e TUSS.

O problema aparece quando a equipe de tecnologia escreve a lógica de triagem, diagnóstico e planejamento direto dentro de tabelas ou telas amarradas exclusivamente ao glaucoma. Na semana seguinte, o ambulatório de retina, o de catarata e o de estrabismo precisam da mesma sequência abstrata: coletar evidências, definir prioridades, testar hipóteses contra critérios clínicos e alocar recursos em ordem.

Muda o tecido ocular; a lógica de resolução do problema é a mesma. Quando essa lógica fica cimentada em silos verticais por especialidade, cada departamento reinventa a roda e a agenda do centro cirúrgico para de bater com a farmácia e com a auditoria de contas. A gente pode batizar esse desperdício crônico de ossificação procedimental.

A saída pra separar o quê, que é o domínio, do como resolver, que é a tarefa, antecede a própria Web Semântica. Em 1986, Chandrasekaran, na Universidade Estadual de Ohio, propôs as Generic Tasks pra quebrar sistemas especialistas em blocos reutilizáveis de classificação, diagnóstico e planejamento.

Entre 1994 e 2000, o consórcio europeu CommonKADS, conduzido em Amsterdã por Guus Schreiber, Bob Wielinga e Joost Breuker, formalizou a separação entre modelos de domínio, inferência e tarefa. Em 1998, Nicola Guarino encaixou essa tradição como o terceiro estrato da sua taxonomia: a ontologia de tarefa.

Em 2004, Riichiro Mizoguchi, engenheiro do conhecimento da Universidade de Osaka e criador da ontologia superior YAMATO e do editor HOZO, detalhou como a ontologia de tarefa funciona por dentro. Ela decompõe um processo de resolução de problemas em ações básicas, papéis desempenhados pelos objetos do domínio durante a execução, estados desses objetos e fluxos de informação.

O limite desse estrato é limpo: ele ignora o órgão específico e o software específico. Um exame de OCT ou um frasco de colírio existem como entidades clínicas fixas, mas assumem papéis temporários conforme a tarefa em curso: viram evidência diagnóstica durante o diagnóstico e insumo alocado durante o planejamento cirúrgico.

Pra evitar definições duplicadas, a ontologia de tarefa ancora suas peças na camada superior. Na BFO, os papéis entram como continuantes realizáveis que só se manifestam dentro de processos ocorrentes. Na DOLCE com DnS Ultralite, a tarefa entra como uma descrição abstrata que classifica situações concretas, facilitando o controle de metas e desvios.

E quando a equipe quer apenas registrar eventos históricos sem bagagem metafísica pesada, entra o Simple Event Model, proposto por Willem Robert van Hage e colaboradores em 2011, ligando cada evento a ator, lugar e tempo.

Na Web Semântica, a ontologia de tarefa declara hierarquias de atividades na TBox, como colocar triagem debaixo de atividade clínica, restringe o encadeamento entre ações e papéis na RBox e joga os episódios reais na ABox. Só que a OWL 2 padrão esbarra aqui em dois muros duros, tá?

Primeiro, como mostram frameworks hospitalares híbridos como SP-ACT e MetaQ, a OWL 2 nativa não faz raciocínio temporal de intervalos complexos, a famosa álgebra de intervalos de James Allen de 1983, não resolve comparações aritméticas estilo cláusulas de Horn e não cria indivíduos compostos dinamicamente a partir de eventos menores.

Pra contornar isso em produção, acoplam-se regras SWRL, a Linguagem de Regras da Web Semântica submetida ao W3C em 2004 por Ian Horrocks e colaboradores, restritas ao recorte decidível chamado DL-safe, aplicadas apenas a indivíduos nomeados na ABox.

Isso permite checar com funções numéricas se uma pressão intraocular maior que 21 milímetros de mercúrio dispara escalonamento de risco, ou usar regras declarativas em SPARQL CONSTRUCT. Segundo, continua valendo o perigo do Mundo Aberto e da ausência de Nome Único: sem barreira fechada, falta de lateralidade vira desconhecimento e CPFs colidindo sofrem fusão silenciosa.

Olha como uma triagem real desce pro chão do hospital. O episódio junta vocabulário de tarefa com padrões clínicos: a triagem 8841 aponta pro paciente 402 e gera uma evidência de pressão intraocular no olho direito. Dentro dessa observação, a LOINC identifica a pergunta pelos seis eixos, grava o valor 26, aponta os códigos SNOMED CT de lateralidade direita e hipertensão ocular e crava a autoria e a janela temporal em PROV-O, registrando o enfermeiro Silva com horário exato de início e fim.

Nas tarefas de prescrição de colírios, como análogos de prostaglandina ou betabloqueadores, o fluxo chama RxNorm ou a ontologia brasileira OntoDrug pra checar interações, enquanto no planejamento cirúrgico amarra a Tabela 22 de procedimentos e a Tabela 19 de órteses, próteses e materiais especiais com registro Anvisa da TUSS aos recursos HL7 FHIR e arquétipos openEHR.

Antes que essas triplas toquem o grafo principal, validadores SHACL como pySHACL, Apache Jena ou TopBraid aplicam o fechamento localizado. Uma forma sobre tarefas cirúrgicas oftalmológicas exige exatamente uma lateralidade válida, olho direito, olho esquerdo ou ambos os olhos, e pelo menos um código TUSS preenchido. Faltou lateralidade ou código TUSS? Quarentena imediata.

Só que existe uma conta matemática salgada escondida nessa combinação. Oudshoorn, Magdalena Ortiz e Mantas Šimkus provaram que validar formas SHACL junto com axiomas OWL em aberto, mesmo em fragmentos comportados como Horn-ALCHIQ, torna o problema tempo exponencial completo na complexidade combinada e tempo polinomial completo na complexidade de dados.

Rodar HermiT ou Pellet na frente do validador SHACL em tempo real afunda a latência do hospital. A saída elegante em produção é compilar axiomas da TBox, como em fragmentos OWL EL menos, direto pra dentro das restrições SHACL ou manter a inferência OWL isolada em rodada offline.

Pra guardar e consultar esses grafos de tarefa, a equipe equilibra dois mundos. Fluxos que mudam a cada minuto, como fila de triagem, ocupação de sala cirúrgica e estoque de colírios, ficam melhor na virtualização OBDA e Grafos de Conhecimento Virtuais com Ontop sobre R2RML e OWL 2 QL. Já trajetórias longitudinais de cuidado e consultas multi-salto rápidas pedem materialização determinística via RML ou RML-star, mantendo modelos de linguagem longe da ingestão transacional depois de homologar os mapeamentos.

Pra pendurar metadados operacionais numa tarefa, como grau de certeza de um diagnóstico ou lote de lente, a reificação clássica infla o grafo em cinco triplas por fato e propriedades singleton derrubam os índices do GraphDB. O RDF-star, no RDF 1.2, enxuga tudo pra uma única linha, pendurando na declaração de que o paciente 402 tem glaucoma primário quem gerou aquele diagnóstico, a tarefa 99, e o grau de certeza de 0,94, igualando a concisão dos grafos de propriedades.

Fica atento apenas a dois detalhes técnicos aqui, beleza? A diferença entre o modo de afirmação separada, onde citar uma tripla não afirma que ela seja verdadeira, e o modo de grafo de propriedades, onde citar já afirma, além das perdas na conversão entre RDF-star e Neo4j, dependendo se a tradução é orientada a propriedades de nó ou preservadora de topologia.

Somando grafos nomeados pra isolar protocolos aprovados de dados em quarentena e modelagem bitemporal, que separa o tempo de validade clínica do tempo de gravação no banco, sistematizada por Richard Snodgrass em 1999, o histórico nunca perde revisões de conduta.

Por fim, quando agentes de inteligência artificial chegam via GraphRAG e MCP, ou adaptações reguladas como o Healthcare Model Context Protocol, a ontologia de tarefa fornece subgrafos em um ou dois saltos, curando a cegueira da busca puramente vetorial diante de negações, contas exatas e sequências de fluxo. Só que abrir ferramentas MCP sobre o prontuário amplia a superfície de ataque pra injeção de comandos, vazamento composicional entre agentes e um clássico da segurança desde 1988: o problema do procurador confundido.

Pra quem não conhece essa história clássica da computação, o termo confused deputy foi cunhado em 1988 por Norm Hardy na Key Logic ao investigar um compilador Fortran que tinha permissão de escrita num arquivo de cobrança do sistema operacional. Um usuário comum descobriu que podia enganar o compilador indicando exatamente aquele arquivo de cobrança como destino de saída da compilação, sobrescrevendo o controle financeiro do sistema.

Num hospital, blindar contra isso exige ferramentas tipadas em JSON Schema, proxies com controle de acesso baseado em papéis e autenticação OAuth 2 e OpenID, limpeza determinística de dados pessoais e clínicos sensíveis antes da memória persistente e trilha imutável em PROV-O.

Temos agora o topo universal, o vocabulário médico e a lógica de tarefas no lugar. Ainda assim, falta a peça mais ingrata e mais sujeita a mudanças do quebra-cabeça: aquela regra chata que só existe na tela daquele software específico daquele hospital específico. Onde ela deve morar?

Volta comigo pro centro cirúrgico do hospital oftalmológico no momento exato em que o sistema precisa liberar uma facoemulsificação com implante de lente intraocular no olho direito de um paciente acompanhado por glaucoma e retina.

A ontologia de domínio conhece toda a anatomia do cristalino, a fisiopatologia do glaucoma e os colírios hipotensores, mas desconhece que nesse prontuário eletrônico específico a liberação da sala exige quatro barreiras locais juntas: validade temporal de um OCT pré-cirúrgico, pressão intraocular controlada na última tonometria, reconciliação de colírios na farmácia e lateralidade cravada numa guia autorizada no padrão TISS e TUSS.

Do outro lado, a ontologia de tarefa entende o ciclo abstrato de agendar e auditar, mas não sabe que esquecer a indicação de olho direito ou olho esquerdo num pedido cirúrgico oftalmológico pode gerar um evento adverso catastrófico no olho saudável, nem que a tabela TUSS separa administrativamente o item cobrado do encontro clínico original.

Sem uma quarta camada dedicada, conceitos compostos como paciente elegível pra facoemulsificação em olho direito com bloqueio por pressão elevada ou guia TISS pendente de justificativa por divergência de lateralidade no estrabismo acabam escondidos em consultas SQL rígidas e regras espalhadas pelos módulos. Cada vez que a operadora altera uma diretriz, as glosas disparam sem aviso.

Na taxonomia de Nicola Guarino de 1998, essa quarta camada na base da pilha é a ontologia de aplicação. Ela formaliza conceitos que dependem ao mesmo tempo de um domínio específico e de uma tarefa ou software particular.

Retomando Gruber em 1993 e Borst em 1997, tanto Riichiro Mizoguchi em 2004 quanto o cientista da computação brasileiro Giancarlo Guizzardi em 2007, doutorado na Universidade de Twente e criador da Unified Foundational Ontology e da linguagem OntoUML sobre a metodologia OntoClean de Guarino e Christopher Welty de 2002, destacam uma disciplina vital aqui: separar tipos rígidos, cuja identidade acompanha o indivíduo a vida inteira, como o ser humano e o globo ocular, de papéis anti-rígidos e dependentes de contexto, como olho operado ou paciente cirúrgico elegível.

Pensa bem no propósito real dessa camada, sabe? A ontologia de aplicação não tenta ser reutilizável entre hospitais concorrentes. O trabalho dela é exatamente o oposto: servir de para-choque que absorve a volatilidade das regras locais de tela, negócio e convênio pra manter a ontologia de domínio e a ontologia de tarefa limpas e estáveis. Ela importa seletivamente termos das duas camadas intermediárias pra montar axiomas válidos apenas naquele sistema concreto.

No plano lógico da W3C OWL 2, o compromisso entre expressividade e velocidade repete a divisão de perfis que a gente já viu. A OWL 2 Full é indecidível; a OWL 2 DL em HermiT ou Pellet pode virar exponencial sobre ABoxes grandes; por isso, a produção reparte a carga entre OWL 2 EL no ELK, OWL 2 QL em DL-Lite e OWL 2 RL no GraphDB ou RDFox.

Pra resolver o choque agudo entre o Mundo Aberto da OWL, sem Nome Único e vulnerável a fusões silenciosas e ao ex falso quodlibet, e o Mundo Fechado obrigatório no faturamento e na cirurgia, entram o padrão de fechamento localizado em SHACL na borda de ingestão e compiladores cientes de ontologia, como o ShacOWL pro fragmento OWL EL menos e os modelos universais mínimos pra fragmentos Horn-ALCHIQ analisados por Oudshoorn, Magdalena Ortiz e Mantas Šimkus em 2026, mantendo a complexidade de dados em tempo polinomial completo apesar da complexidade combinada em tempo exponencial completo.

No Brasil, essa ontologia de aplicação encontra terreno regulatório concreto na Portaria número 2.073 de 2011 do Ministério da Saúde, marco de interoperabilidade do SUS e da saúde suplementar que desaguou na Rede Nacional de Dados em Saúde, lançada pelo DATASUS em 2020 sobre perfis HL7 FHIR R4.

Ela também conversa com as camadas de interoperabilidade sistematizadas em 2016 por Tim Benson e Grahame Grieve, o engenheiro australiano que criou o HL7 FHIR em 2011 em Melbourne como reação à complexidade quase intratável do HL7 versão 3, popularizando APIs RESTful na medicina.

Na prática hospitalar, os recursos HL7 FHIR R4 de paciente, encontro, observação, laudo diagnóstico, procedimento, prescrição medicamentosa, prescrição óptica e cobrança, ou os arquétipos openEHR da norma ISO 13606 parte 2, são preenchidos por quatro engrenagens trabalhando em sintonia: LOINC nos seis eixos de exames, SNOMED CT em OWL 2 EL nos diagnósticos e lateralidades, RxNorm nos colírios e as tabelas TUSS, Tabela 22 de procedimentos e Tabela 19 de órteses, próteses e materiais especiais, no faturamento TISS XML instituído pela Resolução Normativa número 305 de 2012 da ANS.

Como evidenciaram Jussara Macedo Pinho Rötzsch e colaboradores em 2026, o TISS XML descola o item cobrado do encontro clínico. A ontologia de aplicação fecha essa brecha usando conceitos codificáveis no recurso de cobrança pra soldar o código TUSS primário ao conceito SNOMED CT ou LOINC secundário dentro do mesmo grafo.

No código do hospital, a regra de elegibilidade do centro cirúrgico fica legível até pra auditores: um paciente elegível pra facoemulsificação no olho direito é todo paciente que possui indicação de catarata com lateralidade direita e um exame de OCT pré-operatório válido. Já a catraca SHACL barra guias mancas antes do raciocínio: toda guia de cirurgia precisa trazer exatamente uma lateralidade válida, olho direito ou olho esquerdo, e pelo menos um código TUSS preenchido como texto.

Pra alimentar tudo isso sem reescrever o prontuário legado, o hospital combina R2RML sobre bancos SQL, com mapas de triplas, tabelas lógicas, modelos de sujeito e condições de junção, com RML e RML-star pra arquivos JSON FHIR e XML de OCT.

A escolha de persistência continua um equilíbrio franco: virtualização no Ontop sobre OWL 2 QL entrega estoque e agenda em tempo real sob a LGPD, mas sofre em junções analíticas fundas; materialização em lote em GraphDB ou Stardog responde consultas SPARQL abaixo de um segundo, mas exige rematerialização toda vez que a TBox muda. E se o time misturar RDF-star com grafos de propriedades como Neo4j em Cypher, precisa vigiar as perdas semânticas entre traduções preservadoras de topologia e orientadas a propriedades de nó.

Mas no final das contas, olhando pra essa pilha de quatro camadas, três perfis OWL, SHACL, R2RML, PROV-O e proxies MCP, surge a dúvida mais honesta que um diretor de tecnologia pode levantar: professor, todo esse rigor se paga de verdade, ou o custo de manter essa máquina ligada acaba engolindo o benefício?

Vamos colocar as três estratégias concorrentes na mesa sob o crivo da Análise de Hipóteses Concorrentes antes de assinar qualquer cheque. Primeira estratégia: deixar as regras de elegibilidade cirúrgica e faturamento enterradas no código imperativo do prontuário eletrônico. Na prática, os números de glosas derrubam esse atalho todo mês. Sempre que a ANS atualiza a tabela TUSS ou o corpo clínico ajusta um protocolo, um módulo muda e os outros ficam pra trás em divergência silenciosa.

Segunda estratégia: jogar as regras locais de tela e convênio direto dentro da ontologia de domínio oftalmológico pra economizar uma camada. Essa falha de um jeito ainda mais caro: polui o vocabulário médico reutilizável com detalhes efêmeros de software e faturamento, produzindo contaminação de estrato e matando qualquer chance de trocar dados limpos com outros centros ou com a RNDS.

Terceira estratégia, a única que aguenta o teste do tempo em hospitais complexos: concentrar as regras compostas na ontologia de aplicação validada por SHACL na ingestão, isolada em grafos nomeados por unidade assistencial e rastreada no tempo via PROV-O, separando entidades, atividades, agentes e pacotes de proveniência.

Essa separação também virou questão de sobrevivência na era dos agentes de inteligência artificial. Como alertou Digvijay Phutane em 2026 ao estudar o vazamento composicional de guardrails, expor leitura e escrita ao grafo hospitalar via servidores MCP abre portas reais pra injeção de comandos e pro problema do procurador confundido.

Sem controle de acesso baseado em papéis no proxy de ferramentas, higienização determinística de dados pessoais e clínicos sensíveis na saída e trilhas imutáveis em PROV-O ancoradas no grafo validado, um agente bem-intencionado vira vetor de vazamento de prontuário.

Pra ser sincero, olhando de fora, dá pra entender perfeitamente por que muita equipe de tecnologia foge desse modelo e prefere criar mais uma tabela SQL rápida na sexta-feira à tarde, né? Montar quatro estratos ontológicos exige gente rara, paciência pra modelar questões de competência e disciplina pra não transformar um hospital médio num departamento de filosofia aplicada.

Uma clínica pequena de bairro, com dois consultórios e um único software, não precisa de BFO, FIBO nem Ontop pra funcionar bem. Ali, o custo cognitivo e de manutenção atropela o ganho, simples assim.

A conta vira do avesso no instante em que a escala cresce e os setores se multiplicam. Quando o ambulatório de glaucoma das nove e quinze da manhã, o tomógrafo de OCT, a farmácia, o centro cirúrgico, o faturamento TISS e TUSS e os agentes de inteligência artificial precisam confiar na mesma verdade sem que um erro de lateralidade passe batido ou uma contradição lógica envenene o grafo inteiro, as quatro camadas deixam de ser luxo acadêmico.

Elas são o preço real de fazer máquinas diferentes falarem sobre o mesmo olho direito sem inventar respostas no caminho.