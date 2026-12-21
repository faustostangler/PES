Imagina a cena num hospital oftalmológico moderno às nove horas da manhã de uma segunda-feira cheia. O sistema precisa cruzar o catálogo internacional de doenças chamado SNOMED CT, que passa de 360 mil conceitos médicos e 830 mil relações clínicas. Tudo isso pra decidir em poucos segundos se um paciente do ambulatório de glaucoma entrou em faixa de alto risco e se o colírio separado na farmácia bate de frente com uma cirurgia marcada pro mesmo dia.

Você carrega esse mapa clínico inteirinho dentro de um motor lógico com expressividade máxima, esperando que a máquina devolva a resposta na hora. Só que os minutos vão passando. O consumo de memória salta pra dezenas de gigabytes, a ventoinha do servidor berra e o sistema morre por esgotamento de tempo antes mesmo de organizar a hierarquia básica das doenças.

Agora olha o contraste de cair os butiá do bolso. Num servidor vizinho, rodando exatamente o mesmo catálogo com os mesmos 360 mil conceitos e as mesmas 830 mil relações, um motor diferente termina a classificação completa em cinco a dez segundos. Cinco a dez segundos, gente! O mesmo silício vira areia movediça pra um algoritmo e pista livre pro outro.

A maioria dos programadores, quando vê uma cena dessas, bota a culpa no hardware, na linguagem de programação ou em falta de índice no banco de dados. Quem vem do desenvolvimento tradicional quase sempre pensa: ah, é só colocar mais memória RAM e um processador mais parrudo que qualquer regra lógica roda voando. Pois é, só que aqui o buraco é muito mais fundo.

Esse abismo nasce de uma lei matemática implacável descoberta lá em 1984. Acrescentar uma única regra aparentemente inofensiva numa linguagem lógica consegue empurrar um cálculo que levava segundos direto pra um precipício exponencial onde nem a idade do universo daria conta no pior caso. E tem um detalhezinho ainda mais assustador que a gente vai desmontar junto hoje.

Um único descuido de modelagem numa relação aparentemente inocente consegue fundir o olho direito e o olho esquerdo de um paciente num único órgão lógico. E tudo acontece dentro do banco de dados, sem disparar um único alerta vermelho na tela do hospital. Guarda essa imagem na cabeça, porque ela volta já já. Vamos entender como as Lógicas de Descrição dividem o conhecimento médico em três caixas separadas pra impedir que sistemas inteiros colapsem sob a própria ambição.

## O caos dos rótulos hospitalares

Mas por que diabos um hospital precisa de matemática formal pesada só pra ler prontuário? Vamos olhar pro chão de fábrica do atendimento entre os ambulatórios de glaucoma, retina e catarata. No consultório de glaucoma, o oftalmologista grava o diagnóstico do paciente com o rótulo glaucoma primário de ângulo aberto. Em outra clínica externa, de onde veio um encaminhamento, o prontuário importado traz o rótulo glaucoma pseudoexfoliativo, ou às vezes apenas um código cru do SNOMED CT apontando neuropatia óptica glaucomatosa.

Pra quem nunca esbarrou nesse nome, o SNOMED CT é a sigla em inglês para Nomenclatura Sistematizada de Medicina, Termos Clínicos. Ele é o grande catálogo clínico multilíngue mantido desde 2007 por uma organização internacional sem fins lucrativos. Essa organização começou como IHTSDO na Dinamarca, com nove países fundadores, e hoje atua sediada em Londres com o nome de SNOMED International. As raízes dele vêm lá de 1965, quando o Colégio Americano de Patologistas criou uma nomenclatura de patologia que cresceu década após década até virar essa biblioteca gigante.

Enquanto o ambulatório registra esses diagnósticos com nomes diferentes, a farmácia hospitalar dá baixa no estoque de um colírio de timolol. O princípio ativo desse frasco é o maleato de timolol, catalogado no vocabulário RxNorm. Esse padrão foi criado no começo dos anos 2000 pela Biblioteca Nacional de Medicina dos Estados Unidos, lá em Bethesda, justamente pra normalizar nomes de medicamentos e princípios ativos entre farmácias e prontuários. Ao mesmo tempo, lá no faturamento, as guias saem nos padrões brasileiros TISS e TUSS.

Vamos situar esses dois padrões brasileiros pra ficar redondinho. O TISS, que quer dizer Troca de Informações na Saúde Suplementar, foi instituído no Brasil pela Agência Nacional de Saúde Suplementar, a ANS, a partir de 2005. Ele serve pra padronizar o envio eletrônico de guias entre hospitais, clínicas e planos de saúde. Já a tabela TUSS, Terminologia Unificada da Saúde Suplementar, unifica os códigos de cada procedimento médico, como o código 30306027 para facoemulsificação com implante de lente intraocular.

Agora junta tudo isso na mesma mesa e repara na bagunça danada. Sem uma camada terminológica formal que declare regras gerais válidas pro hospital inteiro, o computador não enxerga doenças, olhos nem remédios. Ele enxerga só fileiras desconexas de letras e números.

Pensa no que acontece sem regras formais dizendo que toda neuropatia óptica glaucomatosa com ângulo aberto entra numa classe específica de risco, e que olho direito e olho esquerdo nunca podem ser a mesma coisa. Qualquer motor de busca clínica falha feio. Ele falha em classificar automaticamente o paciente de alto risco glaucomatoso e falha em barrar uma prescrição que bate de frente com o diagnóstico antes da cirurgia. Faz sentido para você?

### Das redes semânticas ao muro

Só que esse entrevero do hospital não nasceu ontem. Ele repete, ponto por ponto, uma peleia teórica que sacudiu a inteligência artificial simbólica entre o fim dos anos 1960 e meados dos anos 1980. Lá em 1968, o psicólogo computacional Ross Quillian, que cunhou o termo memória semântica em sua tese na Universidade Carnegie Mellon, propôs organizar o conhecimento em redes semânticas.

Seis anos depois, em 1974, veio Marvin Minsky, cofundador do laboratório de inteligência artificial do MIT e inventor do microscópio confocal na década de 1950. Minsky popularizou a ideia de quadros, os famosos frames, estruturando conceitos por herança hierárquica. A ideia parecia linda no quadro branco, bonitinha demais até. Você desenhava caixinhas, puxava umas setinhas dizendo "é um" ou "tem parte", e pronto, o computador parecia entender o mundo.

Só que tinha um probleminha silencioso que minava tudo por baixo dos panos. Aquelas setas não tinham significado matemático fixo. A mesma setinha rotulada "é um" podia indicar que o Seu Zé da Esquina é um paciente, ou que todo glaucoma é uma doença ocular. Também podia valer como propriedade típica que admite exceção, tipo pássaro que voa a menos que seja pinguim, ou uma associação solta inventada na hora. Tudo dependia do código que o programador escrevesse naquela terça-feira de manhã.

Até que entre 1977 e 1978, um jovem cientista da computação norte-americano resolveu arrumar essa bagunça. O nome dele era Ronald Brachman, doutor por Harvard sob orientação de William Woods, que trabalhava na lendária firma de pesquisa Bolt Beranek and Newman, a BBN, em Cambridge, Massachusetts. O laboratório tinha sido fundado em 1948 pelos acústicos Richard Bolt, Leo Beranek e Robert Newman.

Pra você ter uma ideia do calibre da BBN, foi lá dentro que engenheiros construíram em 1969 os primeiros roteadores da ARPANET, os chamados Interface Message Processors. E foi lá também que Ray Tomlinson mandou o primeiro e-mail em rede da história em 1971. Nesse caldeirão de engenharia, Brachman publicou o relatório técnico BBN 3605 apresentando o sistema KL-ONE.

O pulo do gato do KL-ONE foi recusar aquela mistura de conceito com código improvisado. Brachman separou com clareza os conceitos, que são categorias intensionais gerais, dos papéis, que são as relações binárias entre essas categorias. Mais tarde ele passaria por Fairchild, Bell Labs e AT e T Labs, chefiaria a divisão de tecnologia da informação da DARPA entre 2002 e 2005 e atuaria no Yahoo Labs e na Cornell Tech. Com o KL-ONE, a turma da área se empolgou tanto que achou que bastava empilhar construtores cada vez mais expressivos pra ensinar qualquer raciocínio humano à máquina.

Só que a festa durou exatos seis anos. Em 1984, na conferência AAAI, Ronald Brachman juntou forças com o cientista canadense Hector Levesque, pesquisador da Universidade de Toronto com passagem pela Schlumberger. Décadas depois, em 2011, Levesque proporia o famoso desafio de Winograd pra testar senso comum e ganharia o prêmio de excelência em pesquisa da IJCAI em 2013. Os dois publicaram em 1984 um artigo sobre a tratabilidade da subsunção em linguagens de frames que jogou um balde de água gelada na sala inteira.

O que eles provaram, professor? Eles olharam pra operação central dessas linguagens, a subsunção, que é o cálculo que decide automaticamente se todo membro possível de uma categoria A pertence obrigatoriamente a uma categoria B. E demonstraram que o custo computacional dessa operação não cresce devagarinho como uma rampa suave. Ele tem um precipício vertical, um degrau abrupto e brutal.

Acrescentar uma única restrição que parecia boba numa linguagem simples de frames bastava pra arremessar a subsunção do tempo polinomial direto pra intratabilidade exponencial ou pra indecidibilidade total. Toda a família das Lógicas de Descrição, as chamadas DLs, nasceu dessa constatação amarga. O mesmo vale pro padrão W3C OWL 2, publicado em primeira edição em 27 de outubro de 2009 e em segunda edição em 11 de dezembro de 2012. A expressividade nunca sai de graça; a conta sempre chega no processador. Tá claro para você até aqui?

## A TBox por primeiros princípios

Pois bem, se empilhar tudo no mesmo balaio derruba o servidor, como é que as Lógicas de Descrição organizam a casa? Elas dividem qualquer base de conhecimento em três caixas lógicas complementares, quase como separar o código de trânsito, o mapa das estradas e os carros circulando hoje de manhã. A primeira caixa é a TBox, de Terminological Box, a caixa terminológica. A segunda é a RBox, de Relational Box, a caixa das relações. E a terceira é a ABox, de Assertional Box, a caixa dos fatos concretos sobre indivíduos reais.

Hoje a gente vai abrir cada uma dessas três caixas com calma, começando pela TBox. Como já vimos lá no Capítulo 02 sobre estrutura conceitual, a TBox guarda o conhecimento intensional do domínio. Ela registra os conceitos, que a gente chama de classes, e as leis universais que continuam verdadeiras independentemente de quais pacientes estejam sentados na sala de espera hoje. Mesmo que o hospital esteja completamente vazio num feriado, a regra da TBox dizendo que todo glaucoma primário de ângulo aberto é uma forma de glaucoma continua valendo intacta.

Aí você me pergunta: "Tá, professor, como é que a matemática garante que um computador em Porto Alegre e outro em Londres leiam a TBox do mesmo jeito?" Como escapar daquele jeitinho improvisado das redes semânticas de 1968? A resposta tá na semântica teórico-modelo adotada pela especificação W3C OWL 2 Direct Semantics. Vamos desmontar isso sem fórmula assustadora, direto no concreto.

Imagina uma sala gigante fechada cheia de fichas numeradas espalhadas numa mesa imensa. Essa coleção nunca pode estar vazia; sempre existe pelo menos uma ficha ali dentro. Cada ficha representa uma entidade possível do universo: um paciente, um olho direito, um frasco de colírio, uma medição de pressão intraocular. Agora você pega uma caixa de etiquetas coloridas e começa a distribuir etiquetas sobre subconjuntos dessas fichas.

A etiqueta Glaucoma vai pra cima de um punhado de fichas. A etiqueta Paciente vai pra cima de outro punhado. Essa sala de fichas, somada à função que decide exatamente qual subconjunto de fichas recebe cada etiqueta de conceito atômico, recebe o nome formal de interpretação. É o chão sólido onde o significado mora.

Dentro dessa sala, existem duas etiquetas extremas cujo comportamento nunca varia, aconteça o que acontecer. A primeira é o conceito universal, chamado de Top. A etiqueta Top cobre a sala inteirinha sem deixar uma única ficha de fora; tudo o que existe no domínio tá dentro de Top.

A segunda etiqueta extrema é o conceito vazio, chamado de Bottom. A etiqueta Bottom cobre rigorosamente zero fichas; ela equivale ao conjunto vazio. Pensa no Bottom como o botão vermelho de impossibilidade lógica. Se alguma regra da tua ontologia forçar uma única ficha da sala a entrar dentro do conjunto Bottom, pronto, aquela interpretação desmorona por contradição.

### Os cinco construtores da lógica

Agora presta atenção, porque é aqui que a brincadeira fica engenhosa. Com os conceitos atômicos na mão, a TBox usa cinco peças de montagem recursivas pra construir descrições complexas com precisão matemática, sem margem pra achismo. As três primeiras peças são os velhos conhecidos construtores booleanos de conjuntos.

O primeiro construtor é a conjunção, o famoso E lógico. A conjunção entre dois conceitos pega exclusivamente as fichas da sala que carregam as duas etiquetas ao mesmo tempo. É a interseção exata de dois círculos: só entra quem satisfaz a primeira condição e também a segunda.

O segundo construtor é a disjunção, o OU lógico. A disjunção reúne todas as fichas que carregam a primeira etiqueta, todas que carregam a segunda, e também aquelas que carregam ambas. É a união completa dos dois conjuntos.

O terceiro construtor é o complemento, ou seja, a negação lógica. O complemento de um conceito recolhe todas as fichas da sala que ficaram de fora daquela etiqueta. Se a etiqueta marca pacientes com glaucoma, o complemento marca absolutamente tudo o resto que existe na sala, desde pacientes saudáveis até colírios e salas cirúrgicas.

Beleza, agora entram as duas peças mais interessantes, os quantificadores, que conectam fichas umas às outras por meio de setas nomeadas, os papéis binários. O quarto construtor é a restrição existencial, o famoso "existe algum". Ela seleciona toda ficha da sala da qual saia pelo menos uma seta de uma relação específica apontando pra uma ficha dentro do conceito-alvo. No hospital, isso descreve perfeitamente a turma de indivíduos que possui ao menos uma seta de diagnóstico apontando pra algum elemento da classe Glaucoma.

### A armadilha do para todo

E o quinto construtor é a restrição universal, o famoso "para todo". Ela seleciona cada ficha cujas setas daquele tipo, caso existam, apontem exclusivamente pro conceito-alvo. Agora para tudo e guarda esse detalhezinho aqui, porque ele derruba modelador iniciante e até veterano distraído o tempo todo.

Você deve estar pensando assim: bah, professor, se eu exigir numa restrição universal que todos os diagnósticos de um paciente sejam doenças oculares, então o paciente precisa ter pelo menos um diagnóstico ocular, certo? Errado, tchê! É exatamente aí que mora a pegadinha da vacuidade.

Olha o que a lógica faz se a Dona Maria chegar no hospital sem nenhuma seta de diagnóstico cadastrada no prontuário. Saem zero setas de diagnóstico da ficha dela, então nenhuma seta violou a regra apontando pra uma doença cardíaca. Logo, todas as suas zero setas apontam sem violação pro conjunto de doenças oculares!

A restrição universal fica satisfeita por vacuidade quando o sujeito não tem ligação nenhuma naquela relação. Por isso, exigir quantificação universal jamais obriga a existência de um exame ou de um diagnóstico. Se você quer exigir que o paciente realmente tenha pelo menos um exame, precisa usar a restrição existencial. Percebe o padrão?

Com essas cinco peças montadas, a TBox escreve três famílias fundamentais de sentenças declarativas. A primeira família são os Axiomas Gerais de Inclusão de Conceitos, chamados pela sigla GCI. Um GCI declara que todo elemento que pertence ao conjunto da esquerda pertence obrigatoriamente ao conjunto da direita, podendo usar expressões bem complexas dos dois lados.

A segunda família são as equivalências definicionais. Uma equivalência amarra duas inclusões nos dois sentidos ao mesmo tempo, estabelecendo condição necessária e suficiente. Dizer que o conceito C equivale ao conceito D significa que entrar em C é exatamente a mesma coisa que entrar em D, na ida e na volta.

A terceira família são os axiomas de disjunção. Eles afirmam que a interseção entre dois conceitos cai inteira dentro do conceito vazio, o Bottom. Em bom português, nenhuma ficha do universo pode carregar essas duas etiquetas ao mesmo tempo. Um olho direito nunca pode ser simultaneamente um olho esquerdo. Simples assim.

## Do exponencial ao tempo polinomial

Enquanto essa semântica ganhava forma lá na Europa, dois artigos publicados no mesmo ano de 1991 desenharam com giz no chão a linha exata entre decidibilidade e explosão computacional. Em fevereiro de 1991, no periódico Artificial Intelligence, dois pesquisadores alemães ligados ao polo de lógica computacional de Saarbrücken e Frankfurt, Manfred Schmidt-Schauß e Gerd Smolka, publicaram um artigo clássico apresentando a lógica ALC. A sigla vem do inglês Attributive Language with Complements, uma linguagem que reúne exatamente aquelas cinco peças: conjunção, disjunção, negação plena, restrição existencial e restrição universal.

Eles entregaram a ALC junto com um algoritmo de quadros analíticos, os chamados tableaux, provado correto e completo. Pra decidir se uma única expressão conceitual da ALC era satisfatível sem uma TBox cheia de regras globais, a complexidade ficava em PSPACE-completa, ou seja, exigia espaço polinomial de memória. Só que meses depois, ainda em 1991, na conferência IJCAI, outro pesquisador alemão chamado Klaus Schild mostrou uma correspondência fascinante: a lógica ALC era, na verdade, uma variante notacional exata da lógica multimodal proposicional K.

E junto com essa descoberta, Schild expôs o impacto real da TBox. No instante em que você deixa o modelador escrever GCIs arbitrários na TBox, a verificação de consistência e subsunção na ALC pula de PSPACE direto pra ExpTime-completa. Tempo exponencial no pior caso.

Agora, calma aí, tem um lado bom e um lado duro nessa conta. O lado bom é que toda TBox em ALC pode ser traduzida pro fragmento de duas variáveis da Lógica de Primeira Ordem, garantindo decidibilidade. Lá em 1936, Alonzo Church e Alan Turing provaram que a Lógica de Primeira Ordem inteira e sem freios é indecidível. Quer dizer, nenhum programa garante resposta em tempo finito pra qualquer pergunta. Pois a ALC escapa dessa maldição.

Só que o lado duro dói no bolso e no relógio. Pra você ter uma ideia do que significa tempo exponencial na prática, imagina uma árvore de decisões onde cada disjunção nova dobra o número de caminhos que o computador precisa testar. Com dez escolhas seguidas, o motor testa pouco mais de mil caminhos. Tranquilo, qualquer celular faz isso dormindo.

Com vinte escolhas, já passa de um milhão de caminhos. Com quarenta escolhas, o número estoura a casa de um trilhão de caminhos possíveis. Agora transfere essa matemática pra uma terminologia médica com centenas de milhares de doenças e relações cruzadas. Tempo exponencial transforma um servidor milionário numa estátua de mármore. Você está entendendo por que mais memória RAM não resolve?

Essa matemática dura dividiu o padrão W3C OWL 2 em terrenos rigidamente separados. Lá no alto da liberdade total fica o OWL 2 Full, guiado pela semântica baseada em RDF puro, o Resource Description Framework. No OWL 2 Full você pode fazer quase tudo, inclusive tratar uma classe como instância de outra classe sem restrição sintática nenhuma. E o preço dessa liberdade total é implacável: o raciocínio geral no OWL 2 Full é matematicamente indecidível.

Um degrau abaixo fica o OWL 2 DL, que roda sobre a Semântica Direta ancorada na lógica SROIQ com tipos de dados concretos, a letra D no final. O OWL 2 DL preserva a decidibilidade e alimenta motores pesados e famosos. Um deles é o FaCT plus plus, escrito em C mais mais por Dmitry Tsarkov e Ian Horrocks na Universidade de Manchester, que depois ganhou um porte em Java chamado JFact. O outro é o HermiT, criado em Oxford por Rob Shearer, Boris Motik e Ian Horrocks usando o algoritmo de hypertableau.

Só que como o pior caso da SROIQ escala até patamares duplamente exponenciais não determinísticos, jogar um catálogo clínico gigante dentro desses motores expõe a máquina a explosão combinatória e esgotamento de memória. Durante anos, muita gente achou que a medicina digital ia ficar presa pra sempre nesse dilema cruel: ou usava lógica expressiva e esperava horas sem garantia de resposta, ou abria mão da inferência formal.

### A ruptura de Dresden

A virada que salvou as terminologias médicas veio em 2005, na conferência IJCAI em Edimburgo. Ela nasceu de três pesquisadores da Universidade Técnica de Dresden, a TU Dresden, instituição alemã fundada em 1828 como Escola Técnica Real da Saxônia. A cidade teve o centro histórico reconstruído pedra por pedra depois dos bombardeios de 1945 e acabou virando a capital europeia das lógicas leves. Os nomes do trio merecem respeito: Franz Baader, Sebastian Brandt e Carsten Lutz.

Eles apresentaram um artigo lendário chamado Pushing the EL Envelope. Em vez de tentar acelerar um algoritmo exponencial no grito, eles viraram a mesa e fizeram a pergunta contrária: espera aí, quais construtores da lógica são os verdadeiros culpados por obrigar o computador a ficar chutando caminhos alternativos?

Eles pegaram a tesoura e cortaram fora justamente os grandes geradores de ramificação: a disjunção arbitrária, aquele OU lógico livre, a negação geral irrestrita, a quantificação universal e os papéis inversos. O que sobrou no prato foi a família EL plus plus, e sua variante ELH com conceito vazio, o fundo lógico Bottom. Nela você mantém o que uma taxonomia médica realmente usa todo dia: conjunção, restrição existencial, hierarquias e cadeias de papéis, nominais e disjunção restrita apontando pro conceito vazio.

E olha o resultado de cair o queixo que eles provaram matematicamente. Mesmo quando a TBox tá lotada de ciclos e GCIs arbitrários, toda a classificação e a inferência permanecem em tempo polinomial, a classe PTime. Zero explosão exponencial!

Esse golpe de realismo deu origem ao perfil OWL 2 EL e abriu caminho pros raciocinadores baseados em consequências. Um ótimo exemplo é o motor ELK, construído por Yevgeny Kazakov, Markus Krötzsch e František Simančík entre Oxford e Ulm, capaz de classificar centenas de milhares de classes em paralelo em poucos segundos. Cortar liberdade na gramática comprou ordens de grandeza em velocidade. Beleza?

## A TBox rodando no hospital

Agora vamos tirar o jaleco de matemático e vestir o avental da engenharia em produção no Hospital Oftalmológico. Como é que essa TBox vive dentro dos servidores de verdade? Ela fica gravada em grafos RDF serializados em Turtle, alinhada no topo à ontologia superior BFO, a Basic Formal Ontology do Capítulo 03. A equipe combina vocabulários médicos padronizados com uma separação fria de perfis conforme a escala e o risco de cada setor.

A gigantesca taxonomia clínica de doenças e procedimentos alinhada ao SNOMED CT soma mais de 360 mil conceitos ativos e mais de 830 mil relações modeladas em EL plus plus. Por isso, ela roda estritamente em OWL 2 EL, classificada em lote pelo motor ELK. Ali dentro, declarações em Turtle amarram hierarquias básicas, como dizer via relação de subclasse que glaucoma primário de ângulo aberto é subclasse de glaucoma.

Só que o truque de mestre aparece nas definições por equivalência. A TBox declara que paciente de risco glaucomatoso equivale exatamente à interseção de três condições: ser paciente, possuir algum diagnóstico de glaucoma e possuir alguma tonometria de PIO elevada. A primeira liga pela propriedade tem diagnóstico, e a segunda pela propriedade possui aferição. Repara na diferença prática disso.

Graças a essa equivalência definicional, o prontuário eletrônico não depende de o médico lembrar de clicar numa caixinha manual de alto risco no fim de um plantão exaustivo. Assim que os exames e o diagnóstico entram no sistema, o raciocinador deduz automaticamente que aquele indivíduo entrou no protocolo de glaucoma.

Já o módulo de regras operacionais do centro cirúrgico e da farmácia hospitalar joga outro campeonato. Ele tem uma quantidade bem menor de classes, nada comparado aos 360 mil termos do SNOMED CT, só que precisa de disjunções anatômicas e negações plenas pra detectar incompatibilidades que colocam vidas em risco. Pensa num colírio betabloqueador prescrito pra um paciente com histórico de asma, ou dois procedimentos cirúrgicos que não podem coexistir.

Como o perfil OWL 2 EL proíbe disjunção livre e negação geral, esse núcleo compacto roda em OWL 2 DL, auditado pelo motor HermiT dentro das esteiras de integração contínua, o famoso CI. Ali ficam gravadas regras duras como a declaração de que olho direito e olho esquerdo são classes mutuamente disjuntas, e que colírio tópico é completamente disjunto de lente intraocular.

Aí você pode pensar: professor, não dava pra botar o hospital inteiro num perfil só e evitar essa divisão? Vamos testar as duas alternativas pra ver onde cada uma vai pro vinagre. Se você tentar unificar tudo em OWL 2 DL, o SNOMED CT inteiro sufoca o servidor com esgotamento de tempo. Se você tentar rebaixar o centro cirúrgico pra OWL 2 EL, o motor simplesmente ignora ou recusa as negações e cardinalidades que seguram a segurança do paciente. Só a partição modular aguenta o tranco de latência e segurança clínica ao mesmo tempo.

### Três modos de colapso silencioso

Mesmo com a TBox particionada bonitinha, existem três modos de falha críticos que a equipe precisa vigiar todo santo dia, senão o sistema desaba em silêncio. O primeiro modo de falha tem um nome em latim que vem da lógica escolástica medieval do século 12, ligado a pensadores próximos de Guilherme de Soissons: ex falso quodlibet. A tradução literal é direta: do falso segue-se qualquer coisa.

Os lógicos também chamam isso de princípio da explosão. Na lógica dedutiva clássica, se uma única contradição entrar na TBox, ou se alguém classificar o mesmo indivíduo ao mesmo tempo em duas classes disjuntas, a base inteira fica sem nenhum modelo válido. E quando não existe nenhum modelo que satisfaça a base, qualquer conclusão imaginável passa a ser logicamente verdadeira por vacuidade!

O motor consegue provar que o paciente tá curado, que o olho direito é um frasco de colírio e que uma droga contraindicada tá liberada. Curiosidade histórica que vale guardar: foi justamente pra domar essa explosão que lógicos desenvolveram as chamadas lógicas paraconsistentes, um campo onde o Brasil brilhou mundialmente a partir de 1954 graças ao trabalho pioneiro de Newton da Costa. Mas em OWL 2 clássica, não existe paraconsistência nativa; a única vacina é rodar verificação obrigatória de consistência na esteira de CI antes de publicar qualquer mudança na ontologia.

O segundo modo de falha é a latência ao vivo. Imagina o médico clicando pra abrir o prontuário no consultório e o servidor resolvendo ligar um raciocinador DL em tempo real no meio da consulta SPARQL. A tela ia congelar por segundos ou minutos inteiros, deixando o ambulatório inteiro atucanado.

Pra evitar esse sufoco, a engenharia adota a materialização offline. Toda vez que uma nova versão da ontologia passa nos testes da esteira de CI, o raciocinador pré-calcula todas as inferências da TBox nos bastidores e grava tudo num grafo nomeado dedicado exclusivamente às inferências. Quando o médico dispara a consulta SPARQL no consultório, a resposta já tá pronta, mastigada e instantânea.

E o terceiro modo de falha nasce de uma confusão muito comum entre a Suposição de Mundo Aberto, a OWA que conhecemos lá no Capítulo 01, e a validação fechada de cadastros. Na OWA da OWL, um campo em branco nunca é um erro; ele significa apenas que o sistema ainda não conhece aquela informação.

Então imagina tentar obrigar o preenchimento completo de uma guia TISS e TUSS ou de um laudo em LOINC usando uma restrição existencial da TBox. Aliás, pra situar o LOINC, sigla em inglês para Identificadores Lógicos de Observações, Nomes e Códigos: ele nasceu em 1994 no Instituto Regenstrief, em Indianápolis, sob liderança de Clem McDonald. O objetivo foi dar um código universal único pra cada exame laboratorial e observação clínica, como o código 56844-4 pra tonometria.

Pois se uma guia chega sem lateralidade preenchida, a OWL olha praquilo sob OWA e conclui que a lateralidade existe em algum lugar do universo, só não foi informada ainda. Tentar cobrar formulário obrigatório na TBox cria um fiscal cego.

Por isso, a cobrança rígida de campos obrigatórios sai da TBox e vai pra linguagem SHACL, a Shapes Constraint Language padronizada pelo W3C em 20 de julho de 2017, rodando sob Suposição de Mundo Fechado, a CWA. A TBox define o sentido lógico das doenças; o SHACL barra formulário incompleto na porta de entrada. Entendeu a divisão de tarefas?

## A RBox e suas relações

Agora vamos dar um passo além, porque mesmo com a TBox brilhando, consistente e validada, ainda falta metade inteira do quebra-cabeça clínico. Como é que o computador descobre que uma alteração fotografada na mácula pertence, por cadeia anatômica, exatamente ao olho esquerdo que tá agendado pra cirurgia?

Pensa comigo nessa cena cotidiana do ambulatório. Um paciente faz uma tomografia de coerência óptica, o exame de OCT, direcionado especificamente pra mácula do olho esquerdo. O atlas anatômico do hospital sabe que a mácula do olho esquerdo faz parte da retina esquerda, que por sua vez faz parte do olho esquerdo. Enquanto isso, a farmácia registra a dispensação de um frasco de colírio cujo princípio ativo no RxNorm é o maleato de timolol.

Se o motor de inferência não conhecer a álgebra das relações que ligam esses elementos, ele fica completamente míope. Ele não consegue propagar a localização anatômica de parte em parte pra concluir que o exame avaliou o segmento posterior esquerdo. E também não consegue costurar o caminho entre prescrição, dispensação e princípio ativo pra cruzar aquele betabloqueador com a asma anotada em outro ambulatório.

É exatamente pra resolver essa lida que existe a segunda caixa das Lógicas de Descrição: a RBox, de Relational Box, a caixa relacional. Enquanto a TBox distribui etiquetas sobre fichas individuais, a RBox governa as setas binárias que conectam pares ordenados de fichas dentro daquela sala de interpretações. Na OWL 2, esses papéis binários correspondem às propriedades de objeto.

Vamos subir a escada dos construtores da RBox degrau por degrau. O primeiro degrau são os Axiomas de Inclusão de Papéis, os famosos RIAs. Eles organizam hierarquias entre relações: você declara que toda seta de uma relação mais específica implica automaticamente uma seta de uma relação mais geral. Na sopa de letrinhas das Lógicas de Descrição, essa hierarquia de papéis ganha a letra H, e no RDF Schema vira a declaração de subpropriedade.

No degrau seguinte entram as propriedades algébricas das setas. Você pode declarar propriedades inversas, letra I, que viram a ponta da seta ao contrário: se o paciente realizou o exame, então o exame foi realizado pelo paciente. Você pode declarar transitividade, letra S: se A aponta pra B e B aponta pra C, então A automaticamente aponta pra C.

Dá também pra declarar simetria, quando a relação é obrigatoriamente de mão dupla; assimetria; reflexividade; irreflexividade; disjunção entre papéis diferentes; e funcionalidade, letra F. Funcionalidade significa que de cada ficha pode sair no máximo uma única seta daquele tipo apontando pra um único destino.

E no topo dessa engrenagem aparecem os astros da RBox: as cadeias de propriedades, chamadas em inglês de role chains, que dão a letra R à sigla SROIQ. Uma cadeia de propriedades permite compor uma sequência de dois, três ou mais passos seguidos e declarar que percorrer esse trajeto inteiro implica um atalho direto numa propriedade resultante. É uma ponte automática que atravessa vários saltos do grafo sem ninguém precisar digitar o atalho à mão.

### O preço da regularidade global

Só que essa potência relacional trouxe um baita susto matemático pra comunidade de lógica. Em 2006, na conferência KR, três gigantes da área, Ian Horrocks, Oliver Kutz e Ulrike Sattler, apresentaram o artigo que ficou célebre até pelo título bem-humorado: The Even More Irresistible SROIQ. Eles estavam projetando o motor formal que daria sustentação ao futuro padrão OWL 2 DL, evoluindo a lógica anterior chamada SHOIN usada no OWL 1 DL de 2004.

Só que enquanto montavam a SROIQ, esbarraram num perigo seríssimo. Se você deixar o modelador escrever cadeias de propriedades formando ciclos arbitrários umas nas outras, a lógica inteira perde a decidibilidade! Você consegue codificar dentro de um ciclo de relações problemas clássicos que nenhum computador consegue resolver em tempo finito, como o problema da correspondência de Post ou gramáticas livres de contexto indecidíveis.

E tem mais uma combinação venenosa. Misturar uma relação transitiva, ou o alvo final de uma cadeia de propriedades, com contagem de cardinalidade derruba a decidibilidade na hora. O mesmo vale pra irreflexividade ou disjunção de papéis: juntou com transitividade ou cadeia, a garantia de término vai pro brejo.

Pra impedir que o OWL 2 DL desmoronasse no abismo, a especificação do W3C impôs condições globais de regularidade bem severas sobre a RBox inteira. Primeiro, as cadeias de papéis precisam respeitar uma ordem estrita sem ciclos arbitrários. Segundo, restrições de cardinalidade, irreflexividade e disjunção entre papéis ficam liberadas exclusivamente pros chamados papéis simples.

Guarda essa definição de papel simples porque ela volta lá no módulo cirúrgico do hospital, certo? Um papel simples é uma relação que não é transitiva e que também não aparece como alvo no lado direito de nenhuma cadeia de propriedades.

E olha que mesmo com todas essas cercas de segurança de pé, o poder das cadeias de papéis cobra uma conta pesada no silício. Em 2008, Yevgeny Kazakov provou matematicamente que RIQ e SROIQ são estritamente mais difíceis que a antiga SHOIQ.

As cadeias complexas disparam propagações em cascata que jogam a complexidade de pior caso da SROIQ pra N2ExpTime-completa. Isso é tempo duplamente exponencial não determinístico, um degrau exponencial inteiro acima da velha SHOIN do OWL 1. Cada grau extra de liberdade na RBox exige cautela redobrada na engenharia. Faz sentido para você?

## Quando dois olhos viram um

Vamos voltar pro servidor de produção do Hospital Oftalmológico pra ver a RBox na vida real. Em Turtle, o time declara que a relação realizou OCT é subpropriedade de realizou exame oftalmológico. Também marca parte anatômica de como uma propriedade transitiva, fazendo a mácula apontar pra retina e a retina apontar pro globo ocular.

Ao mesmo tempo, a equipe segura a mão e se recusa a marcar como transitiva uma relação associativa como interage com. Pensa no estrago se alguém fizesse isso por descuido: o colírio A interage com o fármaco B, e o fármaco B interage com o remédio C. Marcar transitividade ali faria o motor concluir que A interage com C, inundando o pronto-socorro de alertas farmacológicos falsos. Já a cadeia de propriedades compondo tem exame, avalia estrutura e parte anatômica de pra derivar tem achado em funciona que é uma beleza, puxando o achado da tomografia macular direto pro olho correspondente.

Agora prepara o fôlego, porque chegou a hora de colher aquela cena que eu plantei lá na abertura. Como é que um erro bobo de digitação consegue fundir o olho direito e o olho esquerdo de um paciente num único órgão lógico sem disparar um único alarme?

Esse modo de falha nasce do choque frontal entre duas coisas: propriedades funcionais na RBox e a ausência da Premissa de Nome Único, a sigla UNA, dentro da OWL. Quem passou a vida trabalhando com bancos de dados relacionais carrega um reflexo quase instintivo: se existem duas chaves primárias diferentes na tabela, elas representam duas coisas diferentes no mundo real. Ponto final.

Só que na OWL, não funciona assim. Na Web Semântica, a UNA não vale por padrão. Dois identificadores IRI distintos, sigla em inglês para Identificador Internacionalizado de Recursos, podem ser simplesmente dois apelidos diferentes apontando pro mesmíssimo objeto físico, igualzinho a Estrela da Manhã e Estrela da Tarde apontando pro mesmo planeta Vênus.

Agora acompanha a cena no centro cirúrgico com o paciente P409. A equipe modelou com toda boa intenção a relação incide sobre olho como propriedade funcional. Afinal, cada procedimento cirúrgico ocular incide sobre um único olho de cada vez.

Só que no meio da correria, um erro de digitação ou uma falha na fila de integração associa a mesma cirurgia ao identificador olho direito P409 e também ao identificador olho esquerdo P409. O programador acostumado com banco relacional fica olhando pro monitor esperando estourar uma tela vermelha de erro bloqueando a gravação.

Sabe o que o raciocinador OWL faz? O exato oposto! É como se o motor olhasse pros dados, desse de ombros e falasse assim: "Ué, pessoal, vocês me ensinaram que essa cirurgia só incide sobre um olho. Se ela incide sobre o olho direito P409 e sobre o olho esquerdo P409, então esses dois nomes são o mesmo olho!"

Em completo silêncio, sem disparar nenhum erro, o raciocinador infere a relação sameAs da OWL entre os dois identificadores. Ele funde o olho direito e o olho esquerdo do paciente P409 numa única entidade lógica dentro do grafo! Todas as medidas, exames e prescrições dos dois olhos passam a se misturar no mesmo indivíduo.

Barbaridade, né? Um erro de digitação virou uma mutação anatômica silenciosa dentro do sistema. E qual é a única forma de transformar essa fusão numa contradição que o HermiT ou o FaCT plus plus barram na hora?

Você precisa declarar explicitamente a relação differentFrom da OWL entre as instâncias dos dois olhos, ou declarar a disjunção entre as classes olho direito e olho esquerdo. Com essa barreira lógica no lugar, o motor tenta fundir os dois, bate de cara na disjunção e acende o alarme vermelho na hora. Tá claro para você o tamanho desse perigo?

### Explosão quadrática e caminhos dinâmicos

Passada essa primeira armadilha, entra um segundo gargalo pesado na RBox em produção: a conta de disco e memória na hora de materializar relações transitivas e cadeias de equivalência sameAs. O crescimento aqui não é linear; ele é quadrático.

Pra você ter uma ideia bem concreta dessa escala, imagina um agrupamento de apenas 100 nós conectados em cadeia transitiva ou amarrados como equivalentes por sameAs. Materializar todas as conexões diretas entre eles já gera até 10 mil arestas derivadas. Agora aumenta esse bloco pra mil nós: o volume explode pra até um milhão de triplas extras brotando no banco de grafos.

Num hospital com milhares de estruturas anatômicas e milhões de eventos clínicos, materializar todo fecho transitivo asfixia os índices de disco e devora a memória RAM inteira. Por isso, quem roda isso em escala evita gravar o fecho transitivo no disco e delega a navegação pros property paths, os caminhos de propriedade do SPARQL 1.1, recomendação do W3C publicada em março de 2013.

Com um property path, você escreve na própria consulta que quer seguir um ou mais saltos da relação parte anatômica de partindo de um exame específico. O banco percorre a cadeia sob demanda, só pro paciente que tá sendo consultado naquele segundo, sem inflar o armazenamento com milhões de atalhos pré-calculados que ninguém pediu.

### O dilema dos fatos múltiplos

E aí chegamos ao terceiro dilema da RBox, que esbarra na própria geometria das setas. Nas Lógicas de Descrição, todo papel da RBox é rigorosamente binário: liga um sujeito a um único objeto, uma ponta na outra. Só que a medicina quase nunca cabe numa setinha de duas pontas só.

Pega uma simples aferição de tonometria pra medir a pressão do olho. Esse único fato clínico carrega cinco dimensões inseparáveis ao mesmo tempo: o paciente, a lateralidade entre olho direito e olho esquerdo e o valor em milímetros de mercúrio. Junta a isso o código LOINC do método de aferição e o carimbo exato de data e hora. Como é que você pendura cinco informações numa seta que só aceita duas pontas?

Aí alguém que trabalha com grafos levanta a mão e me interrompe: "Ô professor, mas nos bancos de grafos de propriedades rotuladas, os famosos LPGs como o Neo4j consultado em Cypher, isso é moleza! Eu só colo pares chave-valor direto na aresta entre o paciente e o olho e tá resolvido!"

É verdade! Num Labeled Property Graph, pendurar metadados direto na aresta é facinho e super ergonômico. Só que tem um preço embutido nessa facilidade: os LPGs não oferecem inferência taxonômica formal padronizada em OWL 2. Você ganha praticidade na seta e abre mão do motor lógico dedutivo nativo.

Dentro do ecossistema RDF e OWL, pra representar esses eventos com múltiplos participantes, os chamados eventos n-ários, a indústria testou quatro caminhos ao longo das últimas décadas. E dois deles deram uma baita dor de cabeça.

O primeiro caminho foi a velha reificação padrão do RDF, nascida lá em 1999, usando a classe Statement pra decompor uma única tripla em sujeito, predicado e objeto separados. O problema é que isso multiplica por quatro o volume de triplas pra cada fato anotado e deixa as consultas arrastadas demais.

O segundo caminho tentado foram as chamadas singleton properties, onde você cria um nome de predicado exclusivo pra cada ocorrência individual no banco. Resultado? O índice de predicados do banco de grafos explode em milhões de entradas únicas e perde completamente a seletividade.

Com esses dois caminhos descartados na prática pesada, a engenharia moderna convergiu pra duas saídas limpas e vencedoras. A primeira é a qualificação por classe de evento. Em vez de espremer cinco dados numa seta só, você transforma a própria aferição num indivíduo da classe medição de tonometria, alinhada à ontologia de proveniência PROV-O, recomendação do W3C de 30 de abril de 2013. Dela saem setas binárias limpinhas pro paciente, pro olho, pro valor em milímetros de mercúrio, pro código LOINC e pro horário, mantendo 100 por cento de compatibilidade com os raciocinadores OWL.

A segunda saída é o padrão RDF-star, acompanhado do SPARQL-star, formalizado pelo grupo comunitário do W3C e incorporado à trilha de padronização do RDF 1.2. O RDF-star permite pegar uma tripla inteira, transformá-la numa tripla citada e anexar metadados de proveniência, autor e nível de confiança direto sobre ela, sem a explosão quádrupla da reificação clássica. Ele brilha sempre que o foco é rastreabilidade e metadados sem precisar rodar inferência OWL clássica sobre o conteúdo interno das triplas citadas.

Olha onde chegamos até aqui. A TBox e a RBox tão erguidas, consistentes, protegidas contra fusões silenciosas de olhos, livres da explosão quadrática e preparadas pra eventos com múltiplos atributos. Só que até esse segundo, o nosso Hospital Oftalmológico continua vazio como um prédio recém-entregue antes da inauguração.

Não tem um único paciente, exame ou colírio registrado lá dentro ainda. O teste de fogo começa agora, quando milhões de fatos reais, incompletos e espalhados ao longo dos anos desembarcam na terceira caixa, a ABox. É aí que duas filosofias opostas batem de frente sobre o que significa um simples campo em branco.

## A ABox e os fatos reais

Pois bem, vamos abrir as portas do nosso Hospital Oftalmológico e deixar os pacientes entrarem. Sem gente circulando nos corredores, toda aquela lei da TBox e da RBox fica em silêncio absoluto.

É na terceira caixa, a ABox, de Assertional Box, que a vida real do hospital acontece em fatos concretos, datados e mutáveis. É ali dentro que moram os indivíduos nomeados de carne e osso e os eventos do dia a dia.

Pensa num prontuário típico entrando no sistema hoje. Ali aparece a paciente Pac 4821, junto com seu olho direito OD 4821 e seu olho esquerdo OE 4821. Logo em seguida entra a tonometria de aplanação PIO 901 marcando 24 vírgula zero milímetros de mercúrio no olho direito, medida às nove horas e quinze minutos do dia 10 de dezembro de 2026.

Na sequência chegam o exame de OCT 104 carimbado com o código LOINC 56844-4, a dispensação do colírio de latanoprosta catalogado no vocabulário RxNorm e a guia TISS amarrada ao código TUSS 30306027 pra uma cirurgia de facoemulsificação. Tudo isso vive na ABox, mudando a cada minuto conforme novos pacientes chegam.

E é justamente quando milhões dessas afirmações heterogêneas e espalhadas ao longo dos anos desembarcam no servidor que o bicho pega. O sistema precisa dar conta de três exigências que puxam pra lados opostos. Dados incompletos jamais podem virar negações clínicas falsas, dados corrompidos jamais podem envenenar os raciocinadores, e consultas analíticas ou agentes de inteligência artificial precisam receber resposta rápida e determinística.

Formalmente, a ABox é surpreendentemente simples por dentro. Ela reúne um conjunto finito de declarações sobre nomes individuais divididas em apenas dois formatos. O primeiro formato são as asserções de conceito, que colocam uma ficha concreta dentro de um conjunto da TBox, tipo afirmar que Pac 4821 pertence à classe Paciente.

O segundo formato são as asserções de papel, que desenham uma seta concreta entre duas fichas da sala, tipo ligar o exame OCT 104 ao olho direito OD 4821. Quando você junta TBox, RBox e ABox no mesmo motor, aparecem quatro grandes tarefas voltadas diretamente pros dados.

A primeira é conferir a consistência global da base inteira. A segunda é a checagem de instância, que decide se a base implica logicamente que um indivíduo pertence a certa classe. Em lógicas que possuem negação, esse teste funciona por absurdo: você finge que o paciente não pertence à classe e vê se a base inteira implode em contradição.

A terceira tarefa é a realização, que encontra o conjunto das classes nomeadas mais específicas às quais cada indivíduo pertence. E a quarta é a resposta a consultas mediada por ontologias, conhecida pela sigla OMQA, onde perguntas conjuntivas cruzam os fatos da ABox com todas as leis da TBox e da RBox. Beleza?

### Mundo aberto contra mundo fechado

Só que existe uma peleia filosófica escondida em cada campo em branco de um prontuário eletrônico. Pra entender por que tanto engenheiro experiente tropeça feio nessa curva, a gente precisa voltar até 1978, no Canadá.

Naquela época, trabalhando entre a Universidade da Colúmbia Britânica e a Universidade de Toronto, um cientista da computação canadense chamado Raymond Reiter publicou um ensaio marcante sobre bancos de dados de mundo fechado. Esse pesquisador canadense nasceu em Toronto, doutorou-se pela Universidade de Michigan e deixou uma marca gigantesca na computação. Além do artigo de 1978, Reiter criou a Lógica de Padrões em 1980, fundou em 1987 a teoria moderna de diagnóstico por primeiros princípios e venceu o prêmio de excelência da IJCAI em 1993.

Pois bem, em 1978, Raymond Reiter formalizou a Hipótese do Mundo Fechado, a famosa CWA. É a regra silenciosa que governa praticamente todo banco de dados SQL do planeta e toda programação lógica baseada em negação por falha.

O raciocínio da CWA é bem fácil de visualizar. Imagina você olhando pro painel gigante de embarque num aeroporto, procurando um voo direto das 14 horas pra Curitiba. Você passa o olho na lista inteira e o voo não aparece. Sob a CWA de Reiter, aquilo que não tá na lista e não pode ser provado a partir dela simplesmente não existe; você fecha a mala e assume com certeza que o voo não vai sair.

Pra estoque de loja, tabela de voos ou fechamento de folha salarial, essa presunção funciona que é uma maravilha. Agora leva essa mesma regra cega pra um hospital oftalmológico quando o Seu Zé da Esquina chega transferido às pressas de uma clínica do interior. O prontuário importado veio com o campo de alergia a medicamentos completamente em branco.

Se o computador aplicar a CWA ali no piloto automático, sabe o que ele faz? Carimba o Seu Zé como "livre de alergias" e libera na farmácia um colírio betabloqueador capaz de desencadear uma crise asmática gravíssima!

É exatamente pra barrar essa tragédia que a ABox das Lógicas de Descrição adota o caminho contrário: a Suposição de Mundo Aberto, a OWA, somada à ausência da Premissa de Nome Único, a UNA. Na OWA, o campo em branco significa exatamente aquilo que qualquer médico prudente pensa na vida real: "eu ainda não sei". A ausência de registro jamais vira prova de ausência da doença ou da alergia.

Aí você me olha meio desconfiado e pergunta: "Ô professor, então o mundo aberto resolve tudo e a gente joga a CWA no lixo?" Capaz! Nem pensar nisso!

Quem veio do mundo SQL geralmente passa raiva na primeira semana usando OWL, porque a máquina se recusa a chiar quando falta um campo obrigatório. Só que na prática hospitalar você precisa das duas filosofias convivendo em zonas separadas.

Na triagem clínica com dados parciais de transferência, a OWA salva vidas impedindo falsas negativas. Já na porta do centro cirúrgico, o hospital precisa do rigor absoluto da CWA pra liberar uma cirurgia de catarata ou mandar uma guia TISS e TUSS pro convênio. Sem lateralidade marcada entre olho direito e olho esquerdo e sem termo de consentimento assinado, ninguém entra na sala. Faz sentido para você?

### O silêncio entre duas consultas

E antes da gente ir pros servidores, tem mais um detalhezinho que assombra qualquer prontuário de doença crônica: o tempo. Um paciente com glaucoma mede a pressão intraocular hoje em março, volta pro retorno em julho ou setembro e só refaz o exame meses depois.

Entre uma consulta e outra sobram centenas de dias completamente mudos dentro da ABox. Se um médico ou algoritmo perguntar qual era o quadro clínico do paciente em junho, quando só há medições em março e setembro, uma lógica estática fica olhando pro vazio sem resposta.

Pra resolver essas bases longitudinais esparsas sem cair na explosão exponencial da lógica temporal completa, pesquisadores criaram Lógicas de Descrição temporais leves, como a T ELH com fundo lógico. Ela combina a família tratável ELH com semântica de mundo mínimo e operadores convexos. Na prática, esses operadores permitem interpolar estados clínicos crônicos persistentes no intervalo entre medições datadas, mantendo a complexidade sobre os dados em tempo polinomial, na classe PTime. Um baita respiro pra medicina de acompanhamento crônico, né?

## Virtualizar ou materializar o grafo

Agora vamos descer pra sala de servidores do Hospital Oftalmológico, porque a pergunta aqui é direta e pragmática. Numa asserção típica em Turtle, a aferição PIO 901 entra como instância de tonometria de aplanação ligada ao paciente Pac 4821 e ao olho OD 4821. Ela carrega também o código LOINC 56844-4, o valor decimal 24 vírgula zero e o horário das nove horas e quinze minutos de 10 de dezembro de 2026 UTC. Esse carimbo temporal e toda a linhagem do dado são rastreados pela ontologia W3C PROV-O, recomendação de 30 de abril de 2013 organizada em três pilares: Entidades, Atividades e Agentes.

A grande dor de cabeça é a escala. Como você transforma milhões de linhas espalhadas nos bancos legados do hospital nessas triplas da ABox sem estourar o orçamento, sem atrasar o faturamento e sem desrespeitar a privacidade dos pacientes?

Na engenharia moderna de grafos de conhecimento, existem duas rotas concorrentes, e cada uma cobra sua conta bem definida. Vamos colocar as duas lado a lado pra ver onde cada uma brilha e onde cada uma engasga.

### A rota da virtualização OBDA

A primeira rota é a virtualização via Acesso a Dados Baseado em Ontologias, conhecida pela sigla OBDA, ou pelo nome mais moderno de Grafos de Conhecimento Virtuais, os VKGs. A sacada aqui é elegante demais: você não move nem duplica um único megabyte de prontuário. Os dados continuam quietinhos dentro do banco relacional PostgreSQL que o hospital já mantém há anos.

Em cima dessas tabelas, a equipe escreve mapeamentos declarativos no padrão W3C R2RML, a linguagem oficial de mapeamento de bancos relacionais pra RDF publicada em 27 de setembro de 2012. Esses mapeamentos definem mapas de triplas, tabelas lógicas, moldes de identificadores de sujeito e referências cruzadas, ensinando o sistema a enxergar colunas SQL como se fossem triplas RDF virtuais.

Quem faz essa mágica ao vivo são motores como o Ontop, desenvolvido na Universidade Livre de Bozen-Bolzano pelo grupo de Diego Calvanese. Quando uma aplicação ou analista manda uma consulta SPARQL usando o vocabulário médico da ontologia, o Ontop intercepta o pedido e reescreve tudo na hora em código SQL otimizado, rodando sob o perfil OWL 2 QL.

Olha as duas grandes virtudes desse caminho. Primeiro, frescor instantâneo de segundo a segundo pro faturamento TISS e TUSS: mudou na tabela do PostgreSQL, mudou na consulta no mesmo milissegundo. Segundo, conformidade limpa com a Lei Geral de Proteção de Dados, a LGPD, Lei brasileira número 13.709 de 2018, porque você minimiza cópias físicas de dados médicos sensíveis espalhadas pela rede.

Só que nada vem de graça, tá? A contrapartida da virtualização aparece em dois lugares. A expressividade lógica fica presa ao teto da família DL-Lite, que corta fora vários construtores avançados. Além disso, consultas com muitos saltos semânticos geram junções SQL gigantescas sobre tabelas milionárias, derrubando a velocidade da resposta.

### A rota da materialização determinística

Aí entra a segunda rota: a materialização determinística em lote. Em vez de reescrever SQL ao vivo, você monta uma esteira que extrai os dados periodicamente, gera as triplas RDF de verdade e grava tudo num banco de grafos dedicado.

Só que prontuário moderno não mora só em tabela relacional. O hospital recebe arquivos JSON no padrão clínico FHIR, sigla em inglês para Recursos Rápidos de Interoperabilidade em Saúde. Mantido pela organização HL7 desde 2011, o FHIR substituiu o rígido HL7 versão 2 por recursos granulares como paciente, observação e dispensação acessados via APIs REST. E chegam também montanhas de guias XML do padrão TISS.

Como o R2RML clássico só enxerga banco relacional, em 2014 pesquisadores do laboratório IDLab da Universidade de Ghent, na Bélgica, criaram a linguagem RML. Sob coordenação de Anastasia Dimou e Ruben Verborgh, eles estenderam o mapeamento declarativo pra JSON, XML, CSV e APIs web, e depois criaram o RML-star pra gerar triplas citadas RDF-star.

Pra transformar esses mapeamentos em triplas voando baixo, o hospital pode rodar motores em Python como o Morph-KGC, criado por Julián Arenas-Guerrero e colegas do Ontology Engineering Group na Universidade Politécnica de Madrid. O Morph-KGC ficou famoso por particionar os mapeamentos pra cortar duplicatas e acelerar a geração em ordens de grandeza.

E onde essas triplas materializadas vão morar? Em bancos de grafos dedicados, os triplestores, como o GraphDB ou o RDFox. O GraphDB, desenvolvido pela empresa Ontotext lá em Sófia, na Bulgária, como evolução do antigo OWLIM, brilha no armazenamento persistente com inferência por encadeamento pra frente em OWL 2 RL e índices textuais. Já o RDFox nasceu de pesquisas em Oxford em 2013 e virou empresa em 2017 nas mãos da Oxford Semantic Technologies, cofundada por Ian Horrocks, Boris Motik e Bernardo Cuenca Grau. Ele roda raciocínio Datalog incremental em memória principal com paralelismo multicore em poucos milissegundos.

Rodando sob OWL 2 RL ou OWL 2 EL, a materialização entrega travessias de múltiplos saltos em milissegundos, com desempenho previsível. O preço que você paga é manter armazenamento extra e aceitar uma janela controlada de consistência eventual entre uma rodada de carga e a próxima. Tá claro para você o equilíbrio entre virtualizar e materializar?

### Quarentena SHACL e saída MCP

Independentemente de escolher virtualização ou materialização, existe uma regra de ouro que separa hospital seguro de desastre anunciado. Deixar dados crus vindos do sistema legado caírem direto dentro do raciocinador equivale a jogar areia dentro da turbina de um avião.

Antes de qualquer tripla da ABox chegar perto do motor lógico, ela passa obrigatoriamente por um portão de validação SHACL configurado no padrão de fechamento localizado. Formas de nó no SHACL cobram, sob mundo fechado, contagem mínima um e contagem máxima um pra lateralidade restrita estritamente a olho direito ou olho esquerdo. Cobram tipo decimal válido pro valor da PIO e presença obrigatória do código TUSS.

Qualquer registro torto ou incompleto que bater nesse portão não entra no grafo principal. Ele é desviado na mesma hora pra um grafo nomeado de quarentena, onde a equipe de dados corrige o defeito sem deixar aquele erro detonar inconsistências globais ou fusões silenciosas de sameAs no resto do hospital.

Agora presta atenção numa pegadinha teórica sutil que pega desprevenido até engenheiro calejado. Você pode pensar assim: "Ô professor, não era mais bonito rodar validação SHACL ao mesmo tempo em que os axiomas OWL vão inferindo tudo junto?"

Pois é, no papel parece um puxadinho genial, só que a matemática cobra caro. Validar formas SHACL simultaneamente com inferência OWL ativa, mesmo em fragmentos Horn normalmente tratáveis, dispara a complexidade combinada do problema pra ExpTime-completo! Além disso, as restrições existenciais da OWL criam nós anônimos que brigam feio com a validação fechada do SHACL.

Por isso, esteiras de produção rápidas escolhem entre duas táticas limpas e previsíveis. A primeira materializa as inferências da ABox já aprovada em processamento offline dentro de um grafo nomeado de inferências. Toda rodada ganha trilha completa de auditoria PROV-O, registrando exatamente qual atividade e qual agente geraram cada lote derivado.

A segunda tática usa reescrita sensível à ontologia, como a ferramenta ShacOWL voltada ao fragmento OWL EL menos. Ela compila os axiomas da TBox direto pra dentro das expressões de caminho do SHACL, permitindo validar tudo numa passada só. E aí você evita o estouro de complexidade sem perder segurança, tá vendo?

E lá na ponta final, quem consome esses dados hoje? Cada vez mais, agentes de inteligência artificial conectados por servidores MCP, o Model Context Protocol que vamos explorar a fundo no Capítulo 06. Esses agentes acessam exclusivamente os grafos validados e materializados por meio de ferramentas tipadas somente leitura. Assim, nenhuma alucinação probabilística e nenhuma consulta malformada de um modelo de linguagem consegue corromper a fronteira entre TBox, RBox e ABox. Faz sentido essa blindagem toda?

## O motor de inferência ligado

Agora sim! Temos TBox consistente, RBox regulada e ABox alimentada, limpa e validada. Só que sem ligar o motor de inferência, o famoso raciocinador ou reasoner, toda essa engenharia continua imóvel como uma planta baixa guardada numa gaveta.

Volta comigo pro ambulatório de glaucoma numa manhã agitada. O prontuário registra uma tonometria de aplanação marcando PIO de 26 vírgula zero milímetros de mercúrio no olho direito. No mesmo olho, o tomógrafo de coerência óptica mostra afinamento da camada de fibras nervosas da retina. A farmácia hospitalar libera maleato de timolol pro paciente.

Enquanto isso, num guichê paralelo, uma guia TISS agenda uma cirurgia de facoemulsificação com código TUSS. Só que alguém escorregou o dedo no teclado e associou aquela mesma guia simultaneamente às duas lateralidades: olho direito e olho esquerdo!

Olha o que acontece num banco relacional comum ou num grafo RDF consultado sem motor lógico. O sistema olha pra essas quatro linhas separadas e não pisca nem um olho. Se o médico esqueceu de marcar manualmente a caixinha "alto risco glaucomatoso", o banco nunca vai descobrir que o paciente entrou em perigo. E a guia com dupla lateralidade escorrega tranquilinha até a fila do centro cirúrgico e até os agentes de apoio à decisão.

Quando você liga o raciocinador, o jogo muda da água pro vinho graças a dois pilares matemáticos da W3C OWL 2 Direct Semantics. O primeiro pilar é a consistência: uma base de conhecimento é consistente se existir pelo menos uma sala de interpretações válida que satisfaça todas as regras da TBox, da RBox e da ABox ao mesmo tempo.

O segundo pilar é a implicação lógica. Uma conclusão nova tá logicamente implicada pela base quando ela é verdadeira em absolutamente todas as salas de interpretação possíveis que respeitam a base, sem uma única exceção. Não é chute estatístico nem probabilidade; é necessidade dedutiva pura.

### Os cinco serviços de raciocínio

Apoiado nesses dois pilares, um raciocinador oferece cinco serviços padrão. Em lógicas expressivas com conjunção e negação plena, como a ALC e a SROIQ com tipos de dados, esses cinco serviços guardam uma elegância matemática linda. Todos se reduzem uns aos outros por meio de provas por absurdo. Vamos passar pelos cinco degrau por degrau.

O primeiro serviço é a verificação de consistência da base inteira. Ele responde à pergunta existencial número um do sistema: existe pelo menos um cenário lógico onde tudo o que declaramos faça sentido junto sem contradição?

O segundo serviço é a satisfatibilidade de conceito. Ele testa se uma classe definida na TBox consegue conter ao menos um indivíduo sem se autodestruir, ou seja, prova que a classe não desabou silenciosamente dentro do conceito vazio Bottom. Na prática, esse serviço funciona como um baita detector de erro humano na modelagem. Se alguém escreveu por engano uma definição impossível, tipo um colírio que também é lente intraocular, o raciocinador aponta a classe insatisfatível na hora, antes de ir pra produção.

O terceiro serviço é a subsunção. Ele decide se todo indivíduo da classe C pertence obrigatoriamente à classe D em todos os modelos possíveis. Como é que o motor prova isso em lógicas com negação? Ele monta uma armadilha maliciosa tentando construir um indivíduo que seja C e ao mesmo tempo não seja D. Se for matematicamente impossível criar esse indivíduo, pronto, a subsunção tá provada com 100 por cento de certeza.

O quarto serviço é a classificação automática. Aqui o raciocinador calcula o fecho transitivo completo da subsunção entre todos os pares de conceitos nomeados da TBox. Ele reorganiza a poli-hierarquia inteira da ontologia sozinho, descobre heranças múltiplas que nenhum ser humano desenhou à mão, junta classes logicamente equivalentes e isola qualquer classe vazia.

E o quinto serviço une a verificação de instância e a realização. Pra cada paciente, exame ou prescrição na ABox, o motor testa se negar o pertencimento daquele indivíduo a uma classe gera inconsistência global, entregando ao final o conjunto exato das classes mais específicas às quais o indivíduo pertence.

Agora repara numa diferença importante nos bastidores. Em fragmentos leves sem negação geral livre, como a lógica ELH com fundo lógico, não dá pra fazer aquele truque de adicionar a negação e testar por absurdo. Em vez disso, o raciocinador usa algoritmos baseados em consequências: normaliza todos os axiomas da TBox em pecinhas padronizadas e roda regras de completamento e saturação em tempo polinomial, na classe PTime. Ele vai derivando todas as inclusões implicadas direto na fonte, e acusa inconsistência global no instante em que o conceito universal Top desaba dentro do conceito vazio Bottom. Você está entendendo como a peça encaixa?

### Quatro serviços para explicar decisões

Só que quem já trabalhou em hospital sabe muito bem de uma verdade incômoda. Um alerta vermelho piscando na tela dizendo apenas "base inconsistente" sem dizer o porquê vira ruído que a equipe clínica aprende a ignorar em dois dias.

Se o motor bloqueia uma prescrição ou classifica um paciente de jeito inesperado, o médico e o engenheiro precisam auditar o motivo exato. Por isso, a literatura científica e a prática clínica desenvolveram quatro serviços não padrão que tiram o raciocinador da caixa-preta.

O primeiro é a explicação de implicações, chamada também de justificação. Em vez de jogar dez mil axiomas no colo do médico, a justificação isola o subconjunto mínimo de axiomas da TBox responsável por disparar aquela inferência ou contradição específica. O clínico lê três ou quatro regras diretas e entende na hora o fio da meada.

O segundo serviço é o reparo de ABox. Quando dados sujos de dois sistemas diferentes colidem, em vez de deixar o hospital inteiro paralisado, o algoritmo calcula o maior subconjunto consistente possível dos fatos clínicos, isolando exatamente quais asserções precisam ser corrigidas.

O terceiro serviço é a abdução. Enquanto a dedução vai das causas pras consequências, a abdução faz o caminho inverso: olha pra um conjunto de sinais clínicos observados e propõe hipóteses diagnósticas faltantes capazes de explicar logicamente aqueles achados.

E o quarto serviço é a extração de módulos, formalizada entre 2007 e 2008 pelos pesquisadores Bernardo Cuenca Grau, Ian Horrocks, Yevgeny Kazakov e Ulrike Sattler com os chamados módulos baseados em localidade. Pensa na utilidade brutal disso na lida diária do hospital. Em vez de carregar todos os 360 mil conceitos do SNOMED CT toda vez que a equipe testa uma regra ocular, a extração de módulos recorta uma fatia bem enxuta da ontologia. E o melhor: ela entrega prova matemática de preservação conservativa de todas as inferências pro vocabulário de oftalmologia. É genial demais, né?

## Subclasse contra equivalência na prática

Agora chega perto, porque eu vou te mostrar o detalhezinho de sintaxe que mais derruba projetos de ontologia em produção. No papel parece uma coisinha à toa, uma linha de diferença no arquivo Turtle. Na prática, decide se o teu raciocinador vai trabalhar como assistente clínico esperto ou ficar parado de braços cruzados.

Estou falando da diferença entre condição apenas necessária e condição necessária e suficiente. Em OWL, isso corresponde à escolha entre declarar subclasse, usando subClassOf, ou declarar equivalência definicional, usando equivalentClass.

Olha o que acontece se o engenheiro declara na TBox que paciente de risco glaucomatoso é apenas subclasse de quem tem tonometria de PIO elevada e exame de OCT alterado. Essa seta só anda em mão única! O raciocinador lê aquilo e pensa assim: "Beleza, se algum médico vier me avisar manualmente que o Seu João é paciente de risco glaucomatoso, eu já sei que ele deve ter esses exames."

Só que quando os resultados reais do Seu João desembarcam na ABox, com pressão de 26 vírgula zero milímetros de mercúrio e OCT alterado, o raciocinador não move uma palha! Ele fica sentado esperando alguém digitar a etiqueta de alto risco à mão.

Agora muda uma única declaração. Troca subclasse por equivalência definicional pra classe paciente de risco glaucomatoso. Você declara que ela equivale exatamente à interseção de ser paciente, ter tonometria de PIO elevada via possui aferição e ter OCT alterado via tem exame.

A seta vira avenida de mão dupla! No segundo em que entram a PIO de 26 vírgula zero milímetros de mercúrio e o OCT alterado na ABox, o motor dispara sozinho a tripla de alto risco glaucomatoso, sem nenhum clique manual. Ao mesmo tempo, na RBox, a cadeia compondo tem exame e avalia estrutura pra derivar tem achado em empurra automaticamente a lateralidade olho direito do exame OCT 104 pro achado clínico do paciente. E enquanto isso, as disjunções entre olho direito e olho esquerdo e entre colírio tópico e lente intraocular vigiam o sistema inteiro como sentinelas sem descanso.

### Blindagem completa contra falhas silenciosas

Mesmo com essa engrenagem redondinha, as armadilhas de produção continuam esperando o menor vacilo. A gente já viu o tamanho do estrago quando alguém esquece que a OWL roda sob OWA e sem UNA. Sem registro de alergia, o estado fica desconhecido. Já se um erro cadastral amarrar duas IRIs diferentes à propriedade funcional ocupa sala cirúrgica sem declaração de differentFrom, o motor infere sameAs silenciosamente e funde dois prontuários dentro da mesma sala!

E tem outra dor de cabeça se a esteira de integração contínua esquecer a checagem de consistência. Basta um indivíduo tipado por engano como olho direito e olho esquerdo diante da disjunção pra detonar o princípio ex falso quodlibet e derrubar a validade lógica da base inteira. Tá, professor, mas como é que a gente segura tudo isso ao mesmo tempo?

Por isso, no Hospital Oftalmológico em produção, nenhuma defesa anda sozinha; elas trabalham em sequência fechada. Na porta de entrada, o portão SHACL aplica fechamento localizado pras guias TISS, códigos TUSS e escalas cirúrgicas, podendo até compilar axiomas do fragmento OWL EL menos via reescrita ShacOWL.

Na camada de inferência, o time abandona o raciocínio DL ao vivo durante consultas SPARQL e adota materialização offline num grafo nomeado de inferências auditado pela ontologia PROV-O. Pra modelar eventos clínicos ricos sem sofrer nem a multiplicação quádrupla da reificação clássica do RDF nem a falta de inferência taxonômica nativa dos grafos de propriedades em Cypher, recorre a classes-evento ou a RDF-star. E na ponta inteligente, entrega aos agentes conectados via MCP e GraphRAG, que a gente vai dissecar no Capítulo 06, exclusivamente subgrafos consistentes, versionados e rastreáveis.

Só que agora a gente bate no ponto mais concreto de todos, onde teoria elegante e servidor real se encaram olho no olho. Com tantas caixas, perfis e armadilhas na mesa, qual motor específico você liga em cada setor do hospital? E por que um único algoritmo entrou em colapso espetacular lá em Manchester nos anos 1990, disparando uma corrida de vinte anos que gerou os três grandes raciocinadores da medicina digital?

## O colapso do projeto GALEN

Vamos entrar direto na sala de servidores do Hospital Oftalmológico quando o desafio sobe de nível. Imagina a equipe conectando a ontologia departamental à edição internacional completa do SNOMED CT pra classificar expressões médicas pós-coordenadas bem complexas. Coisa séria mesmo, tipo glaucoma secundário a uveíte anterior no olho esquerdo associado a edema macular cistoide.

É nesse instante exato que a teoria bonita das aulas de lógica bate de frente com o relógio da máquina. Se você descarrega esses mais de 360 mil conceitos e mais de 830 mil relações biomédicas dentro de um raciocinador genérico de quadros analíticos, os chamados tableaux, o resultado é um sufoco danado. O processo devora dezenas de gigabytes de memória RAM e morre por esgotamento de tempo bem antes de terminar a poli-hierarquia.

Aí você pensa: "Ah, professor, fácil, então eu tiro esse motor pesado e boto um classificador ultrarrápido de taxonomias no hospital inteiro!" Calma aí, porque fazer o inverso cobra um preço ainda mais assustador.

Se você colocar esse motor especializado ultrarrápido no módulo de regras do centro cirúrgico, onde disjunções explícitas, negações e restrições de cardinalidade qualificada vigiam a segurança do paciente, sabe o que acontece? Ele rejeita ou ignora silenciosamente exatamente os axiomas que impedem colisões cirúrgicas ou farmacológicas! Escolher a ferramenta de raciocínio caminha de braço dado com escolher o perfil OWL 2 de cada subsistema.

Pra entender como a ciência da computação escapou dessa sinuca de bico sem escolher entre lentidão mortal e cegueira lógica, a gente precisa pegar um avião até o norte da Inglaterra no fim da década de 1990. Mais especificamente, até a Universidade de Manchester.

Olha o peso histórico daquele endereço. Manchester tinha liderado a mecanização industrial britânica dois séculos antes. E foi lá, em 21 de junho de 1948, que Frederic Williams, Tom Kilburn e Geoff Tootill ligaram o Small-Scale Experimental Machine, apelidado carinhosamente de Manchester Baby. Foi o primeiro computador eletrônico de programa armazenado em memória da história! Quase meio século depois, o departamento de ciência da computação dessa mesma universidade virou o berço dos raciocinadores OWL modernos, da biblioteca OWL API e da migração do editor Protégé pra OWL.

Lá no fim dos anos 1990, o médico e cientista da computação Alan Rector coordenava em Manchester um projeto europeu ambicioso chamado GALEN. O objetivo de Rector era acabar com a explosão combinatória de códigos médicos pré-fabricados criando uma terminologia médica composicional, reutilizável e independente de idioma. Pra isso, o consórcio montou uma linguagem chamada GRAIL, lotada de relações transitivas e de milhares de Axiomas Gerais de Inclusão de Conceitos, os GCIs.

Quando a turma pegou a base do GALEN e jogou dentro dos algoritmos teóricos de tableaux publicados nos artigos da época, foi um fiasco de proporções épicas. Os programas simplesmente não terminavam nunca! Ficavam rodando em círculos até estourar a memória.

Por quê? Por causa de uma explosão silenciosa escondida nos livros-texto. Na versão pura da teoria, cada GCI genérico era convertido numa regra universal disparada sobre absolutamente todos os indivíduos criados no grafo-modelo. A cada novo nó que brotava no grafo, milhares de GCIs abriam novas bifurcações disjuntivas em cascata. A árvore de buscas virava um labirinto sem fim.

### Os truques de Ian Horrocks

Só que o GALEN acabou virando o melhor teste de estresse involuntário da história da inteligência artificial simbólica. Entre 1997 e 1998, um doutorando de Manchester chamado Ian Horrocks resolveu encarar aquela parede de frente.

Pra você dimensionar quem é esse pesquisador, Ian Horrocks hoje é professor na Universidade de Oxford e membro da Royal Society. A carreira dele liga diretamente a engenharia prática de Manchester e Oxford à liderança dos grupos de trabalho do W3C que padronizaram tanto o OWL 1 em 2004 quanto o OWL 2 em 2009.

Pois naquela tese de doutorado, Horrocks construiu um motor batizado de FaCT, sigla em inglês para Classificação Rápida de Terminologias. Em vez de cruzar os braços aceitando que a teoria condenava a prática à lentidão, ele trouxe quatro truques pesados emprestados de solucionadores booleanos SAT e de problemas de satisfação de restrições pra dentro dos tableaux.

O primeiro truque chamava-se absorção. Antes de sair montando grafo-modelo, o FaCT pré-processava aqueles milhares de GCIs genéricos e absorvia quase todos dentro de definições primitivas de conceitos atômicos, matando no berço a maioria das bifurcações globais inúteis.

O segundo truque era o backjumping dirigido por dependência. Imagina que o algoritmo chutou uma escolha lá no passo cinco, seguiu andando até o passo vinte e cinco e bateu numa contradição causada justamente pela escolha do passo cinco. Um algoritmo burro volta pro passo vinte e quatro, depois vinte e três, vinte e dois, desfazendo dezenove escolhas completamente inocentes. O backjumping de Horrocks pula direto pro passo cinco, o verdadeiro culpado!

Somando absorção e backjumping ao desdobramento preguiçoso e à ramificação semântica, o FaCT fez o que parecia impossível: classificou a ontologia GALEN inteira em tempos práticos. Deu um baita fôlego novo pra inteligência artificial simbólica na medicina. Entendeu o tamanho da virada?

### A parede matemática do OWL 2

Só que tem uma lição dura que todo engenheiro precisa respeitar: otimizar código nunca revoga teorema de complexidade. Na década seguinte, enquanto o W3C construía a recomendação OWL 2, publicada em primeira edição em 27 de outubro de 2009 e revisada em 11 de dezembro de 2012, o precipício matemático voltou a cobrar seu preço.

No topo irrestrito, o OWL 2 Full, guiado por semântica RDF sem freios sintáticos, permanecia matematicamente indecidível. Nenhum programa garante resposta em tempo finito pra todas as entradas.

Logo abaixo fica o OWL 2 DL, sustentado pela Semântica Direta da lógica SROIQ com tipos de dados criada por Ian Horrocks, Oliver Kutz e Ulrike Sattler em 2006. Ele garante a decidibilidade mantendo aquelas cercas rigorosas sobre papéis não simples. Lembra? Relações transitivas e alvos de cadeias de propriedades ficam terminantemente proibidos dentro de restrições de cardinalidade, irreflexividade ou funcionalidade.

Mas lembra também do balde de água fria que vimos lá no primeiro bloco. Mesmo dentro do território decidível, o fragmento básico ALC com TBox geral já é ExpTime-completo. E em 2008 Yevgeny Kazakov provou que a lógica SROIQ chega a ser N2ExpTime-completa no pior caso, um degrau exponencial inteiro acima da antiga SHOIN.

Diante de hospitais com milhões de triplas e catálogos com centenas de milhares de doenças, apostar todas as fichas só no OWL 2 DL equivale a bater cabeça contra uma parede de concreto. Ficou cristalino pra comunidade inteira que um único dialeto nunca daria conta de todas as engrenagens de um sistema real.

## Os três perfis tratáveis

Pra sair dessa enrascada sem jogar fora o rigor matemático, Boris Motik, Bernardo Cuenca Grau, Ian Horrocks, Zhe Wu, Achille Fokoue, Carsten Lutz e o grupo de trabalho do W3C cravaram uma solução brilhante em 2009. Em vez de tentar espremer o planeta inteiro num único dialeto, eles padronizaram três perfis tratáveis dentro do OWL 2.

Cada perfil faz um pacto matemático diferente: abre mão deliberadamente de certos construtores em troca de garantias polinomiais ou até subpolinomiais pra um tipo específico de carga em produção. Vamos abrir cada um dos três perfis pra ver exatamente o que entra e o que sai.

### OWL 2 EL para taxonomias

O primeiro perfil é o OWL 2 EL. Ele descende diretamente das lógicas EL e EL plus plus, incluindo o núcleo ELH com fundo lógico, desenvolvidas em 2005 na Universidade Técnica de Dresden por Franz Baader, Sebastian Brandt e Carsten Lutz.

Pra que serve o OWL 2 EL? Ele foi talhado sob medida pra taxonomias biomédicas e industriais gigantescas, com centenas de milhares de classes e definições composicionais profundas. Ele mantém tudo o que esse universo usa na lida diária: conjunção de classes, quantificadores existenciais, nominais individuais, hierarquias de propriedades, cadeias de papéis e disjunção restrita apontando pro conceito vazio Bottom.

Em troca, corta fora sem dó tudo aquilo que obriga o raciocinador a abrir ramificações hipotéticas: sai a união lógica, o OU livre, sai a negação geral arbitrária, sai a quantificação universal e saem os papéis inversos. Sem não determinismo de ramificação, tanto a classificação da TBox quanto a checagem de instância caem pra tempo polinomial determinístico, a classe PTime. É essa dieta matemática enxuta que permite ao SNOMED CT, à Gene Ontology e a dezenas de ontologias do consórcio OBO Foundry rodarem em escala planetária.

### OWL 2 QL para bancos relacionais

O segundo perfil inverte completamente a prioridade do jogo. Estou falando do OWL 2 QL, de Query Language, a linguagem de consultas. Ele nasceu na Itália entre 2005 e 2007, entre a Universidade Sapienza de Roma e a Universidade Livre de Bozen-Bolzano, criado pelo grupo italiano formado por Diego Calvanese, Giuseppe De Giacomo, Domenico Lembo, Maurizio Lenzerini e Riccardo Rosati.

A base matemática dele é a família DL-Lite. Enquanto o OWL 2 EL brilha quando você tem 360 mil classes complicadas, o OWL 2 QL brilha quando você tem uma TBox moderada e milhões ou bilhões de linhas já morando em bancos de dados relacionais tradicionais.

Olha a façanha que o grupo italiano conseguiu alcançar: complexidade de dados na classe AC zero! Pra traduzir isso pro bom português, AC zero é a mesma classe de complexidade absurdamente leve de consultas SQL puras executadas em circuitos paralelos de profundidade constante.

Pra conquistar esse milagre, o OWL 2 QL remove restrições existenciais do lado esquerdo das regras e corta transitividade e cadeias de papéis. E qual é o grande prêmio dessa renúncia? A reescritibilidade completa em Lógica de Primeira Ordem!

Qualquer consulta conjuntiva ou consulta SPARQL escrita no vocabulário bonito da ontologia pode ser reescrita mecanicamente numa união de consultas SQL comuns e disparada direto no PostgreSQL ou no banco corporativo original. Foi assim que nasceram o Acesso a Dados Baseado em Ontologias, o OBDA, e os Grafos de Conhecimento Virtuais, os VKGs.

E não ache que isso ficou só em artigo acadêmico não, tá? A escola italiana colocou essa tecnologia pra rodar em produção pesada com o motor Mastro, da Universidade Sapienza de Roma. Ele entrou tanto em órgãos públicos quanto na avaliação de risco de crédito de instituições seculares, como o banco italiano Monte dei Paschi di Siena! Tudo isso sem duplicar um único megabyte da base original. Faz sentido para você o poder desse perfil?

Aí você me pergunta: "Tá, professor, mas se eu tenho esses três perfis bonitinhos, qual deles eu escolho primeiro?" Pensa no tamanho do teu problema antes de ligar qualquer servidor!

O OWL 2 EL é o campeão quando a peleia tá na complexidade gigante das classes médicas. O OWL 2 QL é o mestre quando o tesouro já vive em tabelas SQL e você não pode sair duplicando prontuário por aí. E o OWL 2 RL entra pra fechar a trinca quando você quer regras Datalog rodando sobre montanhas de triplas RDF.

### OWL 2 RL para regras

O terceiro perfil é o OWL 2 RL, de Rule Language, a linguagem de regras. Ele nasceu da convergência de duas linhagens super influentes na engenharia semântica.

A primeira linhagem foram os Description Logic Programs, os DLPs, apresentados em 2003 na conferência WWW por Benjamin Grosof, Ian Horrocks, Raphael Volz e Stefan Decker. Eles mapearam a interseção exata entre Lógicas de Descrição e programação lógica baseada em regras.

A segunda linhagem foi a extensão semântica batizada de pD estrela, também chamada de OWL Horst, formalizada em 2005 por Herman ter Horst trabalhando na Philips Research, nos Países Baixos. Juntando esses dois alicerces, o OWL 2 RL axiomatiza um subconjunto bem generoso da semântica OWL 2 diretamente como regras de implicação de primeira ordem no estilo Datalog.

O único freio importante é proibir regras que obriguem o computador a inventar indivíduos anônimos desconhecidos no lado direito da implicação. Sem esse detalhezinho perigoso de criar fantasmas anônimos, motores de regras industriais e bancos de grafos RDF conseguem rodar encadeamento pra frente, o chamado forward-chaining, em tempo polinomial PTime direto sobre as triplas. Você dispara as regras sobre centenas de milhões ou bilhões de fatos, materializa tudo em disco ou memória e garante consultas rápidas e previsíveis. Beleza?

## O duelo dos três raciocinadores

Agora vamos dar rosto, nome e anatomia interna aos três raciocinadores canônicos da literatura: FaCT plus plus, HermiT e ELK. Muita gente acha que eles fazem a mesma coisa, só que uns foram melhor programados que outros. Nada mais distante da verdade!

Pensa neles como três detetives contratados pra descobrir todos os parentescos escondidos numa árvore genealógica gigante de 360 mil pessoas. Cada detetive usa um método completamente diferente por dentro, e é isso que explica por que o desempenho salta do céu pro inferno.

### FaCT plus plus e os quadros

O primeiro detetive é o FaCT plus plus. Ele foi apresentado em 2006 na conferência IJCAR por Dmitry Tsarkov e Ian Horrocks na Universidade de Manchester, reescrevendo em C mais mais o legado do FaCT de 1998. Mais tarde, ganhou um porte fiel inteiro em Java batizado de JFact, mantido por Ignazio Palmisano.

O FaCT plus plus representa a terceira geração de raciocinadores OWL 2 DL baseados no método clássico de quadros analíticos, os tableaux. Ele suporta toda a expressividade pesada da lógica SROIQ com tipos de dados.

Como é que ele pensa por dentro? Pra testar consistência ou subsunção, o FaCT plus plus monta um grafo-modelo concreto passo a passo, expandindo nó por nó com regras de decomposição. Quando encontra uma conjunção, cola as duas etiquetas no mesmo nó; quando encontra uma restrição existencial, cria um novo nó sucessor ligado pela seta certa.

O problema aparece toda vez que ele esbarra numa disjunção, tipo A ou B. Ali o detetive é obrigado a chutar! Ele aposta no ramo A, sai construindo o universo inteiro até bater numa contradição; se der muro, ele volta atrás, faz o backtrack e tenta o ramo B.

Bah, imagina o entrevero quando essas disjunções começam a se empilhar uma dentro da outra! Mesmo com absorção e backjumping afiadíssimos, o calcanhar de Aquiles mora na própria geometria do tableau. Diante de dezenas de disjunções aninhadas e ontologias densas, o número de bifurcações explode sem dó. Tanto é que em benchmarks pesados de validação combinada OWL e SHACL, o FaCT plus plus chega a estagnar por esgotamento de tempo em cerca de 40 por cento dos casos! Sabe o que é perder quatro em cada dez testes por timeout?

### HermiT e o salto hypertableau

É aí que entra o segundo detetive, inaugurando a quarta geração lá na Universidade de Oxford. Estou falando do HermiT, escrito em Java por Rob Shearer, Boris Motik, Ian Horrocks e Birte Glimm, anunciado no workshop OWLED em 2008 e detalhado em 2014 no Journal of Automated Reasoning.

O HermiT abandonou o tableau clássico e adotou duas inovações brilhantes juntas: o cálculo de hypertableau e o bloqueio em qualquer lugar, o famoso anywhere blocking. Deixa eu te mostrar por que isso fez tanta diferença na prática, porque o mecanismo é lindo de entender.

No tableau clássico tradicional, uma regra inocente como "todo glaucoma é uma doença ocular" acabava convertida numa disjunção artificial: "ou esse indivíduo não é glaucoma, ou ele é doença ocular". E o motor saía disparando essa disjunção cegamente contra absolutamente todos os indivíduos do grafo! Até contra cadeiras, salas cirúrgicas e frascos de colírio, criando avalanches de ramificações falsas que depois precisavam ser descartadas.

O hypertableau do HermiT deu fim nessa palhaçada. Ele reescreve a ontologia em cláusulas DL diretas e só dispara a regra quando o nó realmente já carrega todas as premissas do corpo, ou seja, só quando aquele indivíduo já tem mesmo a etiqueta de glaucoma. Isso corta pela raiz o não determinismo espúrio!

E o segundo trunfo, o anywhere blocking, atacou outro gargalo. Pra impedir que regras existenciais fiquem criando nós filhos infinitamente, todo raciocinador precisa de bloqueio. No método antigo, um nó só podia parar de se expandir quando encontrava um ancestral direto idêntico na mesma linha vertical da árvore.

Já o anywhere blocking do HermiT permite estacionar um nó assim que encontra qualquer outro nó equivalente em qualquer ponto do grafo-modelo inteiro! O tamanho da árvore encolhe drasticamente.

O resultado foi avassalador: o HermiT passou a resolver ontologias complexas onde tanto o FaCT plus plus quanto o famoso Pellet estouravam o limite de tempo. Aliás, vale citar o Pellet com o devido respeito histórico, porque ele foi o primeiro raciocinador completo de código aberto pra OWL DL baseado em tableaux. Ele nasceu em Java a partir de 2003 no laboratório Mindswap da Universidade de Maryland, criado por Evren Sirin, Bijan Parsia, Bernardo Cuenca Grau, Aditya Kalyanpur e Yarden Katz, e foi mantido depois pela Clark e Parsia, hoje Stardog Union.

Ainda assim, não se engane, tá? Nem o HermiT faz milagre contra o teorema de Kazakov de 2008. Quando você joga uma ABox transacional com milhões de fatos e disjunções densas nas costas dele, a barreira exponencial de pior caso volta a cobrar a conta e o servidor vai pro vinagre. Você está entendendo por que a escala dos dados muda tudo?

### ELK e a saturação paralela

Agora olha o terceiro detetive, porque esse cara literalmente mudou de profissão. O ELK foi desenvolvido em Java entre a Universidade de Oxford e a Universidade de Ulm, na Alemanha, cidade natal de Albert Einstein onde Yevgeny Kazakov assumiu cátedra depois do período em Oxford. Os autores são Yevgeny Kazakov, Markus Krötzsch e František Simančík, com marcos publicados na conferência ISWC em 2011 e consolidados em 2014 no artigo The Incredible ELK no Journal of Automated Reasoning.

O ELK joga exclusivamente no perfil OWL 2 EL. E a ruptura dele é total: ele abandona completamente a ideia de construir grafos-modelos hipotéticos com indivíduos de mentira.

Em vez de tableau ou hypertableau, o ELK usa raciocínio baseado em consequências. Ele normaliza cada axioma da ontologia em pecinhas elementares e dispara regras diretas de saturação dedutiva sobre pares de conceitos. Funciona como uma fileira gigante de peças de dominó caindo em cadeia até atingir o ponto fixo, sem nunca precisar chutar um único ramo alternativo!

E tem mais um detalhezinho de engenharia pura que faz os olhos de qualquer programador brilharem. Como as regras de completamento são monotônicas, a equipe desenhou um esquema de saturação concorrente livre de cadeados rígidos de memória, apoiado em instruções atômicas de troca condicional chamadas compare-and-swap. Com isso, o ELK espalha o trabalho simultaneamente por todos os núcleos da CPU sem um núcleo ficar bloqueando o outro.

O resultado empírico virou a informática médica de ponta-cabeça. Lembra da abertura lá no começo da nossa conversa? O ELK classifica integralmente a edição internacional do SNOMED CT com suas extensões, superando 360 mil conceitos e 830 mil relações, em cinco a dez segundos num computador multicore comum! Uma tarefa que poucos anos antes levava horas ou simplesmente morria sem resposta.

Claro que existe um limite transparente e honesto nessa mágica. Qualquer construtor que saia da lógica EL plus plus, como disjunções livres, negação geral ou cardinalidades qualificadas, é recusado ou ignorado pelo ELK. Além disso, ele não executa completação arbitrária de ABox OWL 2 DL pela OWL API. Cada ferramenta no seu quadrado, certo?

## O hospital dividido em zonas

Juntando quarenta anos de ciência entre Cambridge, Toronto, Manchester, Dresden, Oxford, Ulm e Roma, chegamos à regra de ouro que governa o Hospital Oftalmológico em produção. A equipe abandona de uma vez por todas a fantasia de ligar um único raciocinador monolítico pro hospital inteiro.

Quem tenta fazer isso quebra a cara rapidinho: ou o catálogo SNOMED CT congela o servidor no HermiT, ou as regras vitais de segurança do centro cirúrgico evaporam silenciosamente dentro do ELK. A saída madura é o particionamento híbrido em três zonas especializadas, acoplando cada zona ao perfil OWL 2 exato que ela exige.

### Taxonomia clínica e regras cirúrgicas

A primeira zona é a taxonomia clínica massiva. É ali que vivem os diagnósticos de glaucoma, retinopatia diabética, catarata e as expressões pós-coordenadas de olho direito e olho esquerdo conectadas ao SNOMED CT completo.

Essa zona roda estritamente em OWL 2 EL, com classificação paralela pelo motor ELK. Na esteira de integração contínua, a equipe automatiza tudo usando a biblioteca padrão OWL API, nascida em Manchester, ou a ferramenta de linha de comando ROBOT. Pra quem não conhece, ROBOT é um utilitário Java padronizado pelo consórcio OBO Foundry pra automatizar classificação, conversão de formatos, verificação de relatórios de qualidade e extração de módulos direto no terminal. Assim, qualquer nova pós-coordenação clínica entra na hierarquia em poucos segundos.

A segunda zona é o módulo de regras críticas do centro cirúrgico e da farmácia hospitalar. Aqui a TBox é bem compacta, coisa de algumas centenas de classes apenas, só que ela precisa de poder lógico completo pra proteger a vida do paciente.

Ela usa disjunção entre cirurgia eletiva e cirurgia de urgência. Usa restrição de cardinalidade qualificada impondo exatamente um implante de lente intraocular por olho atendido, por meio da propriedade tem implante de lente. E usa negações fortes cruzando colírios betabloqueadores no RxNorm com histórico respiratório de asma.

Por isso, essa segunda zona roda em OWL 2 DL, auditada pelo HermiT na esteira de integração contínua antes de qualquer atualização subir pra produção. E durante a prototipagem rápida em Python, os engenheiros e informáticos clínicos nem precisam sair do script pra chamar o motor.

Eles acionam esse mesmo HermiT ou o Pellet direto do código usando a biblioteca Owlready2, criada em 2017 por Jean-Baptiste Lamy no laboratório LIMICS da Universidade Sorbonne Paris Nord, na França. A sacada do Owlready2 é permitir manipular classes OWL 2 como objetos Python nativos, sem atucanar a equipe com arquivos verbosos na mão.

Mas espera aí: você deve estar pensando se dá pra misturar qualquer relação da RBox ali no meio dessas regras cirúrgicas, né? Capaz, guarda aquela regra inviolável que a gente plantou lá atrás no bloco da RBox! Nenhum papel transitivo anatômico pode entrar dentro de uma restrição de cardinalidade nessa zona cirúrgica. Violou essa regra de papel simples, a ontologia escorrega sem aviso pro território indecidível do OWL 2 Full. Tá claro para você como a RBox e os perfis se amarram aqui?

### Dados transacionais em duas rotas

A terceira zona encara o tranco diário do volume transacional do prontuário eletrônico e do faturamento TISS e TUSS. Estamos falando de milhões de aferições de PIO, códigos LOINC e guias armazenados em PostgreSQL, uma escala onde tanto o HermiT quanto o FaCT plus plus não aguentam o tirão.

Nessa terceira zona, a engenharia escolhe entre duas rotas escaláveis conforme a prioridade do caso de uso. Se a prioridade número um for manter dados médicos sensíveis protegidos sem duplicação sob a LGPD e garantir frescor instantâneo de segundo a segundo, entra a virtualização OBDA e VKG em OWL 2 QL. Motores como o Ontop, de Bozen-Bolzano, ou o Mastro, da Sapienza de Roma, traduzem SPARQL direto em SQL sobre mapeamentos R2RML, aceitando o teto expressivo da família DL-Lite e o custo de junções SQL múltiplas em consultas profundas.

Já se a prioridade for velocidade previsível em travessias analíticas com muitos saltos e entrega limpa pros agentes de inteligência artificial, entra a materialização em lote. Pipelines em RML e RML-star rodando no Morph-KGC alimentam o raciocínio incremental por regras OWL 2 RL em motores como GraphDB ou RDFox. As triplas derivadas ficam persistidas num grafo nomeado exclusivo, entregando latência estável de consulta ao custo conhecido de uma janela controlada de consistência eventual.

## De Cambridge até o seu bolso

Antes de fechar esse ciclo, olha uma notícia discreta que saiu em julho de 2024 e amarra quase cinquenta anos de história num laço impressionante. A gigante sul-coreana Samsung Electronics anunciou a aquisição da Oxford Semantic Technologies, aquela startup fundada em 2017 por Ian Horrocks, Boris Motik e Bernardo Cuenca Grau pra levar o motor Datalog incremental RDFox pro mercado corporativo.

Qual foi o plano da Samsung? Colocar raciocínio semântico local rodando dentro de smartphones e eletrodomésticos, perto dos dados pessoais do usuário!

Pensa na jornada que essas ideias percorreram até chegar no seu bolso. Tudo começou em 1977, em Cambridge, quando Ronald Brachman recusou a bagunça das redes semânticas sem regra fixa e separou conceitos de papéis no KL-ONE. Em 1984, ele e Hector Levesque expuseram o precipício brutal da tratabilidade.

No fim dos anos 1990, em Manchester, a medicina europeia do projeto GALEN quase sufocou os algoritmos antigos até Ian Horrocks inventar os truques do FaCT. Em 2005, Dresden encontrou o alívio polinomial do EL plus plus e Roma abriu a estrada da virtualização com o DL-Lite. Depois vieram o ELK e o HermiT em Oxford, dando velocidade paralela às terminologias médicas e rigor dedutivo às regras de segurança.

Hoje essa mesma matemática sustenta desde prontuários oftalmológicos cheios de normas clínicas até a próxima geração de inteligência artificial pessoal rodando fora da nuvem. Fica uma lição muito sóbria dessa travessia inteira pelas Lógicas de Descrição.

Em computação e em medicina, tentar expressar todas as regras do universo numa única lógica sem limites acaba sempre em promessa vazia e servidor parado. A inteligência real de um sistema confiável nasce da disciplina de escolher, em cada camada, exatamente quais construtores manter e quais renunciar. Quando cada caixa faz o seu papel e cada perfil respeita seu limite matemático, a lógica sai do papel, responde na hora certa e protege quem tá sentado na cadeira do consultório.
