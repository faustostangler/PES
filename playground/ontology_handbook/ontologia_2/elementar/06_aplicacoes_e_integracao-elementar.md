**Palavra-chave foco**: ontologias e grafos de conhecimento na saúde
**Palavras-chave secundárias**: Web Semântica hospitalar, interoperabilidade FHIR openEHR SNOMED CT, RDF SPARQL vs Neo4j Cypher, GraphRAG camada semântica MCP
**Title Tag SEO**: Ontologias na Saúde: Por Que Sistemas Médicos Não Conversam
**Slug**: ontologias-grafos-conhecimento-saude-interoperabilidade-graphrag
**Meta Description**: Após US$ 35 bilhões gastos em prontuários digitais nos EUA, dados médicos seguem presos em silos e IAs erram 69% das consultas SQL. Entenda o porquê.

# Ontologias, Grafos de Conhecimento e IA na Saúde: Por Que Sistemas Hospitalares Ainda Não Conversam

Em um hospital oftalmológico comum, duas letras inocentes podem significar olho direito na ficha do ambulatório de glaucoma e outros débitos na planilha do setor financeiro. O paciente entra para medir uma pressão intraocular de 24 mmHg no olho direito e 17 mmHg no olho esquerdo, faz tomografia de retina em um aparelho, recebe colírio na farmácia e agenda cirurgia no centro cirúrgico.

Em cada sala, ele vira um número diferente em um banco que ignora o banco da sala ao lado.

Pior que isso: esse caos de bastidor está longe de ser um descuido isolado de clínicas pequenas. Nos Estados Unidos, o governo federal despejou mais de US$ 35 bilhões desde 2009 para digitalizar prontuários hospitalares, e os dados continuaram trancados em ilhas incompatíveis.

Na saúde suplementar brasileira, falhas de codificação e desconexão entre atendimento e cobrança alimentam glosas financeiras que ultrapassam com frequência 15% do valor apresentado, o que significa R$ 15 retidos em disputa manual a cada R$ 100 faturados.

Para completar, a corrida pela inteligência artificial vendeu uma promessa sedutora para resolver a bagunça de uma vez: jogar evoluções médicas e tabelas em buscadores vetoriais ou mandar modelos de linguagem escreverem SQL direto sobre o banco do hospital.

Nos testes independentes do benchmark Spider 2.0 em 2025, a geração direta de SQL sobre esquemas corporativos extensos não passou de 31% de acurácia, errando quase sete em cada dez perguntas reais e inventando caminhos de junção com aparência convincente.

Então por que décadas de software hospitalar, padrões internacionais e inteligência artificial ainda tropeçam em uma pergunta clínica básica sobre um único paciente? E o que precisa existir debaixo do capô, entre Web Semântica, terminologias médicas, bancos de grafos e camadas de controle, para que sistemas e agentes autônomos parem de adivinhar?

## Por que os sistemas de um hospital falam línguas incompatíveis (e quem lucra com isso)?

Quando uma equipe tenta ligar uma camada semântica em produção dentro de um hospital oftalmológico, o primeiro muro aparece na própria mecânica dos sistemas transacionais. O banco relacional legado do ambulatório de glaucoma grava medições seriadas de pressão intraocular (PIO) obtidas por tonometria usando chaves primárias inteiras autoincrementais que só fazem sentido dentro daquela tabela específica.

Ao lado dele, o tomógrafo de coerência óptica (OCT), como os modelos Heidelberg Spectralis ou Zeiss Cirrus, e o campímetro computadorizado do setor de retina exportam laudos em arquivos JSON e XML com esquemas proprietários definidos pelo fabricante do aparelho.

No mesmo corredor físico, a farmácia hospitalar controla a dispensação de colírios hipotensores em planilhas CSV planas, enquanto o centro cirúrgico administra reservas de salas, lotes de lentes intraoculares (OPME) e guias TISS/TUSS em módulos separados.

Pensa bem no que acontece quando o mesmo paciente sai do ambulatório de estrabismo para uma avaliação retiniana pré-operatória. Sem identificadores globalmente únicos, a sigla `OD` depende de convenções implícitas da coluna onde foi digitada. O paciente acumula prontuários duplicados entre atendimento e faturamento, e ninguém consegue reconstruir sua trajetória clínica sem cruzar arquivos na mão.

Se a equipe de tecnologia tenta ligar tudo isso na força bruta, cai na matemática cruel das integrações ponto a ponto. Para conectar `N` sistemas independentes, o número de pontes sob medida cresce segundo a fórmula `N(N-1)/2`. Em um hospital com 10 sistemas, são 45 conectores; quando esse parque sobe para 20 equipamentos e módulos, o time precisa sustentar 190 pontes frágeis, todas vulneráveis a qualquer alteração de esquema DDL (*Data Definition Language*).

A engenharia de sistemas chama a raiz desse problema de descompasso de impedância semântica, somado ao custo marginal crescente da tradução bilateral. Toda vez que duas aplicações trocam dados sem um vocabulário intermediário canônico, programadores escondem regras de interpretação clínica dentro de scripts procedurais de extração, transformação e carga (ETL).

O resultado é uma verdadeira **esclerose de conector**: o esforço de manutenção cresce de forma quadrática com cada aparelho novo, drenando o orçamento de tecnologia para remendar scripts quebrados após cada atualização de firmware de um tomógrafo.

Só que essa opacidade raramente nasce por acidente técnico. Fabricantes de aparelhos diagnósticos e fornecedores de prontuários eletrônicos legados colhem receitas recorrentes de aprisionamento tecnológico (*vendor lock-in*), vendendo módulos pagos de integração proprietária e empurrando a conta da reconciliação para o hospital. Resistir a identificadores abertos e exportações padronizadas protege margens de serviço e torna a troca de fornecedor cara demais para qualquer diretoria encarar.

O papel fala em inovação; o contrato cobra pedágio por cada arquivo exportado.

Para furar esse bloqueio sem jogar fora os sistemas transacionais que mantêm o hospital de pé, a engenharia recorre aos quatro princípios dos Dados Conectados (*Linked Data*), formulados em 2006 por Tim Berners-Lee.

O cientista da computação britânico que inventou a World Wide Web, e que em 1976 montou seu primeiro computador na Universidade de Oxford com um ferro de solda, portas lógicas TTL, um processador M6800 e uma televisão antiga, consolidou essas diretrizes em 2010 no esquema de cinco estrelas para Dados Abertos Conectados (LOD, *Linked Open Data*).

Em língua portuguesa, essa sistematização ganhou corpo em 2015 com Seiji Isotani, pesquisador da Universidade de São Paulo em São Carlos, e Ig Ibert Bittencourt na obra *Dados Abertos Conectados*.

A genealogia intelectual dessa ideia, aliás, é bem mais antiga do que o manifesto de 2001 publicado na revista *Scientific American* por Berners-Lee, James Hendler e Ora Lassila.

Ela conversa diretamente com o *Memex* imaginado por Vannevar Bush em 1945, o projeto *Xanadu* de Ted Nelson nos anos 1960, as redes semânticas de Ross Quillian em 1968, os *frames* de Marvin Minsky em 1974 e o formalismo KL-ONE proposto por Ronald Brachman em 1977.

A história popular gosta de concentrar o crédito em um único gênio solitário, mas a infraestrutura normativa exigiu o trabalho miúdo de engenheiros como Ralph Swick e Ora Lassila na primeira especificação do RDF em 1999, sob o guarda-chuva do W3C (*World Wide Web Consortium*), fundado em 1994 no Massachusetts Institute of Technology, em Cambridge, vizinho à Universidade Harvard de 1636.

Na prática, a mecânica dos Dados Conectados resolve o caos da sigla `OD` de forma direta. Cada entidade clínica, anatômica ou administrativa recebe um Identificador Internacionalizado de Recurso (IRI, padronizado pela RFC 3987 em extensão à RFC 3986), globalmente único e acessível via HTTP.

Quando alguém consulta esse endereço, o servidor usa negociação de conteúdo pelo cabeçalho `Accept`: se o pedido vem de um navegador humano, entrega uma página HTML; se vem de um agente de software, devolve dados estruturados no padrão W3C Resource Description Framework (RDF 1.1, consolidado em 2014).

Existe até uma sutileza filosófica que precisou virar regra de protocolo para evitar confusão entre um paciente de carne e osso e o arquivo digital que fala sobre ele. Em junho de 2005, em Edimburgo, o grupo técnico do W3C selou a decisão *httpRange-14*, detalhada em 2008 nas diretrizes *Cool URIs for the Semantic Web*.

Recursos reais que não são documentos respondem com redirecionamento `HTTP 303 See Other` apontando para a ficha descritiva, ou usam identificadores com fragmento `#` resolvidos pelo próprio cliente.

Sob o capô matemático, um grafo RDF reduz qualquer fato a triplas atômicas `(s, p, o)` retiradas do produto cartesiano `(I U B) x I x (I U B U L)`. Aqui, `I` reúne os IRIs, `B` representa os nós em branco (*blank nodes*) e `L` guarda literais tipados por XML Schema Datatypes, como `xsd:decimal` e `xsd:dateTime`, ou marcados por idioma via `rdf:langString`.

Como um IRI carrega identidade global por definição, duas ocorrências do mesmo identificador em bancos separados apontam para exatamente o mesmo referente no mundo real.

Ou seja: fundir dados de dois sistemas deixa de exigir dezenas de rotinas artesanais de deduplicação e vira uma simples união conjuntista de triplas. Essa mesma cola permite conectar registros locais a grandes bases públicas da LOD Cloud, como a DBpedia (lançada em 2007 a partir da Wikipédia), a Wikidata (inaugurada em 2012 pela Wikimedia Foundation) e o BioPortal, repositório de ontologias biomédicas mantido pelo National Center for Biomedical Ontology na Universidade de Stanford.

Só que colocar etiquetas globais em triplas resolve apenas a primeira metade do problema. Assim que o hospital tenta ensinar a máquina a raciocinar sobre doenças, anatomia e procedimentos médicos, bate de frente com um muro matemático que derruba sistemas inteiros se for ignorado.

## Qual é o limite lógico entre expressividade e velocidade em ontologias clínicas?

Em cima da camada básica de triplas RDF, a pilha do W3C organiza vocabulários mínimos em RDFS (`rdfs:subClassOf`, `rdfs:domain`, `rdfs:range`) e reserva a lógica pesada para a Web Ontology Language (OWL 2, recomendada em 2009 após a primeira versão de 2004).

Os alicerces formais em Lógicas de Descrição, divididos entre camada terminológica (TBox), hierarquia de relações (RBox) e fatos instanciados (ABox), vêm diretamente do trabalho de Franz Baader, Ian Horrocks (cientista de Oxford criador do raciocinador FaCT e coautor do padrão OWL) e Ulrike Sattler.

É exatamente nesse degrau que aparece uma lei física da computação, formalizada em 1984 por Ronald Brachman e Hector Levesque: existe um compromisso implacável entre expressividade representacional e tratabilidade computacional. Quanto mais liberdade lógica você entrega à linguagem para descrever nuances médicas, mais caro e lento fica provar se a base faz sentido.

No corredor de um hospital, escolher o dialeto errado decide se o prontuário responde em milissegundos ou congela o servidor em tempo exponencial.

Veja o contraste entre as variantes da própria OWL 2. A OWL 2 Full, com semântica baseada em RDF, libera praticamente qualquer liberdade sintática, inclusive tratar classes como instâncias de outras classes. O preço é pesado: ela sacrifica a decidibilidade, o que significa que nenhum algoritmo no planeta garante terminar uma verificação de consistência em tempo finito.

Para recuperar a decidibilidade, entra a OWL 2 DL, sustentada pela lógica `SROIQ(D)`, que proíbe construções perigosas como misturar propriedades transitivas dentro de restrições de cardinalidade. Mesmo domada, a OWL 2 DL ainda carrega complexidade de pior caso N2EXPTIME-completa, pesada demais para rodar sem filtro sobre milhões de atendimentos. A engenharia hospitalar precisa, então, escolher entre três perfis tratáveis da OWL 2, cada um desenhado para uma tarefa específica.

O perfil OWL 2 EL restringe o vocabulário a quantificadores existenciais e interseções de classes, permitindo que raciocinadores baseados em saturação por regras de completude, como o ELK, classifiquem terminologias médicas gigantescas em tempo polinomial na memória principal.

Já o perfil OWL 2 QL, nascido da família *DL-Lite* formalizada em 2007 por Diego Calvanese (professor da Universidade Livre de Bozen-Bolzano, na Itália, cidade alpina cujo estatuto bilíngue remonta às disputas pós-1918) e colaboradores, elimina construtos que exigem inferência sobre dados materializados para assegurar complexidade de dados em AC0, possibilitando traduzir consultas SPARQL direto em uniões de consultas SQL conjuntivas sobre bancos relacionais comuns.

Por fim, o perfil OWL 2 RL aproxima a lógica de descrição da programação lógica Datalog, permitindo materializar inferências em lote por encadeamento direto de regras sobre grafos já gravados em disco.

Mesmo acertando o perfil lógico, duas armadilhas conceituais costumam explodir projetos corporativos antes da primeira semana em produção.

A primeira é o choque entre a Suposição de Mundo Aberto (OWA, *Open World Assumption*) da OWL e a Suposição de Mundo Fechado (CWA, *Closed World Assumption*), formalizada em 1978 por Raymond Reiter (cientista da computação da Universidade de Toronto, pioneiro no raciocínio não monotônico e nos bancos dedutivos) em linha com o modelo relacional criado por Edgar Codd em 1970.

Pensa bem no perigo disso dentro de um centro cirúrgico. Sob a OWA monotônica, somada ao fato de a OWL rejeitar a Suposição de Nome Único (UNA, *Unique Name Assumption*), a ausência de uma tripla informando se a cirurgia de catarata será no olho direito ou no esquerdo indica apenas que o sistema ainda desconhece o dado, jamais que a ficha está incompleta.

Pior que isso: se dados sujos violarem uma propriedade funcional (`owl:FunctionalProperty`), um raciocinador OWL sem UNA funde silenciosamente dois IRIs distintos de pacientes via `owl:sameAs`, em vez de disparar um alerta de erro. Dois seres humanos diferentes viram um único registro contaminado sem disparar um único alerta no sistema.

Do outro lado, sob a CWA dos bancos tradicionais, tudo o que não está gravado é tratado como falso por negação como falha (*Negation as Failure*).

Para conciliar os dois mundos sem mutilar a semântica clínica, a engenharia aplica o padrão de **fechamento localizado**: a TBox permanece em mundo aberto sob OWL para preservar expressividade terminológica e descoberta de subclasses, enquanto a porta de entrada transacional fica blindada sob CWA pela linguagem W3C SHACL (*Shapes Constraint Language*, recomendada em 2017) ou por ShEx (*Shape Expressions*), barrando registros omissos antes que toquem o grafo.

A segunda divergência coloca o ecossistema RDF/SPARQL frente a frente com os Bancos de Grafos de Propriedades Rotulados (LPG, *Labeled Property Graphs*), liderados por motores como o Neo4j (consultado via Cypher ou pelo padrão ISO/IEC 39075 GQL de 2024). Os LPGs entregam adjacência livre de índice (*index-free adjacency*), correndo por caminhos profundos em frações de milissegundo e colando pares chave-valor direto nas arestas.

Em contrapartida, carecem de IRIs globais, separação nativa entre TBox e ABox e inferência dedutiva padronizada, deixando a porta aberta para deriva silenciosa de esquema (*schema drift*) sempre que duas equipes gravam atributos com nomes ligeiramente diferentes.

Quando um grafo RDF precisa qualificar afirmações com metadados sobre a aresta, como o grau de confiança ou o aparelho de medição usado, a escolha da técnica pesa direto no disco e na latência. A reificação clássica do W3C (`rdf:Statement`) multiplica por cinco o volume de triplas e castiga as junções.

As propriedades *singleton* (`rdf:singletonPropertyOf`, propostas por Vinh Nguyen e colaboradores em 2014) criam um predicado único por relação, pulverizando a cardinalidade e inflando índices.

Por isso, a preferência em produção recai sobre o encapsulamento em Named Graphs (formulados por Jeremy Carroll e colaboradores em 2005) ou sobre a extensão RDF-star, incorporada ao candidato RDF 1.2 a partir dos trabalhos de Olaf Hartig, pesquisador da Universidade de Linköping, na Suécia.

Ainda assim, experimentos empíricos publicados em 2022 por Shahrzad Khayatbashi, Sebastián Ferrada e Olaf Hartig, e também por Ghadeer Abuoda e colaboradores no mesmo ano, comprovaram perdas inevitáveis na conversão entre RDF-star e LPG: estratégias preservadoras de topologia (RPT) enchem o grafo de nós auxiliares para literais e metadados, enquanto estratégias focadas em propriedades de nós (PGT, padrão no plugin Neosemantics) compactam literais dentro dos vértices, mas jogam fora etiquetas de idioma, tipagem XSD estrita e proveniência sobre valores literais.

Nesse ponto, vale fazer a pergunta incômoda que quase nenhum manual acadêmico responde direito: se os padrões do W3C são tão elegantes, por que a adoção corporativa da Web Semântica ficou praticamente congelada entre 2005 e 2018? Três hipóteses disputam essa explicação. A primeira culpa a lentidão dos raciocinadores OWL em larga escala.

A segunda aponta um desalinhamento econômico cru: quem produz os dados paga sozinho a conta da modelagem semântica, enquanto consumidores externos colhem o ganho da interoperabilidade. A terceira atribui o bloqueio ao atrito cognitivo entre pensar em triplas sob mundo aberto e a cultura cotidiana de programadores acostumados a documentos JSON e APIs REST.

O teste empírico que desempata essa disputa aconteceu depois de 2011, quando Google, Bing e Yahoo lançaram o Schema.org usando sintaxe JSON-LD. Bastou os buscadores amarrarem a marcação semântica direto ao ranqueamento comercial e à visibilidade de tráfego para que milhões de portais adotassem dados estruturados em poucos anos. Esse resultado enfraquece a desculpa puramente computacional e reforça o peso dos incentivos econômicos e da ergonomia de desenvolvimento.

Padrão semântico só escala quando devolve dinheiro ou reduz risco para quem tem o trabalho de publicar o dado.

Sabendo disso, como um hospital real traduz décadas de tabelas SQL legadas, arquivos JSON de tomógrafos e planilhas CSV da farmácia para um grafo confiável sem reescrever seus sistemas e sem deixar uma IA improvisar no meio do caminho?

## Como transformar bancos legados em grafos determinísticos sem reescrever o hospital?

A lição de 2011 cobra uma disciplina rígida na hora de colocar um hospital oftalmológico em produção: modelos de linguagem probabilísticos ficam estritamente fora do fluxo transacional em tempo real. Quem traduz dados clínicos vivos são linguagens declarativas determinísticas, onde a mesma entrada sempre gera exatamente a mesma saída.

Para as tabelas SQL homogêneas do ambulatório de glaucoma e do setor de faturamento, entra a recomendação W3C R2RML (*RDB to RDF Mapping Language*, publicada em 2012 sob o prefixo `rr:`).

Em documentos escritos em sintaxe Turtle, cada regra `rr:TriplesMap` combina três peças mecânicas: uma fonte relacional (`rr:logicalTable` via `rr:tableName` ou `rr:sqlQuery`), um mapa de sujeito (`rr:subjectMap` montando IRIs determinísticas com `rr:template` a partir da chave primária da medição e atribuindo classe via `rr:class oft:Tonometria`) e mapas de predicado-objeto (`rr:predicateObjectMap`) que resolvem chaves estrangeiras usando `rr:RefObjectMap` e `rr:joinCondition`.

O problema é que o R2RML foi desenhado assumindo iteração linha a linha sobre um único banco relacional via ODBC ou JDBC. Ele não alcança sozinho os arquivos JSON cuspidos pelos tomógrafos de OCT, os laudos XML de campimetria ou os CSVs soltos da farmácia.

Para cobrir essa fauna heterogênea, entra a linguagem RML (*RDF Mapping Language*, prefixo `rml:`), criada em 2014 por Anastasia Dimou e Ruben Verborgh no grupo IDLab da Universidade de Gante e do instituto imec, na Bélgica.

O RML generaliza `rr:LogicalTable` para `rml:LogicalSource`, introduz iteradores explícitos como `rml:iterator "$.exames[*]"` com expressões `ql:JSONPath` ou `ql:XPath`, habilita etiquetas dinâmicas de idioma via `rml:LanguageMap` e permite limpeza de dados em linha através de funções FnO (*Function Ontology*) ou FunUL. Quando o hospital esbarra em bancos NoSQL documentais e listas ordenadas, extensões como o xR2RML (proposto por Franck Michel e colaboradores em 2015) fecham a lacuna.

Já o RML-star, executado em motores particionados como o Morph-KGCstar (que divide regras de mapeamento em grupos disjuntos para evitar estouro de memória), gera diretamente triplas citadas como `<< hosp:obs_pio_01 hosp:valorPIO "26.0"^^xsd:decimal >> prov:wasGeneratedBy hosp:TonometroGoldmann_03.`.

Na hora de executar esses mapeamentos, a equipe enfrenta uma bifurcação técnica central: virtualização ou materialização. Na virtualização, batizada de OBDA (*Ontology-Based Data Access*) ou VKG (*Virtual Knowledge Graphs*), motores como Ontop ou Mastro deixam os registros intactos nas tabelas originais e executam um roteiro em quatro estágios.

Primeiro, a consulta SPARQL é expandida pelos axiomas da TBox em OWL 2 QL; segundo, o motor desdobra os padrões expandidos contra as regras R2RML, criando uma árvore de consultas SQL intermediárias; terceiro, o otimizador elimina junções redundantes usando restrições de integridade do banco e expressões inversas declaradas em `rr:inverseExpression`; quarto, o SQL limpo roda direto no banco de dados tradicional.

Essa escolha entrega frescor instantâneo para agendas cirúrgicas e estoques da farmácia, além de respeitar o princípio de minimização de dados da Lei Geral de Proteção de Dados (LGPD, Lei nº 13.709 de 2018, em vigor desde 2020) por evitar cópias físicas duplicadas. Em contrapartida, fica presa à expressividade mais modesta do perfil OWL 2 QL e sofre picos de latência quando `rr:RefObjectMap` dispara junções pesadas.

Do outro lado, a materialização em lote via R2RML ou RML para um *triplestore* dedicado como Ontotext GraphDB, Stardog, OpenLink Virtuoso, Apache Jena ou Oxigraph libera inferência pré-computada em OWL 2 EL ou RL e entrega travessias de múltiplos saltos em frações de segundo para sistemas de GraphRAG, cobrando em troca janelas de consistência eventual e pipelines incrementais de atualização.

Na configuração híbrida adotada no hospital, modelos de linguagem trabalham apenas em tempo de projeto, sugerindo alinhamentos iniciais entre colunas legadas e a TBox dentro de uma fila de quarentena revisada por humanos. Depois de homologados os arquivos R2RML e RML, o duto determinístico roda em milissegundos e desarma duas armadilhas clássicas que costumam derrubar ambientes de produção.

A primeira é a explosão quadrática `O(n^2)` gerada quando alguém materializa o fechamento transitivo e simétrico de `owl:sameAs` sobre milhares de cadastros duplicados do mesmo paciente. Em vez de inflar o disco com combinações desnecessárias, a equipe substitui a materialização por caminhos de propriedade em SPARQL 1.1 no formato `?s (owl:sameAs | ^owl:sameAs)+ ?t`, protegidos por `FILTER(?s != ?t)` e `FILTER(isIRI(?s) && isIRI(?t))`.

A segunda armadilha mora nos nós em branco dentro de estruturas clínicas compostas. Comparar duas versões longitudinais de um prontuário contendo nós anônimos recai no problema matemático de isomorfismo de grafos, cuja complexidade fica em um terreno nebuloso entre P e NP-completo, fazendo ferramentas de comparação de versões (*diffs*) perderem a identidade estável entre revisões.

A saída prática é aplicar **skolemização determinística**, gerando IRIs permanentes sob o prefixo `/.well-known/genid/` (padronizado pela RFC 5785 de 2010 e pelo RDF 1.1), ou enriquecer o modelo com propriedades funcionais inversas no estilo do sistema SemVersion. Cada linha alterada no prontuário continua auditável anos depois.

Mas dominar R2RML, RML e skolemização ainda deixa de pé o teste de fogo do hospital: acompanhar um paciente real da primeira aferição de glaucoma até a sala de cirurgia e a cobrança no plano de saúde sem errar o olho e sem perder dinheiro no meio do caminho.

## Por que o prontuário eletrônico vira uma máquina de glosas e erros clínicos?

Acompanhe a jornada real de um paciente no ambulatório de glaucoma de um hospital oftalmológico. Tudo começa com uma pressão intraocular de 24 mmHg no olho direito e 17 mmHg no olho esquerdo medida por tonometria de aplanação. Na sequência, o paciente passa por OCT macular e campimetria computadorizada, sai com prescrição de colírio de latanoprosta 0,005% dispensado na farmácia e agenda uma trabeculectomia no centro cirúrgico.

Esse mesmo episódio precisa viajar ao mesmo tempo para dois destinos burocráticos distintos: o faturamento da operadora de plano de saúde e o sumário da Rede Nacional de Dados em Saúde (RNDS), instituída no Brasil em 2020 durante a pandemia de COVID-19 como barramento nacional de interoperabilidade.

Quando o módulo de contas reduz tudo a um código administrativo solto, desconectado da lateralidade anatômica e do encontro clínico que justificou a cirurgia, três problemas sérios explodem juntos.

O primeiro é assistencial e imediato: o risco concreto de intervenção no olho contralateral, um dos eventos sentinela mais graves da oftalmologia, cuja prevenção motivou o *Universal Protocol* publicado pela Joint Commission em 2004. O segundo é financeiro: glosas recorrentes que na saúde suplementar brasileira superam com frequência 15% do valor apresentado, estrangulando o fluxo de caixa hospitalar.

O terceiro é analítico: sistemas de apoio à decisão e agentes de IA ficam cegos, incapazes de cruzar a curva pressórica com a adesão ao colírio e a espessura da camada de fibras nervosas da retina.

Para ser sincero, eu mesmo já passei pela experiência banal de olhar uma guia de exame oftalmológico recusada onde o mesmo procedimento aparecia sob dois códigos distintos e ninguém na recepção conseguia explicar qual regra do plano havia barrado a autorização. Quando você abre a engenharia por trás dessa cena cotidiana, descobre que o defeito vem de um choque de primeiro princípio entre epistemologia clínica e contabilidade atuarial.

A medicina trabalha com hipóteses evolutivas, incerteza diagnóstica, lateralidade física e continuidade biológica. O faturamento, em contrapartida, exige códigos discretos, elegibilidade binária e contenção de sinistralidade. Essa colisão produz o que se pode chamar de **miopia atuarial de prontuário**: softwares hospitalares construídos primeiro para emitir guias de cobrança distorcem a captura da verdade clínica, esmagando um quadro oftalmológico complexo até caber em uma lista plana de procedimentos faturáveis.

Pensa bem em quem ganha com essa fricção permanente no mercado brasileiro. Glosas administrativas disparadas por inconsistências de codificação funcionam, na prática, como capital de giro involuntário retido pelas operadoras de planos de saúde, adiando pagamentos por meses. Enquanto isso, clínicas e hospitais mantêm departamentos inteiros pagos apenas para recorrer manualmente de guias negadas, sustentando ainda uma indústria paralela de consultorias e softwares de auditoria de contas. O erro de formato vira modelo de negócio.

Tentar corrigir esse desequilíbrio exigiu articular uma pilha padronizada que separe persistência clínica, troca ágil de mensagens e terminologias controladas, seguindo os quatro níveis de interoperabilidade definidos pela HIMSS (*Healthcare Information and Management Systems Society*, fundada em 1961 nos Estados Unidos): fundacional, estrutural, semântico e organizacional.

No Brasil, o ciclo regulatório levou mais de uma década para ganhar contornos claros. A Portaria nº 2.073 de 2011 do Ministério da Saúde adotou padrões abertos como openEHR, HL7, SNOMED CT e LOINC no SUS.

Em seguida, a Resolução Normativa ANS nº 305 de 2012, editada pela Agência Nacional de Saúde Suplementar (autarquia sediada no Rio de Janeiro, cidade que recebeu a corte portuguesa em 1808), instituiu o padrão TISS (*Troca de Informações na Saúde Suplementar*) e as tabelas TUSS.

A LGPD de 2018 ergueu barreiras estritas para dados sensíveis de saúde, a RNDS de 2020 consolidou perfis nacionais em FHIR, e o Decreto nº 12.560 de 2025 atualizou a governança de dados e interoperabilidade no país.

Lá fora, o mesmo movimento de médio prazo ganhou dentes legais com o GDPR europeu (aprovado em 2016 e vigente desde 2018), o *21st Century Cures Act* norte-americano de 2016 (seguido pela regra antiesconde-dados do ONC em 2020 exigindo APIs FHIR abertas) e a iniciativa SPHN (*Swiss Personalized Health Network*), lançada em 2017 na Suíça.

Ainda assim, uma auditoria honesta precisa responder por que a interoperabilidade clínica segue precária depois de trinta anos de comitês e portarias. Três hipóteses concorrem: a inadequação técnica dos formatos antigos em XML e SOAP frente a FHIR e RDF; o descompasso estrutural entre sistemas desenhados para faturamento e sistemas desenhados para raciocínio clínico; e os incentivos econômicos de operadoras e fornecedores de prontuários para manter barreiras de troca e bloqueio informacional.

O experimento natural que resolveu essa dúvida veio do *HITECH Act* norte-americano de 2009. O governo federal desembolsou mais de US$ 35 bilhões, o equivalente a mais de US$ 100 por habitante dos Estados Unidos, para digitalizar prontuários hospitalares. O resultado?

"Prontuário digitalizado em tela própria e PDF exportável? Missão cumprida, pode liberar o cheque bilionário." Os dados permaneceram trancados em silos incompatíveis até o Congresso ser obrigado a aprovar penalidades diretas contra bloqueio informacional no *Cures Act* de 2016. A evidência derruba a desculpa puramente tecnológica e expõe o peso real dos desalinhamentos clínico-contábeis e dos incentivos de mercado.

Então como se monta, peça por peça, uma pilha técnica que devolva a verdade clínica ao centro do hospital sem quebrar o faturamento nem abrir brechas na LGPD?

## Como openEHR, FHIR e quatro terminologias impedem erros semânticos e vazamentos?

Para separar o que muda toda semana na medicina do que precisa durar décadas no banco de dados, a camada de persistência longitudinal do Registro Eletrônico de Saúde (RES) apoia-se no padrão openEHR, cujo formalismo de arquétipos é normatizado pela ISO 13606-2.

Nascido do projeto europeu GEHR (*Good European Health Record*, conduzido entre 1992 e 1995), o openEHR ganhou forma com David Ingram, Sam Heard e Thomas Beale, engenheiro de software australiano que concebeu a divisão formal em dois níveis.

No primeiro nível fica um *Reference Model* (RM) enxuto e invariante no tempo, compilado no código da aplicação e composto por cinco classes centrais de entrada clínica (`OBSERVATION`, `EVALUATION`, `INSTRUCTION`, `ACTION` e `ADMIN_ENTRY`). No segundo nível moram os **arquétipos**, escritos em *Archetype Definition Language* (ADL) e curados por médicos no repositório colaborativo *Clinical Knowledge Manager* (CKM), contendo cabeçalho, árvore estrutural e seção ontológica de vínculo terminológico.

Na rotina do hospital, arquétipos como aferição de PIO e exame de fundo de olho são combinados em *Operational Templates* (OPT) e consultados via AQL (*Archetype Query Language*), independente do esquema físico de tabelas. Quando surge uma nova diretriz oftalmológica, nenhum DBA precisa rodar migração arriscada no banco.

Complementando essa persistência de longo prazo, o intercâmbio granular em tempo real via APIs RESTful em JSON, XML ou RDF ficou nas mãos do HL7 FHIR R4, publicado em 2019 e adotado pela RNDS nos perfis nacionais BR-Core.

O FHIR nasceu em 2011 pela mão de Graham Grieve, consultor australiano de informática médica que, frustrado com o fracasso comercial do mastodôntico HL7 v3 RIM de 2005, desenhou inicialmente o padrão sob o nome *Resources For Healthcare*, inspirado na simplicidade pragmática da Web.

Em vez de documentos monolíticos, o FHIR quebra o domínio em recursos modulares descritos por `StructureDefinition`, como `Patient`, `Encounter`, `Observation`, `Condition`, `DiagnosticReport`, `MedicationRequest`, `Procedure`, `VisionPrescription` e `Claim`.

Como mostraram Rötzsch, Puttini, Kiatake e Sanzovo em 2026, o recurso `fhir:Claim` ataca direto a fratura histórica do padrão TISS XML da ANS, que empilha lotes SOAP desconectados do encontro assistencial e quebra validações XSD a cada nova resolução normativa. O `fhir:Claim` unifica autorização prévia e cobrança apontando diretamente para `Encounter` e `Condition`, enquanto usa o tipo composto `CodeableConcept` para carregar múltiplos códigos terminológicos lado a lado no mesmo objeto.

Só que levar recursos FHIR para dentro de um grafo RDF analítico cobra uma escolha prática importante. A serialização RDF normativa da HL7 (`fhir.ttl`) garante reversibilidade total (*round-trip fidelity*) com JSON e XML, mas paga por isso enterrando cada valor simples em cadeias de nós em branco intermediários e elementos polimórficos `choice[x]` que imitam a árvore XML.

Em produção, essa verbosidade multiplica saltos de junção e eleva a taxa de erro de tradutores de linguagem natural para SPARQL (NL2SPARQL). A saída é aplicar uma projeção pragmática que promove atributos terminais diretamente a `owl:DatatypeProperty`, cortando o número de nós em cerca de 80% e o de arestas em torno de 53%. De cada dez nós do registro original, oito eram apenas embalagem burocrática do XML.

Dentro dos contêineres FHIR e openEHR, quatro terminologias dividem o trabalho de forma ortogonal, evitando a polissemia lógica documentada em 2023 por Stefan Schulz (médico e pesquisador da Universidade Médica de Graz, na Áustria) e colaboradores, que mostraram como códigos desalinhados de ontologias fundacionais como a BFO (*Basic Formal Ontology*) misturam processos patológicos, achados diagnósticos e registros documentais.

A primeira é a **SNOMED CT**, cujas raízes vêm da nomenclatura SNOP criada em 1965 por Arthur Wells no *College of American Pathologists*, evoluída para SNOMED em 1974 e fundida entre 1999 e 2002 aos *Read Codes* criados em 1985 pelo médico inglês James Read para o NHS britânico.

Governada hoje pela SNOMED International (fundada como IHTSDO em 2007, em Londres), ela organiza 19 hierarquias sob Lógica Descritiva OWL 2 EL (`EL++`), classificadas em segundos pelo motor ELK e distribuídas em *Release Format 2* (RF2).

Na oftalmologia, seu recurso de `RoleGroup` salva vidas: quando um paciente tem glaucoma no olho direito e catarata no olho esquerdo na mesma consulta, cada par achado-lateralidade fica fechado em seu próprio grupo, impedindo o raciocinador de cruzar os dados e inventar uma doença no olho errado.

Além disso, servidores terminológicos FHIR como o Ontoserver respondem consultas de subsunção (`$subsumes`) via ECL (*Expression Constraint Language*), recuperando todos os subtipos de glaucoma sem obrigar ninguém a listar centenas de códigos na mão.

Em acordo cooperativo firmado com a SNOMED International em 2013, o **LOINC** (*Logical Observation Identifiers Names and Codes*) cuida da pergunta padronizada do exame, deixando a resposta categórica para a SNOMED CT.

Criado em 1994 no Regenstrief Institute (em Indianápolis, onde em 1972 já rodava um dos primeiros prontuários eletrônicos funcionais do mundo) por Clement McDonald (médico internista que projetou o *Regenstrief Medical Record System* e depois dirigiu o *Lister Hill National Center* na NLM), o LOINC descreve cada observação em seis eixos: Componente, Propriedade, Tempo, Sistema ou Amostra, Escala e Método.

Graças a esses seis eixos, o sistema distingue sem ambiguidade uma PIO medida por tonometria de aplanação de Goldmann de uma leitura feita por tonometria de sopro, que carrega desvio padrão clínico diferente.

Na farmácia hospitalar entra o **RxNorm**, iniciado em 2001 pela National Library of Medicine (NLM, em Bethesda, Maryland, casa do PubMed e do UMLS) e integrado ao modelo analítico OMOP CDM.

Ele normaliza colírios e injeções intravítreas pela tríade ingrediente ativo, concentração e forma farmacêutica (usando tipos como `IN`, `SCDC`, `SCD` e `SBD`), criando ponte limpa com listas brasileiras como DCB, CMED e RENAME, a exemplo da ontologia OntoDrug consultada via SPARQL sobre GraphDB.

Fechando o quarteto, a **TUSS** padroniza o faturamento suplementar na Tabela 22 (procedimentos médicos) e na Tabela 19 (OPME, como lentes intraoculares e válvulas de drenagem, sincronizadas via Open Concept Lab, OCL), encaixada no mesmo `CodeableConcept` do recurso `fhir:Claim`.

Veja como um episódio real de tonometria e cobrança aterrissa em triplas Turtle auditáveis no hospital: `hosp:Obs_PIO_501 a fhir:Observation; fhir:subject hosp:Pac_1042; fhir:encounter hosp:Enc_308; oft:codigoLOINC "56844-4"; oft:codigoSNOMED "41633001"; oft:lateralidade snomed:24028007; fhir:valueQuantity [ fhir:value "24.0"^^xsd:decimal; fhir:unit "mm[Hg]"^^ucum:Unit ].`, ligado ao código `tuss:30306027` no `fhir:Claim`.

Antes de qualquer inferência OWL em mundo aberto, um portão determinístico em SHACL sob CWA exige `sh:minCount 1` e `sh:maxCount 1` para `oft:lateralidade` (restrita a `oft:OlhoDireito` ou `oft:OlhoEsquerdo`) e limites fisiológicos de `0.0` a `80.0` para a PIO.

Acoplar OWL e SHACL em ambiente clínico, porém, exige três salvaguardas matemáticas estritas.

Primeira: como provaram Oudshoorn, Magdalena Ortiz e Mantas Šimkus ao analisar validação de formas sobre fragmentos `Horn-ALCHIQ`, validar SHACL junto com ontologias eleva a complexidade combinada para EXPTIME-completo, embora a complexidade de dados permaneça PTIME-completo via reescrita como no algoritmo ShacOWL; logo, o SHACL barra anomalias na entrada e a inferência OWL roda de modo assíncrono em um grafo nomeado separado (`<graph/inferred>`).

Segunda: na lógica trivalorada do SPARQL dentro de regras `SHACL-SPARQL`, variáveis não ligadas (*unbound*) diante de dados ausentes geram erro de avaliação que o motor converte silenciosamente em `false`, colapsando `INDETERMINATE` em `FALSE`; por isso, guardas explícitas com `BOUND()` e `OPTIONAL` são obrigatórias.

Terceira: aplicar CWA globalmente à tabela de alergias faria um paciente transferido sem histórico importado receber o veredito letal de ausência de alergias; usa-se fechamento localizado seletivo (análogo a `close_world()`), restrito a anamneses formalmente encerradas pelo médico, somado a regras temporais auxiliares que barram exames pós-operatórios datados antes da cirurgia, já que o SHACL básico carece de checagem temporal nativa e consenso para formas recursivas.

Privacidade regulatória e isolamento de locatários fecham essa camada sob LGPD e GDPR. Seguindo o desenho do *SPHN Connector* suíço, todas as unidades compartilham uma única TBox canônica, enquanto a ABox de cada paciente vive isolada em seu próprio Named Graph serializado em TriG ou N-Quads.

Isso garante cargas incrementais atômicas (*delta loads*), quarentena separada para registros reprovados pelo SHACL e atendimento imediato a pedidos de revogação de consentimento com um único `DROP GRAPH`.

Para pesquisa clínica, rotinas determinísticas combinam substituição de identificadores por UUID com *salting* criptográfico, deslocamento consistente de datas (*date shift*, escondendo a data civil enquanto preserva o intervalo exato em dias entre o OCT pré-operatório e a cirurgia) e mascaramento de texto livre por expressões regulares.

Quando várias equipes compartilham o mesmo grafo lógico, o controle clássico baseado em papéis (RBAC) falha porque deixa brechas em travessias de múltiplos saltos.

Implanta-se então o **Entry-Point Control**, separando a permissão de iniciar uma busca `Start(u, v)` da permissão de atravessar um nó `Access(u, v)` sob a invariante estrutural C1: nenhuma aresta liga diretamente nós privados de nível 2 de grupos distintos sem passar por uma âncora compartilhada de nível 0 ou 1.

Empurrando a checagem *check-before-enqueue* para cada passo da busca em largura no motor, zera-se o vazamento na resposta final (superfície T2) e impede-se até que o algoritmo enfileire nós proibidos na memória interna (superfície T1a), contendo também a exposição lateral em predicados e logs (T1b e T1c).

Para fechar a trilha forense, toda revisão de laudo ou recomendação de agentes conectados via servidores MCP somente leitura grava linhagem em W3C PROV-O (`prov:Entity`, `prov:Activity`, `prov:Agent`, *Qualification Pattern* com `prov:qualifiedAssociation`, `prov:hadPlan` e `prov:Bundle` mapeados ao `Provenance` do FHIR com hash SHA-256), acoplada a controle bitemporal e arestas `Supersedes` com sinalizadores `deprecated`.

Auditores humanos enxergam o histórico completo (`include_deprecated=true`), enquanto dutos de GraphRAG filtram `WHERE NOT item.deprecated` para jamais ressuscitar uma conduta médica revogada.

Com a casa semântica organizada, surge a disputa técnica mais quente de qualquer projeto de dados atual: na hora de guardar e navegar tudo isso em escala, o hospital deve apostar em um triplestore RDF/SPARQL ou em um banco de grafos de propriedades como o Neo4j com Cypher?

## RDF/SPARQL ou Neo4j/Cypher: qual grafo aguenta o hospital real (e por que nenhum vence sozinho)?

Imagine um especialista em glaucoma tentando responder a uma pergunta clínica que parece simples no papel: a perda de campo visual no olho esquerdo de um paciente acelerou depois que ele suspendeu um colírio de maleato de timolol por causa de uma contraindicação cardiológica anotada semanas antes no ambulatório pré-anestésico?

Em bancos relacionais tradicionais, cruzar prontuário, OCT, campimetria, farmácia, centro cirúrgico e faturamento TISS/TUSS exige dezenas de operações `JOIN` entre tabelas que desconhecem hierarquias farmacológicas e lateralidade ocular.

A latência das junções dispara conforme aumentam os saltos e o volume de linhas, enquanto a falta de semântica obriga cada consulta SQL a listar manualmente dezenas de códigos soltos de fármacos e diagnósticos. É para romper esse teto que entram os Grafos de Conhecimento alimentados por ontologias, ligando fatos instanciados (`ABox`) a vocabulários e regras relacionais (`TBox` e `RBox`) em uma malha navegável com significado verificável.

Historicamente, um Grafo de Conhecimento se distingue de um banco de grafos genérico por subordinar suas instâncias a uma ontologia, definida em 1993 por Thomas Gruber (pesquisador do *Knowledge Systems Laboratory* de Stanford que décadas depois cofundou a empresa da assistente virtual Siri) e refinada em 1998 por Rudi Studer (professor do *Karlsruhe Institute of Technology*, na Alemanha), Richard Benjamins e Dieter Fensel como especificação formal e explícita de uma conceitualização compartilhada.

Embora o termo tenha explodido comercialmente em maio de 2012 com o *Google Knowledge Graph* sob o lema *Things, not Strings* (construído sobre os cerca de 12 milhões de entidades da base aberta Freebase, criada em 2005 pela Metaweb de Danny Hillis e Robert Cook e comprada pelo Google em julho de 2010), sua linhagem matemática começa nas sete pontes de Königsberg resolvidas por Leonhard Euler em 1736, passa pelos bancos em rede CODASYL de 1969 liderados por Charles Bachman (Prêmio Turing em 1973, cujos ponteiros físicos voltam com ironia nos motores de grafos atuais após quatro décadas de domínio relacional) e pelo modelo entidade-relacionamento de Peter Chen em 1976.

Na engenharia de hoje, porém, esse universo se divide em dois modelos matemáticos incompatíveis sem tradução explícita: o RDF do W3C e os Grafos de Propriedades Rotulados (LPGs).

Os LPGs ganham vida em motores como o Neo4j (fundado em 2007 pelo engenheiro sueco Emil Eifrem, que rascunhou o modelo em um guardanapo durante um voo para Mumbai em 2000), TigerGraph, JanusGraph e ArangoDB, consultados via Cypher (criado em 2011 e aberto via openCypher em 2015), Gremlin ou o padrão internacional ISO/IEC 39075 GQL, publicado em abril de 2024 pelo comitê ISO/IEC JTC 1/SC 32 como a primeira nova linguagem internacional de banco de dados desde o SQL em 1987.

Na formalização consolidada em 2017 por Renzo Angles (professor da Universidade de Talca, no Chile) e retomada em 2022 por Khayatbashi, Ferrada e Hartig, bem como por Abuoda, Daniele Dell'Aglio, Arthur Keen e Katja Hose, um LPG é a tupla `G = (V, E, rho, lambda, sigma)`.

Aqui, `V` reúne os vértices, `E` as arestas disjuntas de `V`, `rho: E -> (V x V)` associa cada aresta a um par ordenado de nós (permitindo múltiplas arestas de mesmo rótulo entre o mesmo par), `lambda` rotula nós e arestas, e `sigma` pendura pares chave-valor diretamente tanto em nós quanto em arestas.

Já um grafo RDF 1.1 é um conjunto matemático de triplas `(s, p, o)` que proíbe duas triplas idênticas e não admite propriedades nativas nas arestas, compensando com IRIs globais, serializações abertas (Turtle, RDF/XML, N-Quads e TriG), consultas federadas via `SERVICE` no SPARQL 1.1 e semântica formal OWL 2 sob OWA e sem UNA.

Essa diferença matemática vira física pura dentro do disco e da memória RAM. O Neo4j usa **adjacência livre de índice**: cada nó guarda ponteiros físicos de tamanho fixo direto para seus vizinhos. Saltar de um nó para outro custa `O(1)`, não importa se o hospital tem mil ou cem milhões de registros, escalando apenas pelo grau local do nó (`O(d^k)` em profundidade `k`).

Já triplestores RDF como Ontotext GraphDB, Stardog, OpenLink Virtuoso, Apache Jena Fuseki, AllegroGraph ou Oxigraph armazenam triplas em árvores B e índices de permutação (`SPO`, `POS`, `OSP`, `GPOS`), cobrando busca logarítmica `O(log N)` seguida de junção a cada salto.

No hospital oftalmológico, o LPG brilha ao correr caminhos fundos e rodar algoritmos topológicos em memória, mapeando encaminhamentos entre estrabismo, retina e centro cirúrgico com data e código de aparelho grudados na própria aresta. Mas paga o preço da falta de IRIs globais, inferência OWL 2 e validação SHACL nativa, abrindo margem para deriva silenciosa de esquema.

O RDF/SPARQL, por sua vez, conversa na língua nativa de SNOMED CT, LOINC, RxNorm, FHIR, openEHR e TUSS sob a Portaria MS nº 2.073 de 2011, usando SHACL na entrada e inferência OWL 2 EL/RL materializada de forma assíncrona em grafo dedicado para manter latência clínica aceitável.

Olhando para os incentivos de mercado, fica claro por que a briga nunca termina em nocaute. Fornecedores de bancos de grafos de propriedades miram velocidade de prototipagem para desenvolvedores e retenção em nuvens gerenciadas, onde esquemas soltos reduzem o atrito inicial da venda.

Fornecedores de triplestores semânticos miram setores regulados até o pescoço (saúde, farmacêutica, finanças e defesa), onde auditabilidade formal e padrões abertos pesam mais do que açúcar sintático. Tanto que serviços em nuvem como o Amazon Neptune oferecem os dois motores separados debaixo do mesmo painel.

Quando o grafo RDF precisa anotar uma afirmação clínica específica, como o método de tonometria de Goldmann, o médico preceptor validador ou o carimbo temporal da medição, a escolha da reificação pode salvar ou destruir o servidor.

O experimento de Kieffer e colaboradores sobre propriedades multivaloradas deixou isso em números brutos: a reificação clássica do W3C (`rdf:Statement`) consome cinco triplas por fato e pesa nas junções; já as propriedades *singleton* (`rdf:singletonPropertyOf`) consomem três triplas, mas criam um predicado único por relação, destruindo a premissa de baixa cardinalidade de predicados dos índices do GraphDB e fazendo o banco saltar de 6,4 GB para 257 GB em disco.

O mesmo conjunto de fatos inflou 40 vezes de tamanho.

Por isso, a produção séria fica entre dois caminhos enxutos: Named Graphs (duas estruturas por declaração, ótimo desempenho em junções múltiplas e isolamento por paciente no padrão SPHN Connector) ou RDF-star (base do candidato RDF 1.2 trabalhado pelo W3C entre 2022 e 2026 a partir do grupo comunitário de 2020), que compacta a anotação na tripla citada `<< s p o >>` em dois modos: *Separate Assertion* (`SA`, em que citar uma tripla não a afirma como verdade, ideal para registrar hipóteses médicas descartadas) e *Property Graph* (`PG`, com asserção implícita).

Os benchmarks independentes também desmontam qualquer torcida organizada por um único motor. Nos testes de 2022 de Khayatbashi, Ferrada e Hartig comparando GraphDB, Stardog e Neo4j, ninguém ganhou todas: o GraphDB montou planos eficientes para padrões aninhados em RDF-star, o Stardog derrapou quando a tripla citada trazia três variáveis simultâneas, e o Virtuoso nem tinha suporte nativo a RDF-star.

Na tradução inversa de RDF-star para LPG, Abuoda, Dell'Aglio, Keen e Hose (2022) expuseram um dilema sem almoço grátis: conversões preservadoras de topologia (RPT, em RDF-star Tools e RDF2PG) multiplicam nós auxiliares para literais e metadados, deixando travessias lentas; conversões orientadas a propriedades de nós (PGT, no Neosemantics/n10s do Neo4j) enxugam o grafo, mas perdem anotações sobre triplas literais, pois LPGs proíbem propriedades penduradas em outras propriedades.

Velocidade e fidelidade dependem da geometria da consulta, nunca de fé em uma marca.

No hospital oftalmológico real, um episódio completo de glaucoma em RDF 1.1 e RDF-star isola o paciente no grafo nomeado `hosp:grafoPaciente_8842` (em TriG) com linhagem PROV-O: `hosp:obs_pio_01 a fhir:Observation; fhir:code loinc:56844-4; fhir:subject hosp:pac_8842; fhir:bodySite sct:OlhoEsquerdo; fhir:valueQuantity "26.0"^^xsd:decimal; fhir:unit "mmHg"; prov:wasGeneratedBy hosp:atend_amb_glaucoma_901.`, qualificado pela tripla citada `<< hosp:obs_pio_01 hosp:valorPIO "26.0"^^xsd:decimal >> hosp:metodoAfericao sct:TonometriaGoldmann; hosp:validadoPor hosp:med_3312; prov:generatedAtTime "2026-12-10T14:20:00Z"^^xsd:dateTime.`.

Na TBox versionada em Git, axiomas OWL 2 EL determinam que `sct:OlhoDireito owl:disjointWith sct:OlhoEsquerdo.` e encadeiam `hosp:aplicaColirioEm owl:propertyChainAxiom ( hosp:prescreveColirio hosp:temAlvoAnatomico ).` para o raciocinador ELK materializar a aplicação exata de `rxnorm:Timolol_05_Colirio` em `hosp:grafo_inferido`, após o portão SHACL validar `sh:minCount 1; sh:maxCount 1` em `fhir:bodySite`.

Para integrar o banco legado de TISS/TUSS, escolhe-se entre virtualização OBDA/VKG via R2RML no Ontop (`rr:tableName "tiss_guias_procedimentos"` com `rr:RefObjectMap` em `id_paciente`, entregando frescor imediato sob DL-Lite) e materialização via RML/RML-star com Morph-KGC sobre JSON FHIR (liberando OWL 2 EL/RL em troca de consistência eventual).

A diferença prática salta aos olhos quando colocamos as duas consultas lado a lado.

Em SPARQL, escrever `SELECT ?pac ?pio ?guia WHERE { GRAPH ?g { ?obs a fhir:Observation; fhir:subject ?pac; fhir:bodySite sct:OlhoEsquerdo; fhir:valueQuantity ?pio. FILTER(?pio > 21.0) ?pac hosp:temDiagnostico ?diag; hosp:prescreveColirio ?colirio; hosp:temGuia ?guia. } ?diag a sct:Glaucoma. ?colirio a hosp:BetabloqueadorOftalmico. }` aciona automaticamente todas as subclasses clínicas de glaucoma e todos os colírios betabloqueadores sem que o analista decore um único código individual.

No Neo4j, o Cypher equivalente `MATCH (p:Paciente)-[:REALIZOU]->(o:Observation {lateralidade: "OE"}) WHERE o.pio > 21.0 MATCH (p)-[:TEM_DIAGNOSTICO]->(:Diagnostico {grupo: "Glaucoma"}), (p)-[:USA_COLIRIO]->(:Medicamento {classe: "Betabloqueador"}), (p)-[:TEM_GUIA]->(g:GuiaTUSS) RETURN p.id, o.pio, g.codigo` voa na travessia graças à adjacência livre de índice, mas fica completamente cego se um pipeline de ETL anterior não tiver carimbado manualmente os rótulos `grupo: "Glaucoma"` e `classe: "Betabloqueador"`. O LPG corre mais rápido; o RDF entende o que está lendo.

Só que toda essa discussão de motores vira fichinha quando a diretoria decide plugar agentes autônomos de inteligência artificial em cima dos dados do hospital. É nesse momento que os atalhos mais populares do mercado começam a produzir erros caros em silêncio.

## Por que o VectorRAG e o SQL por IA falham na saúde (e como o GraphRAG corrige a rota)?

Coloque dois cenários reais na mesa de um agente baseado em Modelo de Linguagem Grande (LLM) dentro do hospital oftalmológico. No primeiro, a diretoria clínica investiga um surto de endoftalmite pós-operatória depois de cirurgias de catarata.

No segundo, um especialista em retina quer saber quais pacientes diabéticos com edema macular submetidos a injeção intravítrea tiveram PIO sustentada acima de 24 mmHg nos 30 dias seguintes, cruzando lotes de medicamentos da farmácia e salas do centro cirúrgico.

Para ser sincero, quando testei pela primeira vez um buscador vetorial convencional sobre documentos técnicos longos, achei que o problema da busca corporativa tinha acabado de vez, até pedir uma conta simples cruzando três arquivos diferentes e receber um número inventado com cara de certeza absoluta.

O motivo é mecânico: o paradigma de recuperação vetorial (VectorRAG, popularizado após o artigo de Patrick Lewis e colaboradores em 2020) fatia evoluções médicas, atas cirúrgicas e guias TISS em blocos de texto de tamanho fixo e os indexa apenas por similaridade de cosseno.

Ao picotar os documentos, o VectorRAG corta exatamente as arestas relacionais que ligavam o paciente à cirurgia, a cirurgia à sala e ao lote de OPME, e o lote à tonometria trinta dias depois. Ele devolve parágrafos soltos contendo as palavras "catarata", "endoftalmite" ou "PIO elevada", mas erra a cadeia de saltos intermediários.

Somado ao efeito *lost in the middle* documentado por Nelson Liu e colaboradores em 2023 (diluição de atenção no meio de janelas de contexto longas), um modelo treinado para prever o próximo token falha em álgebra relacional determinística e alucina somas de glosas financeiras toda vez que tenta somar números espalhados em prosa.

O paradigma de **GraphRAG** (*Graph Retrieval-Augmented Generation*, impulsionado em 2024 pelo Microsoft GraphRAG de Darren Edge e colaboradores) conserta essa cegueira topológica estruturando o conhecimento como rede explícita de entidades e relações, em três etapas: pré-processamento da consulta e do grafo, pareamento de nós-semente e poda de conhecimento (*knowledge pruning*). A literatura organiza o campo em três famílias.

O *Index-based GraphRAG* (como KGP e PG-RAG) mantém passagens textuais ligadas por índices relacionais.

O *Knowledge-based GraphRAG* extrai entidades e fatos atômicos e agrupa comunidades com o **algoritmo de Leiden** (formulado em 2019 por Vincent Traag, Ludo Waltman e Nees Jan van Eck na Universidade de Leiden, na Holanda, corrigindo o algoritmo de Louvain de 2008, que podia gerar até 25% de comunidades internamente desconexas, ou seja, um em cada quatro grupos juntando assuntos que nem se tocavam).

Nos testes do Microsoft GraphRAG, essa sumarização hierárquica venceu o VectorRAG em 72% a 83% das avaliações de abrangência, cortando o consumo de tokens de contexto entre 26% e 97%. A terceira família, *Hybrid GraphRAG*, preserva simultaneamente a malha semântica e o texto de origem, como faz o MedGraphRAG ao conectar prontuários privados, artigos revisados por pares e vocabulários médicos.

Para impedir que a janela de contexto exploda durante o raciocínio em múltiplos saltos (*multi-hop*), entram algoritmos enxutos de poda de subgrafos. O G-Retriever trata a extração como o problema da Árvore de Steiner Coletora de Prêmios (PCST, *Prize-Collecting Steiner Tree*), pesando o valor semântico de cada nó contra o custo topológico de incluí-lo.

O PathRAG propaga massa de recurso com decaimento exponencial ao longo das arestas, descartando trilhas irrelevantes. O HippoRAG se inspira na indexação hipocampal do cérebro humano e navega um grafo bipartido de entidades e passagens com Personalized PageRank (extensão de 2002 de Taher Haveliwala sobre o PageRank criado em 1998 por Sergey Brin e Larry Page em Stanford), achando vínculos clínicos indiretos mesmo sem coincidência exata de palavras.

Redes neurais de grafos como GNN-RAG e SURGE codificam vizinhanças por passagem de mensagens vetoriais, enquanto agentes como ToG, ToG-2 e KnowGPT fazem busca em feixe (*beam search*) direto sobre arestas rotuladas.

Ainda assim, dar memória episódica longitudinal a um agente médico bate em um limite teórico duro da lógica formal.

Em 2005, Giorgos Flouris (pesquisador do instituto FORTH-ICS em Heraklion, Creta, ilha do palácio minoico de Cnossos do segundo milênio antes da era comum) e colaboradores provaram pelo teorema da impossibilidade que Lógicas de Descrição plenas violam os postulados clássicos de revisão racional de crenças AGM/Hansson (propostos em 1985 por Carlos Alchourrón, Peter Gärdenfors e David Makinson), pois não possuem fechamento arbitrário sob disjunção e negação para contrair crenças antigas sem colapso lógico.

Na engenharia prática, resolve-se o impasse com nós de revisão imutáveis ligados por arestas `Supersedes` e ponteiros mutáveis, filtrando sempre `WHERE NOT item.deprecated`.

Em paralelo, bancos bitemporais como o AeonG (baseados na teoria temporal de Richard Snodgrass de 1995) oferecem cláusulas Cypher como `FOR VT AS OF` (validade clínica no mundo real) e `FOR TT AS OF` (registro no sistema), acompanhados por grafos episódicos como Zep e Graphiti, permitindo auditar um protocolo exatamente como valia na data da cirurgia, sem anacronismos.

Só que sair do laboratório para o hospital revela uma assimetria brutal entre perguntas relacionais e contas analíticas.

Em perguntas relacionais, o grafo ajuda muito: no benchmark da data.world em 2023, Juan Sequeda (cientista principal da data.world e coautor de *Designing and Building Enterprise Knowledge Graphs*), Dean Allemang (coautor de *Semantic Web for the Working Ontologist*) e Bryon Jacob mediram um salto de 16,7% para 54,2% de acurácia ao responder perguntas empresariais sobre um grafo ontológico em vez de tabelas cruas.

Mas quando a pergunta exige agregações numéricas rigorosas, deixar o LLM gerar consultas direto desmorona: no CypherBench de 2024 (Feng, Papicchio e Rahman), o melhor modelo atingiu apenas 61,58% de acurácia em texto-para-Cypher; no Spider 2.0 de 2025, o SQL direto sobre esquemas corporativos extensos parou em 31%, errando quase sete em cada dez perguntas ao inventar caminhos de junção e esquecer deduções obrigatórias como glosas TISS.

A resposta de engenharia que fecha essa ferida é acoplar ao Grafo de Conhecimento uma **Camada Semântica** (*Semantic Execution Layer*) atuando como compilador determinístico entre o agente e o banco relacional. O Grafo de Conhecimento descobre quais entidades, protocolos e caminhos clínicos se conectam; a Camada Semântica define como calcular métricas certificadas, quais junções são permitidas e quem tem permissão de leitura linha a linha.

No benchmark publicado em 2026 pela dbt Labs, essa divisão elevou a acurácia em perguntas cobertas para a faixa de 98,2% a 100%, com recusa explícita sempre que alguém pede um indicador sem definição homologada. Quase dez acertos em dez, e zero chute fora do catálogo.

Ao mesmo tempo, o benchmark OntologyBench divulgado em 2026 por Gao e colaboradores sobre especificações YAML do padrão aberto Apache Ossie (*Open Semantic Interchange*, dividido nas camadas Semântica `S`, de Mapeamento `M` e Ontológica `O`) disparou um alarme contra a automação preguiçosa: ontologias autogeradas sem curadoria humana cuja precisão de junção na camada `S` fica abaixo de 0,80 provocam **transferência negativa** (*negative transfer*), fazendo o agente errar perguntas que teria acertado sobre os dados crus.

Esse fenômeno, uma verdadeira **ilusão de semântica instantânea**, explica o ciclo comercial de 2023 a 2026: fornecedores de bancos vetoriais e plataformas de agentes venderam VectorRAG pronto e ontologias automáticas para fechar contrato rápido e aumentar consumo de tokens, deixando o passivo silencioso de alucinações no colo dos hospitais.

Colocando três hipóteses na balança sobre por que agentes falham em saúde (modelos pouco inteligentes, falta de camadas semânticas curadas ou segurança frágil baseada em texto no *prompt*), os números de Spider 2.0 (31%), dbt Labs (98,2% a 100% usando o mesmo modelo) e OntologyBench (queda abaixo de 0,80 na camada `S`) derrubam a desculpa de "esperar o próximo LLM mais esperto". O gargalo está na engenharia ao redor do modelo.

Mas mesmo com GraphRAG, bitemporalidade e uma camada semântica que acerta quase 100% das contas, resta um risco capaz de interditar um hospital inteiro: o que acontece quando um agente autenticado, com ferramentas legítimas, é induzido em cascata a vazar prontuários de outro departamento?

## Como impedir que agentes de IA vazem dados médicos em cascata (e o custo real da maturidade)?

Na produção do hospital oftalmológico, a camada semântica compilada segue o ciclo NVIDIA Auto Ontology (*Discover, Ground, Validate, Expose, Learn*) sobre PostgreSQL com extensão pgvector, sob validação determinística contínua no padrão `auto-ontology-eval`. Em vez de depender da variância de um juiz LLM opinando sobre outra IA, o teste compara resultados exatos de `schema_only_sql` contra `auto_ontology_sql`.

Tanto a camada semântica quanto o Grafo de Conhecimento clínico ficam expostos exclusivamente por trás de um servidor MCP (*Model Context Protocol*, padrão aberto lançado em 2024 pela Anthropic, empresa de pesquisa em segurança de inteligência artificial fundada em 2021 em São Francisco), protegido por um *gateway* autenticado com OAuth2 e OpenID Connect. Por regra inegociável, não existe navegador de esquema bruto (*raw schema browser*).

O agente só enxerga ferramentas tipadas somente leitura, validadas por esquemas Pydantic na fronteira da chamada: `check_readiness`, `search_terms`, `get_term`, `get_term_columns`, `get_term_sql_attributes`, `describe_table`, `check_answerable` e `ask_question`.

Veja o percurso real quando a diretoria pergunta pela taxa de glosa TISS em cirurgias de estrabismo no último trimestre. O ciclo ReAct (paradigma de raciocínio intercalado com uso de ferramentas formalizado em 2022 por Shunyu Yao e colaboradores) começa com zero código DDL dentro do *prompt*.

Primeiro ele chama `search_terms` e `check_answerable` para checar cobertura terminológica por distância vetorial; se o conceito não estiver certificado, a execução para ali mesmo, antes de gerar uma linha de SQL. Quando o conceito está homologado, a ferramenta `run_sql` valida cada tabela e coluna contra o catálogo oficial e injeta predicados RBAC e ABAC em tempo de compilação antes de tocar o banco.

Quando o agente precisa caminhar por saltos múltiplos no grafo hospitalar, ligando prontuários da retina ao centro cirúrgico e à farmácia, os *guardrails* atuam em três níveis (político, técnico e de execução) através de *Policy Enforcement Points* (PEPs) posicionados estritamente fora da janela de contexto do LLM. Afinal, pedir educação por escrito dentro do *prompt* nunca substituiu controle de acesso.

Esses PEPs rodam motores determinísticos de *Policy-as-Code* como Open Policy Agent (`OPA/Rego`), Cedar ou OpenFGA em modo *fail-closed*: qualquer exceção, estouro de tempo ou pacote malformado bloqueia a chamada automaticamente, seguindo o princípio do menor privilégio formulado em 1975 por Jerome Saltzer e Michael Schroeder.

Na travessia do grafo, o Entry-Point Control separa `Start(u, v)` de `Access(u, v)` sob a invariante de que áreas privadas de grupos distintos só se conectam por nós âncora compartilhados, empurrando a filtragem *check-before-enqueue* direto para a busca em largura (BFS) dentro do motor.

Assim, um médico do ambulatório de catarata que alcança um nó compartilhado do centro cirúrgico jamais ganha licença para iniciar busca recursiva sobre nós privados do ambulatório de estrabismo. O toque em nós interditados cai a zero (`T1a = 0`), contendo também a exposição lateral de predicados (`T1b`) e da resposta final (`T2`).

Pior que isso: em ambientes multiagentes, onde um agente de triagem passa resumos para um coordenador que aciona um agente executor de faturamento, controles isolados por agente deixam uma brecha sorrateira.

A literatura de 2026 chamou esse vetor de **vazamento composicional de autoridade** (*compositional guardrail leakage*, formalizado por Phutane em 2026), parente direto do problema clássico do **procurador confundido** (*confused deputy*), cunhado em 1988 por Norm Hardy, engenheiro do sistema operacional baseado em capacidades KeyKOS.

Na empresa Tymshare, Hardy descobriu um compilador Fortran que tinha permissão de escrita em um arquivo interno de faturamento chamado `SYSX`; quando um usuário comum indicava `SYSX` como arquivo de saída da compilação, o compilador obedecia e sobrescrevia a contabilidade da empresa sem quebrar nenhuma regra local isolada.

No hospital, chamadas individualmente lícitas entre três agentes podem se encadear para exfiltrar Informações Protegidas de Saúde (PHI) no último salto. A defesa estrutural modela toda a execução como um grafo direcionado de interação vigiado pelo padrão **CompositeGuard**, que bloqueia qualquer agente descendente tentando executar ação fora do conjunto `Permits(scope(r))` da raiz originadora mais restrita.

Junto a isso, entram higienização *zero-shot* de PII e PHI antes de qualquer gravação em memória persistente e um monitor longitudinal de deriva **CUSUM** (técnica de somas cumulativas criada em 1954 pelo estatístico britânico Ewan S. Page na Universidade de Cambridge para controle estatístico de qualidade industrial) alimentado por cenários canário sintéticos.

Todas as chamadas MCP, vereditos de política, versões de ontologia e consultas SQL, SPARQL e Cypher ficam gravadas em trilhas imutáveis encadeadas por hash SHA-256 em armazenamento WORM (*Write-Once-Read-Many*).

Claro, vale fazer justiça à realidade dura de quem toca um hospital de verdade. Construir mapeamentos R2RML e RML, curar arquétipos openEHR, alinhar SNOMED CT, LOINC, RxNorm e TUSS, sustentar portões SHACL, manter grafos nomeados por paciente e fechar servidores MCP com CompositeGuard custa engenharia cara, tempo político e paciência institucional.

Em um setor onde margens apertadas disputam orçamento com compra de equipamento cirúrgico e onde um fornecedor promete uma demonstração vistosa de busca vetorial em duas semanas, a tentação do atalho é racional e perfeitamente compreensível.

Só que o atalho nunca sai de graça; ele apenas muda o lugar onde a conta aparece, transferindo o custo do projeto de engenharia para as glosas de 15%, para o retrabalho manual de recursos e para o risco clínico silencioso.

No fim das contas, toda essa pilha de Web Semântica, grafos de conhecimento, GraphRAG e guardrails determinísticos existe para garantir uma coisa surpreendentemente modesta: quando aquele paciente de glaucoma chegar ao centro cirúrgico com 24 mmHg de pressão intraocular, nenhum sistema nem nenhum agente de IA confunda o olho direito com outros débitos.

### Extra Info

1. A decisão *httpRange-14* do *Technical Architecture Group* do W3C foi selada em junho de 2005 em Edimburgo após três anos de debate filosófico sobre se um endereço HTTP poderia identificar simultaneamente uma pessoa física e a página HTML que a descreve, consolidando o redirecionamento `HTTP 303` como convenção de desambiguação.
2. O prefixo `/.well-known/genid/` usado na skolemização determinística de nós em branco apoia-se na RFC 5785 (2010), permitindo que dois sistemas RDF distintos reconheçam que uma IRI sintética substitui um nó anônimo original sem quebrar a sintaxe global da Web.
3. A fusão entre a nomenclatura norte-americana SNOP/SNOMED e os *Read Codes* britânicos entre 1999 e 2002 combinou a profundidade anatomopatológica do *College of American Pathologists* com a cobertura de atenção primária do NHS, formando a base conceitual da SNOMED CT atual.
4. No estudo original de Traag, Waltman e van Eck (2019), o algoritmo de Louvain podia gerar comunidades internamente desconexas em até 25% dos casos em redes grandes, falha corrigida pela fase de refinamento do algoritmo de Leiden que sustenta a sumarização hierárquica do Microsoft GraphRAG.
5. O episódio de 1988 que originou o conceito de *confused deputy* ocorreu na empresa Tymshare, onde um compilador Fortran mantinha permissão de escrita no arquivo interno de faturamento `SYSX`; ao receber `SYSX` como destino de saída de um usuário comum, o compilador obedecia e apagava o registro contábil sem violar regras locais isoladas.
6. A aquisição da Metaweb Technologies pelo Google em julho de 2010 incorporou cerca de 12 milhões de entidades da base aberta Freebase, servindo de semente estrutural para o lançamento do *Google Knowledge Graph* em maio de 2012 e, mais tarde, para a migração de dados públicos para a Wikidata.

