Um paciente entra no ambulatório de glaucoma às nove e quinze da manhã. Ele mede uma pressão intraocular de 24,5 milímetros de mercúrio no olho direito e 19 milímetros de mercúrio no olho esquerdo. Faz uma tomografia de coerência óptica e sai dali com um frasco de maleato de timolol na mão.

Se você olhar para a tela do prontuário eletrônico, tá tudo bonitinho. Os campos parecem limpos, organizados e prontos para seguir rumo à farmácia e ao faturamento do plano de saúde. Só que tem um detalhezinho escondido por baixo dessa interface que custa caro.

O sistema costuma guardar na mesma coluna três coisas que moram em mundos completamente diferentes. Ele mistura a categoria clínica do exame, o código alfanumérico da Tabela 22 da TUSS e o atendimento físico que aconteceu naquela manhã. Quando tudo isso vai pro mesmo balaio, a conta desanda rápido.

Consultas automáticas começam a contar procedimentos em dobro. Operadoras de saúde glosam órteses e próteses da Tabela 19 sem pestanejar. E agentes de inteligência artificial passam a recomendar condutas médicas em cima de agregações tortas, né?

Para você ter uma ideia do tamanho dessa peleia na engenharia semântica, uma auditoria no alinhamento do SNOMED CT encontrou entre 8.200 e 18.200 classes capazes de gerar contradição direta por causa de herança mal resolvida. Em outro experimento com grafos clínicos, escolher o jeito errado de anotar relações fez o mesmo conjunto de dados saltar de 6,4 gigabytes para 257 gigabytes em disco.

Mesmo vendo esse estrago, muita equipe de tecnologia continua tentando resolver o problema empilhando filtro SQL e etiqueta solta em banco relacional ou banco de grafos de propriedades. Aí fica a pergunta que não quer calar: por que sistemas hospitalares caríssimos ainda confundem a ideia geral de um exame com o exame feito hoje de manhã? E quais são, afinal, as peças formais de uma ontologia que impedem um erro silencioso de dados de virar glosa financeira ou erro clínico?

## Por que o prontuário confunde tudo

Vamos começar pelo básico lá no corredor de um hospital oftalmológico. Para qualquer médico ou enfermeiro, a fronteira entre uma categoria abstrata e um objeto real é óbvia. Ninguém confunde o conceito geral de um colírio hipotensor com o frasco lacrado que acabou de sair da prateleira da farmácia.

Só que, para um banco de dados convencional, essa diferença evapora no segundo em que o rótulo vira texto numa coluna. Quando o oftalmologista pede uma tonometria de aplanação ou uma tomografia de coerência óptica para o olho direito, o sistema precisa lidar com três camadas ao mesmo tempo.

Primeiro, existe a classe clínica do exame. Segundo, existe o código da Terminologia Unificada da Saúde Suplementar, a TUSS, que a Agência Nacional de Saúde Suplementar, a ANS, publicou em 2009 para acompanhar o padrão TISS criado em 2005. Terceiro, existe o ato assistencial único que aconteceu naquela cadeira, naquele horário.

Na farmácia hospitalar dá o mesmo entrevero. O maleato de timolol aparece ora como classe farmacológica de primeira linha para glaucoma de ângulo aberto, ora como formulação padronizada com princípio ativo, concentração e forma farmacêutica, ora como aquele frasquinho físico entregue no balcão para o paciente levar pra casa.

Na filosofia da linguagem, essa confusão ganhou nome próprio lá nos anos 1940: ambiguidade uso e menção. Quem bateu firme nisso foi Willard Van Orman Quine, lógico de Harvard, no livro Mathematical Logic, de 1940. Ele mostrou a diferença entre usar uma palavra para falar de um objeto no mundo real e mencionar o próprio símbolo escrito entre aspas.

Quando uma tabela de banco ou um arquivo JSON grava o código de um exame sem separar essas camadas, o motor de busca perde a bússola. Ele deixa de saber distinguir a facoemulsificação como tipo de procedimento listado no contrato do plano de saúde da cirurgia real feita num paciente específico.

E olha que isso vem de antes ainda. Meio século antes de Quine, em 1892, o matemático Gottlob Frege já tinha destrinchado esse nó no ensaio Sobre o Sentido e a Referência, escrito em Jena, na Turíngia, a mesma cidade universitária alemã onde Napoleão derrotou a Prússia em 1806 enquanto Hegel terminava a Fenomenologia do Espírito. Frege separou o sentido conceitual, o referente real no mundo e o sinal gráfico que representa os dois.

Quando o software mistura essas três camadas, nasce um ciclo vicioso que a gente pode chamar de remendo recursivo. Sem tipagem ontológica no modelo, o programador sai empilhando regra improvisada em consulta SQL e script de auditoria. A cada atualização semestral das tabelas da ANS ou da classificação internacional de doenças, o débito técnico cresce, um puxadinho esconde o defeito anterior e já prepara o próximo. Faz sentido para você?

## A quádrupla formal e as classes

Tá, professor, mas como é que a engenharia de ontologias sai dessa armadilha? Ela organiza a base de conhecimento em quatro peças formais bem definidas, uma estrutura consolidada por Atanas Kiryakov, pesquisador búlgaro e cofundador da Ontotext, lá em Sófia, a empresa por trás do triplestore GraphDB, que nasceu do projeto europeu OWLIM no início dos anos 2000.

Essas quatro peças são as classes, que reúnem os conceitos abstratos do domínio, as relações, que ligam esses conceitos, as instâncias, que registram os casos concretos do mundo real, e os axiomas, que formalizam as regras lógicas. Pesquisadores de peso como Riichiro Mizoguchi, da Universidade de Osaka em 2004, o brasileiro Giancarlo Guizzardi, criador da Unified Foundational Ontology, a UFO, e da linguagem OntoUML em 2007, e Seiji Isotani, da Universidade de São Paulo em 2009, repetem a mesma lição.

Uma ontologia modela o significado estruturado dos conceitos de forma independente do texto que a gente lê na tela. O nome bonitinho em português ou inglês fica restrito a uma etiqueta de apresentação, nada mais.

Pensa comigo na diferença entre definir uma classe listando membros um por um e definir por critério lógico. A definição extensional faz uma lista fechada. Se um hospital definisse pacientes com glaucoma colando uma lista de CPFs, esse conceito ficaria velho no minuto seguinte, assim que o Seu Zé da Esquina recebesse o diagnóstico na triagem.

Já a definição intensional fixa as propriedades necessárias ou suficientes para alguém entrar naquela classe. Ela captura quem já está internado hoje e qualquer paciente futuro que apresente os critérios de pressão intraocular elevada e lesão estrutural no nervo óptico.

No andar lógico e matemático, quem traduz essas classes para computação verificável é a Lógica de Descrição conhecida pela sigla SROIQ com domínios concretos. Ela foi formalizada em 2006 por Ian Horrocks, Oliver Kutz e Ulrike Sattler para servir de base à recomendação W3C OWL 2 DL, publicada em 2009 e revisada em 2012.

Nessa lógica, cada conceito atômico funciona como um predicado de um único argumento da Lógica de Primeira Ordem. Uma interpretação matemática projeta cada conceito num subconjunto do universo do discurso, onde a classe coisa cobre tudo o que existe e a classe nada representa o conjunto vazio.

Em cima das classes nomeadas, você combina construtores booleanos e quantificadores para montar definições compostas. Dá para usar interseção, união, complemento, restrições existenciais, restrições universais, cardinalidades qualificadas e nominais.

Essa árvore genealógica é longa, tá? Começou em 1977 com a rede semântica KL-ONE de Ronald Brachman, quando ele estava na Bolt, Beranek and Newman, em Cambridge, Massachusetts, antes de virar diretor de pesquisa do Yahoo Labs. Em 1991, ganhou um esqueleto mínimo na lógica ALC de Manfred Schmidt-Schauß e Gert Smolka, e em 2004 passou pela lógica SHOIN com domínios concretos da primeira versão da OWL.

Cada letra da sigla SROIQ com D marca uma conquista matemática contra a explosão combinatória. O S traz a base ALC com papéis transitivos. O R soma hierarquias e cadeias complexas de papéis. O O coloca os nominais na jogada. O I libera papéis inversos. O Q adiciona cardinalidades qualificadas. E o D acopla os domínios concretos para números, datas e textos tipados, tudo isso sem perder a decidibilidade do raciocínio.

## BFO contra DOLCE na prática clínica

Só que aí entra uma briga filosófica que divide quem constrói ontologias no mundo real. O que exatamente uma classe representa? De um lado tá a Basic Formal Ontology, a BFO, que virou norma internacional ISO IEC 21838 parte 2 em 2021.

Quem puxa essa escola é Barry Smith, filósofo britânico da Universidade de Buffalo, consultor de defesa dos Estados Unidos e articulador do consórcio OBO Foundry, que junta mais de cem ontologias abertas como a Gene Ontology, trabalhando junto com o médico belga Werner Ceusters. Na visão realista da BFO, as classes representam universais reais que existem na natureza. Isso impede o sistema de misturar a neuropatia óptica que destrói células ganglionares no olho do paciente com o formulário administrativo preenchido pelo médico.

Do outro lado tá a Descriptive Ontology for Linguistic and Cognitive Engineering, a DOLCE. Ela nasceu em 2002 no Laboratory for Applied Ontology, em Trento, aquela cidade alpina no norte da Itália famosa pelo Concílio de Trento entre 1545 e 1563, dentro do projeto europeu WonderWeb liderado por Nicola Guarino e Claudio Masolo. A DOLCE olha para o mundo de forma descritiva e multiplicativa, focada na cognição humana, na linguagem natural e nos artefatos sociais.

Na lida de um hospital brasileiro, abraçar qualquer uma das duas escolas com dogmatismo cobra um preço alto. O realismo estrito da BFO funciona muito bem para modelar córnea, humor aquoso e pressão intraocular, mantendo a fisiopatologia limpa de ruído de interface. Só que ele sofre atrito na hora de representar guias TISS, glosas de convênio, pacotes cirúrgicos negociados em contrato ou hipóteses diagnósticas provisórias que o médico descarta depois do exame.

Já a DOLCE acomoda contratos e papéis temporários com uma folga danada, mas abre a porteira para uma enxurrada de categorias subjetivas e sinônimos locais se faltar governança firme. Por isso, projetos clínicos maduros adotam uma síntese pragmática. Anatomia e processos biológicos ficam ancorados no realismo da BFO e do SNOMED CT, enquanto guias, laudos e registros informacionais entram como artefatos de informação separados, seguindo a Information Artifact Ontology, a IAO, derivada da própria BFO. Tá claro para você até aqui?

## Padrões do W3C e o fechamento na porta

Agora olha o lado técnico lá no World Wide Web Consortium, o W3C, fundado por Tim Berners-Lee em 1994 no MIT. Mesmo dentro do ecossistema semântico, as peças para definir classes variam bastante em rigor lógico.

O RDF Schema, o RDFS, padronizado em 2004 e atualizado em 2014, oferece classes para inferência taxonômica leve, sem construtores booleanos nem disjunções. O SKOS, Sistema Simples de Organização do Conhecimento, de 2009, trabalha com conceitos ligados por relações de mais amplo e mais restrito. Ele serve bem para tesauros e busca documental, mas deixa a desejar na dedução clínica estrita.

Já a OWL 2 separa dois universos. A OWL 2 Full deixa uma classe agir livremente como instância de outra classe, só que perde a decidibilidade computacional. A OWL 2 DL mantém a decidibilidade apartando classes e indivíduos, e quando precisa de metamodelagem usa um truque sintático chamado punning, onde o mesmo identificador aponta para uma classe e para um indivíduo em interpretações lógicas completamente isoladas.

É exatamente aí que o mundo semântico se distancia dos bancos de grafos de propriedades rotulados, os chamados LPG, como o Neo4j consultado em Cypher e padronizado em 2024 pela norma internacional ISO IEC 39075 GQL. Num banco desses, os rótulos grudados nos nós funcionam como etiquetas de indexação controladas pelo código da aplicação, sem definições intensionais nativas, sem axiomas de disjunção e sem inferência automática sobre conjuntos.

No ambiente de produção de um hospital oftalmológico, essas classes viram triplas RDF gravadas em sintaxe Turtle, mantendo o núcleo terminológico separado dos dados assistenciais. Você declara classes para paciente, exame oftalmológico, tonometria e tomografia de coerência óptica, e escreve preto no branco que paciente é disjunto de exame oftalmológico, assim como os ambulatórios de glaucoma, retina, estrabismo e catarata são mutuamente disjuntos entre si.

Por que precisa escrever isso explicitamente? Porque a OWL trabalha sob a Premissa de Mundo Aberto e sem Suposição de Nome Único. Se você não disser que duas classes são disjuntas, o raciocinador assume que um mesmo indivíduo pode pertencer às duas ao mesmo tempo.

Além disso, a equipe separa o que é condição apenas necessária, usando subclasse, do que é condição necessária e suficiente, usando classe equivalente. Você pode definir paciente de alto risco retiniano como alguém que pertence à classe paciente, tem diagnóstico de retinopatia diabética e realizou uma tomografia macular. Assim que o prontuário recebe esses dois dados, o raciocinador coloca o paciente em monitoramento intensivo automaticamente, sem esperar ninguém rodar filtro manual.

Para puxar esses dados de tabelas relacionais antigas, mensagens JSON no padrão HL7 FHIR R4, publicado pela Health Level Seven International em 2019, e guias XML do TISS, os engenheiros usam mapeamentos declarativos em W3C R2RML, de 2012, ou em RML, a RDF Mapping Language proposta por Anastasia Dimou e colegas na Universidade de Gante em 2014.

Nesse cruzamento aparece uma escolha dura. Materializar tudo em grafos nomeados acelera consultas de vários saltos, mas cria risco de defasagem de horário frente ao prontuário original. Virtualizar via acesso a dados baseado em ontologia, o OBDA, sob o perfil OWL 2 QL em motores como o Ontop, criado na Universidade Livre de Bozen-Bolzano sob coordenação de Diego Calvanese, traduz consultas SPARQL em SQL na hora. Isso evita duplicar dados clínicos sensíveis sujeitos à Lei Geral de Proteção de Dados Pessoais, a LGPD, Lei número 13.709 de 2018, mas cobra o preço em junções relacionais pesadas na hora da consulta.

E tem uma pegadinha ainda mais perigosa nessa mistura de mundo aberto sem nome único. Se um bug classificar o mesmo indivíduo em duas classes disjuntas, a ontologia explode pelo princípio lógico conhecido em latim como ex falso quodlibet, onde de uma falsidade você consegue deduzir qualquer absurdo. No outro extremo, se um campo obrigatório vier em branco do prontuário, a OWL simplesmente dá de ombros, acha que o dado existe em algum lugar fora do grafo e não acusa erro nenhum.

Como é que se resolve isso na prática? Com um padrão de fechamento localizado. Você coloca formas de validação em W3C SHACL, a linguagem de restrição de formas de 2017, rodando sob Hipótese de Mundo Fechado bem na porta de entrada. Ela barra e manda para quarentena qualquer registro incompleto antes do raciocínio OWL e antes de agentes de GraphRAG lerem o grafo via Model Context Protocol, o MCP.

Ao mesmo tempo, metadados de proveniência em W3C PROV-O, de 2013, usam grupos de relacionamento do SNOMED CT ou triplas citadas em RDF-star, escapando da multiplicação por quatro que a reificação clássica causava. Só que separar classes de indivíduos resolve apenas o primeiro andar da história. O que acontece quando um exame ou uma cirurgia precisa pertencer a duas linhagens clínicas ao mesmo tempo?

## Organizando exames sem quebrar a lógica

Imagina a cena numa sexta-feira à tarde. A diretoria clínica pede um relatório que parece coisa de dois minutos: a taxa de complicações em cirurgias do segmento anterior no trimestre, ou todos os exames funcionais feitos para acompanhar glaucoma nos ambulatórios de catarata, retina, estrabismo e glaucoma.

Só que o prontuário eletrônico e as guias TUSS quase nunca falam em categorias amplas. Eles gravam termos muito específicos lá na ponta da árvore: facoemulsificação com implante de lente intraocular, trabeculectomia, campimetria computadorizada, tonometria de aplanação. Sem uma hierarquia formal dizendo que facoemulsificação é subclasse de cirurgia de catarata, que por sua vez é subclasse de cirurgia do segmento anterior, o analista precisa listar na mão dezenas de códigos locais toda vez que roda a consulta.

Aí a ANS altera um único código numa tabela nova e, pronto, o relatório quebra em silêncio e ninguém percebe. E a situação fica ainda mais delicada quando entra uma síndrome que cruza especialidades médicas.

Pensa num paciente com síndrome de Marfan, aquele distúrbio hereditário autossômico dominante do tecido conjuntivo ligado a mutações no gene FBN1, descrito pelo pediatra francês Antoine Marfan lá em 1896. Esse paciente chega com ectopia lentis, a subluxação do cristalino. Esse quadro pertence ao mesmo tempo à linhagem das doenças oculares e à linhagem das síndromes hereditárias sistêmicas. O modelo precisa saber quando aceitar dois pais na hierarquia e quando essa dupla filiação planta uma bomba lógica.

Formalmente, uma hierarquia pura de classes e subclasses forma uma taxonomia, o que a literatura chama de ontologia leve. Uma ontologia completa vai além e soma definições intensionais e axiomas capazes de sustentar dedução automática.

O motor dessa taxonomia em RDFS e OWL é a relação de subsunção, a inclusão geral de conceito. Se toda instância da classe A pertence também à classe B, e se a inclusão vale nos dois sentidos, temos equivalência de classes. Como a subsunção é transitiva, se A está dentro de B e B está dentro de C, qualquer instância de A herda automaticamente a pertinência a B e C, levando junto todas as restrições ligadas a elas.

Mas bah, olha o alerta clássico que Ronald Brachman publicou em 1983 no artigo What IS-A Is and Isn't. Ele mostrou como a preguiça de usar a relação de ser um tipo de para qualquer coisa destrói a capacidade de inferência de uma base de conhecimento.

Na prática, muita equipe confunde subsunção com relação de parte e todo, com instanciação ou com causa e efeito. A mácula é parte da retina, e a retina é parte do globo ocular, mas a mácula não é um tipo de retina, né? Misturar ser parte de com ser tipo de contamina a árvore inteira.

Quando a hierarquia terminológica, a chamada TBox, é bem montada, os raciocinadores entregam cinco serviços formais: verificação de subsunção, verificação de satisfatibilidade para caçar classes vazias que herdam de pais disjuntos, verificação de consistência global, checagem de instância e realização, que descobre a classe mais específica de cada indivíduo.

### Herança simples contra poli-hierarquia

Aí entram em campo duas filosofias de herança. A BFO impõe herança simples estrita, uma árvore limpa de divisões mutuamente disjuntas que já começa separando entidades que existem por inteiro a cada instante, como o cristalino ou um frasco de colírio, chamadas de continuants, de processos que se desenrolam no tempo, como uma campimetria computadorizada ou a progressão da escavação glaucomatosa, chamados de occurrents.

Essa disciplina conversa direto com o trabalho de Mizoguchi em 2004 e com a metodologia OntoClean, criada por Nicola Guarino e Christopher Welty em 2002. A OntoClean usa metapropriedades de rigidez, identidade e unidade justamente para limpar hierarquias contaminadas por papéis passageiros.

No outro extremo tá o SNOMED CT, a Nomenclatura Sistematizada de Medicina e Termos Clínicos, mantida desde 2007 pela organização sem fins lucrativos SNOMED International, lá em Londres, depois de fundir o SNOMED RT do Colégio Americano de Patologistas com os Read Codes do sistema público de saúde britânico, o NHS. O SNOMED CT organiza suas 19 hierarquias superiores sob um único conceito raiz numa poli-hierarquia aberta a múltiplos pais. Por isso, um transtorno ocular causado pela síndrome de Marfan aparece pendurado tanto em transtornos do olho quanto em síndrome de Marfan.

Olhando no papel, a gente até pensa assim: mas capaz, uma poli-hierarquia pronta resolve tudo com menos trabalho! Só que os números contam outra história. Stefan Schulz, professor de informática médica na Universidade Médica de Graz, na Áustria, auditou o alinhamento do SNOMED CT com a BFO e descobriu que entre 8.200 e 18.200 classes de achados clínicos gerariam inconsistências lógicas diretas se seus múltiplos pais fossem lidos ao pé da letra sem uma semântica unificada de ocorrente clínico.

Fazendo a conta rápida: numa terminologia de 350.000 conceitos, quase 1 em cada 20 classes carregava uma contradição pronta para estourar. A saída elegante para não manter grafos manuais que brigam entre si é a normalização ontológica proposta por Alan Rector, na Universidade de Manchester. O engenheiro mantém uma árvore declarada limpa de herança simples e deixa o raciocinador inferir as classes compostas a partir dos axiomas. Entendeu como isso alivia a manutenção?

### A parede matemática da computação

Só que classificar 350.000 conceitos clínicos não sai de graça para o processador. Enquanto a OWL 2 Full é indecidível e a OWL 2 DL chega à complexidade duplamente exponencial não determinística no pior caso, resultado provado por Yevgeny Kazakov em 2008, mesmo o fragmento básico ALC já custa tempo exponencial desde a prova de Klaus Schild em 1991.

Para rodar em tempo polinomial, que é rápido de verdade, o perfil OWL 2 EL se apoia na lógica EL mais mais, formulada em 2005 por Franz Baader, Sebastian Brandt e Carsten Lutz na Universidade Técnica de Dresden. Para aguentar o tirão, a OWL 2 EL corta recursos sem dó. Ela mantém o conjunto total, o vazio, a conjunção, a quantificação existencial e cadeias de propriedades, mas abre mão de negação arbitrária, disjunção, quantificação universal e propriedades inversas.

A fronteira é tão sensível que basta devolver propriedades inversas para a lógica EL que o custo computacional dispara de volta para tempo exponencial. Graças a esse corte algébrico certeiro, raciocinadores baseados em consequências como o ELK, de Yevgeny Kazakov, Markus Krötzsch e František Simančík em Oxford e Dresden, e o Snorocket, de Michael Lawley e Cyril Bousquet no CSIRO australiano, classificam mais de 350.000 conceitos do SNOMED CT em poucos segundos num computador comum. O rigor que corta recursos salva o relógio.

No ambiente real do hospital oftalmológico, essa herança taxonômica trabalha em três frentes ao mesmo tempo. Na farmácia, declarar que o colírio de timolol é subclasse de colírio antiglaucomatoso, que é subclasse de medicamento oftálmico, faz com que um frasco específico receba essas classificações por materialização offline em OWL 2 RL ou via ELK num grafo nomeado separado. Isso preserva a decomposição de ingrediente, concentração e forma farmacêutica do vocabulário RxNorm, mantido pela National Library of Medicine dos Estados Unidos em Bethesda desde 2001, onde o maleato de timolol aparece normalizado sob o código 197696, e livra as consultas SPARQL de ficar percorrendo caminhos recursivos lentos em tempo real.

Na validação fechada, o alvo de classe do SHACL herda a mesma árvore. Se você criar uma forma exigindo código LOINC, aquele padrão criado em 1994 no Regenstrief Institute em Indianápolis sob coordenação de Clement McDonald com seis eixos formais que são componente, propriedade, tempo, sistema, escala e método, mais a lateralidade de olho direito ou olho esquerdo para qualquer exame oftalmológico, essa regra vale automaticamente para tonometria, tomografia de coerência óptica e campimetria.

Só que misturar raciocínio ontológico aberto com validação fechada cobra uma conta teórica pesada. Em 2026, Marnix Oudshoorn, Magdalena Ortiz e Mantas Šimkus, pesquisadores da Universidade Técnica de Viena, provaram que validar formas SHACL na presença de axiomas ontológicos, mesmo em fragmentos comportados como Horn-ALCHIQ, torna o problema exponencial na complexidade combinada e polinomial na complexidade de dados. Para não derrubar o servidor do hospital, a esteira valida primeiro os registros brutos em SHACL na entrada, materializa a taxonomia em lotes controlados ou compila axiomas de OWL EL reduzido direto nos caminhos SHACL usando a técnica conhecida como ShacOWL.

Lá na ponta das APIs clínicas, servidores terminológicos FHIR como o Ontoserver, também do CSIRO australiano, expõem essa subsunção por operações de consulta e pela Expression Constraint Language, a ECL. Isso conecta os arquétipos clínicos em dois níveis do padrão openEHR, concebido por Thomas Beale a partir de projetos europeus dos anos 1990, aos itens de faturamento que ligam códigos TUSS a SNOMED CT e LOINC para agentes consumirem via MCP. Mas espera aí: uma taxonomia impecável ainda deixa de fora metade da história. O que acontece quando os valores numéricos de um exame caem no prontuário como texto solto?

## O perigo do texto livre nos exames

Volta comigo para o ambulatório de glaucoma às nove e quinze da manhã. O paciente faz a tonometria de aplanação depois de começar o colírio hipotensor e marca 24,5 milímetros de mercúrio no olho direito e 19 milímetros de mercúrio no olho esquerdo, junto com uma paquimetria mostrando espessura corneana central de 520 micrômetros.

Se o prontuário eletrônico salvar isso como uma frase solta de texto livre, escrevendo 24 ponto 5 seguido da sigla de milímetros de mercúrio e das letras O D entre parênteses, qualquer regra automática criada para disparar alerta de hipertensão ocular, que começa em 21 milímetros de mercúrio, ou para calcular a queda de pressão entre duas consultas simplesmente quebra. Para o computador, aquela linha de texto é só uma fila opaca de letras e números, sem tipo matemático nem unidade verificável.

Para conseguir fazer contas, comparações fisiológicas e buscas determinísticas, o modelo precisa separar a identidade da observação clínica, que ganha um identificador único de recurso, dos seus valores numéricos, datas e rótulos literais. No modelo RDF do W3C, cada afirmação é uma tripla atômica formada por sujeito, predicado e objeto. O sujeito pode ser um identificador de recurso ou um nó em branco, o predicado é sempre um identificador de recurso, e o objeto pode ser outro recurso, um nó em branco ou um valor literal.

Em 2022, Ghadeer Abuoda e colegas formalizaram nos estudos comparativos de transformação de grafos a divisão prática entre declarações cujo objeto é um literal, chamadas de propriedades de tipo de dado, e declarações cujo objeto aponta para outro recurso, chamadas de propriedades de objeto. Na OWL 2, essa propriedade de tipo de dado liga uma classe de indivíduos aos tipos do padrão XML Schema Datatypes, o XSD, formalizado pelo W3C em 2001 e revisado em 2012. Aí entram números decimais, inteiros, valores booleanos, datas, carimbos de data e hora, strings simples e textos com marcação de idioma.

Lembra daquele D no final da sigla SROIQ com domínios concretos? Ele existe exatamente para acoplar esses domínios concretos, mecanismo criado por Franz Baader e Philipp Hanschke em 1991 para aplicar comparadores de igualdade, maior que e menor que sobre literais. Para não perder a decidibilidade, a OWL 2 DL isola os domínios concretos da malha de indivíduos. Uma propriedade de dado nunca pode ter uma propriedade de objeto como superpropriedade, nem receber traços algébricos como transitividade ou simetria.

Também é bom separar propriedade de dado de propriedade de anotação, que é a família de rótulos, comentários e avisos de descontinuação. As anotações carregam metadados editoriais invisíveis aos raciocinadores lógicos, garantindo que um recadinho escrito por um humano nunca altere uma dedução clínica.

Na prática de produção, a tonometria gravada em Turtle fica limpinha e tipada: um valor decimal 24,5, uma unidade seguindo o padrão UCUM, o Código Unificado para Unidades de Medida criado por Gunther Schadow e Clement McDonald no Regenstrief Institute em 1999 justamente para acabar com a bagunça de prontuários escrevendo milímetros de mercúrio de cinco jeitos diferentes, a lateralidade marcada em português do Brasil e a data exata com fuso horário.

### O gargalo do FHIR e o espelho em Neo4j

Só que, quando esses dados chegam em mensagens HL7 FHIR, aparece um gargalo que pouca gente vê chegando. A serialização RDF oficial do HL7 foi desenhada para garantir reversibilidade total com o JSON e o XML originais. Para conseguir isso, ela enterra um número simples debaixo de várias camadas de nós em branco e elementos polimórficos. Em produção, essa profundidade extra derruba a velocidade das consultas SPARQL e faz agentes autônomos tropeçarem navegando no grafo.

Por isso, dutos analíticos de ontologização puxam os valores finais direto para propriedades de dado no nó da observação. E olha o tamanho do ganho: essa compactação corta cerca de 80 por cento dos nós e 53 por cento das arestas do grafo. Traduzindo pro chão de fábrica, um prontuário que antes gastava 10 nós intermediários para guardar uma leitura de pressão passa a usar só 2 nós. Você abre mão conscientemente de reconstruir byte a byte o JSON original em troca de consultas determinísticas de um único salto. Menos saltos, menos espera e menos erro de agente.

O mesmo dilema volta quando o hospital decide espelhar seu triplestore RDF num banco de grafos de propriedades como o Neo4j. Em 2022, Shahrzad Khayatbashi, Sebastián Ferrada e Olaf Hartig, da Universidade de Linköping na Suécia, onde Hartig também cocriou o RDF-star, mostraram junto com a linha de Abuoda que converter propriedades de dado para banco LPG se divide em duas rotas incompatíveis.

A primeira é a Property Graph Transformation, a PGT, padrão do conector Neosemantics do Neo4j, que transforma literais em pares chave e valor dentro do próprio nó. Isso encolhe muito a quantidade de vértices e acelera buscas locais em Cypher. A segunda é a RDF-topology Preserving Transformation, a RPT, que cria um vértice separado para cada literal ligado por uma aresta.

Onde é que a PGT bate na parede? Toda vez que o hospital precisa pendurar metadados em RDF-star em cima de um valor literal, como registrar qual aparelho de tonometria mediu aquela pressão ou o grau de certeza da leitura, porque o modelo LPG simplesmente não aceita propriedades grudadas em cima de outras propriedades do nó.

Na porta de entrada, mapeamentos em R2RML e RML puxam colunas relacionais e campos JSON dos equipamentos de tomografia e campimetria de modo determinístico. Antes de qualquer carga no grafo, um portão SHACL sob mundo fechado checa se o valor é decimal, se está entre zero e 80 e se o campo veio preenchido. Se alguém errar a vírgula e digitar uma pressão negativa ou de 800 milímetros de mercúrio, o dado fica barrado ali na portaria. Só que, mesmo com números limpinhos e tipados, existe um erro ainda mais perigoso esperando na camada das conexões entre entidades: o tipo de bug que funde o olho direito com o olho esquerdo sem disparar um único alerta.

## Quando um bug funde os dois olhos

No centro de operações de um hospital oftalmológico, uma facoemulsificação com implante de lente intraocular envolve muito mais do que números soltos. Esse ato conecta um paciente, um procedimento codificado, um médico responsável, uma estrutura ocular específica de olho direito ou olho esquerdo, um colírio ou material OPME da farmácia e uma guia TISS e TUSS.

Se o prontuário registrar o diagnóstico de glaucoma ou o código do procedimento como texto numa propriedade de dado, nenhum agente de inteligência artificial consegue subir na taxonomia para deduzir que uma trabeculectomia faz parte dos procedimentos antiglaucomatosos, nem cruzar eventos adversos de um colírio com a perda de campo na campimetria visual. Quem transforma tabelas isoladas numa rede navegável capaz de sustentar inferência e consultas de vários saltos são os relacionamentos binários direcionados entre recursos com identificadores próprios, as propriedades de objeto da OWL.

Na Lógica de Descrição, cada propriedade de objeto funciona como uma relação binária direcionada de um sujeito para um objeto, regulada por domínio na saída e imagem na chegada. Mas presta atenção, porque aqui mora o primeiro choque de cultura para quem veio do mundo SQL. Sob a Premissa de Mundo Aberto, domínio e imagem funcionam como motores de inferência, jamais como chaves estrangeiras que barram dado errado.

Olha o que acontece na prática. Se você declarar que a relação realizou exame tem domínio paciente e imagem exame oftalmológico, e o prontuário jogar no grafo uma ligação solta entre o registro 441 e a tomografia macular 88 sem declarar o tipo de nenhum dos dois, o raciocinador aceita o dado dando risada. Ele simplesmente deduz sozinho que o registro 441 é um paciente e que a tomografia 88 é um exame oftalmológico.

E tem uma armadilha ainda pior. Declarar mais de um domínio ou mais de uma imagem na mesma propriedade vira dor de cabeça na hora, porque a especificação RDFS e OWL interpreta múltiplos domínios como interseção, nunca como união. Se alguém disser que a propriedade tem lateralidade tem domínio exame oftalmológico e também domínio procedimento, o raciocinador conclui que todo item lateralizado é exame e procedimento ao mesmo tempo. Se as duas classes forem disjuntas, dá contradição imediata. Quando uma propriedade precisa aceitar domínios disjuntos, como acontece com localização no padrão W3C PROV-O, o jeito certo é usar uma união explícita ou criar uma superclasse comum, lembrando que união anônima sai fora do perfil OWL 2 RL.

### As regras algébricas das conexões

Além de tipar as pontas da aresta, a OWL 2 atribui características algébricas formais dentro da RBox, o componente relacional da base. Uma propriedade simétrica garante ida e volta sem duplicar triplas. No ambulatório de genética ocular ou estrabismo, declarar que compartilha variante genética ou que um laudo de campimetria é revisão alternativa de outro como relação simétrica permite achar o vínculo nas duas direções.

Já relações causais, de derivação ou de ordem no tempo exigem assimetria e irreflexividade. Isso proíbe logicamente que um laudo de retinografia derive de si mesmo ou que uma etapa do atendimento venha antes dela própria.

A transitividade propaga conexões por cadeias de qualquer tamanho. Seguindo a Relations Ontology, a RO, formalizada por Barry Smith e colegas em 2005 para o OBO Foundry, e o SNOMED CT, declarar parte anatômica de como transitiva faz com que uma lesão na mácula, que é parte da retina, que é parte do globo ocular, apareça automaticamente em buscas sobre o segmento posterior ou sobre o globo ocular inteiro. Junto com isso, cadeias de propriedades criam atalhos dedutivos, ligando prescrição de colírio mais alvo anatômico direto na aplicação do colírio, ou sala de atendimento mais setor direto no setor onde o exame ocorreu.

Existem também propriedades inversas, como prescreveu colírio e foi prescrito por. Só que vale ouvir o aviso do Apêndice B da recomendação W3C PROV-O: sair criando propriedade inversa para tudo atrapalha a interoperabilidade. Cada produtor de dados passa a escolher livremente qual lado prefere gravar, forçando qualquer consulta SPARQL sem raciocinador ligado a dobrar de tamanho com blocos de união ou caminhos inversos. Por isso, o PROV-O escolhe uma direção principal para gravar os dados e guarda o nome inverso apenas como metadado de orientação.

### O acidente silencioso da propriedade funcional

Agora chegamos no susto grande da RBox em produção: a propriedade funcional, aquela que garante no máximo um destino por sujeito. Por exemplo, exigir que um procedimento de catarata tenha um único olho alvo, ou que uma guia TISS tenha um único código de autorização principal.

Imagina que um bug de integração associe a mesma cirurgia de catarata tanto ao olho direito quanto ao olho esquerdo do paciente através dessa propriedade funcional. Como a OWL rejeita a Premissa de Nome Único, o raciocinador não para e não grita erro. Na lógica fria e cínica dele, o veredito é simples: se essa cirurgia só pode ter um olho alvo e você me mandou dois nomes de olhos, então esses dois nomes são o mesmo olho.

Sem dar um pio, o motor infere equivalência de identidade e funde o olho direito e o olho esquerdo do paciente numa única entidade lógica. O mesmo estrago acontece com uma propriedade inversa funcional quando dois pacientes diferentes herdam um identificador mal higienizado: o sistema funde dois prontuários inteiros, gerando um vazamento grave sob a LGPD. Só declarar explicitamente que os indivíduos são diferentes impede essa fusão silenciosa e obriga o raciocinador a acusar inconsistência. O erro mais perigoso da OWL não é aquele que derruba o servidor; é o que concorda com você em silêncio. Faz sentido?

Essas características algébricas ainda obedecem a uma regra global rígida para manter a decidibilidade da lógica SROIQ com domínios concretos. Propriedades transitivas ou que aparecem no lado direito de uma cadeia de propriedades são chamadas de papéis não simples e ficam proibidas de ser funcionais, inversas funcionais, irreflexivas, assimétricas ou de entrar em restrições de cardinalidade. Declarar parte anatômica de como transitiva e funcional ao mesmo tempo joga a ontologia direto no terreno indecidível da OWL 2 Full.

E tem outro custo escondido em grafos densos: materializar de forma exaustiva propriedades transitivas e o fechamento de igualdade cresce de forma quadrática na memória do triplestore. Em 2018, Joe Raad, Wouter Beek, Frank van Harmelen, Nathalie Pernelle e Fatiha Saïs mediram essa crise de identidade na Web de Dados, mostrando como links de igualdade propagam fusões falsas e explodem o banco. Em produção de larga escala, a equipe evita materializar fechamentos amplos de igualdade e usa caminhos de propriedade no SPARQL 1.1 com filtros contra auto-laços e contra nós em branco.

### Cinco jeitos de anotar contexto numa aresta

Tá, professor, mas e quando uma ligação clínica precisa carregar contexto? Tipo ligar um paciente a um colírio RxNorm especificando qual olho, qual posologia, qual médico prescreveu e qual o grau de certeza? Como toda propriedade de objeto na OWL é estritamente binária, existem cinco estratégias de reificação disputando esse espaço, e os testes comparativos de Kieffer e colaboradores mostraram uma diferença abismal de custo entre elas.

Na primeira estratégia, a reificação padrão do RDF, cada afirmação anotada exige cinco triplas, empurrando grafos de médio porte para mais de 61 milhões de triplas. Na segunda, as propriedades singleton, propostas por Vinh Nguyen, Olivier Bodenreider e Amit Sheth em 2014 na Universidade Estadual de Wright, o sistema cria um predicado exclusivo para cada ocorrência. No teste em GraphDB, isso destruiu os índices de predicados e fez o banco saltar de cerca de 6,4 gigabytes para 257 gigabytes. Na conta de padaria, você paga 40 vezes mais disco para guardar a mesmíssima informação clínica.

Na terceira estratégia, os grafos nomeados em TriG ou N-Quads, mantendo o disco perto de 6,4 gigabytes, o hospital ganha isolamento ótimo por paciente e proveniência em pacotes do PROV-O, mas perde precisão quando precisa anotar uma única aresta isolada. Na quarta, o padrão de qualificação n-ária do W3C, usado pelo PROV-O ou numa classe de evento como prescrição oftálmica, você mantém compatibilidade total com OWL 2 DL e propriedades funcionais para cada participante, ao preço de cuidar de propriedades inversas separadas por papel.

Na quinta estratégia, entra o RDF-star, incorporado ao padrão RDF 1.2 e ocupando cerca de 6,6 gigabytes no mesmo teste. Nele, triplas citadas entram direto como sujeito ou objeto, permitindo dizer, por exemplo, que o diagnóstico de glaucoma naquela observação foi atribuído à doutora Silva com certeza de 0,94. O RDF-star roda nos modos de asserção separada ou de grafo de propriedades e pode ser gerado de forma declarativa via RML-star em motores como o Morph-KGCstar, criado por Julián Arenas-Guerrero e colegas na Universidade Politécnica de Madri. Só precisa ter calma em produção, porque o suporte varia muito entre bancos: roda muito bem no GraphDB, perde fôlego em padrões aninhados no Stardog, não existe no Virtuoso clássico e raciocinadores OWL 2 anteriores ao RDF 1.2 ainda não conversam nativamente com triplas citadas.

No dia a dia integrando bancos relacionais e guias TISS e TUSS, essas conexões são mapeadas em R2RML por condições de junção, alternando entre virtualização OBDA no Ontop sob OWL 2 QL e materialização em RML ou RML-star. Nos dois caminhos, antes de agentes de inteligência artificial consultarem o grafo via servidores MCP somente leitura, um portão SHACL sob mundo fechado checa se as arestas críticas vieram certinhas, como exigir exatamente uma lateralidade entre olho direito e olho esquerdo. Mesmo assim, classes, atributos e relações bem tipados ainda não barram sozinhos combinações clinicamente absurdas. Falta a peça que transforma um vocabulário passivo num contrato lógico de verdade.

## Axiomas e o contrato lógico

Imagina que o hospital já montou a hierarquia de classes, gravou a pressão intraocular em milímetros de mercúrio tipados e criou as propriedades binárias de lateralidade. Mesmo com isso tudo no lugar, um vocabulário passivo com domínio e imagem não impede um módulo de ingestão ou um agente autônomo de tipar o mesmo globo ocular como olho direito e olho esquerdo, ligar uma facoemulsificação a uma estrutura fora do cristalino ou gravar duas lateralidades brigando na mesma tonometria.

Quem fecha essa porta são os axiomas. Na definição clássica de Thomas Gruber, em 1993 em Stanford, o mesmo pesquisador que anos depois liderou o desenvolvimento da assistente Siri antes de a Apple comprar o projeto em 2010, definição ampliada em 1998 por Rudi Studer, Richard Benjamins e Dieter Fensel, axiomas são sentenças lógicas sempre verdadeiras que restringem a interpretação dos termos e separam uma ontologia de verdade de um simples tesauro.

Sob a lógica decidível SROIQ com domínios concretos, um axioma funciona pela teoria dos modelos: uma interpretação só é modelo válido de uma ontologia quando satisfaz todos os axiomas ao mesmo tempo. E uma conclusão só é consequência lógica quando vale em todos os modelos admissíveis. É isso que permite a raciocinadores como o HermiT, baseado em hypertableaux e criado por Boris Motik e Ian Horrocks em Oxford, o Pellet, da Clark e Parsia originado em Maryland, o Fact Plus Plus em C mais mais, de Dmitry Tsarkov e Ian Horrocks em Manchester, e o ELK verificar consistência, satisfatibilidade, subsunção e realização.

Só que o jeito como esses axiomas agem muda da água para o vinho conforme o regime epistêmico escolhido. A OWL 2 vive sob a Hipótese do Mundo Aberto e sem suposição de nome único. Faltar uma tripla nunca significa que o fato é falso, mantendo a monotonicidade lógica, onde somar fatos novos nunca derruba deduções anteriores, e dois identificadores distintos podem apontar para o mesmo objeto até alguém declarar que são diferentes.

No extremo oposto, bancos relacionais, Datalog e W3C SHACL seguem a Hipótese do Mundo Fechado, formalizada por Raymond Reiter em 1978 na Universidade da Colúmbia Britânica no artigo On Closed World Data Bases por meio da Negação por Falha, somada à suposição estrita de nome único. Se um campo obrigatório faltou no grafo, o registro é barrado na hora. Já os bancos de grafos de propriedades como o Neo4j priorizam travessias locais rápidas com pares chave e valor, abrindo mão de axiomas padronizados para restringir modelos.

Para equilibrar expressividade e velocidade, a OWL 2 recortou três perfis que rodam em tempo polinomial. A OWL 2 EL, baseada na lógica EL mais mais, serve para grandes hierarquias biomédicas com interseção e restrição existencial. A OWL 2 QL, baseada na família DL-Lite criada em 2007 na Universidade Sapienza de Roma por Diego Calvanese, Giuseppe De Giacomo, Domenico Lembo, Maurizio Lenzerini e Riccardo Rosati, entrega complexidade de dados na classe AC zero para reescrever SPARQL em SQL direto sobre bancos relacionais sem duplicar dados. E a OWL 2 RL reduz axiomas a regras de encadeamento direto para motores de regras escaláveis. Acima deles, OWL 2 DL custa tempo exponencial no pior caso e OWL 2 Full cruza para o lado indecidível.

Na produção do hospital oftalmológico, esses axiomas ficam gravados na TBox alinhada ao SNOMED CT. Você escreve que toda facoemulsificação precisa ter o cristalino como sítio anatômico, que olho direito e olho esquerdo são disjuntos e que a lateralidade é funcional. E para impedir que uma contradição acidental derrube a lógica inteira em produção, as esteiras de integração contínua rodam validadores de consistência e scanners de armadilhas como o OOPS, o OntOlogy Pitfall Scanner, criado em 2014 na Universidade Politécnica de Madri por María Poveda-Villalón, Asunción Gómez-Pérez e Mari Carmen Suárez-Figueroa, que catalogou mais de 40 armadilhas clássicas como domínios múltiplos em interseção, falta de disjunções e inversas redundantes.

### Três brechas clínicas fechadas pelos axiomas

Olhando de perto, os axiomas fecham três brechas bem concretas no hospital. A primeira é a definição semântica de termos por equivalência, que permite classificar automaticamente um paciente com hipertensão ocular assim que ele apresenta uma tonometria com pressão elevada.

Mas aqui existe um limite matemático sutil que derruba muita modelagem ingênua: a propriedade de modelo em árvore das Lógicas de Descrição, caracterizada por Moshe Vardi em 1996. Restrições existenciais aninhadas geram indivíduos anônimos independentes em galhos separados da árvore e não fecham diamantes de correferência.

Traduzindo para o consultório: em OWL pura, você consegue dizer que o paciente tem pressão intraocular alta em algum olho e escavação do nervo óptico em algum olho, mas a expressão de classe sozinha não garante que os dois achados estejam no mesmo olho. Para fechar esse diamante sem perder a decidibilidade, o engenheiro usa grupos de relacionamento do SNOMED CT ou regras externas DL-safe em SWRL, a Semantic Web Rule Language, cuja integração decidível com OWL foi formalizada em 2005 por Boris Motik, Ulrike Sattler e Rudi Studer restringindo as variáveis apenas a indivíduos nomeados na ABox. Você está entendendo como a matemática dita o desenho da regra?

A segunda brecha são os axiomas de disjunção, impedindo que setores ou estruturas anatômicas se misturem, como os quatro ambulatórios e os dois olhos. Vale notar um detalhezinho de complexidade: a OWL 2 EL aceita disjunção restrita entre classes atômicas mantendo tempo polinomial, enquanto disjunções arbitrárias e negação geral em OWL 2 DL empurram o cálculo para o terreno exponencial dos algoritmos de tableaux e hypertableaux.

A terceira brecha são as restrições de cardinalidade, inclusive cardinalidades qualificadas, que dizem quantos alvos um indivíduo deve referenciar, sempre exigindo papéis simples fora de cadeias ou transitividade. E é justamente na cardinalidade que o choque entre OWL e SHACL fica escancarado.

Pega a regra clínica que exige exatamente um olho submetido ao procedimento. Se o prontuário chegar sem o campo de olho preenchido, o SHACL barra na hora porque violou contagem mínima de um, enquanto o raciocinador OWL aceita tudo como consistente supondo que o olho existe em algum lugar fora do arquivo. No caso inverso, se chegarem dois identificadores de olho para o mesmo procedimento, o SHACL dispara erro por passar da contagem máxima de um, enquanto a OWL funde os dois identificadores silenciosamente e só reclama se houver uma declaração prévia dizendo que eles são diferentes. Dois padrões do mesmo consórcio W3C lendo o mesmo prontuário e chegando a vereditos opostos.

Na prática hospitalar, os dois padrões trabalham juntos. Na porta de entrada sob mundo fechado, formas SHACL exigem código TUSS como texto, contagem exata de um, lateralidade válida entre olho direito, olho esquerdo ou ambos os olhos e propriedades incompatíveis disjuntas. Respeitando o resultado de complexidade de Oudshoorn, Ortiz e Šimkus de 2026, o hospital materializa a inferência OWL offline num grafo nomeado dedicado antes de acionar validadores como pySHACL ou Apache Jena, ou compila axiomas via ShacOWL.

Por fim, em filtros SPARQL e regras SHACL-SPARQL rodando sobre históricos clínicos cheios de buracos, a equipe exige checagem explícita de variável vinculada junto de blocos opcionais. Isso impede que um campo vazio vire um falso silencioso quando na verdade é indeterminado, sempre amarrando ausências validadas a metadados temporais em PROV-O. Só que toda essa engrenagem lógica ainda precisa enfrentar o teste mais duro: o momento em que os dados bagunçados de pacientes reais entram na ABox.

## Quando os dados reais entram na ABox

No dia a dia do ambulatório de glaucoma, da farmácia hospitalar e do centro de procedimentos, existe uma verdade simples que costuma sumir nos slides de conferência. Nenhuma enfermeira pinga colírio num conceito abstrato, e nenhum médico faz incisão corneana numa categoria taxonômica.

Tudo o que importa para a segurança do paciente e para o caixa do hospital mora nos indivíduos, também chamados de instâncias ou particulares. A paciente Maria Silva é um indivíduo concreto que instancia a classe de pacientes. O olho esquerdo dela, anatomicamente irrepetível e distinto do olho direito, é outro indivíduo. A pressão intraocular de 24 milímetros de mercúrio aferida por tonometria de aplanação às duas e meia da tarde no consultório 4 é um evento único no tempo e no espaço. O frasco de maleato de timolol a 0,5 por cento dispensado na farmácia e a guia ligada ao código TUSS no padrão TISS são instâncias específicas que sustentam tanto a assistência quanto a auditoria.

No formalismo das Lógicas de Descrição da OWL 2, esses indivíduos formam a ABox, a caixa assertiva, que é o componente extensional da base de conhecimento. Ela se constrói com dois tipos finitos de declarações: afirmações de conceito, dizendo a qual classe um indivíduo pertence, e afirmações de papel, ligando dois indivíduos por uma relação. Na teoria dos modelos, a interpretação satisfaz essas declarações quando o indivíduo pertence de fato ao conjunto daquela classe e quando o par de indivíduos pertence de fato àquela relação.

Embora os indivíduos fiquem normalmente na ABox, a lógica SROIQ com domínios concretos deixa puxar instâncias para dentro de definições de classe usando nominais, montando enumerações fechadas como exigir que a lateralidade seja especificamente o indivíduo olho direito. Só que esse recurso tem um custo real no algoritmo: os nominais, que são justamente o O da sigla, rompem localmente a propriedade de modelo em árvore e exigem bloqueios específicos nos algoritmos de tableaux para evitar geração infinita de nós.

Além disso, a literatura do Semantic Units Framework, proposto por Lars Vogt na TIB Hannover, na Alemanha, aponta um limite expressivo curioso da OWL clássica. Afirmações existenciais sobre instâncias ainda não especificadas, como um foco indeterminado de neovascularização retiniana visto numa angiografia, acabam presas em nós em branco e restrições de classe em vez de virar unidades semânticas endereçáveis e versionáveis de primeira classe.

### O problema dos nós em branco e a escala da ABox

Na camada de produção em RDF 1.1, recomendação W3C de 2014, cada indivíduo da ABox ganha corpo com identificadores ancorados em padrões internacionais. O atendimento da paciente Maria Silva, com identificador 98421 traço 0, conecta-se ao exame com código LOINC 56844 traço 4, lateralidade de olho direito, valor numérico de 24 milímetros de mercúrio na unidade UCUM, ao diagnóstico codificado no SNOMED CT como 77075001, à prescrição RxNorm 197696 de maleato de timolol e à guia TISS e TUSS.

Só que, dentro da estrutura de quantidade do padrão FHIR, mora uma armadilha silenciosa de engenharia de dados: os nós em branco. Como esses nós anônimos têm escopo existencial limitado a um único grafo RDF e não carregam identidade persistente entre versões, qualquer comparação longitudinal entre retratos sucessivos do prontuário falha. O algoritmo simplesmente não tem chave estável para saber se o nó anônimo zero de janeiro corresponde ao nó anônimo sete de março.

Para garantir rastreabilidade clínica e auditoria sob a LGPD, a recomendação W3C RDF 1.1 padronizou a skolemização, que substitui nós em branco por identificadores determinísticos padronizados. Outra rota consolidada é enriquecer nós com propriedades inversas funcionais, estratégia usada no sistema de versionamento ontológico SemVersion, criado por Max Völkel e Tudor Groza em 2006 no instituto AIFB, em Karlsruhe.

E na escala real da ABox, os dois grandes dilemas de persistência voltam com tudo. Primeiro, quando o hospital leva instâncias RDF e OWL para um banco LPG como o Neo4j, usando Cypher ou a norma internacional ISO IEC 39075 GQL, a transformação PGT com conversão de tipos em rótulos achata a tipagem desconectada da TBox e perde anotações RDF-star em cima de literais, como dizer que aqueles 24 milímetros de mercúrio foram medidos pelo tonômetro 04. Manter esses metadados obriga a migrar para a estratégia RPT, pagando mais vértices em disco.

Do mesmo jeito, eventos n-ários complexos, como um procedimento de catarata que reúne médico, paciente, lateralidade, lente intraocular e registro de lote na Agência Nacional de Vigilância Sanitária, a Anvisa, criada pela Lei número 9.782 em 1999, escapam da verbosidade quádrupla da reificação clássica adotando uma classe de evento intermediária no estilo PROV-O ou triplas citadas em RDF-star.

O segundo dilema é escolher entre materializar e virtualizar diante do volume real de prontuários. Materializar com mapeamentos declarativos RML sobre fluxos JSON FHIR e XML TISS pré-calcula junções pesadas no triplestore. Em contrapartida, virtualizar via OBDA no Ontop sobre mapeamentos W3C R2RML evita duplicar centenas de milhões de observações clínicas em disco e facilita cumprir pedidos de retificação e descarte exigidos pela LGPD.

Em qualquer um dos caminhos, a regra de ouro na borda continua intacta: fechar a entrada com SHACL sob mundo fechado antes da materialização OWL, aproveitando o limite polinomial na complexidade de dados sobre Horn-ALCHIQ ou OWL EL reduzido demonstrado por Oudshoorn, Ortiz e Šimkus em 2026, e isolar instâncias validadas e trilhas PROV-O em grafos nomeados separados para agentes de GraphRAG consultarem via MCP. Mas, depois de empilhar tanta sigla, tanta prova de complexidade e tanto cuidado de borda, sobra uma pergunta bem honesta que qualquer gestor de TI hospitalar faria na mesa de café.

## Vale a pena ou o SQL dá conta

Olhando de fora, dá perfeitamente para entender por que a imensa maioria dos hospitais brasileiros continua rodando em tabelas SQL planas, campos de texto livre e dezenas de scripts de auditoria escritos na correria. E não é por preguiça, tá?

Os motivos práticos são reais e pesados. Montar e manter uma TBox coerente exige profissionais raros no mercado. O prazo de implantação de um prontuário novo raramente espera meses de alinhamento com BFO, SNOMED CT, LOINC e RxNorm. Além disso, consultas simples de cadastro respondem em milissegundos num banco relacional comum sem precisar de raciocinador nenhum.

E convenhamos: nenhum padrão semântico resolve a vida sozinho. A OWL é aberta demais para barrar formulário incompleto. O SHACL não infere hierarquia clínica sem custo exponencial. O RDF-star roda em velocidades bem diferentes entre GraphDB, Stardog e Virtuoso. E a virtualização OBDA sofre quando a consulta vira um emaranhado de junções num banco legado.

Nenhuma dessas restrições some com discurso bonito. Se a clínica é pequena, faz poucos exames padronizados e quase não tem integração automática com agentes de inteligência artificial, montar uma pilha inteira de OWL 2 DL, SHACL e triplestore distribuído provavelmente vai custar mais caro do que o probleminha que ela tenta resolver.

O ponto de virada aparece quando o volume de procedimentos dispara, as tabelas TUSS mudam a cada semestre, as glosas de OPME corroem a margem e a instituição coloca agentes autônomos ou fluxos de GraphRAG para ler prontuários heterogêneos. A partir desse patamar, ignorar a separação entre classes, propriedades, axiomas e instâncias não economiza complexidade. Só empurra essa complexidade para o lugar mais caro de manter, espalhada em filtros SQL duplicados, planilhas de conferência manual e falhas silenciosas que ninguém enxerga até o lote voltar glosado ou o agente misturar dois registros.

No fim das contas, tudo volta àquele paciente das nove e quinze da manhã com 24,5 milímetros de mercúrio no olho direito e um frasco de timolol na mão. Entre a bagunça viva de um hospital real e o rigor frio da lógica formal, não existe ferramenta mágica que zere o atrito. Existe apenas a escolha consciente de onde pagar a conta, se na definição explícita das peças antes da carga de dados ou no retrabalho silencioso de consertar um banco que confunde o código do exame com o olho do paciente.
