## Quando um Frasco Vira Conceito

Imagina a cena comigo. Nove horas da manhã no ambulatório de glaucoma de um hospital oftalmológico. O médico olha pro prontuário eletrônico e pede dois procedimentos comuns: uma tonometria de aplanação pra medir a pressão intraocular, a famosa PIO, e uma tomografia de coerência óptica, o exame de OCT, pro olho direito do paciente. Enquanto o técnico prepara o aparelho na sala ao lado, a farmácia hospitalar separa um frasco de maleato de timolol. Ao mesmo tempo, o pessoal do faturamento já monta a guia no padrão TISS puxando o código certinho da Tabela 22 da TUSS.

Olhando de fora, tudo parece redondinho, bonitinho, funcionando que é uma beleza. Só que, por baixo dos panos do banco de dados tradicional, tem uma confusão silenciosa rodando exatamente nesse minuto. Sabe qual é o problema? O mesmo texto "maleato de timolol" circula pelo sistema assumindo três papéis completamente diferentes sem que o computador perceba a diferença.

Numa tela, esse nome representa a classe farmacológica abstrata que aparece nos protocolos de tratamento do glaucoma. Noutra tela, ele designa uma formulação padronizada por ingrediente, concentração e forma farmacêutica. E lá no balcão da farmácia, o mesmo rótulo tá apontando pro frasco físico específico, com número de lote e validade, entregue na mão do paciente.

Pior que isso, a mesma salada acontece com o exame de OCT e com as órteses, próteses e materiais especiais da Tabela 19 da TUSS, a famosa sigla OPME. A categoria clínica abstrata, o código administrativo que nomeia essa categoria e o atendimento real daquela manhã acabam jogados na mesma gaveta de texto. Quando um auditor automatizado ou um agente de inteligência artificial lê esses dados sem separação formal, ele mistura regras universais da medicina com fatos individuais, duplica contagem de procedimentos, dispara glosas em lentes intraoculares caríssimas e sugere triagens tortas.

Na lógica e na engenharia de conhecimento, esse curto-circuito tem nome próprio: ambiguidade uso e menção. E se você acha que isso é probleminha de clínica pequena que usa planilha improvisada, segura esse número pra você ter uma ideia da dimensão do negócio. Pesquisadores liderados por Stefan Schulz testaram o alinhamento dos mais de 350 mil conceitos da terminologia médica internacional SNOMED CT com uma ontologia formal rígida. O resultado assustou: eles encontraram entre 8.200 e 18.200 classes de achados clínicos prestes a entrar em contradição direta se suas ligações fossem lidas ao pé da letra.

Mas bah, 18 mil classes batendo cabeça dentro do maior vocabulário médico do planeta! Aí surge a pergunta que guia toda essa nossa conversa: como é que a gente estrutura um sistema pra que categorias médicas universais, códigos de faturamento e objetos físicos reais nunca se misturem em silêncio? E quais são os quatro alicerces lógicos que impedem um computador de cometer absurdos quando interpreta o mundo real?

## Os Quatro Blocos de uma Ontologia

Vamos lá começar pelo alicerce. Durante muito tempo, muita gente da tecnologia achou que construir uma ontologia era basicamente montar um dicionário caprichado cheio de palavras bonitas organizadas em pastas. Só que um dicionário humano depende da inteligência de quem tá lendo pra desfazer ambiguidades. Uma máquina não tem bom senso.

Quem botou ordem nessa casa com uma notação matemática enxuta foi o cientista da computação búlgaro Atanas Kiryakov. Pra quem nunca ouviu esse nome, o Kiryakov cofundou a empresa Ontotext lá no ano 2000 e idealizou a plataforma KIM e a ontologia leve PROTON pra anotar montanhas de textos corporativos em escala. Ele resumiu a estrutura de qualquer base de conhecimento ontológica numa quádrupla muito limpa: classes, relações, instâncias e axiomas.

Pensa nesses quatro blocos como a planta completa de um hospital que realmente funciona. As classes são os conceitos gerais do domínio, tipo paciente, exame oftalmológico ou medicamento. As relações são os atributos e as pontes que ligam esses conceitos entre si. Os axiomas são as leis invioláveis que definem o que precisa ser verdade e o que tá terminantemente proibido. E as instâncias são os indivíduos de carne, osso e plástico no chão do hospital, tipo a Dona Maria sentada na cadeira de espera e o frasco de colírio no bolso dela.

Mas por que os sistemas hospitalares antigos viviam misturando tudo isso num texto solto? Porque lá nas décadas de 1990 e 2000, o incentivo principal das empresas de prontuário eletrônico era acelerar a digitação do médico e emitir guia TISS pra operadora sem fricção. A desambiguação ficava empurrada pra frente, pro pessoal da auditoria resolver no braço semanas depois.

Se você testa as duas hipóteses possíveis, se a glosa nasce só de erro de digitação ou de falha estrutural do esquema, a evidência desmonta a desculpa fácil. Mesmo quando os registros entram 100 por cento automatizados por integração entre servidores, as duplicações e glosas continuam pipocando. Isso acontece porque a fronteira entre classe, código e indivíduo nunca foi declarada. Faz sentido para você?

## O Que Realmente Define uma Classe

Pois bem, vamos entrar no primeiro desses quatro alicerces: as classes, que muita gente também chama de conceitos. Aqui vale prestar muita atenção num detalhezinho que separa um vocabulário raso de uma ontologia de verdade. Quem martelou esse ponto com força foram três nomes de peso da engenharia ontológica.

O primeiro é o japonês Riichiro Mizoguchi, no tratado clássico dele de 2004 na Universidade de Osaka, onde também criou o ambiente de modelagem Hozo. O segundo é o brasileiro Giancarlo Guizzardi, que entre 2005 e 2007 formalizou a Unified Foundational Ontology, a UFO, e a linguagem OntoUML a partir da Universidade de Twente e da Universidade Federal do Espírito Santo. O terceiro é o também brasileiro Seiji Isotani, da USP em São Carlos, que fez doutorado justamente com o Mizoguchi no Japão e aplicou esses métodos em sistemas colaborativos em 2009.

O recado unânime desses três pesquisadores é direto ao ponto: uma ontologia modela o significado estruturado de conceitos, reservando as palavras em português ou inglês só pra camada visual de apresentação. Na Web Semântica, o nome humano exibido pro usuário no sistema fica guardado numa etiqueta separada, o rótulo lexical do RDFS. Porque pensa comigo: duas palavras diferentes podem apontar exatamente pro mesmo conceito clínico, enquanto a mesma sigla pode esconder coisas que não têm nada a ver uma com a outra.

Aí você me pergunta: tá, professor, mas como é que um computador sabe quem entra e quem fica fora de uma classe sem ler um dicionário em português? Boa pergunta. A lógica resolve isso com uma distinção que é um baita divisor de águas: definição extensional contra definição intensional.

Imagina a portaria de um condomínio tentando controlar quem pode entrar pelo portão. O método extensional é aquela prancheta velha com a lista nominal de todos os moradores de hoje: Seu João, Dona Maria, Seu Carlos, e ponto final. Funciona? Até funciona às oito da manhã. Mas se um morador novo assinar o contrato às dez horas, aquela lista já nasceu velha e errada.

Agora compara com o método intensional. Em vez de listar nomes um por um, a portaria estabelece uma regra clara de pertinência: entra qualquer pessoa que tenha o crachá magnético validado pela administração. Não importa se o morador chegou ontem ou vai se mudar daqui a três anos; se ele cumpre a condição, ele pertence à classe automaticamente.

Traz isso pro nosso hospital oftalmológico. Se você montar uma classe extensional listando na mão os pacientes de alto risco retiniano, ela caduca no segundo em que o próximo paciente diabético cruzar a recepção. Com uma definição intensional, você escreve as propriedades necessárias ou suficientes que caracterizam esse risco, e o sistema classifica sozinho todo paciente que aparecer hoje ou daqui a dez anos. Você está entendendo?

### A Matemática das Classes na OWL

Na lógica formal que sustenta a recomendação W3C OWL 2 DL, publicada em primeira edição em outubro de 2009 e revisada em dezembro de 2012, essas definições ganham carne matemática através da Lógica de Descrição chamada SROIQ com domínios concretos. Sem precisar assustar ninguém com sopa de letrinhas, a ideia por baixo do capô é surpreendentemente limpa.

Cada classe básica funciona como um predicado unário da Lógica de Primeira Ordem. Imagina um grande pátio contendo tudo o que existe no domínio do hospital: pacientes, olhos, médicos, exames, frascos, consultórios. Uma função de interpretação pega cada classe e desenha um cercado em volta do subconjunto de elementos que pertencem a ela dentro desse pátio. No topo de tudo fica a classe universal, chamada de owl Thing, que abraça o pátio inteiro sem deixar ninguém de fora. Lá no fundo absoluto fica a classe vazia, chamada de owl Nothing, um cercado trancado onde nenhum indivíduo consegue entrar sem gerar absurdo lógico.

A partir dessas classes simples, a linguagem entrega peças de montar pra construir conceitos complexos com precisão matemática. Você pode cruzar dois cercados usando interseção, juntar territórios usando união ou excluir tudo o que tá fora de um grupo usando complemento. Também dá pra exigir pelo menos uma ligação específica com restrição existencial, ou obrigar todas as ligações a caírem num tipo com restrição universal. Por fim, você consegue contar ligações com cardinalidade qualificada ou fechar um cercado na marra listando indivíduos específicos por meio de nominais.

Repara na força disso. Com esses construtores, a máquina consegue entender a diferença entre um paciente qualquer e um paciente que tem simultaneamente diagnóstico de retinopatia diabética e um exame de OCT macular registrado. Nenhum texto solto numa planilha consegue sustentar esse tipo de conta sozinho, tá?

## Universais Reais ou Conceitos da Mente

Só que antes mesmo de escrever a primeira linha de código, existe uma peleia filosófica pesada nos bastidores da engenharia ontológica. E não ache que é papo furado de filósofo tomando café não, porque essa escolha muda inteirinho o desenho do sistema do hospital. A pergunta é simples de fazer e difícil de responder: o que é, afinal, uma classe no mundo real?

De um lado da mesa tá a escola realista da Basic Formal Ontology, a famosa BFO, que em 2021 virou até norma internacional oficial, a norma ISO e IEC 21838 parte 2. Os grandes defensores dela são o filósofo britânico Barry Smith, da Universidade de Buffalo, líder do consórcio biomédico OBO Foundry, e o médico belga Werner Ceusters. Pra turma da BFO, classes representam universais reais que existem na natureza, independentemente do que passa na cabeça de qualquer ser humano.

Sob essa lupa realista, a catarata crescendo no cristalino do paciente é uma entidade física particular instanciando um universal patológico real. O diagnóstico digitado no prontuário fica noutra gaveta completamente separada, como registro de informação. Você nunca confunde a doença que tá no olho do paciente com a opinião mental do médico. Não é por acaso que a BFO virou base obrigatória pra centenas de ontologias biomédicas e até pra padrões militares dos Estados Unidos.

Do outro lado da mesa tá a DOLCE, sigla para Ontologia Descritiva para Engenharia Linguística e Cognitiva, concebida lá em 2002 na cidade de Trento, na Itália, dentro do projeto europeu WonderWeb, por Nicola Guarino, Aldo Gangemi e Claudio Masolo. A DOLCE segue uma linha descritivista e cognitiva: ela aceita que categorias nascem também da percepção humana, dos contratos sociais, do direito e da linguagem natural. Um patrimônio histórico, uma norma jurídica ou um acordo econômico entram de cabeça erguida na DOLCE, enquanto um realismo estritamente fisicalista torceria o nariz.

Essa mesma gradação de rigor se espelha direitinho nos padrões técnicos criados pelo W3C pra Web Semântica. No degrau mais leve tá o RDF Schema, o RDFS, que oferece uma noção bem solta de classe, onde o mesmo predicado de tipagem serve pra quase tudo sem grandes restrições. Num trilho paralelo tá o SKOS, feito pra tesauros, bibliotecas e buscas por assunto, trabalhando com conceitos informacionais sem a rigidez matemática da teoria de conjuntos. E lá no topo de rigor formal tá a OWL 2, onde cada classe carrega semântica conjuntista estrita pronta pra dedução automática.

Só que essa potência toda da OWL esbarrou num muro perigoso. E quem tentou ter liberdade absoluta acabou pagando um preço impagável. Tá claro para você até aqui?

## O Preço da Liberdade Absoluta

Vamos entender esse ponto com calma porque é aqui que muita gente cai do cavalo. Na especificação da W3C existe um dialeto irrestrito chamado OWL 2 Full. Nele, você pode fazer praticamente tudo o que der na telha, inclusive transformar uma classe inteira em instância de outra classe, o que os técnicos chamam de metamodelagem de ordem superior sem freios.

Parece um sonho, né? Imagina na farmácia do hospital: você declara que Timolol é uma classe que agrupa milhares de frascos individuais nas prateleiras. No mesmo instante lógico, trata a classe Timolol como um indivíduo pertencente à classe Medicamento Aprovado pela Anvisa, com data de registro e CNPJ do fabricante. Tudo junto e misturado.

Só que essa liberdade total cobra uma conta matemática pesadíssima: o raciocínio se torna indecidível. E quando um lógico diz que um problema é indecidível, não significa que o servidor vai ficar lentinho ou precisar de mais memória RAM. Significa que é matematicamente impossível escrever qualquer algoritmo que garanta terminar a conta com a resposta certa pra toda consulta que você fizer. O raciocinador pode entrar num labirinto infinito e nunca mais voltar.

Aí você me diz: tá, professor, mas na prática da farmácia eu realmente preciso falar dos frascos de timolol e também preciso registrar a data em que a Anvisa aprovou o remédio! Como é que a OWL 2 DL resolve essa encrenca sem virar indecidível?

Os criadores da OWL 2 deram um baita pulo do gato em 2009 com um truque sintático chamado punning, que em inglês significa literalmente trocadilho. Pelo punning, o sistema mantém classes, propriedades e indivíduos separados por muros blindados dentro da lógica, preservando a decidibilidade 100 por cento intacta. Mas na hora de escrever os nomes, você tem permissão pra usar exatamente o mesmo identificador global, o mesmo IRI, pra batizar uma classe e pra batizar um indivíduo.

É como um ator que faz dois personagens gêmeos na mesma novela usando o mesmo crachá na portaria do estúdio, mas com contratos completamente separados no departamento financeiro. O raciocinador lê o contexto: quando você fala de instâncias de frascos, ele ativa o lado classe; quando você pergunta pela aprovação da Anvisa, ele ativa o lado indivíduo, sem jamais cruzar os fios lógicos entre os dois.

### Diferença Para Grafos de Propriedades

E já que estamos falando de rigor lógico, vale esclarecer uma confusão muito comum hoje em dia entre ontologias OWL e os famosos bancos de grafos de propriedades rotulados, os LPGs, como o Neo4j consultado na linguagem Cypher. Para ser bem sincero, quem já subiu um protótipo rápido em banco de grafos sabe como é gostoso colar rótulos soltos num nó, puxar meia dúzia de setas e ver a consulta voando em milissegundos.

O detalhezinho que muita gente esquece é que, num banco LPG, aquele rótulo em cima do nó funciona apenas como uma etiqueta de indexação que o programador inventou pra achar o registro mais depressa. O banco LPG não carrega definições intensionais de classe, não entende axiomas nativos de exclusão mútua e não dispara inferência automática de subconjuntos. A etiqueta do LPG turbina a navegação local; a classe da OWL sustenta a dedução formal sobre o conhecimento. Beleza?

## Armadilhas de Produção no Prontuário

Agora vamos tirar a teoria do quadro branco e pisar dentro do servidor do hospital oftalmológico. A equipe começa a escrever as classes em triplas RDF no formato Turtle, declarando paciente, exame oftalmológico, tonometria, OCT e os quatro ambulatórios de glaucoma, retina, estrabismo e catarata. E bem aí ela dá de cara com uma surpresa que já derrubou turmas inteiras de engenheiros experientes.

Lá em 2004, na conferência EKAW, o pesquisador britânico Alan Rector e seus colegas Nick Drummond e Matthew Horridge, da Universidade de Manchester, publicaram um estudo antológico chamado OWL Pizzas. Eles reuniram os erros que alunos e desenvolvedores repetiam sem parar quando aprendiam OWL DL na prática. E qual era o campeão absoluto de tropeços? Esquecer de declarar disjunção entre classes irmãs.

Quem vem de banco relacional ou de programação orientada a objetos olha pra uma árvore com Paciente num galho e Exame Oftalmológico no galho do lado. E jura de pés juntos que ninguém pode ser as duas coisas ao mesmo tempo. Capaz que vai! Só que na OWL, sob a Hipótese do Mundo Aberto, a OWA, somada à ausência da Premissa de Nome Único, a UNA, duas classes quaisquer podem compartilhar indivíduos à vontade até que alguém proíba explicitamente.

Imagina que você não escreveu que Paciente é disjunto de Exame Oftalmológico, nem fechou a disjunção mútua entre os ambulatórios de glaucoma, retina, estrabismo e catarata. O raciocinador olha pra um código bagunçado classificado nos dois lugares e pensa tranquilo: "Ih, rapaz, ninguém me disse que um ambulatório de catarata não pode ser um paciente, então tá tudo certo por aqui".

No modelo bem construído, a equipe também separa com precisão o que é condição apenas necessária, declarada por subclasse, do que é condição necessária e suficiente, declarada por equivalência de classe. Você pode definir Paciente Alto Risco Retiniano por equivalência como um paciente que possui ao menos um diagnóstico de retinopatia diabética e ao menos um exame de OCT macular. Com isso, o raciocinador varre a base e classifica automaticamente cada paciente elegível a monitoramento intensivo, sem ninguém precisar manter filtros manuais espalhados pelo código.

### Materializar Dados ou Consultar na Hora

Só que os dados reais do hospital não nascem em formato Turtle bonito, né? Eles vivem espalhados em tabelas relacionais antigas do prontuário eletrônico, em mensagens JSON do padrão clínico HL7 FHIR versão R4 e nas guias XML do TISS. Pra puxar tudo isso pra dentro das classes, entram os mapeamentos declarativos: o W3C R2RML, quando a origem é banco relacional, e o RML, quando a origem mistura arquivos heterogêneos como JSON e XML.

Nesse cruzamento, o engenheiro enfrenta uma escolha clássica de custo e benefício. A primeira opção é materializar tudo em grafos nomeados isolados, os Named Graphs, dentro de um repositório semântico. A consulta multi-salto fica voando baixo, super rápida, mas você assume o risco de defasagem entre o banco vivo do pronto-socorro e a cópia materializada.

A segunda opção é a virtualização por Acesso a Dados Baseado em Ontologia, o famoso OBDA. Ele roda sobre o perfil OWL 2 QL, que descende diretamente da família lógica DL-Lite criada entre 2005 e 2007 na Itália por Diego Calvanese, Giuseppe De Giacomo, Domenico Lembo, Maurizio Lenzerini e Riccardo Rosati, entre Roma e Bolzano. Motores como o Ontop pegam a sua consulta em SPARQL e reescrevem tudo em SQL na hora, direto sobre o banco legado do hospital. Você evita duplicar milhões de dados sensíveis protegidos pela LGPD, mas paga a conta em forma de junções SQL pesadas acontecendo em tempo real.

E tem uma pegadinha final na porta de produção que ninguém pode subestimar. Quando o mundo aberto da OWL encontra a falta de nome único, duas bombas opostas ficam armadas. Primeira bomba: se um bug rotular o mesmo indivíduo em duas classes que você declarou disjuntas, a base sofre o princípio escolástico chamado ex falso quodlibet, a explosão lógica. A partir de uma única contradição, qualquer afirmação absurda vira dedutível e a base inteira vai pro vinagre. Segunda bomba: se um campo obrigatório do exame vier faltando, a OWL nem pisca, porque no mundo aberto dado ausente significa apenas dado ainda não informado.

Como é que um hospital real escapa dessas duas armadilhas ao mesmo tempo? Aplicando o padrão de fechamento localizado. Na porta de entrada, antes de qualquer dado chegar perto do raciocinador OWL ou dos agentes de GraphRAG conectados por servidores MCP, entra um guarda-costas rígido: a linguagem W3C SHACL, padronizada em julho de 2017.

O SHACL trabalha sob a Hipótese do Mundo Fechado, a CWA, checando formas de nó com contagem mínima um e contagem máxima um. Faltou dado obrigatório? O SHACL barra na catraca e manda pra quarentena. Já quando uma informação clínica precisa carregar metadados de proveniência no padrão W3C PROV-O de 2013, o sistema usa grupos de relacionamento do SNOMED CT ou triplas citadas em RDF-star. Assim ele foge da reificação antiga que multiplicava o tamanho do banco por quatro.

Só que agora pensa numa cena muito comum da rotina clínica. As classes já estão limpas e protegidas, mas a diretoria médica chega na sua mesa pedindo a taxa de complicações de todas as cirurgias do segmento anterior no último trimestre. E é aí que começa uma nova peleia.

## A Rebelião Contra a Seta Preguiçosa

A diretoria pede todas as cirurgias do segmento anterior, ou um agente de IA busca todos os exames funcionais pro acompanhamento do glaucoma. Você abre o prontuário e as guias da TUSS e não encontra essas categorias gerais escritas em lugar nenhum. O que tá gravado lá no banco são termos folha hiperespecíficos: facoemulsificação com implante de lente intraocular, trabeculectomia, campimetria computadorizada, tonometria de aplanação.

Imagina trabalhar sem uma hierarquia formal dizendo pro computador que facoemulsificação é subclasse de cirurgia de catarata, e que cirurgia de catarata é subclasse de cirurgia do segmento anterior. Todo analista e todo algoritmo teria de digitar dezenas de códigos locais na mão a cada consulta nova. E na hora de lidar com síndromes complexas, tipo um paciente com síndrome de Marfan apresentando ectopia lentis, o deslocamento do cristalino, a condição pertence ao mesmo tempo à linhagem das doenças oculares e à linhagem das síndromes genéticas sistêmicas. Aí entra a taxonomia.

Organizar o conhecimento em árvores de categorias é uma obsessão antiga da humanidade. Vem desde Aristóteles, passa pela famosa Árvore de Porfírio lá no século 3 da nossa era e explode na biologia com a taxonomia binomial de Carl Linnaeus em 1735. Só que, quando os pioneiros da inteligência artificial resolveram desenhar essas árvores em computadores na década de 1970, dentro das primeiras redes semânticas, virou uma bagunça danada.

Em 1975, num centro de pesquisa lendário chamado Bolt Beranek and Newman, o BBN, em Cambridge, Massachusetts, o pesquisador William Woods soltou um artigo demolidor intitulado O Que Há Num Elo. Aliás, aquele era o mesmo prédio onde nasceu a ARPANET e o primeiro e-mail da história! Woods denunciou na cara de todo mundo que os programadores desenhavam caixinhas e setas bonitinhas na lousa sem nenhuma regra matemática dizendo o que cada seta significava.

Oito anos depois, em outubro de 1983, outro gigante dessa mesma linhagem publicou na revista IEEE Computer o texto que chacoalhou a área inteira: O Que o Elo É-Um É e O Que Ele Não É. Era Ronald Brachman, o criador do sistema KL-ONE, pai direto das Lógicas de Descrição modernas. Brachman provou que a seta IS-A tinha virado o puxadinho universal da computação. Um programador usava a seta pra dizer subclasse, outro usava pra dizer instância, outro usava pra valor padrão de protótipo e tinha gente usando até pra relação de parte e todo!

A partir do choque causado por Brachman, a engenharia ontológica estabeleceu uma regra sagrada: nunca, jamais misture subsunção taxonômica com partonomia. Olha o exemplo clássico no olho humano. A mácula é parte da retina, e a retina é parte do globo ocular. Essa cadeia de parte e todo é transitiva, beleza, mas a mácula não é um tipo de retina!

Subsunção, expressa na Web Semântica pela relação de subclasse do RDFS, exige inclusão rigorosa de conjuntos. Todo indivíduo de uma subclasse herda automaticamente a pertinência e todas as restrições das superclasses que estão acima dela. Misturar "é parte de" com "é um tipo de" ou com efeito farmacológico envenena toda a árvore de inferências. Entendeu?

### A Lupa Implacável do OntoClean

Aí você me pergunta: tá, professor, mas como é que eu testo se uma ligação de subclasse faz sentido de verdade antes de colocar o sistema no ar e quebrar o hospital? Entre os anos 2000 e 2004, dois pesquisadores geniais deram a ferramenta exata pra fazer essa auditoria: o italiano Nicola Guarino e o norte-americano Christopher Welty. Aliás, é o mesmo Welty que anos depois integrou a equipe principal do supercomputador IBM Watson que venceu o programa de televisão Jeopardy em 2011.

Eles criaram a metodologia OntoClean, que estreou limpando nada menos que o topo cheio de contradições do famoso léxico WordNet. O OntoClean passa cada classe por quatro testes filosóficos transformados em regras matemáticas de validação: rigidez, identidade, unidade e dependência.

Pega o teste da rigidez, que é cristalino de visualizar. Todo estudante é uma pessoa, certo? Só que uma pessoa se forma e deixa de ser estudante amanhã, continuando vivinha da silva como pessoa. No OntoClean, Pessoa é uma classe rígida, porque você não consegue deixar de ser pessoa sem deixar de existir, enquanto Estudante, ou Paciente Internado no nosso hospital, é uma classe anti-rígida, um papel passageiro. A lei do OntoClean é seca: uma classe rígida nunca pode ser subclasse de uma classe anti-rígida, pois colocar Pessoa embaixo de Estudante, ou Olho embaixo de Órgão Operado, quebra a coerência do tempo.

Os outros três filtros completam a blindagem. O critério de identidade checa como você garante que dois registros falam do mesmo indivíduo. O critério de unidade separa um todo orgânico coerente, como um órgão ou um animal, de um amontoado sem forma, como uma pilha de tijolos. Já o critério de dependência mapeia o que só existe apoiado noutra coisa, tipo uma úlcera de córnea que simplesmente não existe sem a córnea.

Com a árvore limpa por essas lentes, os raciocinadores ganham terreno firme pra trabalhar. Eles conseguem executar seus cinco serviços formais sobre a terminologia: checar subsunção, testar satisfatibilidade pra caçar classes logicamente vazias que herdaram de pais disjuntos, provar consistência, checar instâncias e realizar a classificação completa.

## Herança Simples Contra Poli-Hierarquia

Mesmo com a taxonomia higienizada, surge uma bifurcação pesada que divide o ecossistema médico mundial: uma classe pode ter só um pai ou pode herdar de vários pais ao mesmo tempo?

A ontologia de topo BFO bate o martelo na herança simples estrita. Ela corta o universo ao meio numa fronteira blindada entre continuantes e ocorrentes. Continuantes são coisas que existem inteiras a cada instante no tempo, como o cristalino do paciente ou o frasco de colírio na prateleira. Ocorrentes são processos que acontecem em fases ao longo do tempo, como uma sessão de campimetria ou uma cirurgia. Todas as subdivisões abaixo são mutuamente disjuntas, exatamente como o Mizoguchi recomendava em 2004 pra preservar a clareza do modelo.

Já o SNOMED CT vai pelo caminho oposto e abraça abertamente a poli-hierarquia, a herança múltipla. Pra situar o tamanho desse colosso, o SNOMED CT nasceu em 1999 da fusão entre a nomenclatura americana do Colégio de Patologistas e os termos clínicos do sistema público britânico de saúde, o NHS. Hoje ele reúne mais de 350 mil conceitos distribuídos em 19 hierarquias ligadas ao conceito raiz 138875005 pela relação 11668003. Lá dentro, um distúrbio ocular causado pela síndrome de Marfan descende simultaneamente de distúrbio ocular próprio e de síndrome de Marfan.

É nesse ponto exato que volta aquele número espantoso que eu plantei lá na abertura, lembra dele? Stefan Schulz e sua equipe tentaram encaixar essa poli-hierarquia médica dentro da rigidez da BFO. Entre 8.200 e 18.200 classes da árvore de achados clínicos entraram em colisão lógica direta porque seus múltiplos pais carregavam premissas incompatíveis sem uma semântica unificada de ocorrente clínico.

### A Corrida dos 350 Mil Conceitos

E tinha uma segunda muralha tão assustadora quanto a filosofia: a velocidade de processamento. Imagina botar um computador pra classificar 350 mil conceitos médicos usando toda a expressividade da OWL 2 DL. A complexidade matemática dessa lógica no pior caso é chamada de N2ExpTime, tempo duplamente exponencial não determinístico! Mesmo no fragmento clássico básico chamado ALC, a conta já bate em EXPTIME completa, tempo exponencial. Em português claro, qualquer atualização na tabela médica deixaria o servidor suando por horas ou congelando a noite inteira sem terminar.

A virada histórica que salvou a informática médica aconteceu em 2005, quando três pesquisadores alemães, Franz Baader, Sebastian Brandt e Carsten Lutz, publicaram um artigo brilhante chamado Empurrando o Envelope do EL. Eles fizeram a conta exata de quais ferramentas lógicas você pode manter e quais precisa deixar na gaveta pra velocidade disparar.

O achado deles foi de cair os butiá do bolso. Você mantém a classe universal, a classe vazia, interseção, restrições existenciais e cadeias de propriedades, abrindo mão da negação arbitrária, da união, da quantificação universal e das propriedades inversas. Repara que bastava devolver propriedades inversas pra conta explodir de volta ao tempo exponencial! Com essa dieta exata, o raciocínio inteiro despenca pra tempo polinomial, a classe PTIME.

Esse recorte genial recebeu o nome de EL mais mais e virou o perfil oficial W3C OWL 2 EL. Em cima desse teorema nasceram raciocinadores baseados em consequências que são verdadeiros foguetes. Um deles é o Snorocket, construído em 2010 por Michael Lawley e Cyril Bousquet na agência científica australiana CSIRO; o outro é o ELK, criado a partir de 2011 por Yevgeny Kazakov, Markus Krötzsch e František Simančík. Com o ELK, aqueles mais de 350 mil conceitos do SNOMED CT são classificados em tempo polinomial em questão de poucos segundos! Faz sentido?

## A Taxonomia Trabalhando no Hospital

Pra fechar esse primeiro bloco vendo tudo girar na vida real, olha como a taxonomia trabalha em três engrenagens coordenadas dentro do nosso hospital oftalmológico.

Primeira engrenagem: a farmácia. Você declara que Timolol Colírio é subclasse de Colírio Antiglaucomatoso, e este é subclasse de Medicamento Oftálmico. Um frasco individual registrado no estoque recebe automaticamente, por materialização em lote via OWL 2 RL ou via ELK, os tipos herdados num grafo nomeado só de inferências. Isso preserva a decomposição limpa em ingrediente, concentração e forma farmacêutica do padrão RxNorm e evita que toda consulta SPARQL precise ficar escalando a árvore inteira de subclasses em tempo real, o que derrubaria a resposta do sistema.

Segunda engrenagem: a propagação de contratos de qualidade. Na camada fechada do SHACL, você define um alvo de classe em Exame Oftalmológico exigindo código LOINC e lateralidade olho direito ou olho esquerdo. Pra quem não lembra, o LOINC é aquele padrão criado pelo Instituto Regenstrief em 1994 que organiza exames em seis eixos bem definidos. Essa regra desce automaticamente pela herança de subclasses e passa a proteger tonometria, OCT e campimetria sem precisar copiar e colar código.

Só que aqui tem um detalhezinho técnico pesado que os pesquisadores Oudshoorn, Magdalena Ortiz e Mantas Šimkus provaram. Se você tentar rodar validação SHACL misturada ao vivo com axiomas ontológicos, mesmo num fragmento tratável como o Horn-ALCHIQ, a complexidade combinada dispara pra EXPTIME completa, ainda que a complexidade sobre o volume de dados permaneça em PTIME completa. Pra não pagar esse mico em produção, o hospital primeiro passa o dado bruto na peneira do SHACL. Depois ele materializa a taxonomia em lote ou compila os axiomas de um OWL EL enxuto direto dentro das formas SHACL usando a abordagem chamada ShacOWL.

Terceira engrenagem: as APIs clínicas na ponta. Servidores terminológicos de FHIR como o Ontoserver entregam essa subsunção pronta em tempo real pela operação subsumes e por filtros na linguagem de restrição de expressões, a ECL. Eles costuram arquétipos clínicos do padrão openEHR e itens de cobrança que ligam códigos TUSS às hierarquias do SNOMED CT e do LOINC pros agentes de IA consultarem com determinismo via MCP.

Pronto, agora as classes estão de pé e a árvore taxonômica responde em segundos. Tá claro para você até aqui? Só que uma árvore impecável de caixinhas vazias ainda fica muda diante da pergunta mais concreta de qualquer consultório: quanto marcou a pressão do olho direito hoje às nove e quinze, e qual médico prescreveu qual colírio pra qual paciente? É exatamente nesse terreno que entram as propriedades e os relacionamentos.

## Quando Números Viram Texto Morto

Pensa comigo na rotina do ambulatório de glaucoma exatamente às nove e quinze da manhã. Um paciente que acabou de começar um colírio hipotensor senta na frente do aparelho pra fazer a tonometria de aplanação. O exame marca 24,5 milímetros de mercúrio no olho direito e 19,0 milímetros de mercúrio no olho esquerdo. Logo em seguida, a paquimetria registra uma espessura corneana central de 520 micrômetros. Parece a coisa mais simples do mundo jogar esses números no computador, certo?

A peleia começa no segundo em que o prontuário eletrônico guarda tudo isso dentro de uma única caixa de texto livre. O médico ou o técnico digita uma frase solta misturando o número, a abreviação da unidade e a sigla do olho direito entre parênteses. Pra quem é ser humano lendo no consultório, aquilo faz sentido na hora. Só que pro computador, essa caixinha é uma parede de concreto opaca.

Imagina agora que o hospital quer ligar um alerta automático de hipertensão ocular pra qualquer paciente acima de 21 milímetros de mercúrio. Ou então quer calcular quanto a pressão baixou entre a consulta de março e a de junho. O computador olha praquela frase de texto solto e não faz ideia do que tá escrito ali. Ele enxerga só uma fila muda de caracteres, sem noção de grandeza, sem unidade de medida e sem capacidade de ordenar números ou detectar um erro grosseiro de digitação.

Pra tirar esse dado da escuridão e transformar prontuário em conhecimento que a máquina entende de verdade, a gente precisa separar duas coisas. De um lado fica a identidade conceitual do evento clínico, que ganha um endereço próprio no grafo. Do outro lado ficam as grandezas numéricas, as datas e os textos descritivos pendurados nesse evento. É assim que o modelo RDF padronizado pelo W3C organiza o mundo inteiro: quebrando cada fato em triplas atômicas com sujeito, predicado e objeto.

Na regra do RDF, o sujeito é um identificador global, o tal IRI, ou então um nó anônimo. O predicado, que é a ponte no meio da frase, precisa sempre ser um IRI. Já a ponta final, o objeto, abre uma bifurcação decisiva. Esse objeto pode apontar pra outro recurso do mundo real ou pode carregar um valor literal puro, como um número ou uma data.

Foi exatamente essa bifurcação que o pesquisador Ghadeer Abuoda e seus colegas sistematizaram em 2022 nos estudos sobre transformação entre modelos de grafos. Quando a ponta final é um literal, a gente tá falando de uma propriedade de dados, a chamada DatatypeProperty da OWL 2. Quando a ponta final aponta pra outro recurso identificável do mundo, a gente entra no território das propriedades de objeto, a ObjectProperty. Percebe o padrão? A primeira responde quanto e quando; a segunda responde quem se conecta com quem.

## Domínios Concretos Sem Explodir a Lógica

Aí você me pergunta: tá, professor, mas a lógica matemática dos computadores sempre soube lidar com números e datas direitinho, né? Então, não foi bem assim não. Durante as primeiras décadas das Lógicas de Descrição, os sistemas eram craques em combinar conceitos abstratos, tipo cruzar paciente com diagnóstico. Mas tropeçavam feio na hora mais boba: comparar a idade de duas pessoas ou conferir se a pressão de um olho passou do limite de segurança.

A grande virada aconteceu lá em 1991, no Instituto Alemão de Pesquisa em Inteligência Artificial, o DFKI, na cidade de Kaiserslautern. Dois pesquisadores alemães, Franz Baader e Philipp Hanschke, publicaram o artigo fundador mostrando um esquema seguro pra integrar domínios concretos dentro de linguagens conceituais. Aliás, pra situar o peso desse nome, o Franz Baader hoje é professor na Universidade Técnica de Dresden e é um dos grandes pilares da teoria moderna das Lógicas de Descrição. A sacada dele com o Hanschke abriu a porta matemática que, anos depois, juntou o raciocínio sobre classes com números e datas reais na Web Semântica.

Sabe aquela letra D que aparece entre parênteses no nome da lógica SROIQ de domínios concretos que sustenta a OWL 2 DL? Ela veio direto desse trabalho de 1991! Graças a essa ponte, a OWL 2 acoplou oficialmente os tipos de dados do XML Schema Datatypes do W3C, o famoso XSD, publicado pela primeira vez em maio de 2001 e revisado em 2012. Aí entraram na brincadeira números decimais, inteiros, valores booleanos de verdadeiro ou falso, datas, carimbos completos de data e hora, cadeias de texto simples e ainda os textos com etiqueta de idioma do RDF.

Com facetas numéricas e comparadores de igualdade, diferença e ordem, a ontologia ganha olhos matemáticos. Ela finalmente sabe, por dedução pura, que 24,5 é maior que 21,0, sem precisar de nenhum código improvisado no meio do caminho. Só que essa integração cobra um pedágio severo de organização, uma regra de quarentena que não admite jeitinho.

Pra manter o raciocínio em SROIQ decidível, o mundo dos números precisa ficar separado por um muro grosso do mundo das relações entre indivíduos. Na OWL 2 DL, uma propriedade de dados jamais pode herdar de uma propriedade de objeto. Ela também não pode receber traços algébricos de rede, como transitividade ou simetria. E tem ainda uma terceira prima nessa família que muita gente mistura na pressa: as propriedades de anotação, as chamadas AnnotationProperty.

Pensa nas propriedades de anotação como aqueles post-its amarelos colados na capa de uma pasta de arquivo. Ali dentro moram rótulos legíveis, comentários editoriais, referências cruzadas e avisos de que um conceito ficou obsoleto. Esse pessoal todo conversa com seres humanos e ferramentas de documentação. Quando o raciocinador lógico entra na sala pra fazer contas, ele passa reto por todas as anotações como se elas fossem completamente invisíveis. Tá claro para você até aqui?

### O Atalho Analítico no FHIR

Agora vamos descer do quadro teórico direto pro servidor do hospital oftalmológico, porque é na hora de ingerir dados reais que o bicho pega. Quando o sistema recebe uma medição de tonometria e grava em sintaxe Turtle, ele separa o evento clínico, tipado como uma observação do padrão HL7 FHIR, de cada um dos seus atributos. O valor numérico vai num tipo decimal do XSD. A lateralidade vai num texto marcado com a etiqueta de português brasileiro. A data e a hora vão com o fuso horário bem cravado.

E a unidade de medida? Essa vai padronizada no UCUM, o Código Unificado para Unidades de Medida. Pra quem nunca esbarrou nessa sigla, o UCUM nasceu em 1999 pelas mãos de Gunther Schadow e Clement McDonald, lá no Instituto Regenstrief, o mesmo berço do padrão LOINC. Eles criaram esse vocabulário exatamente pra dar um basta na bagunça das grafias manuais na medicina, onde cada clínica escrevia milímetros de mercúrio ou microgramas de um jeito diferente. Com o UCUM, toda máquina reconhece a escala e converte medidas sem chute.

Tudo muito bonitinho no papel, né? Só que quando a equipe tenta usar a conversão oficial de RDF do próprio HL7 FHIR, o famoso arquivo fhir ponto ttl, ela dá de cara com um gargalo de produção medonho. Sabe por quê? Porque o formato oficial do HL7 foi desenhado pra uma missão bem específica: reversibilidade integral, a famosa fidelidade de ida e volta. Você pega o JSON original do prontuário, converte pra RDF e depois consegue remontar exatamente o mesmo JSON vírgula por vírgula.

O preço dessa fidelidade é um labirinto de cair os butiá do bolso. Pra preservar cada dobrinha da estrutura polimórfica do FHIR, o padrão enterra um número simples de pressão ocular debaixo de vários nós anônimos e caixas intermediárias de quantidade. Quando um analista roda uma consulta SPARQL ou um agente de inteligência artificial tenta navegar por aquele labirinto, a velocidade despenca e a taxa de erro dispara.

Como é que a engenharia de ontologias resolve essa encrenca? Com a chamada ontologização analítica. A equipe corta fora toda essa burocracia intermediária e pendura o valor numérico direto no nó da observação como uma propriedade de dados limpa. E olha o tamanho do ganho medido em pipelines reais pra você ter uma ideia: essa compactação corta o número de nós em cerca de 80 por cento e reduz a quantidade de arestas em aproximadamente 53 por cento!

Traz isso pra nossa vida cotidiana. É como se, de cada dez gavetas trancadas que o computador precisava abrir pra ler uma única pressão ocular, oito simplesmente sumissem da frente. Claro que existe uma troca honesta na mesa: o hospital abre mão de reconstruir o JSON bruto do FHIR automaticamente, mas conquista consultas de salto único que voam baixo em produção. Faz sentido para você?

### Exportando Dados Para Grafos de Propriedades

Só que essa tensão estrutural não acaba no triplestore. Ela volta a bater na porta assim que o hospital tenta espelhar os dados clínicos num banco de grafos de propriedades rotulados, os famosos LPGs, tipo o Neo4j consultado na linguagem Cypher. Em 2022, dois estudos independentes, um liderado por Shahrzad Khayatbashi, Sebastián Ferrada e Olaf Hartig, e o outro por Ghadeer Abuoda e colaboradores, destrincharam as duas maneiras opostas de traduzir propriedades de dados do RDF pro mundo LPG.

Vamos colocar essas duas estratégias lado a lado pra enxergar a pegadinha. A primeira é a Transformação para Grafo de Propriedades, conhecida pela sigla PGT, que aliás vem ligada por padrão em conectores populares como o Neosemantics. O que a PGT faz? Ela pega todos aqueles literais pendurados no sujeito e dobra tudo pra dentro do próprio nó, virando pares internos de chave e valor. O grafo encolhe uma barbaridade, fica enxuto e as travessias locais em Cypher ganham uma velocidade danada.

A segunda estratégia vai na contramão: é a Transformação Preservadora de Topologia do RDF, a sigla RPT. Em vez de esconder os literais dentro do nó, a RPT cria um vértice separado pra cada valor literal e conecta tudo com uma aresta explícita. À primeira vista, todo mundo olha pra RPT e pensa: bah, pra que gastar tanto nó assim se a PGT deixa tudo mais leve e rápido?

Pois aí entra o pulo do gato que pega quase todo engenheiro desprevenido. A estratégia PGT funciona que é uma maravilha até o dia em que o hospital precisa trazer metadados em RDF-star pendurados em cima de um número específico. Imagina que você quer registrar exatamente qual grau de certeza ou qual aparelho de tonometria aferiu aqueles 24,5 milímetros de mercúrio. No modelo clássico de bancos LPG, é proibido anexar uma propriedade em cima de outra propriedade interna de um nó! Na hora em que essa exigência aparece, a PGT perde a capacidade de representar a qualificação e obriga o time inteiro a migrar pra estratégia RPT.

Enquanto isso, lá na porta de entrada do hospital, os dados brutos chegam das tabelas relacionais antigas e dos equipamentos de OCT e campimetria. Mapeamentos declarativos em W3C R2RML puxam colunas com seus tipos certinhos, enquanto mapeamentos em RML cuidam dos campos em JSON e dos mapas de idioma.

Antes que uma única gota desse dado encoste nos servidores MCP pros agentes de IA consultarem, entra o porteiro linha-dura: o SHACL sob Hipótese do Mundo Fechado, a CWA. Ele confere na catraca se o valor veio mesmo como decimal, se respeita a faixa fisiológica entre zero e 80 milímetros de mercúrio e se existe contagem mínima de pelo menos uma medição. Chegou dado sem tipo ou pressão absurda de 800? Volta pra fila de quarentena sem dó. Beleza?

## O Erro Crítico P19 de Domínio

Até agora a gente tratou do quanto e do quando, os atributos escalares. Só que a medicina de verdade não se resume a números flutuando no ar. Dá um pulo comigo no centro cirúrgico e nos ambulatórios de estrabismo, retina e catarata. Uma facoemulsificação com implante de lente intraocular amarra uma rede viva de participantes: o paciente, o procedimento codificado, o cirurgião responsável e o olho direito ou esquerdo operado. Nessa mesma rede entram ainda o colírio ou material OPME dispensado pela farmácia e a guia de faturamento no padrão TISS e TUSS.

Pensa no que acontece se você guardar o diagnóstico de glaucoma ou o código da cirurgia numa simples propriedade de texto. O raciocinador fica cego e o agente de inteligência artificial também. Ninguém consegue deduzir que uma trabeculectomia pertence à família dos procedimentos antiglaucomatosos, nem cruzar um efeito colateral de um colírio dispensado na farmácia com a piora do campo visual na campimetria. Quem costura esses fragmentos numa malha navegável com poder dedutivo são as propriedades de objeto, relações binárias direcionadas que ligam um recurso com IRI a outro recurso com IRI.

Na teoria dos modelos das Lógicas de Descrição, cada papel atômico corresponde a um conjunto de pares ordenados dentro do domínio de discurso. Essa seta tem direção firme: sai de um sujeito e aponta pra um objeto. E pra qualificar o que mora em cada ponta dessa seta, o RDFS e a OWL 2 oferecem dois axiomas famosíssimos: domínio e imagem, que no jargão inglês aparecem como domain e range.

Agora presta muita atenção, porque aqui mora uma das armadilhas mais traiçoeiras de toda a engenharia de ontologias. Esse tropeço apareceu lá atrás no estudo clássico OWL Pizzas de Alan Rector em 2004. Dez anos depois, em 2014, o grupo de Engenharia Ontológica, o OEG, da Universidade Politécnica de Madri publicou o famoso catálogo OOPS, o Scanner de Armadilhas de Ontologias.

Liderado por María Poveda-Villalón, Asunción Gómez-Pérez e Mari Carmen Suárez-Figueroa, o grupo auditou centenas de ontologias reais publicadas na web em áreas como biomedicina, energia, patrimônio cultural e indústria. Eles catalogaram 41 erros que se repetem no mundo inteiro, e esse mal-entendido de domínio e imagem ganhou destaque como a armadilha crítica número P19.

Por que tanta gente experiente cai nesse buraco? Porque todo programador acostumado com banco de dados relacional olha pra domínio e imagem e jura que eles funcionam como uma chave estrangeira do SQL. O sujeito pensa assim: se eu disser que a propriedade realizouExame tem domínio Paciente e imagem ExameOftalmologico, o sistema vai dar uma bronca vermelha e rejeitar qualquer coisa errada que tentarem gravar ali.

Capaz que vai! Sob a Hipótese do Mundo Aberto da OWL, domínio e imagem não bloqueiam nada, funcionando exatamente ao contrário como geradores automáticos de inferência. Imagina que entra no prontuário uma tripla solta dizendo que o registro 441 realizou o exame OCT Macular 88, sem ninguém ter declarado antes que tipo de coisa eles são. O raciocinador não rejeita a tripla nem solta um alerta. Ele olha tranquilo pro domínio e pra imagem e carimba na hora: opa, então o registro 441 é um Paciente e o OCT Macular 88 é um Exame Oftalmológico!

Mas espera aí, professor, e se eu colocar dois domínios diferentes na mesma propriedade pra ela aceitar tanto exame quanto cirurgia? Ih, rapaz, aí o caldo entorna de vez! Esse é exatamente o golpe mortal da armadilha P19. No português da mesa de bar, quando a gente lista duas opções, a gente pensa em "ou": ou é exame ou é cirurgia. Na matemática do RDFS e da OWL, declarar dois domínios ou duas imagens na mesma propriedade significa interseção lógica, um "e" obrigatório!

Olha o estrago em câmera lenta. Um engenheiro bem-intencionado escreve que a propriedade temLateralidade tem domínio ExameOftalmologico e também escreve que ela tem domínio ProcedimentoCirurgico. No segundo seguinte, o raciocinador deduz que qualquer exame com olho direito anotado é, ao mesmo tempo, um procedimento cirúrgico! Se você tiver declarado que exame e cirurgia são classes disjuntas, a base inteira explode em contradição na sua cara.

Como é que você faz quando uma propriedade realmente precisa aceitar pontas de classes disjuntas, igual acontece com a propriedade de localização atLocation no padrão W3C PROV-O? Você precisa declarar explicitamente uma união lógica entre as classes ou criar uma superclasse comum lá em cima que abrace todo mundo. Só lembra de um detalhezinho técnico importante: expressões anônimas de união já escapam do perfil enxuto OWL 2 RL, então o desenho da superclasse costuma dar menos dor de cabeça em produção. Você está entendendo?

## A Álgebra Oculta das Conexões

Qualificar as pontas da seta é só o começo da conversa. Dentro da chamada RBox, a caixa de regras sobre relações, a OWL 2 entrega uma caixa de ferramentas algébricas que ensina a máquina a deduzir conexões novas a partir das conexões que já existem. Vamos subir essa escada uma propriedade por vez, enxergando onde cada uma salva o dia e onde cada uma pode virar problema.

No primeiro degrau moram as propriedades simétricas. Nelas, se a seta vai de A pra B, ela volta automaticamente de B pra A, sem precisar duplicar nenhuma tripla no disco. No ambulatório de genética ocular ou de estrabismo, você pode declarar compartilhaVarianteGenetica como simétrica, ou usar a propriedade alternateOf do PROV-O entre duas versões de um laudo de campimetria. A partir daí, qualquer consulta puxa o vínculo pelos dois lados com metade do esforço.

No segundo degrau, exatamente no lado oposto, ficam a assimetria e a irreflexividade. Pensa em relações de causa, derivação ou ordem no tempo, tipo as relações wasGeneratedBy, wasDerivedFrom e wasScheduledAfter lá do PROV-O. Um laudo de retinografia jamais pode ser derivado de si mesmo. Uma etapa cirúrgica nunca pode acontecer antes dela própria. Declarar essas relações como assimétricas e irreflexivas proíbe esse absurdo lógico de existir na base.

No terceiro degrau entra a transitividade, que funciona feito efeito dominó. Se A aponta pra B e B aponta pra C, a máquina deduz sozinha que A aponta pra C, atravessando quantos degraus existirem. Seguindo a Relations Ontology, a RO, e o SNOMED CT, você declara parteAnatomicaDe como transitiva. Como a mácula é parte da retina e a retina é parte do globo ocular, qualquer lesão anotada na mácula aparece automaticamente nas buscas sobre o segmento posterior ou o globo ocular inteiro.

E no quarto degrau vêm os axiomas de cadeia de propriedades, que levam essa lógica um passo adiante costurando relações diferentes num atalho direto. Você ensina pro computador uma receita de dois passos: se um médico executa prescreveColirio e esse colírio temAlvoAnatomico no olho esquerdo, o raciocinador deduz o atalho aplicaColirioEm direto no olho esquerdo. Da mesma forma, se um exame foi realizadoEmSala e a sala pertenceASetor, o sistema infere ocorreNoSetor sem que o analista precise ficar empilhando junções manuais em toda consulta.

Por fim, no quinto degrau aparecem as propriedades inversas, emparelhando sentidos contrários como prescreveuColirio com prescritoPor, ou generated com wasGeneratedBy no PROV-O. À primeira vista, parece comodidade pura: você navega do médico pro remédio ou do remédio pro médico sem esforço. Só que aqui vale ouvir um conselho de ouro gravado no Apêndice B da recomendação W3C PROV-O de 2013.

Sabe o que acontece na vida real quando uma ontologia cria inversas formais pra tudo quanto é propriedade? Metade das equipes de desenvolvimento passa a gravar os dados num sentido, e a outra metade grava no sentido oposto! Quando chega um consumidor rodando consultas SPARQL sem um raciocinador ativo em tempo real, o pobre coitado fica atucanado tendo que dobrar toda consulta com cláusulas UNION ou setas invertidas pra não perder metade dos dados.

Por isso, a escola pragmática do PROV-O adota uma saída muito mais limpa. Ela elege uma única direção oficial pra gravação e deixa o nome inverso guardado apenas como pista documental. Assim, você só formaliza uma inversa lógica de verdade quando a dedução realmente precisa dela. Tá vendo como a prática corta os excessos da teoria?

### O Acidente Silencioso do Mesmo Indivíduo

Agora segura firme na cadeira, porque chegamos no acidente mais perigoso dessa engrenagem toda: as propriedades funcionais e as propriedades inversas funcionais. Declarar uma propriedade funcional, como temOlhoAlvo numa cirurgia, significa impor unicidade no destino: cada cirurgia de catarata número 55 pode apontar pra no máximo um olho anatômico. Da mesma forma, uma guia TISS só pode carregar um único código principal de autorização. Já a propriedade inversa funcional garante unicidade na origem: um número de documento ou identificador único só pode apontar pra no máximo um paciente.

Se você cresceu trabalhando com SQL, já sabe o que espera acontecer quando alguém tenta quebrar essa regra. Se um bug de importação tentar gravar dois olhos na mesma cirurgia, o banco de dados apita, joga uma tela vermelha e rejeita a gravação na hora. Só que na OWL, onde não existe a Premissa de Nome Único, a reação do raciocinador é de gelar o sangue.

Imagina a cena real no servidor do hospital. Uma falha de integração associa a mesma cirurgia 55 tanto ao olho direito quanto ao olho esquerdo do paciente P1042, usando a propriedade funcional temOlhoAlvo. O raciocinador OWL não apita, não interrompe a fila e não grava uma linha de erro no log. Ele olha pra regra de que só pode existir um olho alvo e pros dois identificadores diferentes. E então conclui com a maior calma do mundo: "Ah, então o olho direito e o olho esquerdo do paciente P1042 são exatamente o mesmo órgão!".

Sem pedir licença pra ninguém, ele dispara silenciosamente uma dedução de identidade usando owl sameAs e funde os dois olhos numa única entidade lógica. Agora imagina esse mesmo mecanismo disparando numa propriedade inversa funcional quando dois pacientes diferentes chegam com um número de documento mal higienizado. O sistema funde os dois prontuários num paciente híbrido e gera um vazamento gravíssimo de privacidade clínica!

E se você acha que eu estou exagerando com história de terror de sala de aula, puxa um episódio real que sacudiu a Web Semântica inteira. Em 2010, na conferência ISWC, cinco pesos-pesados da área publicaram um artigo histórico cujo título já dizia tudo: Quando owl sameAs Não É a Mesma Coisa. Assinavam o alerta Harry Halpin, Patrick Hayes, que foi simplesmente o editor principal da semântica formal do RDF no W3C, James McCusker, Deborah McGuinness, coeditora da especificação original da OWL, e Henry Thompson.

O grupo auditou a web de Dados Abertos Conectados e provou que redes inteiras estavam sofrendo colapsos de inferência em efeito cascata. Autores mundo afora saíam colando a identidade matemática estrita de Leibniz, aquela lei da indiscernibilidade dos idênticos onde tudo que vale pra um passa a valer pro outro, entre coisas que eram apenas parecidas.

Eles chegaram a encontrar ligações de identidade fundindo o elemento químico sódio, um remédio feito à base de sódio e um artigo de enciclopédia sobre o sódio no mesmo balaio! No nosso hospital, a única barreira de segurança que impede essa fusão muda é declarar explicitamente que os indivíduos são diferentes, usando differentFrom ou AllDifferent da OWL. Só assim o raciocinador bate de frente numa contradição e acusa o erro. Faz sentido?

## A Barreira de 2006 dos Papéis

A essa altura, todo engenheiro entusiasmado com tanta alavanca algébrica na mão tem exatamente a mesma tentação. O sujeito pensa: "Poxa, se transitividade é boa e funcionalidade também é boa, vou botar tudo junto na propriedade parteAnatomicaDe e ainda vou botar contagem de cardinalidade em cima da minha cadeia de propriedades!". E é nesse exato segundo que ele dá com a cara numa muralha matemática erguida em 2006.

Na conferência KR daquele ano, três gigantes das Lógicas de Descrição, Ian Horrocks, Oliver Kutz e Ulrike Sattler, apresentaram um artigo com um título bem-humorado: O Ainda Mais Irresistível SROIQ. Pra quem curte os bastidores dessa história, Horrocks e Sattler eram nomes centrais da Universidade de Manchester e depois de Oxford, onde Horrocks inclusive fundou a empresa Oxford Semantic Technologies. Esse título espirituoso brincava como continuação direta do artigo clássico deles de 1999 sobre raciocínio prático em lógicas expressivas e do trabalho anterior sobre a lógica SHIQ.

O desafio do trio em 2006 era adicionar cadeias complexas de relações em cima da antiga lógica SHOIN, que sustentava a OWL 1, sem quebrar a computação. E com uma prova matemática finíssima, eles descobriram o limite exato onde a máquina quebra. Misturar propriedades transitivas ou cadeias de propriedades com restrições de contagem, funcionalidade, assimetria ou irreflexividade destrói a garantia de terminação dos algoritmos de tableau. Em português claro: a ontologia cai direto no poço da indecidibilidade.

Pra salvar a decidibilidade da OWL 2 DL, Horrocks, Kutz e Sattler partiram todas as propriedades do universo em dois clubes fechados que nunca se misturam: papéis simples e papéis não simples. Imagina uma linha de metrô expressa onde você sai pulando estações em sequência infinita, esse é o papel não simples. Do outro lado, imagina uma catraca individual na entrada da estação contando exatamente quantas pessoas passaram uma por uma, esse é o papel simples.

A regra de regularidade é seca e não aceita conversa fiada. Qualquer propriedade declarada transitiva, que herde transitividade ou que apareça como resultado final de um axioma de cadeia entra automaticamente no clube dos papéis não simples. E, uma vez nesse clube, ela fica sintaticamente proibida de ser funcional, inversa funcional, irreflexiva ou assimétrica, e proibida de participar de qualquer contagem de cardinalidade. Tentar botar transitividade e funcionalidade juntas em parteAnatomicaDe expulsa o modelo direto pro terreno indecidível do OWL 2 Full ou faz qualquer validador sério rejeitar o esquema na hora.

Além dessa fronteira teórica, existe ainda um paredão bem físico dentro da memória RAM do servidor. Quando você materializa na marra o fechamento completo de propriedades transitivas ou do owl sameAs, que é reflexivo, simétrico e transitivo ao mesmo tempo, o número de triplas explode em crescimento quadrático. Um grupinho de mil registros equivalentes gera um milhão de ligações redundantes entupindo o disco!

Por isso, equipes experientes em produção não saem materializando fechos gigantes de identidade no banco. Elas resolvem essas equivalências sob demanda na hora da consulta, usando caminhos de propriedade do SPARQL 1.1 navegando o owl sameAs nos dois sentidos. Pra manter tudo limpo, cada consulta leva cláusulas FILTER que eliminam auto-laços entre um registro e ele mesmo e barram nós anônimos exigindo IRIs válidos nas duas pontas. Entendeu como a matemática e a infraestrutura andam de braços dados?

## Cinco Saídas Para Relações Complexas

Agora vamos encarar uma dor muito concreta do dia a dia de qualquer consultório. Lembra que toda propriedade de objeto no RDF é estritamente binária? Ela liga um sujeito a um objeto e acabou. Só que na vida real da oftalmologia, quase nenhum ato clínico cabe numa dupla simples de dois pontinhos.

Imagina que a Doutora Silva prescreve um colírio do padrão RxNorm pro paciente. Você precisa registrar quem recebeu qual remédio, qual é o olho alvo, a posologia exata, quem é o médico prescritor e qual o grau de certeza diagnóstica. Como é que você enfia cinco informações dentro de uma seta que só aceita duas pontas? A indústria testou cinco caminhos diferentes, e os números de benchmark medidos pelo pesquisador Kieffer e seus colegas derrubam qualquer chute de intuição. Vamos subir essa escada comparando o custo real de cada alternativa.

A primeira saída é a mais antiga: a reificação padrão do RDF, usando a classe Statement com sujeito, predicado e objeto separados. Pra qualificar uma única frase clínica, você gasta cinco triplas extras. O resultado na prática é um desastre de volume: nos testes de Kieffer sobre grafos de porte médio, a base disparou pra mais de 61 milhões de triplas. Uma lida pesada demais pro servidor aguentar o tirão.

A segunda saída tentou ser mais esperta e acabou ainda pior: as chamadas propriedades singleton. A ideia era criar um predicado exclusivo e descartável pra cada ocorrência individual de uma relação. O que ninguém previu no papel foi o estrago dentro dos índices de predicados de bancos como o GraphDB, que pulverizou sem poder agrupar predicados repetidos.

No mesmo benchmark comparativo, o armazenamento em disco deu um salto assustador de cerca de 6,4 gigabytes pra inacreditáveis 257 gigabytes! Quarenta vezes mais gordo. Em escala humana, é como levantar um galpão de quarenta andares só pra guardar as etiquetas de uma bibliotequinha que cabia inteira no térreo. Barbaridade, né?

A terceira saída já bota o pé no freio: usar Named Graphs em formatos como TriG ou N-Quads. O disco fica comportadinho nos mesmos 6,4 gigabytes. Essa técnica brilha demais pra isolar dados por paciente e empacotar proveniência em blocos Bundle do PROV-O. O probleminha dela é a grossura do pincel: ela serve muito bem pra carimbar um lote inteiro de um atendimento, mas fica desajeitada se você precisar qualificar uma única aresta isolada sem criar milhões de grafos minúsculos.

A quarta saída foi padronizada numa nota técnica clássica do W3C em abril de 2006 por Natasha Noy e Alan Rector, chamada Definindo Relações N-árias na Web Semântica. Essa mesma abordagem aparece de ponta a ponta no PROV-O em classes como Usage e Association. Em vez de tentar pendurar tudo na seta, você promove a própria relação a um nó-evento intermediário, criando uma classe chamada PrescricaoOftalmica. A vantagem é manter compatibilidade 100 por cento com a OWL 2 DL e aplicar propriedades funcionais limpas pra cada participante, ao preço de criar nós extras e propriedades separadas por papel.

E chegamos na quinta saída, a grande virada da última década: o RDF-star. Ele nasceu em 2014 numa proposta original chamada RDF estrela, assinada por Olaf Hartig, professor da Universidade de Linköping na Suécia, em parceria com Bryan Thompson. O objetivo deles era fechar o abismo que existia entre a facilidade de pendurar metadados em arestas nos bancos LPG e o rigor formal da Web Semântica. A proposta amadureceu no Grupo Comunitário do W3C em 2021 e hoje entrou no núcleo oficial do padrão RDF 1.2.

O truque do RDF-star é de uma elegância limpa: você pega a própria tripla citada e usa essa tripla inteira como sujeito de outra frase. Assim, você anexa a autoria da Doutora Silva via wasAttributedTo do PROV-O e o grau de certeza decimal de 0,94 direto em cima da ligação entre a observação de pressão e o diagnóstico de glaucoma. E quanto isso pesou no disco no mesmo benchmark de Kieffer? Enxutos 6,6 gigabytes, praticamente empatado com os 6,4 gigabytes originais!

Além de leve, o RDF-star trabalha em dois modos muito úteis na medicina. No modo de Asserção Separada, o modo SA, você cita uma hipótese diagnóstica ou uma afirmação contestada pra comentar sobre ela sem afirmar que ela é um fato provado no grafo principal. No modo Grafo de Propriedades, o modo PG, citar já implica afirmar junto. E na esteira de dados, tudo isso nasce de forma declarativa com mapeamentos em RML-star, usando mapas de triplas afirmadas ou não afirmadas em motores como o Morph-KGCstar.

Só que aqui a honestidade técnica fala mais alto, tá? Não dá pra sair dizendo que o RDF-star já é perfeito em todo lugar porque o mercado ainda é bem desigual. Enquanto o GraphDB roda esse padrão com uma otimização danada, o Stardog ainda perde fôlego em certos padrões aninhados e o Virtuoso clássico fica completamente de fora. Além disso, os raciocinadores OWL 2 construídos antes do RDF 1.2 ainda precisam de adaptações pra digerir triplas citadas.

Fechando essa ponta operacional das propriedades, a conexão entre as velhas tabelas relacionais do prontuário e do faturamento TISS e TUSS passa por mapeamentos R2RML usando mapas de objetos referenciados e condições de junção entre colunas filhas e mães. De novo, o engenheiro arbitra entre virtualizar tudo em tempo real por OBDA, também chamado de Grafo de Conhecimento Virtual ou VKG, rodando no Ontop sobre OWL 2 QL. A outra via é materializar tudo antes com RML e RML-star pra ganhar consultas multi-salto rápidas sem sufocar o banco relacional.

Em qualquer dos caminhos, antes que um agente de IA faça consultas somente leitura num servidor MCP, entra em cena o portão SHACL sob mundo fechado. Ele audita cada propriedade binária crítica, checando contagem mínima um, contagem máxima um e lista fechada de olho direito e olho esquerdo. Quando precisa conferir vínculos no sentido contrário, ele usa até caminho inverso antes de liberar o acesso.

Pronto, agora a gente tem classes bem definidas, hierarquias que respondem em segundos, números tipados e arestas com álgebra afiada. Tá claro para você até aqui?

Só que agora eu preciso te fazer a pergunta incômoda que separa um vocabulário elegante de uma ontologia que protege vidas. O que impede um módulo de software de gravar hoje à tarde que o mesmo olho é ao mesmo tempo direito e esquerdo, ou de dizer que uma cirurgia de catarata atingiu a retina sem tocar no cristalino? A resposta tá na camada que transforma dicionário passivo em lei inviolável: os axiomas.

## Axiomas Como Contrato Matemático

Imagina uma joalheria toda iluminada, com vitrines de vidro limpinhas, etiquetas caprichadas em cada prateleira e nenhuma fechadura na porta. Sem axiomas, uma ontologia cheia de classes elegantes, atributos numéricos de pressão intraocular e arestas direcionadas funciona exatamente desse jeito. Nada impede que um script de integração ou um agente de inteligência artificial grave no prontuário que o mesmo globo ocular pertence ao mesmo tempo à classe OlhoDireito e à classe OlhoEsquerdo.

Pior ainda. Sem regras formais trancando a porta, qualquer carga bagunçada pode vincular uma facoemulsificação a uma estrutura anatômica que não chega nem perto do cristalino. Ou então gravar duas lateralidades brigando entre si dentro de uma única medição de tonometria. Pra transformar esse vocabulário passivo num contrato computacional de verdade, que crava o que precisa ser verdadeiro e o que tá terminantemente proibido, a engenharia ontológica chama pro jogo o terceiro alicerce daquela quádrupla inicial: os axiomas.

Essa linha divisória foi desenhada lá em 1993 por Thomas Gruber, no Laboratório de Sistemas de Conhecimento da Universidade de Stanford. Aliás, uma curiosidade boa pra guardar na memória: esse mesmo Gruber, anos depois, ajudou a fundar a assistente de voz Siri, comprada pela Apple em 2010. No artigo clássico de 1993, Gruber cunhou a definição célebre de ontologia como a especificação explícita de uma conceitualização.

Cinco anos depois, em 1998, três pesquisadores europeus que trabalhavam entre o Instituto de Informática Aplicada de Karlsruhe e o laboratório IIIA de Barcelona juntaram a definição de Gruber com o trabalho de Willem Borst. Rudi Studer, Richard Benjamins e Dieter Fensel consagraram a fórmula que a área repete até hoje: especificação formal e explícita de uma conceitualização compartilhada. E qual é o ingrediente que separa uma ontologia genuína de um tesauro ou de uma árvore de pastas? Exatamente os axiomas, as sentenças lógicas sempre verdadeiras que restringem a interpretação pretendida de cada termo.

Aí você me pergunta: tá, professor, mas como é que um computador sem bom senso testa se um conjunto de axiomas tá sendo respeitado sem sair chutando? A resposta vem de uma sacada genial nascida em Varsóvia lá em 1933, pelas mãos do lógico polonês-americano Alfred Tarski, que depois fundou a escola de teoria dos modelos em Berkeley. Tarski formulou a definição semântica rigorosa de verdade para linguagens formais, entregando a engrenagem matemática que décadas depois sustentaria a OWL inteira.

Pensa na teoria dos modelos com uma imagem bem pé no chão. Imagina uma planta baixa de engenharia com normas rígidas de segurança pra um hospital. Qualquer hospital físico erguido no mundo real que cumpra todas as regras daquela planta conta como um modelo válido do projeto.

Na lógica SROIQ com domínios concretos da OWL 2 DL, uma interpretação junta um conjunto não vazio de objetos possíveis com um mapa de correspondências. Esse mapa liga cada nome de indivíduo a um objeto, cada classe a um subconjunto e cada propriedade a pares ordenados. É essa peça que amarra as três caixas da base: a TBox das classes, a RBox das relações e a ABox das instâncias.

Uma interpretação só vira um modelo da ontologia se satisfizer todos os axiomas ao mesmo tempo, sem pular um detalhezinho sequer. Quando a gente escreve uma inclusão de classe, exige que um conjunto caiba inteiro dentro do outro. Quando escreve uma equivalência, exige identidade total entre os dois conjuntos. E uma conclusão só ganha o carimbo de consequência lógica quando permanece verdadeira em absolutamente todos os modelos admissíveis da base.

É essa disciplina implacável que permite aos raciocinadores formais rodarem seus quatro serviços dedutivos centrais: checar consistência, testar satisfatibilidade de classes, inferir subsunções e classificar instâncias. Na linha de frente dessas ferramentas brilham nomes de peso.

Tem o HermiT, desenvolvido em Oxford a partir de 2008 por Boris Motik, Rob Shearer e Ian Horrocks, que inovou com o cálculo de hipertableaux pra cortar ramificações desnecessárias em ontologias densas. Tem também o Pellet, o FaCT mais mais, criado em linguagem C mais mais em Manchester por Dmitry Tsarkov e Ian Horrocks, e o veloz ELK que a gente já viu voando sobre o SNOMED CT. Um baita time de engenharia, né? Faz sentido para você?

## A Grande Fenda de 1978

Só que antes de escrever o primeiro axioma clínico, existe uma fenda histórica gigante que pega quase toda equipe de surpresa quando migra de sistemas tradicionais pra Web Semântica. A pergunta que parte a computação ao meio é curta e direta: o que o sistema deve fazer quando um dado obrigatório simplesmente não apareceu?

Pra entender por que um banco de dados reage de um jeito e uma ontologia OWL reage do jeito oposto, a gente precisa voltar ao ano de 1978. Naquele ano saiu um volume histórico chamado Lógica e Bancos de Dados. Dentro da capa daquele mesmo livro, dois cientistas selaram o destino dos sistemas comerciais.

De um lado, o canadense Raymond Reiter, da Universidade de Toronto, pioneiro também em lógica de padrões e cálculo de situações em robótica, formalizou matematicamente a Hipótese do Mundo Fechado, a famosa CWA. Do outro lado, no mesmo volume, o britânico Keith Clark, do Imperial College de Londres, apresentou a semântica formal da Negação por Falha, a NAF, feita originalmente pra programação lógica em Prolog.

Quando você junta o mundo fechado de Reiter, a negação por falha de Clark e a Premissa de Nome Único, a UNA, a lei fica cristalina e seca. Se uma informação obrigatória não tá gravada na tabela agora, então ela não existe e o registro é barrado na hora. É essa herança direta de 1978 que comanda todos os bancos relacionais, os programas em Datalog e a linguagem de validação W3C SHACL, oficializada em julho de 2017.

A W3C OWL 2 caminha exatamente na margem oposta do rio. Como ela foi pensada pra web aberta, onde nenhum servidor isolado conhece tudo o que acontece no planeta, a OWL abraça a Hipótese do Mundo Aberto, a OWA, e dispensa a Premissa de Nome Único. Na OWL, faltar uma tripla jamais significa que aquele fato é falso. Isso garante a chamada monotonicidade lógica: qualquer informação nova descoberta amanhã amplia as suas deduções sem nunca precisar apagar uma verdade que já tinha sido provada ontem. E dois IRIs diferentes podem muito bem apontar pro mesmo objeto real até que alguém escreva explicitamente que eles são distintos.

Enquanto essas duas grandes escolas debatem o aberto e o fechado, uma terceira turma corre numa pista paralela: os bancos de grafos de propriedades rotulados, os LPGs, como o Neo4j consultado em Cypher. Eles entregam travessias locais muito rápidas sobre pares de chave e valor pendurados em nós e arestas, mas passam longe de axiomas formais padronizados pra restringir modelos ou disparar dedução automática.

E não se engane achando que expressividade matemática sai de graça. Liberar axiomas sem freio no dialeto OWL 2 Full empurra o servidor direto pra indecidibilidade. Manter toda a potência da OWL 2 DL cobra complexidade duplamente exponencial no pior caso.

Pra que hospitais de carne e osso aguentem o tranco sem derreter a sala de servidores, o W3C recortou três perfis em tempo polinomial, a classe PTIME. O OWL 2 EL, filho do EL mais mais, foca em gigantes taxonômicos clínicos com interseção e quantificação existencial. O OWL 2 QL, vindo do DL-Lite, reescreve consultas direto sobre bancos SQL legados, e o OWL 2 RL roda encadeamento direto em motores baseados em regras. Beleza?

## As Três Missões dos Axiomas

Agora vamos tirar os pés da teoria pura e voltar pro corredor agitado do nosso hospital oftalmológico. Imagina o que acontece no ambulatório de glaucoma, na farmácia e no centro cirúrgico se a camada semântica só listar rótulos bonitinhos como PacienteComHipertensaoOcular, OlhoDireito, OlhoEsquerdo e CirurgiaCatarata, sem nenhum axioma dizendo o que cada termo exige ou proíbe.

Um agente de inteligência artificial encarregado de selecionar pacientes pro protocolo cirúrgico olha pra um prontuário com tonometria marcando 24,0 milímetros de mercúrio e fica parado, sem conseguir deduzir que aquela pessoa entrou no grupo hipertensivo. Na mesma hora, um lote importado do centro cirúrgico amarra uma única trabeculectomia a dois olhos diferentes, ou a nenhum olho, ou joga dois códigos TUSS incompatíveis na mesma guia TISS. Os axiomas entram na jogada pra fechar exatamente essas três brechas: definir a semântica formal dos termos, impor disjunções entre categorias incompatíveis e controlar cardinalidades.

Vamos abrir a primeira missão, que é a definição semântica formal. Tudo aqui depende de nunca confundir condição necessária com condição necessária e suficiente. Quando você declara por subclasse na TBox alinhada ao SNOMED CT que toda facoemulsificação envolve necessariamente o sítio anatômico do cristalino, ligando a propriedade SNOMED 363704007 ao conceito 78076003, você cravou uma condição necessária. Toda facoemulsificação obrigatoriamente toca o cristalino. Só que a recíproca não vale: o computador não pode sair dizendo que qualquer mexida no cristalino virou facoemulsificação.

Já a equivalência de classes joga noutra liga, porque entrega condição necessária e suficiente ao mesmo tempo. Quando você declara PacienteComHipertensaoOcular como equivalente à interseção de Paciente com pelo menos um exame do tipo TonometriaPIOElevada, os dois conjuntos viram exatamente o mesmo espelho em todo modelo. A partir daquele segundo, toda vez que a Dona Maria aparecer com pressão de 24,0 milímetros de mercúrio, o raciocinador classifica o prontuário dela automaticamente no protocolo hipertensivo.

Mas espera aí, professor, quer dizer que com interseção e restrição existencial eu consigo escrever qualquer regra clínica complexa direto dentro de uma classe da OWL? Pois é, aí mora uma surpresa matemática que derruba muita gente boa. E quem explicou o motivo com clareza absoluta foi o cientista da computação israelense-americano Moshe Vardi, da Universidade Rice, vencedor do Prêmio Gödel no ano 2000.

Em 1997, Vardi publicou um ensaio famoso com uma pergunta instigante no título: Por Que a Lógica Modal É Tão Decidível? A resposta dele desvendou o segredo oculto que rege tanto as lógicas modais quanto as Lógicas de Descrição como ALC e SROIQ: a chamada propriedade de modelo em árvore.

Imagina uma árvore genealógica cujos galhos sobem se abrindo pro céu, mas jamais se dobram de volta pra se cruzar fechando um triângulo. Porque os modelos dessas lógicas sempre podem ser desenrolados em formato de árvore sem fechar ciclos arbitrários entre variáveis anônimas, eles continuam decidíveis. Só que o outro lado dessa moeda cobra um preço bem concreto no consultório.

Quando você escreve duas restrições existenciais lado a lado dentro da mesma expressão de classe, cada uma cria o seu próprio galho anônimo independente. Na prática clínica, o OWL puro não consegue exigir sozinho que a pressão intraocular elevada medida num ramo da regra e a lesão do nervo óptico flagrada noutro ramo pertençam exatamente ao mesmo olho do mesmo paciente! Um galho pode apontar pro olho direito e o outro pro olho esquerdo sem que a fórmula de classe perceba a troca.

Como é que a informática médica dribla esse muro sem perder a decidibilidade? Por dois caminhos consagrados. O primeiro são os grupos de relacionamento criados dentro do próprio SNOMED CT pra amarrar atributos que pertencem ao mesmo foco anatômico. O segundo são as regras externas conhecidas como regras DL-safe dentro da linguagem SWRL, a Linguagem de Regras da Web Semântica proposta em 2004.

Olha o sufoco que o pessoal enfrentou lá atrás: juntar SWRL sem freios com OWL DL jogava o sistema direto na indecidibilidade. Em 2005, Boris Motik, Ulrike Sattler e Rudi Studer salvaram o dia com o artigo Respondendo Consultas em OWL DL com Regras. A sacada das regras DL-safe foi brilhante e enxuta: restringir as variáveis das regras pra só se ligarem aos indivíduos explicitamente nomeados lá na ABox, nunca a fantasmas anônimos criados em galhos infinitos. Com essa rédea curta, a co-referência cruzada funciona direitinho e o raciocinador continua terminando a conta sem engasgar. Você está entendendo?

### Disjunções e Contagem Sob Regra Rígida

Fechada a definição dos termos, vamos pra segunda missão dos axiomas: declarar disjunções. Lembra daquela permissividade silenciosa da teoria dos conjuntos na OWL? Se você não proibir expressamente que duas classes se sobreponham, forçando a interseção delas a cair na classe vazia owl Nothing, o raciocinador acha super natural que um indivíduo more nas duas ao mesmo tempo. No catálogo OOPS de 2014, esquecer de declarar disjunções aparece como a armadilha importante número P10, um dos vícios mais comuns das ontologias publicadas na web.

No nosso hospital oftalmológico, essa higiene é inegociável. Você declara explicitamente que OlhoDireito é disjunto de OlhoEsquerdo e fecha todos os quatro ambulatórios especializados, glaucoma, retina, estrabismo e catarata, dentro de um axioma de classes mutuamente disjuntas, o AllDisjointClasses da OWL. Qualquer erro de tipagem que misture dois setores vira na hora uma contradição detectável.

E aqui volta aquele velho cabo de guerra de velocidade entre os perfis do W3C. O perfil OWL 2 EL joga fora a união, a negação geral, a quantificação universal e as propriedades inversas. É essa dieta rígida que deixa ele classificar os 350 mil conceitos do SNOMED CT em tempo polinomial, aceitando disjunção só na forma binária enxuta de interseção vazia. Já quem precisa de complementos e disjunções irrestritas em OWL 2 DL precisa acionar motores como HermiT, Pellet ou FaCT mais mais, assumindo o custo exponencial no pior caso.

Entra agora a terceira missão dos axiomas: as restrições de cardinalidade, que mandam na conta de quantas ligações cada indivíduo deve ou pode carregar numa propriedade. Partindo do núcleo ALC, as Lógicas de Descrição ganharam primeiro restrições numéricas genéricas, sendo a funcionalidade o caso famoso de no máximo um alvo qualquer. Depois, com a recomendação da OWL 2 em 2009, chegaram as restrições de cardinalidade qualificada.

Com a cardinalidade qualificada, você especifica a classe do alvo com precisão matemática. Você exige que cada procedimento ou exame oftalmológico tenha ao menos, no máximo ou exatamente uma ligação pela propriedade temLateralidade apontando pra classe LateralidadeOcular.

Só tem um detalhezinho que não pode escapar da sua cabeça: a barreira global de regularidade que Horrocks, Kutz e Sattler provaram em 2006, lembra dela? Nenhum papel não simples, seja propriedade transitiva ou saída de cadeia de propriedades, pode pisar dentro de um axioma de cardinalidade. Quebrou essa regra, a ontologia escorrega na hora pro território indecidível do OWL 2 Full. Tá claro para você?

## O Choque Frontal de Cardinalidade

É exatamente quando a equipe coloca no ar uma regra de contagem simples, exigindo exatamente um olho operado por cirurgia, que o abismo entre OWL e SHACL explode diante dos nossos olhos em câmera lenta. Vamos acompanhar dois cenários reais do centro cirúrgico pra você nunca mais confundir essas duas camadas.

Primeiro cenário: na correria pós-operatória, a equipe de enfermagem esquece de preencher na guia qual olho passou pela cirurgia. O registro desce pelo duto de dados com esse campo em branco. O que faz o validador SHACL, filho do mundo fechado de 1978? Ele dispara a sirene no mesmo milissegundo acusando violação de contagem mínima igual a um. Registro rejeitado na catraca!

Agora olha o que faz o raciocinador OWL diante da mesma guia sem olho anotado. Vivendo sob o mundo aberto, o raciocinador dá de ombros, toma um gole de café imaginário e diz tranquilo: "Mas capaz que o paciente fez cirurgia sem olho! O olho existe lá no centro cirúrgico, o pessoal só esqueceu de digitar ainda. Tudo 100 por cento consistente por aqui!". Zero erro, zero alerta.

Agora inverte o filme pro segundo cenário. Um bug de importação cola dois identificadores diferentes de olho na mesma cirurgia de trabeculectomia. O que faz o porteiro SHACL? Bloqueia a entrada no ato por violação de contagem máxima igual a um. Simples assim.

E o que faz o raciocinador OWL sem Premissa de Nome Único? Em vez de recusar o lote sujo, ele olha pra sua regra de máximo um olho e pros dois códigos diferentes pendurados na trabeculectomia. E aí solta uma conclusão de arrepiar: "Se só pode existir um olho nessa cirurgia e apareceram dois nomes, então esses dois nomes só podem ser o mesmo olho!". No silêncio total, ele funde os dois identificadores usando owl sameAs sem acender uma única luz vermelha.

Aí você me pergunta: tá, professor, então quando é que o raciocinador OWL finalmente grita que deu erro nesse caso? Somente quando você tiver gravado antes um axioma de diferença dizendo que aqueles dois identificadores são distintos! Aí sim nasce um trilema matemático sem saída: a cirurgia aceita no máximo um olho, vieram dois registros e tá proibido dizer que são iguais. Diante desse entrevero, o algoritmo de tableau para tudo e acusa inconsistência, provando na prática que SHACL vigia o dado que entra enquanto a OWL deduz o que decorre do dado que já entrou limpo. Percebe o padrão?

## Três Sentinelas da Produção Hospitalar

Vamos ver como um hospital de verdade amarra todas essas peças em produção sem deixar o sistema ir pro vinagre. Na camada de conhecimento, os axiomas da OWL 2 vivem serializados em arquivos Turtle dentro da TBox clínica alinhada ao SNOMED CT em OWL 2 EL, que o motor ELK classifica em poucos segundos. Os exames amarram códigos LOINC, como o código 56844-4 pra tonometria, e a farmácia amarra prescrições ao padrão RxNorm.

Pra trazer os dados das tabelas antigas do prontuário e das guias TISS e TUSS pra dentro dessa malha, o time escolhe entre duas estradas conhecidas. A primeira opção é virtualizar consultas em tempo real com mapeamentos R2RML sobre OWL 2 QL no Ontop, reescrevendo SPARQL em SQL na hora. A segunda opção é materializar tudo usando mapeamentos RML e RML-star pros arquivos JSON de equipamentos de OCT e mensagens XML do HL7 FHIR.

Bem na porta de entrada, aplicando o padrão de fechamento localizado sob mundo fechado, entram as formas do SHACL. Uma forma chamada ExameOCTShape mira a classe alvo ExameOCT e bota ordem na casa. Ela exige exatamente um código TUSS em formato texto XSD, com contagem mínima um e contagem máxima um. Além disso, restringe a lateralidade à lista fechada contendo olho direito, olho esquerdo ou ambos os olhos, a sigla AO, e usa propriedades disjuntas do SHACL pra barrar atributos incompatíveis antes mesmo que cheguem perto do raciocinador. Entendeu?

Pra segurar a bronca no dia a dia sem sustos, a engenharia hospitalar mantém três sentinelas ligadas vinte e quatro horas por dia.

Primeira sentinela: defesa contra a explosão lógica, aquele princípio escolástico chamado ex falso quodlibet. Se um desenvolvedor distraído publicar uma única contradição na TBox, a lógica clássica colapsa e qualquer absurdo vira dedutível. Por isso, checagens automáticas de consistência e o scanner de armadilhas OOPS rodam obrigatoriamente dentro da esteira de integração contínua antes que qualquer mudança suba pra produção.

Segunda sentinela: proteção das chaves funcionais contra fusões silenciosas por owl sameAs. Toda chave crítica passa por higienização rigorosa na origem e caminha escoltada por declarações explícitas de diferença entre indivíduos, bloqueando qualquer mistura indevida entre lateralidades ou pacientes.

Terceira sentinela: controle do peso computacional na fronteira entre SHACL e OWL. Como já vimos antes, Oudshoorn, Magdalena Ortiz e Mantas Šimkus provaram um limite bem sério nessa combinação. Rodar validação SHACL ao vivo misturada com inferência OWL empurra a complexidade combinada pra EXPTIME completa, mesmo em fragmentos tratáveis como o Horn-ALCHIQ. Só a complexidade sobre o volume de dados permanece em PTIME completa sobre modelos universais mínimos.

Pra não pagar essa conta salgada em tempo real, hospitais maduros separam o relógio em dois tempos. Primeiro rodam a materialização OWL em lote fora do horário de pico, salvando as inferências num Named Graph separado com trilha W3C PROV-O e metadados em RDF-star. Só depois acionam validadores SHACL determinísticos bem disseminados, como o pySHACL em Python sobre a biblioteca RDFLib, ou o Apache Jena no ecossistema Java.

E se a equipe trabalha sobre um OWL EL restrito, tem ainda um baita atalho elegante. Ela pode compilar os axiomas da TBox direto dentro das expressões de caminho das próprias formas SHACL usando a técnica ShacOWL. Assim o servidor aguenta o tirão bonito, sem engasgar no meio do expediente. Certo?

E tem uma última guarda sutil que salva a pele de quem escreve consultas SPARQL e regras SHACL-SPARQL em cima de prontuários incompletos. Na vida clínica real, muitos campos ficam vazios simplesmente porque aquele exame não foi pedido naquela consulta. Por isso, sempre que a equipe usa um bloco OPTIONAL numa consulta, ela amarra obrigatoriamente a guarda explícita da função BOUND.

Sabe por que essa coisinha pequena faz tanta diferença? Porque sem a guarda BOUND, uma variável que voltou vazia pode ser convertida silenciosamente num "falso" clínico. Quando você combina BOUND com metadados temporais de proveniência em PROV-O, garante que nenhum agente de IA plugado via servidor MCP confunda falta de registro no banco com negação médica comprovada. Não ter exame de glaucoma anotado hoje é completamente diferente de ter provado que o paciente não tem glaucoma!

Pronto, olha onde a gente chegou. Já construímos classes rigorosas, erguemos hierarquias que classificam centenas de milhares de termos em segundos, calibramos propriedades com álgebra afiada e trancamos as portas com axiomas capazes de interditar contradições. Tá claro para você até aqui? Só que vamos cair na real num detalhe fundamental: nenhuma enfermeira pinga colírio numa classe abstrata, e nenhum cirurgião entra no centro cirúrgico pra fazer incisão num axioma matemático. Falta descer ao quarto e último alicerce da ontologia, o chão concreto onde a assistência médica finalmente acontece: os indivíduos.

## Onde a Abstração Encosta no Chão

Olha só que verdade simples de enxergar quando você entra no corredor de um hospital oftalmológico. Nenhuma enfermeira pinga uma gota de colírio numa classe abstrata. Nenhum cirurgião pega o bisturi pra fazer incisão numa árvore taxonômica. Quando o prontuário dispara uma prescrição antiglaucomatosa ou reserva a sala pra uma facoemulsificação com lente intraocular, tudo o que a gente construiu até aqui precisa encostar no chão firme do mundo físico.

É exatamente esse chão concreto que recebe o nome de indivíduos, que muita gente também chama de instâncias ou particulares. Eles são os objetos específicos, concretos ou abstratos, que realmente existem no domínio e dão carne às classes da ontologia.

Bota rosto e nome nisso comigo pra ficar cristalino. A paciente Maria Silva, sentada na sala de espera com a carteirinha do convênio na mão, é um indivíduo concreto que instancia a classe de pacientes. O olho esquerdo dela, anatomicamente separado do olho direito, é um indivíduo particular próprio.

Já a medição de pressão intraocular marcando 24,0 milímetros de mercúrio feita às duas e meia da tarde no consultório quatro é um evento clínico único, irrepetível na história inteira do universo. O mesmo vale pro frasco específico de maleato de timolol a 0,5 por cento entregue pela farmácia com lote e validade. Junto com a guia administrativa amarrada ao código TUSS no padrão TISS, essas instâncias singulares materializam o atendimento e a cobrança no dia a dia.

Na mecânica das Lógicas de Descrição que sustenta a recomendação W3C OWL 2, todos esses indivíduos moram na terceira gaveta da base de conhecimento. Essa gaveta é a chamada ABox, a caixa de asserções extensionais que caminha lado a lado com a TBox das classes e a RBox das propriedades. E sabe o que é bonito na ABox? Ela é super enxuta e fala apenas duas frases fundamentais.

A primeira frase é a asserção de conceito, escrita em RDF pelo predicado de tipagem: ela pega um indivíduo nomeado e inscreve esse sujeito dentro de uma classe, dizendo que Maria Silva pertence à classe Paciente. A segunda frase é a asserção de papel: ela liga dois indivíduos nomeados por uma relação binária direcionada, conectando a Maria Silva ao seu exame de tonometria.

Pela teoria dos modelos, a função de interpretação pega cada nome de indivíduo e aponta pra exatamente um elemento real dentro do domínio do discurso. A asserção de conceito vale como verdadeira quando aquele elemento cai dentro do cercado da classe. A asserção de papel vale quando o par ordenado cai dentro da relação binária correspondente.

Aí você me pergunta: tá, professor, então os indivíduos ficam trancados pra sempre lá na ABox e nunca podem aparecer nas definições de classe da TBox? Boa pergunta! Na lógica SROIQ com domínios concretos da OWL 2 DL, existe uma ponte bem esperta chamada nominais, usando os construtores oneOf e hasValue da OWL. Com eles, você puxa indivíduos selecionados pra dentro de uma definição de classe, fechando conjuntos unitários ou enumerações finitas como todos os exames apontando estritamente pro indivíduo nominal olho direito. Faz sentido para você?

### A Mordida Dupla Sem Nome Único

Só que é justamente aqui, no piso térreo das instâncias, que a ausência da Premissa de Nome Único junto com a Hipótese do Mundo Aberto volta a morder com toda a força. Quem trabalha com banco de dados relacional tá acostumado com uma paz maravilhosa: se duas linhas têm chaves primárias diferentes, elas representam duas entidades separadas e pronto, acabou.

Na OWL 2, o mundo funciona ao contrário. Dois identificadores IRIs completamente distintos podem estar apontando exatamente pro mesmo indivíduo real no domínio até o dia em que alguém escreva um axioma de diferença, usando differentFrom ou AllDifferent da OWL, pra separar os dois na marra.

Agora cruza essa regra com uma propriedade funcional exigindo que cada exame avalie no máximo uma estrutura anatômica. Imagina um bug bobo de integração que amarra o mesmo exame de OCT ou a mesma cirurgia tanto ao IRI do olho direito quanto ao IRI do olho esquerdo da paciente Maria Silva. O raciocinador OWL não grita, não para a carga e não joga erro nenhum. Ele olha pra propriedade funcional e deduz silenciosamente owl sameAs entre os dois olhos, fundindo o olho direito e o esquerdo numa entidade absurda!

E o estrago fica ainda mais feio quando acontece entre pessoas. Se duas pacientes homônimas chamadas Maria Silva cruzarem por acidente numa chave funcional mal higienizada, o raciocinador costura os dois prontuários numa pessoa híbrida que não existe em lugar nenhum. Somente uma declaração prévia de diferença entre os dois IRIs cria aquele trilema matemático insolúvel que obriga o algoritmo de tableau a bater no muro, acusar contradição e interromper a inferência corrompida antes que ela se espalhe pelo hospital.

O peso bruto da ABox também dita qual perfil lógico o hospital consegue aguentar sem explodir a conta de servidor. No dialeto OWL 2 Full, um mesmo IRI pode bancar classe e indivíduo livremente, mas você perde a decidibilidade e fica sem garantia de resposta. Na OWL 2 DL, a decidibilidade tá salva, só que a conta pode escalar pra complexidade exponencial quando a ABox acumula milhões de atendimentos. É exatamente por essa conta prática de sobrevivência que o SNOMED CT roda no perfil polinomial OWL 2 EL, enquanto o acesso analítico a montanhas de prontuários hospitalares corre no perfil OWL 2 QL.

E tem ainda uma fronteira expressiva bem recente que vale a pena conhecer. Entre 2023 e 2024, o pesquisador Lars Vogt e seus colegas publicaram a proposta do Semantic Units Framework. O grupo atua dentro da infraestrutura alemã de dados científicos NFDI e do centro de informação TIB Leibniz em Hannover. O que eles apontaram com o dedo? Que na OWL clássica existe um pontinho cego bem chato quando a gente precisa fazer afirmações existenciais sobre uma instância ainda sem nome.

Imagina o médico anotando que o paciente apresenta um foco indeterminado de neovascularização na retina, sem nenhum código próprio pra aquele foco ainda. Na OWL tradicional, essa afirmação acaba confinada dentro de nós anônimos e expressões existenciais de classe. Por causa disso, ela perde o direito de existir como recurso endereçável e versionável de primeira classe no grafo. A proposta das unidades semânticas busca superar esse limite segmentando o grafo em blocos autocontidos com identificador URI próprio. Interessante ver onde a pesquisa tá empurrando a fronteira, né?

## O Pesadelo dos Nós Anônimos

Vamos agora abrir um arquivo Turtle real gerado pelo hospital oftalmológico no padrão W3C RDF 1.1, cuja recomendação oficial saiu em 25 de fevereiro de 2014. Quando a gente olha pras triplas de uma consulta comum da Maria Silva no ambulatório de glaucoma, enxerga uma constelação inteira conectada aos grandes padrões globais da saúde.

O recurso da paciente recebe o identificador 98421-0, tipado como indivíduo nomeado da OWL e paciente do HL7 FHIR. Ele se liga à observação de pressão intraocular, amarrando o código LOINC 56844-4 e a lateralidade olho direito. Dentro dessa observação mora uma subestrutura de quantidade que junta o decimal 24,0 pelo vocabulário QUDT à unidade milímetros de mercúrio do sistema UCUM. Essa mesma consulta conecta ainda o diagnóstico SNOMED CT 77075001, a prescrição RxNorm 197696 pro maleato de timolol e a guia TISS amarrada ao código TUSS.

Dá uma paradinha rápida de dez segundos nesse vocabulário QUDT que acabou de cruzar a frase, porque a história dele é daquelas que grudam na cabeça. A sigla significa Quantidades, Unidades, Dimensões e Tipos de Dados, e ele não nasceu de capricho teórico de sala de aula não. O QUDT foi impulsionado por projetos financiados pela NASA na década de 2000, especialmente no programa Constellation, logo depois de um vexame histórico que custou centenas de milhões de dólares.

Em 1999, a sonda Mars Climate Orbiter se desintegrou na atmosfera de Marte por um descuido que parece piada triste. Uma equipe de engenharia entregou cálculos de empuxo em libras-força e a outra equipe leu aqueles mesmos números como se fossem newtons! Pensa no tamanho do prejuízo espacial por causa de um rótulo de unidade jogado de lado. Foi pra impedir que confusões desse naipe derrubassem foguetes e protocolos médicos que o QUDT padronizou classes e predicados ligando decimais a unidades físicas verificáveis como as do UCUM. Uma baita lição de humildade pra qualquer engenheiro, certo?

Só que agora chega bem pertinho daquela subestrutura de quantidade vinda do HL7 FHIR, que na sintaxe Turtle aparece escrita dentro de colchetes sem nome nenhum. Ali dentro mora um bicho traiçoeiro da engenharia semântica: o nó anônimo, o famoso blank node.

Em 2011, na conferência ISWC, quatro pesquisadores publicaram um estudo demolidor chamado Sobre Nós Anônimos. Eram Alejandro Mallea, Marcelo Arenas, Aidan Hogan e Axel Polleres. Três anos depois, em 2014, eles expandiram essa pesquisa no periódico Journal of Web Semantics com o título bem-humorado Tudo o Que Você Sempre Quis Saber Sobre Nós Anônimos. Esse time trabalhava conectado entre a Pontifícia Universidade Católica do Chile, a Universidade do Chile, o Instituto DERI em Galway na Irlanda e a Universidade de Economia de Viena na Áustria.

Eles auditaram bilhões de triplas reais da web, como o grande conjunto de dados BTC-2012, e mediram o abismo entre a teoria bonitinha dos livros e o chão de fábrica. Oficialmente, na lógica de primeira ordem, um nó anônimo é uma variável existencial pura sem nome: ele diz apenas "existe alguma coisa aqui cujo valor é 24,0". O problema matemático? Comparar dois grafos cheios de nós anônimos pra saber se dizem exatamente a mesma coisa ou se escondem redundâncias atinge complexidade NP-completa e coNP-completa no pior caso!

Pra ser justo com os dados que eles encontraram, na prática a maior parte dos blocos conexos de nós anônimos espalhados pela web acaba formando pequenas árvores rasas que dá pra domar com disciplina. Mesmo assim, dentro do hospital oftalmológico o sintoma prático dói quase todo dia. Sabe por quê? Porque um nó anônimo só vale dentro daquele único arquivo ou grafo RDF específico; ele não carrega identidade persistente de um dia pro outro.

Imagina o time de auditoria rodando um comparador de versões entre a cópia do prontuário de ontem e a cópia de hoje pra rastrear o que mudou na pressão ocular da Dona Maria. Quando o comparador esbarra nos nós anônimos, ele fica atucanado sem conseguir casar qual fantasma sem nome de ontem corresponde à mesma leitura de hoje! Aí você me diz: tá, professor, mas se eu não posso usar nó anônimo solto, como é que o sistema dá nome estável pra uma medição de quantidade sem virar bagunça?

A engenharia resolve esse nó cego sem fazer puxadinho usando dois caminhos testados em batalha. O primeiro foi consagrado no próprio padrão RDF 1.1 em 2014 e se chama skolemização. Esse nome homenageia o matemático norueguês Thoralf Skolem, que viveu de 1887 a 1963. Lá em 1920, Skolem mostrou como eliminar quantificadores existenciais na lógica de primeira ordem trocando fantasmas anônimos por constantes estáveis.

Na prática do RDF 1.1, a skolemização substitui cada nó anônimo por um identificador determinístico e persistente, o chamado IRI de Skolem. O padrão até reservou um prefixo de caminho especial pra esses endereços. Assim qualquer software consegue bater o olho e diferenciar na hora um identificador sintético estável de um IRI oficial de negócio.

O segundo caminho é enriquecer a estrutura com propriedades funcionais inversas que ancorem a identidade do nó entre versões diferentes. Essa estratégia pioneira nasceu em 2006 com Max Völkel e Tudor Groza no sistema de versionamento ontológico SemVersion, criado no Instituto AIFB da Universidade de Karlsruhe, na Alemanha. Inspirados em ferramentas clássicas de código como CVS e Subversion, eles provaram que comparar revisões de um grafo RDF só funciona de verdade quando cada nó anônimo ganha uma âncora firme de identidade. Você está entendendo como a identidade estável muda tudo no versionamento?

### A Explosão Quadrática das Duplicatas

Antes de fechar a conta dos gargalos de instância, tem um segundo multiplicador escondido que adora derrubar servidor na madrugada: a reconciliação de prontuários duplicados. Imagina que o hospital recebe cadastros repetidos da mesma paciente vindos do PEP, o prontuário eletrônico, e do módulo de faturamento TISS, e resolve costurar tudo usando owl sameAs.

Parece inocente, né? Só que lembra dos três poderes algébricos que o owl sameAs carrega nas costas: ele é reflexivo, simétrico e transitivo ao mesmo tempo. Se o seu triplestore tentar materializar explicitamente no disco todas as ligações deduzidas a partir desse fechamento, o número de triplas cresce ao quadrado da quantidade de duplicatas!

Faz a conta rápida comigo pra sentir o tranco. Um grupinho minúsculo de cem registros equivalentes vira 10.000 ligações de identidade na memória. Um lote de mil registros duplicados explode instantaneamente pra 1 milhão de triplas repetidas sem acrescentar um único fato médico novo!

Por isso, equipes experientes fogem dessa materialização quadrática igual o diabo foge da cruz. Em produção, a saída limpa é deixar as equivalências sem materializar tudo e resolver a travessia na hora da consulta usando caminhos de propriedade no SPARQL 1.1.

Na prática, a consulta percorre o predicado owl sameAs tanto na direção direta quanto na direção inversa em caminhos de um ou mais saltos. Pra manter o resultado limpo e rápido, ela vai sempre cercada por duas cláusulas FILTER essenciais. A primeira elimina auto-laços garantindo que sujeito e alvo sejam diferentes; a segunda descarta nós anônimos exigindo IRIs válidos nas duas pontas. Simples, rápido e sem estourar a memória RAM. Tá claro para você?

## Triplestores Contra o Padrão ISO GQL

Agora que a gente desceu até o átomo final da ontologia, o volume e a complexidade dessas instâncias colocam o engenheiro de dados na frente de dois grandes trade-offs. E não tem conversa mole: é a resposta a essas duas encruzilhadas que decide se o grafo clínico do hospital sobrevive cinco anos em produção ou morre afogado no primeiro semestre.

O primeiro grande confronto bota frente a frente os triplestores RDF e OWL contra os bancos de grafos de propriedades rotulados, os famosos LPGs. Estamos falando de bancos como o Neo4j consultado em Cypher, ou então consultado pelo novíssimo padrão internacional ISO e IEC 39075, o GQL, sigla pra Linguagem de Consulta a Grafos. Vale abrir um parêntese rápido pra situar o peso histórico desse padrão.

O GQL foi publicado em abril de 2024, mais de três décadas depois da padronização inicial do SQL lá em 1986 e 1987. É simplesmente a primeira linguagem padrão de consulta a bancos de dados ratificada pela ISO desde o nascimento do SQL! O padrão unificou contribuições de peso vindas da Neo4j, da Oracle com seu PGQL, da TigerGraph e da AWS. Com isso, a indústria consolidou de vez uma convivência em dois trilhos: o ecossistema ISO GQL pros bancos LPG e o ecossistema W3C de SPARQL, RDF e OWL.

Aí você me pergunta: tá, professor, então eu posso só jogar meus dados RDF pro Neo4j com um plugin e aproveitar o melhor dos dois mundos, né? Calma lá! Olha o entrevero que acontece na hora de atravessar a ponte entre esses dois mundos. Quando o hospital exporta instâncias clínicas RDF pro Neo4j usando a estratégia PGT, que vem ligada por padrão no conector Neosemantics, existe uma opção inocente chamada typesToLabels. Ligou essa chavinha, as declarações formais de tipo viram etiquetas locais soltas no nó, completamente cortadas da TBox e sem herança axiomática nenhuma.

E piora ainda mais quando entra rastreabilidade fina. Imagina que o hospital anotou em RDF-star, do padrão RDF 1.2, que a leitura de 24,0 milímetros de mercúrio saiu exatamente do aparelho tonometro 04, usando o predicado wasAttributedTo do PROV-O. A estratégia PGT quebra na hora, porque bancos LPG proíbem pendurar propriedades em cima de outras propriedades internas de um nó! Pra preservar essa trilha de proveniência, você é obrigado a migrar pra estratégia RPT, preservadora de topologia, onde cada literal vira um nó independente conectado por uma aresta.

A mesma disciplina vale pros eventos cirúrgicos com cinco participantes acontecendo ao mesmo tempo: cirurgião, paciente, lateralidade, modelo da lente intraocular e lote rastreável da Agência Nacional de Vigilância Sanitária, a Anvisa. Em vez de cair na verbosidade quádrupla da reificação clássica do Statement no RDF, o time escolhe entre criar uma instância de classe-evento intermediária no padrão de qualificação do PROV-O ou usar triplas citadas em RDF-star. Beleza?

O segundo grande trade-off nasce do peso bruto dos anos de prontuário empilhados no servidor. Quando o hospital acumula centenas de milhões de aferições de PIO, imagens de OCT, prescrições e guias TISS, surgem duas estradas opostas.

Na primeira estrada, você materializa tudo dentro de um triplestore usando mapeamentos declarativos em RML, com fontes lógicas e iteradores mastigando fluxos heterogêneos de JSON FHIR e XML TISS. É como montar um almoxarifado espelho ao lado da sala de análise: você ganha consultas multi-salto rápidas sem sobrecarregar o banco transacional do pronto-socorro. O preço aparece em terabytes extras de disco e na peleia eterna de manter as cópias sincronizadas sem defasagem.

Na segunda estrada, você escolhe a virtualização por Acesso a Dados Baseado em Ontologia, o OBDA, rodando em motores como o Ontop sobre mapeamentos W3C R2RML com mapas de triplas e templates. Aqui o hospital não copia nada pro lado. O Ontop funciona como um tradutor instantâneo: ele pega cada consulta SPARQL e converte em SQL na hora, direto sobre o banco relacional original, sem duplicar centenas de milhões de linhas sensíveis em disco. Em troca, cada consulta paga a conta das junções SQL acontecendo ao vivo, que podem pesar quando o atendimento tá no pico da manhã. Entendeu essa balança entre disco e latência?

Pra fechar essa cadeia inteira com segurança clínica de verdade, entra pela última vez o nosso guarda-costas favorito: o padrão de fechamento localizado em W3C SHACL, de 2017, sob Hipótese do Mundo Fechado. Antes que qualquer instância chegue na materialização OWL ou na camada analítica, formas mirando a classe alvo Observation do FHIR aplicam contagem mínima um, contagem máxima um e exigem lateralidade trancada estritamente em olho direito ou olho esquerdo.

Assim você impede que instâncias mutiladas atravessem a catraca e disparem fusões espúrias sob mundo aberto. E a melhor notícia dessa história toda é que rigor formal e escala hospitalar finalmente cabem juntos no mesmo servidor. Como provaram Oudshoorn, Ortiz e Šimkus em 2026, reescrever essas validações sobre ontologias nos fragmentos Horn-ALCHIQ ou OWL EL restrito preserva a complexidade de dados em tempo polinomial, a classe PTIME completa. Segregadas em Named Graphs limpos com linhagem PROV-O, essas instâncias validadas enfim alimentam agentes de GraphRAG e servidores MCP com determinismo limpo e zero alucinação categorial. Faz sentido pra você como tudo se fecha num círculo completo?

## Quando a Tabela Simples Não Basta

Agora vamos parar um segundo, respirar fundo e ter uma conversa bem sincera de pessoa pra pessoa. Quem olha de fora pra essa sopa inteira de siglas que passou pela nossa jornada costuma levar um susto legítimo. Deixa eu respirar junto com você: OWL, RDFS, SROIQ, SHACL, PROV-O, R2RML, RDF-star, SKOS, BFO, GQL. Dá até vontade de suspirar fundo e dizer: "Bah, professor, uma boa tabela SQL com meia dúzia de índices não resolvia tudo isso muito mais depressa?".

E quer saber a verdade nua e crua? Em sistemas pequenos, fechados, mantidos por uma única equipe que nunca vai precisar cruzar dados com outros hospitais nem sustentar dedução automática, aquela boa tabela SQL realmente entrega o recado com muito menos atrito! Ninguém precisa levantar uma catedral ontológica pra controlar o cadastro de uma clínica de três consultórios que trabalha isolada.

A virada de chave aparece numa manhã completamente comum. É o dia em que o hospital cresce, conecta o prontuário eletrônico à farmácia e liga a farmácia ao faturamento TISS e TUSS. E naquele mesmo trimestre, a diretoria coloca um agente de inteligência artificial pra cruzar laudos de glaucoma dos últimos dez anos.

É exatamente nessa manhã que volta pra cima da mesa aquele frasco de maleato de timolol lá do começo da nossa conversa. Lembra dele? Agora junta na cabeça os quatro alicerces que a gente destrinchou passo a passo até aqui.

Primeiro, classes limpas e uma taxonomia disciplinada que separam conceito de rótulo e nunca misturam parte anatômica com categoria clínica. Segundo, propriedades tipadas e arestas com limites algébricos claros, evitando tanto a armadilha P19 de domínio quanto a explosão de reificações mal feitas. Terceiro, axiomas formais acompanhados pelo fechamento localizado do SHACL, interditando absurdos antes que virem contaminação silenciosa. E quarto, instâncias com identidade estável no chão do hospital, protegidas contra nós anônimos efêmeros e fusões invisíveis.

Sem esses quatro pilares de pé, o sistema continua rodando direitinho, emitindo relatórios bonitos, imprimindo guias e cobrando convênios sem piscar. Mas, no silêncio absoluto do banco de dados, ele mistura uma lei geral da oftalmologia com o olho errado do paciente certo.

No fim das contas, a engenharia de conhecimento se resume a uma disciplina incômoda e inegociável. Separar com rigor matemático o que existe no mundo físico dos rótulos que a gente digita na pressa é a única defesa real. É a fronteira exata entre uma automação em que dá pra confiar e o erro repetido em escala industrial. Agora você carrega no bolso o mapa completo dos quatro componentes que dão vida a uma ontologia de verdade.
