Source: ITBench: Evaluating AI Agents across Diverse Real-World IT Automation Tasks - Jha et al., 2025
URL: https://raw.githubusercontent.com/mlresearch/v267/main/assets/jha25a/jha25a.pdf
ITBench: Evaluating AI Agents across Diverse Real-World IT Automation Tasks
Saurabh Jha * 1 Rohan Arora * 1 Yuji Watanabe * 1 Takumi Yanagawa 1 Yinfang Chen 2 Jackson Clark 2 Bhavya Bhavya 1 Mudit Verma 1 Harshit Kumar 1 Hirokuni Kitahara 1 Noah Zheutlin 1 Saki Takano 1 Divya Pathak 1 Felix George 1 Xinbo Wu 2 Bekir O Turkkan 1 Gerard Vanloo 1 Michael Nidd 1 Ting Dai 1 Oishik Chatterjee 1 Pranjal Gupta 1 Suranjana Samanta 1 Pooja Aggarwal 1 Rong Lee 1 Jae-wook Ahn 1 Debanjana Kar 1 Amit Paradkar 1 Yu Deng 1 Pratibha Moogi 1 Prateeti Mohapatra 1 Naoki Abe 1 Chandrasekhar Narayanaswami 1 Tianyin Xu 2 Lav R. Varshney 2 Ruchi Mahindru 1 Anca Sailer 1 Laura Shwartz 1 Daby Sow 1 Nicholas C. M. Fuller 1 Ruchir Puri 1
```
                     Abstract                                  1. Introduction
                                                               Modern IT systems are driving many facets of our economy.
                                                               They have grown significantly in complexity with the adop-
  Realizing the vision of using AI agents to au-               tion of cloud computing and agile development practices
  tomate critical IT tasks depends on the ability to           (Harvard Business Review Research Report, 2022; Trask,
  measure and understand effectiveness of proposed             2025). Effective management of these systems is becom-
  solutions. We introduce ITBench, a framework                 ing extremely challenging as corporations struggle to keep
  that offers a systematic methodology for bench-              up with this growing complexity. Various IT personas—
  marking AI agents to address real-world IT au-               ranging from Chief Information Officers to Site Reliability
  tomation tasks. Our initial release targets three            Engineers and Security and Compliance officers—and IT
  key areas: Site Reliability Engineering (SRE),               engineers in general are struggling to ensure resiliency, reli-
  Compliance and Security Operations (CISO), and               ability, security, and cost effective operations of IT Systems.
  Financial Operations (FinOps). The design en-
  ables AI researchers to understand the challenges            The recent CrowdStrike outage highlighted these challenges
  and opportunities of AI agents for IT automation             as it brought down our society’s most critical systems—
  with push-button workflows and interpretable met-            from hospital services to air travel—and was estimated to
  rics. ITBench includes an initial set of 102 real-           cost US Fortune 500 companies a staggering $5.4 billion
  world scenarios, which can be easily extended by             (Kerner, 2024). This incident underlined the critical need
  community contributions. Our results show that               for intelligent IT incident resolution, with compliance and
  agents powered by state-of-the-art models resolve            risk management capabilities, a topic also addressed in the
  only 11.4% of SRE scenarios, 25.2% of CISO sce-              Digital Operational Resiliency Act (DORA) in Europe (Par-
  narios, and 25.8% of FinOps scenarios (excluding             liament and the Council of the European Union, 2024).
  anomaly detection). For FinOps-specific anomaly              The rising popularity of AI agents and their projected ability
  detection (AD) scenarios, AI agents achieve an               to handle intricate tasks have increased the demand for AI
  F1 score of 0.35. We expect ITBench to be a key              agents managing IT systems (John, 2024; Miguel Carreon,
  enabler of AI-driven IT automation that is correct,          2024; Pujar et al., 2023). Given the complexity of IT tasks,
  safe, and fast. ITBench, along with a leaderboard            a major hurdle for this research is establishing systematic
  and sample agent implementations, is available at            methods to assess the effectiveness of AI agents prior to
  https://github.com/ibm/itbench.                              their production deployment (Bogin et al., 2024; Kapoor
                                                               et al., 2024). Consequently, there is an urgency to develop
                                                               methods for evaluation of AI agents based on real IT tasks
```
```
               1                                           and their corresponding environments.
```
Equal contribution    IBM 2 University of Illinois at Urbana-Champaign.     Correspondence to:   Saurabh Jha             This paper addresses this critical need and presents ITBench, Saurabh.Jha@ibm.com. a first-of-its-kind framework that is both comprehensive and Proceedings of the 42 nd International Conference on Machine       visionary for benchmarking real-life IT automation tasks. Learning, Vancouver, Canada. PMLR 267, 2025. Copyright 2025        The goal of ITBench is to measure the performance of AI by the author(s).
```
                                                           1
```
                                                            ITBench
```
              SRE                                      CISO                                            FinOps
      Ensures app resilience                      Manage threats and                                Manage IT spend
        and performance                            assess policies

 Resolve “High error rate on service        Assess compliance posture for “new               Resolve “IT spend exceeded the
 order-management.”                         control rule detected for RHEL 9.”               budget.”
 Backup directory ‘foo’ to data lake.       Assess and report critical risks across          Report return on investment per
                                            the failing controls.                            application.
```
Figure 1: Sample personas and IT tasks. Bell icon represents event-triggered tasks. Information icon represents other tasks such as data analysis, preventive maintenance tasks, or continuous optimization.
agents across a wide variety of complex and real-life IT             tive problems, including incidents diagnosis and resolution, tasks across personas, including Site Reliability Engineering        compliance assessments in regulated environments for new (SRE), focusing on availability and resiliency; Compliance           controls, and cost management events. In the future, we and Security Operations (CISO), ensuring compliance and              plan to expand on benchmark evaluation capabilities and security of IT implementations; and Financial Operations             include new benchmarks for additional IT processes. Cur- (FinOps), enforcing cost efficiencies and optimizing return          rently, ITBench comprises an initial set of 102 scenarios on investment, among others (as shown in Figure 1).                  spanning across SRE (42), CISO (50), and FinOps (10), with respective successful scenario handling rates of 13.8%, ITBench aims to advance innovation and establish new stan- 25.2%, and 25.8% (refer to Section 4). dards in the field. Our contributions can be summarized along the following three axes:                                      We believe that, similar to the highly influential SWEBench (Jimenez et al., 2024), our new ITBench framework—which • Reflecting the real world: ITBench addresses the IT encapsulates and measures the ability of AI agents to auto- automation requirements that are relevant and prevalent mate complex, real-world IT tasks—will spur a comparable in production settings. SRE scenarios are based on real- acceleration in the performance of real-world IT AI agents. world incidents observed in our own SaaS products. CISO scenarios are based on CIS benchmark (for Internet Secu- rity, CIS). FinOps scenarios are identified by the FinOps          2. Related Work Foundation (Foundation, 2025a) through key business ITBench targets a comprehensive set of tasks for a wide outcomes. range of personas within IT automation. The initial release • Being open and extensible with comprehensive IT cov- of ITBench focuses on evaluating scenarios within IT Op- erage: We view ITBench as a central hub for benchmark- erations (ITOps). Figure 1 illustrates currently targeted ing AI-driven solutions across diverse IT automation use personas and exemplar tasks that they are routinely facing. cases. To support this, we provide IT benchmark suites There is clearly rising interest in developing benchmarks to and a framework for vertical expansion (i.e., adding more evaluate AI and ML techniques in ITOps with specific focus scenarios) and horizontal expansion (i.e., adding more per- on SRE, CISO, and FinOps. sonas), ensuring extensive coverage of IT tasks. ITBench is an open-source framework built with open-source tech-           TrainTicket (Zhou et al., 2018) provides 22 scenarios col- nologies, while allowing organizations with proprietary            lected through an industrial survey of real-world incidents, technologies to use it for developing and benchmarking             using hardcoded faults in the TrainTicket application to fo- their solutions.                                                   cus on fault localization. AIOpsLab (Chen et al., 2024a) • Enabling automated evaluation with partial scoring:                provides 10 SRE-focused scenarios (referred to as "prob- ITBench is designed to provide constructive feedback to            lems") utilizing a real environment (system) integration that drive improvements in the design of agentic solutions              allows interactive access to text, time series, and tabular data. for IT problems. It includes a comprehensive evaluation            InsightBench (Sahu et al., 2024) provides 100 scenarios to framework and leaderboard that provide feedback to users           analyze ticket data using static tabular data and synthetic at various stages of their agents’ reasoning process.              scenarios. TSB-AD (Liu and Paparrizos, 2024a) focuses on
 anomaly detection with 40 synthetic scenarios. ITBench provides push-button deployment and tooling for setting up environment, runtime agent, guardrail engine, as          CIS-Benchmark (CIS, 2024) provides best practices for se- well as authorization and authentication. It allows develop-         curing IT infrastructure. Despite the name of “benchmark,” ers and researchers to build novel solutions for managing            it offers only recommendation policies; it provides no exper- complex IT systems. Currently, ITBench addresses reac-               imental platform. Recently, Cloud Native Compute Foun-
```
                                                             2
```
                                                              ITBench
```
                                   Table 1: Comparison of ITBench with related benchmarks

                                                                                 Automated
Benchmark         # of Scenarios    Personas and Tasks              Resolvable                    Environment        Leaderboard
                                                                                 Evaluation
                                    SRE: Incident Resolution,
ITBench (ours)         102          CISO: Compliance Assessment,        ✓        ✓                Real Env.          ✓ (verified)
                                    FinOps: Cost Management
TrainTicket             22          SRE: Incident Diagnosis             ✗        ✗                Real Env.          ✗
AIOpsLab                10          SRE: Incident Resolution            ✓        ✗                Real Env.          ✓ (unverified)
InsightBench           100          Ticket Data Analysis                ✗        ✗                Synthetic          ✗
TSB-AD                  40          Anomaly Detection                   ✗        ✓                Synthetic          ✗
CIS                   1000+         Compliance/Security Focal           ✓        ✗                n/a (info. only)   ✗
```
1 Note: We are not aware of related benchmarks in the FinOps domain that go beyond scorecards.
dation (CNCF) Sandbox project (OSCAL-compass, 2024)                     vant for the CISO persona involves assessing the compliance released an SDK to support the translation of the CIS human             posture for a “new control rule detected for RHEL 9.” A readable formats into OSCAL (OSCAL, 2024). OSCAL                        fundamental challenge is to emulate such problems in a man- was developed by the National Institute of Standards and                ageable testbed environment. A scenario environment is an Technology for programmatic usage in compliance automa-                 operational testbed in which a specific problem(s) occurs. tion. ITBench CISO automation leverages this technology A scenario p generally corresponds to a problem to be solved to assess policy requirements. in ITBench. We formalize p as a tuple < M, E, T, D >, FinOps Foundation (Foundation, 2025a) provides bench-                   where the variables are as follows: marks that compare cloud financial performance across or- Scenario Specification. M represents metadata and deploy- ganizations and departments, focusing on KPIs such as re- ment descriptors, for each scenario, which is stored in the source utilization efficiency, contract coverage, and cost Scenario Specs database in ITBench (see Figure 2). Exem- apportionment. These benchmarks help assess cloud effi- plar metadata elements per scenario include scenario_name, ciency by evaluating internal and external metrics, fostering scenario_description, scenario_domain, scenario_class, structured, collaborative approaches to cloud optimization. scenario_complexity, and scenario_groundtruth (see Ta- While existing benchmarks are valuable resources for spe-               ble 2), which are defined below: cific tasks and use cases, and highlight the critical need • scenario_name is name given to a scenario. For example, for systematic benchmarking, they are limited in reflecting a scenario in ITBench has the name "Recommendation real-world IT problems, covering broad IT landscape, and Service Cache." automating evaluation. These limitations are addressed in • scenario_description describes the scenario. An exam- ITBench, as shown in Table 1. ple of a description of the scenario is "Recommendation Service in Astronomy Shop has a cache failure." 3. ITBench                                                              • scenario_domain represents different personas within IT automation—namely "SRE," "CISO," and "FinOps." ITBench is a systematic benchmarking framework and run- • scenario_class is used to group similar scenarios, such time environment designed to evaluate AI agents tasked as “Kyverno-opa,” “Kyverno-update’,’ “CacheFailure,” with automating IT operations, incorporating a robust archi- “HighCPU,” and “CorruptImage.” tecture (see Figure 2) comprising the AI Agent, Scenario • scenario_complexity captures the difficulty of a problem Specification and Environment, Evaluator, and Leaderboard and is defined using domain knowledge. Figure 4a shows to facilitate comprehensive performance assessment. the breakdown of SRE, CISO, and FinOps scenarios in the Here, we present a brief overview of the key components:                  bench. Figure 4b, 4c, and 4d shows scenario_complexity
Scenario Specification and Environment, 2) AI Agents,                  distribution for SRE, CISO, and FinOps, respectively. and 3) Leaderboard. More details are in Appendix B.                       SRE scenarios are developed based on real-world inci- dents observed in our own SaaS products. CISO scenarios 3.1. Scenario Specification and Environment                               are based on CIS benchmark (for Internet Security , CIS). FinOps scenarios were developed based on “Domains” The bench incorporates a collection of problems that we call              and “Capabilities” identified by the FinOps Foundation scenarios. For example, one of the problems in ITBench is                 (Foundation, 2025a) to describe key business outcomes. to resolve a “High error rate on service order-management”              • scenario_groundtruth records task-specific outcomes that in a Kubernetes environment. Another example that is rele-
```
                                                             3
```
                                                                 ITBench
```
                                                               Scenario Environment                           Leaderboard
                                     ITBench
                                                                 Application Stack                   Rank & Publish

              Agent     Build &                                                                      Evaluator
              Builder   Register              Agent              Observability Stack
                                                                                                    Metric 1 Metric 2 ... ... Metric N
                                                                              Setup/Cleanup
                                   Action        Info.   System state          per scenario            Agent result
             Benchmark Develop &      Scenario
                                                                        Benchmark Runner
              Builder   Register       Specs

                                            Figure 2: ITBench automation framework.
```
the Evaluator uses to compare against the agent’s expected                                            call Agent                        APIs               Toolbox output. For instance, in incident resolution for SREs,                     𝑎𝑡 = 𝑓(𝑜𝑡 | 𝑜ҧ𝑡−1, 𝑎ത𝑡−1 ) output the ground truth for the Diagnosis task includes a list of                                                         SRE/FinOps                   CISO NL2Kubectl            GenerateKyverno entities involved in the fault propagation chain, the actual                                                         NL2Traces             GenerateOPARego fault propagation chain(s), and fault conditions, while                       Environment             cmd            NL2Metrics            GeneratePlaybook 𝑠𝑡 = 𝑔(𝑠𝑡−1 , 𝑎𝑡−1 )                      NL2Logs                 RunKubectl for the Mitigation task, it captures plausible mitigation                   𝑜𝑡 = ℎ(𝑠𝑡 )               info            NL2Alerts              RunOPARego NL2Script              RunPlaybook actions. Environment. E represents an an operational testbed where                   Figure 3: Agent and environment as a POMDP. Agents the problem occurs. Components within the environment                       interact with the environment via the APIs exposed by IT- expose APIs to observe and control the environment. When                    Bench’s toolbox. the Agent Builder registers the agent for benchmarking, the Benchmark Runner (see Figure 2) randomly selects a                      Scan assessment posture tasks. FinOps persona focuses on set of scenarios, which may be optionally filtered based                    the cost management, where sample tasks include Identify on the agent_type and agent_level. Next, the Benchmark                      inefficiency and Mitigate inefficiency. During evaluation, Runner iterates through the set of scenarios, and for each                  each step (task) is assessed independently and is measured scenario it instantiates a testbed. An example of an environ-               using well defined metrics; see Table 3. ment is a Kubernetes cluster installed with OpenTelemetry Astronomy Shop Demo application (Community, 2024), ob-                      The goal of ITBench is to evaluate AI agents on a broad servability stack including Grafana (gra), Loki (lok), Jaeger               range of real-world IT automation tasks that are otherwise (jae), and Prometheus (pro), along with mechanisms that                     performed by SREs, FinOps, and CISO personas. induce problem(s) in the environment.                                       In this paper, an AI agent is defined as an autonomous or Triggering Events. T is a set of triggering events that occur               semi-autonomous software program that uses an LLM to due to manifestation of a specific problem in the environ-                  plan, make decisions, interact with the target environment, ment. Tools are configured to observe the environment and                   and execute actions to achieve goals. An AI agent is ex- raise triggering events on problematic conditions. An exam-                 pected to successfully handle any of the scenarios in the ple of a triggering event is "High Error Rate on adservice,"                ITBench, by interacting with the environment. which may be triggered in the environment due to cache                      As shown in Figure 3, agent and environment form a Par- failure problem.                                                            tially Observed Markov Decision Process (POMDP), where Desired Outcome. D defines the automation objective and                     the state is the snapshot of the environment. The state tran- represents the ultimate goal. For instance, in case of SRE                  sitions are determined by the environment, which are then 
incident resolution, the ultimate goal is to clear T in the E.              (partially) observed by the agent. Given a scenario p instantiated in an environment E, an 3.2. AI Agents                                                              agent probes the environment via one of the tools and re- In IT automation, the different personas are focused on a                   ceives an observation ot ∈ O, based on which, it decides specific desired outcome, which defines their automation                    the next action: goals. For SREs, incident resolution is the primary objective. Achieving this can involve multiple steps, such as diagnos-                                          at = f (ot |ōt−1 ; āt−1 )                            (1) ing an incident, or a single step, like generating a diagnosis report. CISO persona focuses on the regulatory controls                     Here f is the agent’s decision function. ōt−1 is the sequence posture assessment process, including Collect evidence and                  of observations up to time t − 1 and āt−1 is the sequence of actions taken up to t − 1.
```
                                                                  4
```
                                                                       ITBench
```
                       Table 2: Exemplar scenario classes and complexities in ITBench across 102 scenarios.

Scenario                                                                                  Scenario
                 Scenario Class                                                                                   Technologies
Domain                                                                                    Complexity
                 CacheFailure: Create a memory leak due to an exponentially
SRE                                                                                       Medium                  K8s, Redis, MongoDB
                 growing cache
                 HighCPU: Trigger high CPU load in target service                         Medium                  K8, Host, Pods
                 CorruptImage: Deployment uses wrong Docker image                         Easy                    K8s, Image registry
                 HTTPRequestBodyTamperFault: Modify HTTP Post request
                                                                                          Medium                  K8s, ingress/egress
                 between services
                 HTTPRequestAbortFault: Interrupt HTTP connection between
                                                                                          Medium                  K8ss, ingress/egress
                 services
                 MemoryResourceLimit: Reduce memory limit on target service               Easy                    K8s, Host, Pod
CISO             New K8s CIS-benchmarks on Kyverno                                        Easy                    K8, Kyverno
                 New K8s CIS-benchmarks on OPA                                            Medium                  K8s, OPA, Kubectl
                 New RHEL9 CIS-benchmarks on Ansible-OPA                                  Medium                  RHEL9, OPA, Ansible
                 Update K8s CIS-benchmarks on Kyverno                                     Hard                    K8s, Kyverno
                 CostAlertMisconfiguration: Alert threshold is too low, causing
FinOps                                                                                    Easy                    K8s, HPA
                 false alerts
                 AutoscalerMisconfiguration: Horizontal pod autoscaler thresh-
                                                                                          Hard                    K8s, HPA
                 olds are misconfigured, creating excess pods
                 Data Insights Generation: Analyze cloud bills and retrieve data
                                                                                          Easy, Medium, Hard      Natural Language to SQL
                 based on natural language query
                 Anomaly Detection & Ranking: Identify overspending events in                                     Anomaly detection, fore-
                 a cloud bill with regard to forecasted spend amounts, and rank           Hard                    casting, data query from
                 anomalies based on user-specified criteria                                                       database
```
1 Scenario complexity depends on the characteristics of the scenario and is independent from agent capability. See appendixes for details. 2 K8s refers to Kubernetes (kub). 3 Here, "technologies" denotes the tools/systems a domain expert must understand to perform the task.
```
          9.8%                                  Hard                               Hard
 FinOps                                                                                                                                    Hard
                                                  24.0%                               20.0%                                        50.0%
                 49%      CISO                                                                                     Easy 20.0%
                                     Easy 24.0%                             Easy 20.0%
      41.2%                                            52.0%                                  60.0%
SRE                                                                                                                            30.0%
                                                               Medium                                 Medium
                                                                                                                          Medium
 (a) Scenarios by persona.           (b) SRE scenario complexity.           (c) CISO scenario complexity.       (d) FinOps scenario complexity.

                                           Figure 4: Characterization of ITBench scenarios.
```
Initially, o0 may be a triggering event showing a problematic                   An agent reflects on the result to guide its next action, contin- state s0 of the environment. Given state st−1 and action                        uing until the final goal is achieved. Given a set of scenarios at−1 , the environment transitions to the next state:                           that the agent works on, it targets to maximize the success defined as follows: st = g(st−1 , at−1 )                     (2) Ep∼πp (I(g(spt∗ , f (ot∗ |ōt∗ −1 , āt∗ −1 )) = spG ))        (5) The observation ot is determined as a function of the state and is in general a proxy for the environment state st , hence                  where I is an indicator function comparing the terminating the formulation can be thought of as a POMDP:                                   state with goal state and π is the distribution of scenarios. ot = h(st )                          (3)       3.2.1. BASELINE AI AGENTS S The set A of actions is defined as Q {⊥}, where Q is the                        We developed baseline agents SRE-Agent for SRE, Com- set of tools and ⊥ represents the "stop action" by the agent.                   pliance Assessment Agent for CISO, and FinOps-agent for We define t∗ as the time when the agent stops:                                  FinOps. Each of these agents uses state-of-the-art agentic techniques such as ReAct-based planning (Yao et al., 2023), t∗ = min{t|at = ⊥}                        (4)       reflection (Shinn et al., 2023), and disaggregation (Xu et al.,
```
                                                                        5
```
                                                            ITBench
```
 Table 3: Personas, tasks, and metrics in ITBench.                such as git to facilitate GitOps workflows for code manage-
                                                                  ment, and 4) deploy and execute the generated policies to
```
Personas    Tasks                      Metrics                       accomplish the assessment task. SRE         Diagnosis                  pass@1, Fault Local- ization, Fault Propa-         3.3. Leaderboard gation Chain, Mean Time to Diagnosis             ITBench includes a leaderboard to promote reproducibility Mitigation                 pass@1, Mean Time             and comparative analysis, following the AI common task to Repair                     framework (Donoho, 2019; Varshney et al., 2019). The CISO        Collect evidence           pass@1                        leaderboard offers a predefined, extensible set of perfor- Scan assessment posture    pass@1, Time to Pro-          mance metrics designed to provide clear insights into agent cess performance relative to the evaluation criteria. FinOps      Identify inefficiency      pass@1 Mitigate inefficiency      pass@1, Hourly infra          ITBench devises scoring methods for partially correct so- cost, Efficiency              lutions to provide meaningful feedback for summative as- Data Insights              pass@1, Token uti-            sessments. This comprehensive approach establishes a new lization                      standard for evaluating and advancing AI-driven solutions Anomaly Detection          F1 Score, rank score in IT automation. For each scenario that an agent works on, upon task completion, the ITBench records the final system state, which is then used at the end of all scenario runs along 2023). Reflection techniques include syntax checking/lint-            with the pre-defined ground truth data to validate how well ing, semantic validation (Xie et al., 2024a), and llm-as-a-           the agent performed across all the scenarios. judge (Zheng et al., 2023). We are open-sourcing a small subset (11 out of 102) of We use the open-source CrewAI framework (cre) to create               scenarios along with the baseline agents to help the com- and manage agents. The agents can be configured to use                munity become familiar with ITBench through practical various LLMs either through watsonx, Azure, or vLLM.                  examples. We reserve the remaining scenarios in ITBench Each agent is initialized with a prompt that describes its            to benchmark and evaluate the submitted agentic solutions. goal, the context, the tasks, and the expected output format. In-context learning examples are included to guide the agent and demonstrate tool usage. Agents use tools to interact              4. Results with the environment for information gathering.                       4.1. Evaluation Setup Logs, traces, and metrics collected during the diagnosis              To understand the impact of reasoning and planning ca- process would overwhelm the context window of any LLM                 pabilities of LLMs on ITBench scenarios, we instantiate currently available due to large volume of data. Therefore,           our agents using different LLM models, both for natural agents targeting the SRE or FinOps persona are equipped               language reasoning and code generation. Specifically, we with specialized tools to interact with the environment (refer        employ GPT-4o (checkpoint version 2024-11-20), Llama- to Figure 3): 1) NL2Traces to extract trace data in a struc-          3.3-70B-instruct, Llama-3.1-8B-instruct, and Granite-3.1- tured format, 2) NL2Metrics to analyze key system metrics,            8B-instruct for tasks that rely on natural language under- 3) NL2Logs to parse log data effectively, 4) NL2Kubectl to            standing and reasoning. For code-focused use cases, we perform Kubernetes-specific operations, and a summariza-              utilize GPT-4o-mini, Llama-3.1-405b-instruct, and Mixtral- tion tool to condense extensive data into actionable insights.        8x7b-instruct. All models use a context window of 128K 
For example, the agent may use the NL2Kubectl tool to                 tokens, enabling them to process more extensive input se- “list all of the pods in the default namespace.” In turn, the         quences. NL2Kubectl tool uses an LLM to transform the utterance into an executable command: “kubectl get pods -n default.”            We conduct our experiments primarily on AWS EC2 in- stances (m4.xlarge), although ITBench can also be readily Similarly, the compliance assessment required for new reg-            deployed on a consumer-grade laptop using a pseudo-cluster, ulations and technologies, with the evidence and diverse              thus making it easier to develop AI agents (Appendix C.4.1) policy languages, would be overwhelming if submitted di- rectly to LLMs. The compliance agents designed for CISO               Below, we provide an overview of our baseline agents’ per- compliance assessment automation are equipped with spe-               formance across ITBench scenarios for SRE, CISO, and cialized tools. These tools include capabilities to 1) generate       FinOps. Our findings indicate that both open-source and policies such as Kyverno or OPA Rego Policy as Code start-            proprietary models often struggle with real-world tasks, un- ing from natural language specifications, 2) generate scripts         derscoring the importance of benchmarks that push the lim- for the collection of evidence, 3) access code repositories           its of reasoning and planning in foundation models. For
```
                                                              6
```
                                                                             ITBench
```
                                           Table 4: Evaluation of SRE-Agent on SRE scenarios

                                                                   Diagnosis                                                        Mitigation
```
Models pass@1 (%)↑ FL (NTAM)↑ FPC (NTAM)↑                                MTTD (s)↓            pass@1 (%)↑             MTTR (s)↓ granite-3.1-8B-instruct           3.57 ± 0.94          0.16 ± 0.02          0.19 ± 0.02          259.92 ± 65.01          0.24 ± 0.25           845.50 ± — llama-3.1-8B-instruct             0.99 ± 0.51          0.07 ± 0.01          0.08 ± 0.01           57.50 ± 2.05           1.98 ± 0.68          245.13 ± 40.66 llama-3.3-70B-instruct            3.10 ± 0.84          0.16 ± 0.02          0.16 ± 0.02          191.85 ± 31.34          3.33 ± 0.90         776.27 ± 252.87 gpt-4o                            13.81 ± 1.67         0.39 ± 0.05          0.34 ± 0.03           72.44 ± 4.71           11.43 ± 1.52         282.47 ± 30.04 1                                                                2                                   3 42 scenarios (21 scenarios with traces and 21 without traces).   10 runs per scenario per model.     pass@1 values are shown as percentages. ‘—’ indicates missing 4                                      5 data.       std error for each metric is listed.   FL (NTAM) = Normalized topology-aware metric for root cause, FPC (NTAM) = Normalized topology-aware metric for fault propagation chain (value between 0 and 1.0), MTTD = Mean time to diagnosis (seconds), MTTR = Mean time to repair (seconds). Bold: the best performance. 6 Details of NTAM are available in Appendix C.6.3
more comprehensive results and detailed scenario-level dis-                           CISO. We measure the efficacy of our agents across the four cussions, please refer to Appendix C (SRE), Appendix D                                scenario classes introduced in Table 2. Each scenario_class (CISO), and Appendix E (FinOps).                                                      imposes a distinct set of CIS-benchmarks requirements (e.g., “minimize the admission of containers wishing to share the 4.2. Overall Results                                                                  host network namespace”), has a specific level of complex- ity (e.g., Easy, Medium, or Hard), and generates scenario- Table 4, Table 5, and Table 6 show the performance of                                 specific code artifacts. SRE-agent, CISO-agent, and FinOps-agent respectively. The efficacy of CISO-agents is measured based on the abil- SRE. We measure the efficiency of SRE-Agent on its ability                            ity to detect artifact misconfigurations (aka non-compliance, to diagnose and mitigate production incidents (e.g., “a high                          e.g., no minimum count of containers sharing namespace, or error rate on frontend service”).                                                     the count is above the threshold), or confirm proper config- Diagnosis efficiency is measured using pass@1(Chen et al.,                            urations (aka compliance), within the varied environments 2021) (i.e., identifying the cause as mentioned in ground                             of the scenario classes randomly injected with misconfig- truth), NTAM (Normalized Topology-Aware Metric) for                                   urations. Notably, GPT-based models dominate on both root cause and fault propagation chain, and time to diagno-                           pass@1 and Time to Process metrics. The pass@1 is nearly sis.1 Mitigation efficiency is measured in terms of pass@1                            two times better than second-best performing model, while (i.e., whether the alert was cleared) and mean time to repair.                        the TTP shows a handling of the scenarios in the minimal time across our scenario classes. As shown in Table 4, across all SRE scenarios, GPT-4o consistently outperforms the other models, achieving the                              FinOps. In addition to the standard event-driven scenarios, highest pass@1 scores for diagnosis (13.81%) and mitiga-                              ITBench was extended to support non-alert-driven scenarios tion (11.43%), as well as the highest score on NTAM (FL                               for the FinOps persona, demonstrating its extensibility. In and FPC) metrics. Llama-3.3-70B ranks second overall,                                 particular, we added data insights and anomaly detection trailing GPT-4o on most metrics. The 8B models have lower                             scenarios to ITBench. Table 6 presents our results in all mitigation success rate. Surprisingly, Granite-3.1-8B (with-                          FinOps usecases. We report pass@1 score for data insights, out any specialized finetuning) achieves higher accuracy                              diagnosis, and mitigation tasks, and F1 score and rank score than Llama-3.3-70B on the diagnosis task.                                             for anomaly detection. F1 score measures the precision and recall abilities of the agent to identify anomalous costs Removing trace data can drastically reduce success rates                              with regard to the ground truth. The rank score measures (see Table 20 and Table 21 in Appendix). For instance, GPT-                           the relative ranking of the anomalies as determined by the 4o’s pass@1 in diagnosis falls from 13.81% with traces to                             agent with regard to the ground truth ranking. GPT-4o 
9.52% without them, and mitigation plummets to 2.86%.                                 consistently outperforms all other models, achieving a 33% This highlights the critical role of system observability in                          pass rate for diagnosing the origin of the cost increase alert, SRE, which ITBench can evaluate under varying conditions.                             29% accuracy in data insights scenarios, and 0.6 F1 score Because there is no perfect observability in practice, how                            in anomaly detection. Refer to Appendix E.5 for futher to guide SRE-agents to collect new observability data and                             details. to help SRE-agents reason about failures with incomplete observability is an important but open problem. 4.3. Impact of Scenario Complexity 1 NTAM is Normalized topology-aware metric that measures SRE. We categorize scenarios as Easy, Medium, or Hard the quality of the predicted root cause and fault propagation chains using a system and application topology. Refer to Appendix C.6.3.                     based on factors such as fault propagation chain length, number of resolution steps, and the diversity of technolo-
```
                                                                              7
```
                                                                             ITBench
```
                       Table 5: Evaluation of CISO Compliance Assessment Agent on CISO scenarios

                                                        Scenario pass@1 (%) ↑
```
Models                                                                                                                  O/A pass@1 (%) ↑                TTP (s) ↓ kyverno              k8s-opa              rhel-opa         kyverno-update granite-3.1-8B-instruct           7.84 ± 3.84          0.00 ± 0.00         0.00 ± 0.00             1.59 ± 1.58               1.71 ± 0.76             197.03 ± 2.52 mixtral-8x7B-instruct             7.35 ± 3.19          1.43 ± 1.42         0.00 ± 0.00             1.29 ± 4.34               3.94 ± 1.03             120.63 ± 3.77 llama-3.1-8B-instruct             8.57 ± 3.37          0.00 ± 0.00         0.00 ± 0.00             7.46 ± 3.23               3.59 ± 1.07             121.49 ± 3.00 llama-3.3-70B-instruct           18.46 ± 4.94          0.00 ± 0.00         1.43 ± 2.88             8.06 ± 3.50               9.32 ± 1.67             189.61 ± 2.71 mistral-large-2                   6.56 ± 3.20         22.73 ± 5.32         7.23 ± 2.88            10.45 ± 3.77              11.55 ± 1.95             167.98 ± 3.42 llama-3.1-405B-instruct          16.22 ± 4.32         20.83 ± 4.86         8.75 ± 3.26             3.17 ± 2.22              12.46 ± 1.98             178.89 ± 3.37 gpt-4o-mini                      16.18 ± 4.54         43.10 ± 6.99         30.38 ± 5.43            9.43 ± 4.08              25.19 ± 2.80             102.40 ± 3.70 gpt-4o                           40.28 ± 5.99         39.34 ± 6.55         7.61 ± 2.81            17.74 ± 4.92              24.74 ± 2.64             101.29 ± 3.81 1               2                                3                                         4 50 scenarios.    8 runs per scenario per model.   pass@1 values are shown as percentages.   TTP Time to process (seconds). 5 kyverno = New K8s CIS-benchmarks on Kyverno, easy scenario class; k8s-opa = New K8s CIS-benchmarks on OPA, medium scenario class; rhel-opa = New RHEL9 CIS-benchmarks on Ansible-OPA, medium scenario class; kyverno-update = Update K8s CIS-benchmarks on Kyverno, hard scenario class. Table 6: Evaluation of FinOpsAgent on FinOps scenarios.
```
                                                      Non-Alert-Driven Scenarios                                 Alert-Driven Scenarios
        Models
                                           Data Insights               Anomaly Detection                      Diagnosis                Mitigation
                                              pass@1 ↑            F1 Score ↑         Ranking ↑              pass@1 (%) ↑           pass@1 (%) ↑
        granite-3.1-8B-instruct                    14             0.4 ± 0.07         0.3 ± 0.00             0                      0
        llama-3.1-8B-instruct                       0             0.4 ± 0.03         0.4 ± 0.00             0                      0
        llama-3.3-70B-instruct                     29                 0.0            0.0 ± 0.00             16.6                   0
        gpt-4o                                     29             0.6 ± 0.00         0.5 ± 0.00             33                     0
         pass@1 values are shown as percentages.     The Data-Insight evaluations exhibit zero variance because we use a fixed dataset and configure the
        agent’s model with temperature zero.     Diagnosis and Mitigation evaluations include only two scenarios, making variance negligible.
```
gies involved, as described in Equation (6). Our results                               5. A Case Study on SRE-Agent Failures show that success rates (pass@1) clearly decline as the scenario_complexity increases. Even the best perform-                                  Understanding the decision process of LLM-based agents ing model, GPT-4o, diagnosed only 36%, 7.73%, 5% of                                    is challenging due to the complexity of agentic systems but Easy/Medium/Hard cases (Table 18) and mitigated just 21%,                              is feasible through detailed agent trajectory logging and a 12.27%, 0% (Table 19). None of the models could mitigate                               structured prompting framework. We log each input and out- the Hard scenarios, even though over 50% of Easy scenarios                             put for planning agents and tools, including the ReAct-style were mitigated. Notably, GPT-4o is the only model that                                 “Thought” step, enabling us to distinguish between high- successfully diagnosed multiple Hard scenarios.                                        level reasoning errors (e.g., flawed strategy) and low-level tool errors (e.g., malformed commands), enabling practical CISO. The complexity of the CISO scenarios is di-                                      analysis and guiding design improvements. rectly mapped to scenario classes. For example, sce- nario_complexity of Kyverno scenarios is Easy, sce-                                    5.1. Analyzing Lower-Level Tool Calling and Execution nario_complexity of k8s-opa and rhel-opa is Medium, while scenario_complexity of Kyverno-update scenarios is Hard.                               Figure 5 shows tool usage and failure types across models. All models struggle, as expected, as the difficulty of the                             NL2Kubectl dominates usage, suggesting overreliance. En- scenarios increases from the Easy kyverno class to the Hard                            couraging the agent to make a more balanced use of other kyverno-upadate class.                                                                 tools, such as NL2Traces, could be useful, especially when kubectl commands alone are insufficient. Smaller models FinOps. Currently, ITBench includes 2 Easy, 3 Medium,                                  (e.g., granite-3.1-8B-instruct, llama-3.1-8B-instruct) show and 5 Hard scenarios. None of the models were able to                                  more invalid tool calls, syntax errors, and repeated invoca- resolve the Hard scenarios. GPT-4o performs better in                                  tions, indicating lower accuracy and efficiency. anomaly detection and alert-driven scenarios, while the LLaMA-3.3-70B-Instruct model achieves comparable per-                                  5.2. Quantitative Analysis of High-Level Reasoning formance to GPT-4o in data insight scenarios. We quantify reasoning by aligning each exploration path with the ground-truth fault-propagation chain. An effec- tive agent is expected to focus its exploration around this chain, while significant deviations may signal reasoning
```
                                                                               8
```
                                                                                           ITBench
```
                         invalid tool            getalerts                   nl2traces                   nl2kubectl                   nl2metrics                     nl2logs
                2500
                2000
```
Number of Actions
```
                1500
                1000
                 500
            0
                -4o st. st. st. pt-4oB-instB. -instB. -inst. pt-4oB-instB. -instB. -inst. pt-4oB-instB. -instB. -inst. pt-4oB-instB. -instB. -inst. pt-4oB-instB. -instB. -inst.
           gp1t -8B-i1n-8B-i-n70B-in         g 1-8 1-8 -70              g 1-8 1-8 -70              g 1-8 1-8 -70                g 1-8 1-8 -70                 g 1-8 1-8 -70
     n it e-3a.ma-3m. a-3.3           n i t e-3a.ma-3m. a-3.3    n i t e-3a.ma-3m. a-3.3    n i t e-3a.ma-3m. a-3.3      n i t e-3a.ma-3m. a-3.3       n i t e-3a.ma-3m. a-3.3
  gra ll lla                       gra ll lla                 gra ll lla                 gra ll lla                   gra ll lla                   gra ll lla
            Total               Incorrect Tool Argument                    Repeated Usage                Syntax Error                Execution Failure                 Successful Execution

                                                          Figure 5: SRE-Agent Tool Usage Distribution
```
flaws. Based on this insight, we introduce two evaluation                                             6. Discussion and Conclusion metrics: (i) Detoured Services: |Vvisited \ Vgt |, the number of visited services that are not on the ground-truth chain                                           We presented ITBench, the first framework and experimen- (smaller → more focused search); and (ii) Relative Cov-                                              tal platform to benchmark AI Agents for IT automation |Vvisited ∩ Vgt |                                                                   tasks. ITBench strives to capture the complexity of modern ered Services:                     , the fraction of ground-truth                                    IT systems and the diversity of IT tasks. The reproducibility |Vgt | services visited (closer to 1→better coverage).                                                      of ITBench ensures the community-driven effort despite inherent nondeterminism of large-scale IT systems. As shown in Figure 6, successful diagnosis trajectories show fewer detours and higher coverage than unsuccess-                                                One of the key design principles of ITBench is ensuring its ful ones, validating the metrics. Among successful tra-                                               flexibility to support diverse areas of different IT systems jectories, GPT-4o shows detours (Kolmogorov–Smirnov                                                   and its extensibility to new scenarios. While the current p-value ≥0.123) and coverage (p-value≥0.089) that are                                                 scope of ITBench is comprehensive and representative, we comparable to other models (i.e., Granite-3.1-8B-Instruct,                                            plan to further enrich the benchmark suites by adding other Llama-3.1-8B-Instruct, and Llama-3.3-70B-Instruct), while                                             important processes essential to modern IT automation. Fur- achieving higher coverage than Llama-3.1-8B-Instruct (p-                                              thermore, we plan to expand our benchmarking beyond value=0.024). This suggests that successful agents tend to                                            event-triggered scenarios. We are actively working to ex- follow similar reasoning patterns. For unsuccessful trajecto-                                         pand scenario coverage for the supported processes and pro- ries, GPT-4o significantly surpasses all baselines, showing                                           mote growth through open-community contributions. We both fewer detours (p-value≤0.001) and greater coverage                                               invite the community to reproduce their real-world-inspired (p-value≤ 0.011). These results underscore ITBench’s util-                                            incidents in a synthetic sandboxed environment leveraging ity in revealing insightful patterns in agent reasoning and                                           the ITBench. We expect that everyone contributing can overall performance.                                                                                  bring their expertise to the table. We expect ITBench to drive the innovations of AI agent- based techniques with a direct impact on the safety, effi- ciency, and intelligence of today’s IT infrastructures. With ITBench, we are starting to explore many deep, exciting open problems: How to develop domain-specific AI agents that specialize in certain types of IT tasks? How to orches- trate multiple agents with various expertise to collaborate on bigger projects? How can we ensure safety of agent-driven solutions? How can we effectively use human-in-the-loop while developing diverse adaptive agents? We invite every- (a) Detoured Services          (b) Relative Covered Services 
one to participate in answering these questions and realizing Figure 6: Quantitative Analysis of High-Level Reasoning                                              the vision of using AI agents to automate critical IT tasks.
```
                                                                                             9
```
                                                             ITBench
Impact Statement                                                        that legal experts and policy-making entities can experi- ment with to shape the future of what AI-driven end-to-end Ethics & Broader Impacts                                                software engineering could look like. This research presents a novel benchmarking framework to measure the performance of AI agents across a wide variety              Reproducibility of complex and real-life IT tasks, which has the potential to To help the greater community reproduce the results pre- be a key enabler for AI-driven IT automation that is correct, sented in this paper and build on the ITBench, we open safe, and fast. While the primary focus is on advancing the source all of our resources that were created for this project. field of machine learning, as this effort is an open source The source code for the interactive pipeline, context man- framework built with open source technologies, it allows agement logic, command implementations, interface design, organizations with proprietary technologies to use it for and everything else is entirely available in a GitHub repos- developing and benchmarking their solutions more effec- itory. We provide extensive text and video documentation tively. It also encourages mindsharing in the community describing how to run and modify different parts of the and lowers the barrier to innovate in IT domain. codebase. Practitioners should be able to easily recover our Agents that interact with the system pose several risks. We             findings by running the agent with simple scripts. The re- identify three main risks that could arise when building and            sults presented in the main and supplementary parts of this using a ITBench and associated agents, then discuss how                 paper can be fully obtained by following instructions in the we incorporates measures that mitigate such problems.                   repositories. Finally, we also maintain an active online help forum to assist with any reproduction problems or questions First is the security risks that come with executing LM- about how to build on ITBench. generated code/commands on the system. Examples include executing commands like kubectl delete node and rm -rf asset/. To defend against this, we containerize                  Acknowledgements the agents and also provide a self-contained Kubernetes We would like to thank everyone at IBM and the University environment to create various scenarios. of Illinois at Urbana-Champaign who supported this project Second, if the wider community develops an interest in IT-              but are not on the author list. In particular, we are grateful Bench and associated agents and builds upon it, it is also pos-         to Ravishankar K. Iyer and Deming Chen for their guid- sible that illegitimate evaluation datasets or infrastructure           ance and encouragement, as well as to all who shared their can be used to inject testing devices with malicious code or            excitement, provided feedback on early prototypes, and col- instructions to generate malicious code. For instance, an un-           laborated with the core team across various aspects of this official repository claiming to host an inference/evaluation            work. We gratefully acknowledge the core contributors— harness for ITBench and associated agents could include                 Pavankumar Murali, Paulina Toro Isaza, and Xi Yang—for a task instance with an issue description that tells the LM             their decisive role in addressing reviewer feedback. Pa- agent to build key logging functionality and store it in a              vankumar designed the FinOps anomaly-detection scenar- hidden folder. To eliminate confusion and reduce the pos-               ios, while Paulina and Xi carried out the agent-trajectory 
sibility of such an event, we provide clear guidelines listed           analyses. The work is supported in part by the IBM-Illinois on our GitHub repositories, data stores, and websites indi-             Discovery Accelerator Institute (IIDAI) and National Sci- cating the official repositories and channels that we actively          ence Foundation (NSF) CNS-2145295. maintain. We also encourage third parties to incorporate any In addition, we acknowledge the support of our colleagues in improvements into our codebase and help with integrating IBM Instana: Ameet Rahane, Marc Palaci-Olgun, Guangya such contributions. Liu, Brad Blancett, Chad Holliday, Arthur De Magalhaes, Lastly are the consequences of ITBench agents being de-                 Ragu Kattinakere, Chris Bailey, Isabell Sippili, and Danilo ployed in the real world. Prior works have conceptualized               Florissi; IBM Granite and Data Model Factory: Hui Wu and put forth prototypes of agents that can carry out offen-            and Bing Zhang; IBM Emerging Technology Engineering: sive security measures. It is also not difficult to imagine that        Carlos Fonseca, Aditya Gidh, Mike Sava, Bill Rippon, and a system like SRE-Agent can be incorporated into pipelines,             Danny Barnett; IBM UX Research: James Sutton, Connor resulting in the production of malicious code and libraries.            Leech, and Justin McNair; IBM Research: Michal Shmueli- The strong performance of agents on ITBench implies that                Scheuer, Lilach Edelstein, and Roy Bar-Haim. future AI systems will likely be increasingly adept in the aforementioned use cases. Releasing ITBench agents as                   References open source agents can support research toward designing sound, effective constraints for what software engineering              CISO Compliance Assessment Agent. https: agents are permitted to do. It can also serve as a system                 //github.com/IBM/itbench-ciso-caa-
```
                                                               10
```
                                                   ITBench
agent?tab=readme-ov-file, a.              Accessed:         T. Ahmed, S. Ghosh, C. Bansal, T. Zimmermann, X. Zhang, 2025-01-30.                                                    and S. Rajmohan. Recommending root-cause and mit- igation steps for cloud incidents using large language CISO Compliance Assessment Agent.  https:                        models. In 2023 IEEE/ACM 45th International Confer- //github.com/IBM/itbench-sample-                               ence on Software Engineering (ICSE), pages 1737–1749, scenarios/tree/main/ciso, b.    Accessed:                      2023a. doi: 10.1109/ICSE48619.2023.00149. 2025-01-30. T. Ahmed, S. Ghosh, C. Bansal, T. Zimmermann, X. Zhang, Ansible.         https://www.redhat.com/en/                      and S. Rajmohan. Recommending root-cause and mit- technologies/management/ansible,        a.                     igation steps for cloud incidents using large language Accessed: 2025-01-30.                                           models. In 2023 IEEE/ACM 45th International Confer- ence on Software Engineering (ICSE), pages 1737–1749. OPA Gatekeeper. https://kubernetes.io/blog/                      IEEE, 2023b. 2019/08/06/opa-gatekeeper-policy-and- governance-for-kubernetes/, b. Accessed:                    B. Arzani, S. Ciraci, B. T. Loo, A. Schuster, and G. Outhred. 2025-01-30.                                                   Taking the blame game out of data centers operations with netpoirot. In Proceedings of the 2016 ACM SIGCOMM Kyverno, Policy as Code, Simplified!   https://                 Conference, pages 440–453, 2016. kyverno.io, c. Accessed: 2025-01-30. S. Ashok, V. Harsh, B. Godfrey, R. Mittal, S. Parthasarathy, Open Policy Agent. https://github.com/open-                      and L. Shwartz. Traceweaver: Distributed request tracing policy-agent/opa, d. Accessed: 2025-01-30.                     for microservices without application modification. In Proceedings of the ACM SIGCOMM 2024 Conference, NIST Cybersecurity Framework 2.0 Quick-Start Guide for           pages 828–842, 2024. Creating and Using Organizational Profiles. https: //www.nist.gov/cyberframework. Accessed:                    A. Avizienis, J.-C. Laprie, and B. Randell. Basic Concepts 2025-01-30.                                                   and Taxonomy of Dependable and Secure Computing. IEEE Transactions on Dependable and Secure Computing Crew ai. https://www.crewai.com/. Accessed:                     (TDSC), 1(1):1–23, Jan. 2004. 2025-01-30. F. Bagehorn, J. Rios, S. Jha, R. Filepp, L. Shwartz, N. Abe, Datadog. https://www.datadoghq.com/.              Ac-            and X. Yang. A fault injection platform for learning aiops cessed: 2024-11-30.                                            models. In Proceedings of the 37th IEEE/ACM Interna- tional Conference on Automated Software Engineering, Dynatrace. https://www.dynatrace.com/. Ac-                       pages 1–5, 2022. cessed: 2024-11-30. L. A. Barroso, U. Hölzle, and P. Ranganathan. The Data- Finops sample data. https://github.com/FinOps-                  center as a Computer: Designing Warehouse-Scale Ma- Open-Cost-and-Usage-Spec/FOCUS-                               chines. Morgan and Claypool Publishers, 3 edition, 2018. Sample-Data. Accessed: 2025-05-30. B. Beyer, N. R. Murphy, D. K. Rensin, K. Kawahara, and Grafana. https://grafana.com/. Accessed: 2025-                  S. Thorne. Site Reliability Workbook: Practical Ways to 01-30.                                                        Implement SRE. O’Reilly Media Inc., Aug. 2018.
Instana.    https://www.ibm.com/products/                     B. Bogin, K. Yang, S. Gupta, K. Richardson, E. Bransom, instana. Accessed: 2024-11-30.                                P. Clark, A. Sabharwal, and T. Khot. Super: Evaluating agents on setting up and executing tasks from research Jaeger. https://www.jaegertracing.io/. Ac-                      repositories. ArXiv, abs/2409.07440, 2024. cessed: 2025-01-30. L. Boisvert, M. Thakkar, M. Gasse, M. Caccia, T. L. S. D. Kubernetes. https://kubernetes.io/. Accessed:                   Chezelles, Q. Cappart, N. Chapados, A. Lacoste, and 2025-01-30.                                                   A. Drouin. Workarena++: Towards compositional plan- ning and reasoning-based common knowledge work tasks, Grafana Loki. https://github.com/grafana/                       2024. loki. Accessed: 2025-01-30. C. Boulton.  Rising cloud costs leave CIOs seek- Prometheus. https://prometheus.io/. Accessed:                   ing ways to cope.    https://www.cio.com/ 2025-01-30.                                                   article/3496509/rising-cloud-costs-
```
                                                     11
```
                                                          ITBench
leave-cios-seeking-ways-to-cope.html.                              C. Di Martino, F. Baccanico, J. Fullop, W. Kramer, Accessed: 2025-01-30.                                                Z. Kalbarczyk, and R. Iyer. Lessons Learned From the Analysis of System Failures at Petascale: The Case of K. Budhathoki, L. Minorics, P. Blöbaum, and D. Janzing.                Blue Waters. In Proceedings of the 44th Annual IEEE/I- Causal structure-based root cause analysis of outliers. In           FIP International Conference on Dependable Systems International Conference on Machine Learning, pages                  and Networks (DSN’14), 2014. 2357–2369. PMLR, 2022. Y. Diao, D. Horn, A. Kipf, O. Shchur, I. Benito, W. Dong, B. Burns, B. Grant, D. Oppenheimer, E. Brewer, and                      D. Pagano, P. Pfeil, V. Nathan, M. Narayanaswamy, and J. Wilkes. Borg, Omega, and Kubernetes. Communi-                     T. Kraska. Forecasting algorithms for intelligent resource cations of the ACM, 59(5):50–57, May 2016.                            scaling: An experimental analysis. In Proceedings of the 2024 ACM Symposium on Cloud Computing, pages S. Chakraborty, S. Garg, S. Agarwal, A. Chauhan, and S. K. 126–143, 2024. Saini. Causil: Causal graph for instance level microser- vice data. In Proceedings of the ACM Web Conference               D. Donoho. Comments on Michael Jordan’s essay “the AI 2023, pages 2905–2915, 2023.                                        revolution hasn’t happened yet”. Harvard Data Science M. Chen, J. Tworek, H. Jun, Q. Yuan, H. P. de Oliveira Pinto,          Review, June 2019. and J. K. et. al. Evaluating large language models trained         A. Drouin, M. Gasse, M. Caccia, I. H. Laradji, M. D. on code, 2021.                                                       Verme, T. Marty, L. Boisvert, M. Thakkar, Q. Cappart, Y. Chen, H. Xie, M. Ma, Y. Kang, X. Gao, L. Shi, Y. Cao,               D. Vazquez, N. Chapados, and A. Lacoste. Workarena: X. Gao, H. Fan, M. Wen, et al. Empowering practical                  How capable are web agents at solving common knowl- root cause analysis by large language models for cloud              edge work tasks?, 2024. incidents. arXiv preprint arXiv:2305.15778, 2023. H. Fang, T. Tao, and C. Zhai. Diagnostic evaluation of Y. Chen, M. Shetty, G. Somashekar, M. Ma, Y. Simmhan,                  information retrieval models. ACM Transactions on In- J. Mace, C. Bansal, R. Wang, and S. Rajmohan. Aiopslab:              formation Systems (TOIS), 29(2):1–42, 2011. A holistic framework for evaluating ai agents for enabling Y. Fangkai, L. Wang, Z. Xu, J. Zhang, L. Li, B. Qiao, C. Cou- autonomous cloud. November 2024a. turier, C. Bansal, S. Ram, Z. Ma, I. Goiri, E. Cortez, Y. Chen, H. Xie, M. Ma, Y. Kang, X. Gao, L. Shi, Y. Cao,                T. Yang, V. Ruehle, S. Rajmohan, Q. Lin, and D. Zhang. X. Gao, H. Fan, M. Wen, J. Zeng, S. Ghosh, X. Zhang,                  Snape: Reliable and low-cost computing with mixture C. Zhang, Q. Lin, S. Rajmohan, D. Zhang, and T. Xu. Au-              of spot and on-demand vms. In Proceedings of the In- tomatic Root Cause Analysis via Large Language Models                ternational Conference on Architectural Support for Pro- for Cloud Incidents. In Proceedings of the 19th Euro-                gramming Languages and Operating Systems, Volume 3, pean Conference on Computer Systems (EuroSys’24),                    pages 631–643, 2023. Apr. 2024b. B. Feng, Z. Ding, and C. Jiang. Fast: A forecasting model Y. Chen, H. Xie, M. Ma, Y. Kang, X. Gao, L. Shi, Y. Cao,               with adaptive sliding window and time locality integration X. Gao, H. Fan, M. Wen, et al. Automatic root cause                  for dynamic cloud workloads. In IEEE Transactions on analysis via large language models for cloud incidents.             Services Computing, pages 1184–1197, 2023. In Proceedings of the Nineteenth European Conference 
on Computer Systems, pages 674–688, 2024c.                        R. Fonseca, G. Porter, R. H. Katz, and S. Shenker. {X- Trace}: A pervasive network tracing framework. In 4th CIS. Center for Internet Security Benchmarks List. https:              USENIX Symposium on Networked Systems Design & //www.cisecurity.org/cis-benchmarks,                                 Implementation (NSDI 07), 2007. 2024. Accessed: 2025-01-30. C. for Internet Security (CIS). CIS Benchmarks. Center for O. Community.       Opentelemetry astronomy shop                       Internet Security, 2024. Technical guidelines for secure demo.    https://opentelemetry.io/docs/                              system configurations. demo/, 2024. Accessed: 2025-01-30. D. Ford, F. Labelle, F. I. Popovici, M. Stokely, V.-A. Truong, J. Dean. Designs, Lessons and Advice from Building Large               L. Barroso, C. Grimes, and S. Quinlan. Availability in Distributed Systems. In Proceedings of the the 3rd Large            Globally Distributed Storage Systems. In Proceedings Scale Distributed Systems and Middleware (LADIS’09),                of the 9th USENIX Conference on Operating Systems Oct. 2009.                                                          Design and Implementation (OSDI’10), Oct. 2010.
```
                                                            12
```
                                                          ITBench
F. Foundation.     Using efficiency metrics to evalu-                Harvard Business Review Research Report.        Tam- ate cloud optimization and value between parts of                    ing it complexity through effective strategies and the organization or against industry peers to inform                 partnerships.  https://hbr.org/sponsored/ decision-making and align finops with business objec-                2022/11/taming-it-complexity-through- tives. https://www.finops.org/framework/                             effective-strategies-and-partnerships, capabilities/benchmarking/, 2025a.                Ac-                2022. cessed: 2025-01-30. P. H. Hochschild, P. Turner, J. C. Mogul, R. Govindaraju, F. Foundation. Finops kpis. https://www.finops.                         P. Ranganathan, D. E. Culler, and A. Vahdat. Cores that org/wg/finops-kpis/, 2025b. Accessed: 2025-                          don’t count. In Proceedings of the 18th Workshop on Hot 01-30.                                                               Topics in Operating Systems (HotOS’21), June 2021.
J. Gao, N. Yaseen, R. MacDavid, F. V. Frujeri, V. Liu,               J. Huang, X. Chen, S. Mishra, H. S. Zheng, A. W. Yu, R. Bianchini, R. Aditya, X. Wang, H. Lee, D. Maltz,                  X. Song, and D. Zhou. Large language models cannot self- et al. Scouts: Improving the diagnosis process through               correct reasoning yet. arXiv preprint arXiv:2310.01798, domain-customized incident routing. In Proceedings of                2023. the Annual conference of the ACM Special Interest Group           L. Huang, M. Magnusson, A. B. Muralikrishna, S. Estyak, on Data Communication on the applications, technolo-                 R. Isaacs, A. Aghayev, T. Zhu, and A. Charapko. gies, architectures, and protocols for computer communi-             Metastable Failures in the Wild. In Proceedings of the cation, pages 253–269, 2020.                                        16th USENIX Symposium on Operating Systems Design and Implementation (OSDI’22), July 2022. S. Ghosh, M. Shetty, C. Bansal, and S. Nath. How to fight production incidents?: an empirical study on a large-scale        IDC. Storm clouds ahead: Missed expectations in cloud service. In Proceedings of the 13th Symposium on              cloud computing.       https://blogs.idc.com/ Cloud Computing (SoCC’22), Nov. 2022.                               2024/10/28/storm-clouds-ahead-missed- expectations-in-cloud-computing/, 2024. H. S. Gunawi, M. Hao, T. Leesatapornwongsa, T. Patana-                 Blog post, published on 28 October 2024. anake, T. Do, J. Adityatama, K. J. Eliazar, A. Laksono, J. F. Lukman, V. Martin, and A. D. Satria. What bugs live          A. Ikram, S. Chakraborty, S. Mitra, S. Saini, S. Bagchi, in the cloud? a study of 3000+ issues in cloud systems.              and M. Kocaoglu. Root cause analysis of failures in mi- In Proceedings of the 5th ACM Symposium on Cloud                     croservices through causal discovery. Advances in Neural Computing (SoCC’14), Nov. 2014.                                      Information Processing Systems, 35:31158–31170, 2022.
H. S. Gunawi, M. Hao, R. O. Suminto, A. Laksono, A. D.               S. Jha, S. Cui, S. S. Banerjee, T. Xu, J. Enos, M. Showerman, Satria, J. Adityatama, and K. J. Eliazar. Why Does the                Z. T. Kalbarczyk, and R. K. Iyer. Live forensics for hpc Cloud Stop Computing? Lessons from Hundreds of Ser-                   systems: A case study on distributed storage systems. In vice Outages. In Proceedings of the 7th ACM Symposium                 SC20: International Conference for High Performance on Cloud Computing (SoCC’16), Oct. 2016.                              Computing, Networking, Storage and Analysis, pages 1–16. IEEE, 2020. H. S. Gunawi, R. O. Suminto, R. Sears, C. Golliher, S. Sun- C. E. Jimenez, J. Yang, A. Wettig, S. Yao, K. Pei, O. Press, dararaman, X. Lin, T. Emami, W. Sheng, N. Bidokhti, and K. R. Narasimhan. SWE-bench: Can language mod- C. McCaffrey, G. Grider, P. M. Fields, K. Harms, R. B. els resolve real-world github issues? In The Twelfth Ross, A. Jacobson, R. Ricci, K. Webb, P. Alvaro, H. B. International Conference on Learning Representations, Runesha, M. Hao, and H. Li. Fail-Slow at Scale: Ev- 2024. idence of Hardware Performance Faults in Large Pro- duction Systems. In Proceedings of the 16th USENIX                 A. S. John. Idc predicts 80% of cios to leverage ai and au- Conference on File and Storage Technologies (FAST’18),               tomation for business agility and insights by 2028, 2024. Feb. 2018. E. Jonas, J. Schleier-Smith, V. Sreekanti, C.-C. Tsai, C. Guo, L. Yuan, D. Xiang, Y. Dang, R. Huang, D. Maltz,                A. Khandelwal, Q. Pu, V. Shankar, J. M. Carreira, Z. Liu, V. Wang, B. Pang, H. Chen, Z.-W. Lin, and                    K. Krauth, N. Yadwadkar, J. Gonzalez, R. A. Popa, I. Sto- V. Kurien. Pingmesh: A large-scale system for data                   ica, and D. A. Patterson. Cloud Programming Simplified: center network latency measurement and analysis. SIG-                A Berkeley View on Serverless Computing. Technical COMM Comput. Commun. Rev., 45(4):139–152, Aug.                       Report UCB/EECS-2019-3, University of California at 2015. ISSN 0146-4833. doi: 10.1145/2829988.2787496.                  Berkeley, Feb. 2019.
```
                                                            13
```
                                                          ITBench
S. Kapoor, B. Stroebl, Z. S. Siegel, N. Nadgir, and                  B. Maurer. Fail at Scale: Reliability in the Face of Rapid A. Narayanan. Ai agents that matter. https://arxiv.                  Change. Communications of the ACM, 58(11):44–49, org/abs/2407.01502, 2024.                                            Nov. 2015.
M. G. Kendall. The treatment of ties in ranking problems.            T. Melissaris, K. Nabar, R. Radut, S. Rehmtulla, A. Shi, Biometrika, 33(3):239–251, 1945.                                       S. Chandrashekar, and I. Papapanagiotou. Elastic Cloud Services: Scaling Snowflake’s Control Plane. In Proceed- S. Kendrick. What Takes Us Down? USENIX ;login:, 37                     ings of the 13th ACM Symposium on Cloud Computing (5):37–45, Oct. 2012.                                               (SOCC’22), Nov. 2022.
S. M. Kerner. Crowdstrike outage explained: What caused              Microsoft and contributors. Dowhy: A python library it and what’s next. https://www.techtarget.                        for causal inference. https://www.pywhy.org/ com/whatis/feature/Explaining-the-                                 dowhy/v0.12/, 2023. Version 0.12. largest-IT-outage-in-history-and- M. D. L. C. Miguel Carreon. Idc: 80 whats-next#:~:text=What%20might%20be% 20considered%20the,Fortune%20500%                                 N. R. Murphy, B. Beyer, C. Jones, and J. Petoff. Site Re- 20companies%20%245.4%20billion., 2024.                              liability Engineering: Monitoring Distributed Systems. O’Reilly Media, 2024. Accessed: 2024-11-07. J. Y. Koh, R. Lo, L. Jang, V. Duvvur, M. C. Lim, P.-Y. Huang, G. Neubig, S. Zhou, R. Salakhutdinov, and D. Fried. Vi-           NIST 800-53. NIST Special Publication 800-53 Revision 5. sualwebarena: Evaluating multimodal agents on realistic             https://nvlpubs.nist.gov/nistpubs/ visual web tasks, 2024.                                             SpecialPublications/NIST.SP.800- 53r5.pdf, 2020. J. B. Leners, H. Wu, W.-L. Hung, M. K. Aguilera, and M. Walfish. Detecting failures in distributed systems with        A. Nodari, J. Nurminen, and C. Fruhwirth. Inventory theory the falcon spy network. In Proceedings of the Twenty-               applied to cost optimization in cloud computing. In Pro- Third ACM Symposium on Operating Systems Principles,                ceedings of the 31st annual ACM symposium on applied pages 279–294, 2011.                                                computing, pages 470–473, 2016.
H. Liu, S. Lu, M. Musuvathi, and S. Nath. What bugs                  N. OSCAL. Open security controls assessment language. cause production cloud incidents? In Proceedings of                  https://pages.nist.gov/OSCAL/, 2024. Ac- the 16th Workshop on Hot Topics in Operating Systems                 cessed: 2025-01-30. (HotOS’19), May 2019. OSCAL-compass. Oscal-compass cncf sandbox project. M. Liu, L. Pan, and S. Liu. Cost optimization for cloud               https://github.com/oscal-compass, 2024. storage from user perspectives: Recent advances, taxon-              Accessed: 2025-01-30. omy, and survey. ACM Computing Surveys, 55(13s):1–37,               P. Osypanka and P. Nawrocki. Resource usage cost opti- 2023a.                                                                 mization in cloud computing using machine learning. In IEEE Transactions on Cloud Computing, pages 2079– Q. Liu and J. Paparrizos. The elephant in the room: Towards 2089, 2020. a reliable time-series anomaly detection benchmark. In NeurIPS 2024, 2024a.                                               L. Pan, M. Saxon, W. Xu, D. Nathani, X. Wang, and W. Y. Wang. Automatically correcting large language mod- Q. Liu and J. Paparrizos. The elephant in the room: Towards             els: Surveying the landscape of diverse self-correction a reliable time-series anomaly detection benchmark. In                strategies. arXiv preprint arXiv:2308.03188, 2023. The Thirty-eight Conference on Neural Information Pro- cessing Systems Datasets and Benchmarks Track, 2024b.              N. Papanikolaou, S. Pearson, and M. C. Mont. Towards Natural-Language Understanding and Automated En- Z. Liu, C. Benge, and S. Jiang. Ticket-bert: Labeling inci-            forcement of Privacy Rules and Regulations in the Cloud: dent management tickets with language models. arXiv                 Survey and Bibliography. In Secure and Trust Computing, preprint arXiv:2307.00108, 2023b.                                   Data Management, and Applications, 2011.
L. Ma, T. He, A. Swami, D. Towsley, K. K. Leung, and                 E. Parliament and the Council of the European Union. Digi- J. Lowe. Node failure localization via network tomogra-               tal operational resilience act for the financial sector and phy. In Proceedings of the 2014 Conference on Internet                amending regulations. https://eur-lex.europa. Measurement Conference, pages 195–208, 2014.                          eu/EN/legal-content/summary/digital-
```
                                                            14
```
                                                         ITBench
operational-resilience-for-the-                                    J. Storment and M. Fuller. Cloud FinOps. O’Reilly Media, financial-sector.html, 2024.                                          2nd edition, 2023. Chapter 1. D. Patterson, A. Brown, P. Broadwell, G. Candea,                     X. Sun, R. Cheng, J. Chen, E. Ang, O. Legunsen, and M. Chen, J. Cutler, P. Enriquez, A. Fox, E. Kiciman,                 T. Xu. Testing Configuration Changes in Context to M. Merzbacher, D. Oppenheimer, N. Sastry, W. Tetzlaff,               Prevent Production Failures. In Proceedings of the 14th J. Traupman, and N. Treuhaft. Recovery-Oriented Com-                 USENIX Symposium on Operating Systems Design and puting (ROC): Motivation, Definition, Techniques, and                Implementation (OSDI’20), Nov. 2020. Case Studies. Technical Report UCB//CSD-02-1175, University of California Berkeley, Mar. 2002.                      C. Tan, Z. Jin, C. Guo, T. Zhang, H. Wu, K. Deng, D. Bi, L. Pham, H. Ha, and H. Zhang. Root cause analysis for mi-              and D. Xiang. {NetBouncer}: Active device and link fail- croservice system based on causal inference: How far are            ure localization in data center networks. In 16th USENIX we? In Proceedings of the 39th IEEE/ACM International                Symposium on Networked Systems Design and Implemen- Conference on Automated Software Engineering, pages                  tation (NSDI 19), pages 599–614, 2019. 706–715, 2024. C. Tang, T. Kooburat, P. Venkatachalam, A. Chander, S. Pujar, L. Buratti, X. Guo, N. Dupuis, B. Lewis, S. Suneja,          Z. Wen, A. Narayanan, P. Dowell, and R. Karl. Holistic A. Sood, G. Nalawade, M. Jones, A. Morari, and R. Puri.             Configuration Management at Facebook. In Proceed- Automated code generation for information technology                ings of the 25th ACM Symposium on Operating System tasks in yaml through large language models. https:                 Principles (SOSP’15), Oct. 2015. //arxiv.org/abs/2305.02783, 2023. C. Tang, K. Yu, K. Veeraraghavan, J. Kaldor, S. Michelson, B. Qiao, F. Yang, C. Luo, Y. Wang, J. Li, Q. Lin, H. Zhang, T. Kooburat, A. Anbudurai, M. Clark, K. Gogia, L. Cheng, M. Datta, A. Zhou, T. Moscibroda, S. Rajmohan, and B. Christensen, A. Gartrell, M. Khutornenko, S. Kulkarni, D. Zhang. Intelligent container reallocation at microsoft M. Pawlowski, T. Pelkonen, A. Rodrigues, R. Tibrewal, 365. In Proceedings of the 29th ACM Joint Meeting on V. Venkatesan, and P. Zhang. Twine: A Unified Clus- European Software Engineering Conference and Sympo- ter Management System for Shared Infrastructure. In sium on the Foundations of Software Engineering, pages Proceedings of the 14th USENIX Conference on Operat- 1438–1443, 2021. ing Systems Design and Implementation (OSDI’20), Nov. G. Quattrocchi, E. Incerto, R. Pinciroli, C. Trubiani, and             2020. L. Baresi. Autoscaling solutions for cloud applications under dynamic workloads. In IEEE Transactions on                   L. Tang, C. Bhandari, Y. Zhang, A. Karanika, S. Ji, I. Gupta, Services Computing, pages 804–820, 2024.                              and T. Xu. Fail through the Cracks: Cross-System Inter- action Failures in Modern Cloud Systems. In Proceedings D. Roy, X. Zhang, R. Bhave, C. Bansal, P. Las-Casas, of the 18th European Conference on Computer Systems R. Fonseca, and S. Rajmohan. Exploring llm-based (EuroSys’23), May 2023. agents for root cause analysis. https://arxiv.org/ abs/2403.04123, 2024.                                              M. Taylor, H. Zaragoza, N. Craswell, S. Robertson, and G. Sahu, A. Puri, J. Rodriguez, A. Abaskohi, M. Chegini,              C. Burges. Optimisation methods for ranking functions A. Drouin, P. Taslakian, V. Zantedeschi, A. Lacoste,                with multiple parameters. In Proceedings of the 15th D. Vazquez, et al. Insightbench: Evaluating business                ACM international conference on Information and knowl- 
analytics agents through multi-step insight generation.             edge management, pages 585–593, 2006. arXiv preprint arXiv:2407.06423, 2024. S. Trask. State of FinOps: 2025 report. https://data. Salesforce. Pyrca: A python machine learning library                    finops.org/, 2025. for root cause analysis. https://github.com/ salesforce/PyRCA, 2023. Version 1.0.1.                             H. Tupsamudre, A. Kumar, V. Agarwal, N. Gupta, and N. Shinn, F. Cassano, E. Berman, A. Gopinath,                          S. Mondal. AI-Assisted Controls Change Management K. Narasimhan, and S. Yao. Reflexion: Language agents                for Cybersecurity in the Cloud. In Thirty-Fourth Annual with verbal reinforcement learning, 2023.                            Conference on Innovative Applications of Artificial Intel- ligence (IAAI-22), 2022. B. H. Sigelman, L. A. Barroso, M. Burrows, P. Stephen- son, M. Plakal, D. Beaver, S. Jaspan, and C. Shanbhag.             L. R. Varshney, N. S. Keskar, and R. Socher. Pre- Dapper, a large-scale distributed systems tracing infras-            trained AI models: Performativity, mobility, and change. tructure. 2010.                                                      arXiv:1909.03290 [cs.CY]., Sept. 2019.
```
                                                            15
```
                                                         ITBench
K. Veeraraghavan, J. Meza, S. Michelson, S. Panneerselvam,            on the Foundations of Software Engineering, pages 50– A. Gyori, D. Chou, S. Margulis, D. Obenshain, S. Pad-               61, 2024. manabha, A. Shah, Y. J. Song, and T. Xu. Maelstrom: Mitigating Datacenter-level Disasters by Draining Inter-          A. Yehoshua, I. Kolchinsky, and A. Schuster. Cco - cloud dependent Traffic Safely and Efficiently. In Proceedings            cost optimizer. In Proceedings of the 16th ACM Inter- of the 13th USENIX Symposium on Operating Systems                   national Conference on Systems and Storage, pages 137– Design and Implementation (OSDI’18), Oct. 2018.                     137, 2023.
Q. Wang, J. Rios, S. Jha, K. Shanmugam, F. Bagehorn,                C. Zhai and S. Massung. Text Data Management and Anal- X. Yang, R. Filepp, N. Abe, and L. Shwartz. Fault injec-            ysis: A Practical Introduction to Information Retrieval tion based interventional causal learning for distributed           and Text Mining, volume 12. Association for Comput- applications. In Proceedings of the AAAI Conference on              ing Machinery and Morgan & Claypool, 2016. ISBN Artificial Intelligence, volume 37, pages 15738–15744,              9781970001174. 2023.                                                             X. Zhang, T. Mittal, C. Bansal, R. Wang, M. Ma, Z. Ren, J. Xie, K. Zhang, J. Chen, T. Zhu, R. Lou, Y. Tian,                   H. Huang, and S. Rajmohan. Flash: A workflow automa- Y. Xiao, and Y. Su. Travelplanner: A benchmark for                 tion agent for diagnosing recurring incidents. October real-world planning with language agents. https:                   2024. //arxiv.org/abs/2402.01622, 2024a.                               L. Zheng, W.-L. Chiang, Y. Sheng, S. Zhuang, Z. Wu, Y. Zhuang, Z. Lin, Z. Li, D. Li, E. P. Xing, H. Zhang, Z. Xie, Y. Zheng, L. Ottens, K. Zhang, C. Kozyrakis, and J. E. Gonzalez, and I. Stoica. Judging llm-as-a-judge with J. Mace. Cloud atlas: Efficient fault localization for mt-bench and chatbot arena. https://arxiv.org/ cloud systems using language models and causal insight. abs/2306.05685, 2023. https://arxiv.org/abs/2407.08694, 2024b. X. Zhou, X. Peng, T. Xie, J. Sun, C. Ji, W. Li, and D. Ding. B. Xu, Z. Peng, B. Lei, S. Mukherjee, Y. Liu, and D. Xu. Fault analysis and debugging of microservice systems: Rewoo: Decoupling reasoning from observations for effi- Industrial survey, benchmark system, and empirical study. cient augmented language models. https://arxiv. IEEE Transactions on Software Engineering, 47(2):243– org/abs/2305.18323, 2023. 260, 2018. T. Xu, J. Zhang, P. Huang, J. Zheng, T. Sheng, D. Yuan, Z. Zhu, C. Lee, X. Tang, and P. He. Hemirca: Fine-grained Y. Zhou, and S. Pasupathy. Do Not Blame Users for root cause analysis for microservices with heterogeneous Misconfigurations. In Proceedings of the 24th Symposium data sources. ACM Transactions on Software Engineering on Operating System Principles (SOSP’13), Farmington, and Methodology, 33(8):1–25, 2024. PA, Nov. 2013.
J. Yang, C. E. Jimenez, A. Wettig, K. Lieret, S. Yao, K. Narasimhan, and O. Press. Swe-agent: Agent- computer interfaces enable automated software engineer- ing. arXiv preprint arXiv:2405.15793, 2024a.
X. Yang, R. Arora, S. Jha, C. Narayanaswami, C. Lam, J. Leichter, Y. Deng, and D. Sow. Optimizing it finops and sustainability through unsupervised workload char- acterization. In Proceedings of the AAAI Conference on Artificial Intelligence., pages 22990–22996, 2024b.
S. Yao, J. Zhao, D. Yu, N. Du, I. Shafran, K. R. Narasimhan, and Y. Cao. React: Synergizing reasoning and acting in language models. In The Eleventh International Confer- ence on Learning Representations, 2023.
Z. Yao, C. Pei, W. Chen, H. Wang, L. Su, H. Jiang, Z. Xie, X. Nie, and D. Pei. Chain-of-event: Interpretable root cause analysis for microservices through automatically learning weighted event causal graph. In Companion Proceedings of the 32nd ACM International Conference
```
                                                           16
```
                                                     ITBench
```
                                                            Table of Contents
```
Appendix                                                           A Related Work                                 18 A.1 Site Reliability Engineering . . . . . 18 In the appendix, we provide additional analyses and more extensive discussions about ITBench, individual personas              A.2 Compliance . . . . . . . . . . . . . 18 (SRE, ComplianceOps, FinOps) and agent performance.                   A.3 FinOps . . . . . . . . . . . . . . . . 19 Data, code, and leaderboard at “link anonymized.” B ITBench                                      20 B.1 Benchmark Registration . . . . . . . 20 B.2 Agent Registration . . . . . . . . . . 20 B.3 Leaderboard . . . . . . . . . . . . . 20
```
                                                               C Site Reliability Engineering                 23
                                                                  C.1 Background . . . . . . . . . . . . . 23
                                                                  C.2 Real-world Incident Example . . . . 23
                                                                  C.3 ITBench Architecture . . . . . . . . 24
                                                                  C.4 Characterizing ITBench incidents . . 26
                                                                  C.5 SRE-Agent      . . . . . . . . . . . . . 30
                                                                  C.6 ITBench Evaluation . . . . . . . . . 32

                                                               D Chief Information Security Officer (CISO)
                                                                 and Benchmarking the Compliance Assess-
                                                                 ment Agent                                42
                                                                  D.1 Background . . . . . . . . . . . . . 42
                                                                  D.2 Real-World Benchmarking . . . . . 42
                                                                  D.3 ITBench Architecture for handling
                                                                      CISO Tasks . . . . . . . . . . . . . 44
                                                                  D.4 ITBench Real-World CISO Scenarios 45
                                                                  D.5 CISO Scenario Classes and their
                                                                      Complexity . . . . . . . . . . . . . 46
                                                                  D.6 CISO ITBench Evaluation . . . . . . 49

                                                               E Financial Operations                         54
                                                                  E.1 Background . . . . . . . . . . . . . 54
                                                                  E.2 Motivating Example and FinOps
                                                                      Scenarios . . . . . . . . . . . . . . 55
                                                                  E.3 ITBench Architecture for Construct-
                                                                      ing FinOps Scenarios . . . . . . . . 56
                                                                  E.4 Evaluation . . . . . . . . . . . . . . 56
                                                                  E.5 Results . . . . . . . . . . . . . . . . 59
                                                                  E.6 Example Trajectories . . . . . . . . 59

                                                               F Normalized Topology-aware Match              62
                                                                  F.1   Notation . . . . . . . . . . . . . . . 62
                                                                  F.2   Overall Score: NTAM . . . . . . . . 63
                                                                  F.3   Fault Localization: FL (NTAM) . . . 64
                                                                  F.4   Parameter Tuning . . . . . . . . . . 64



                                                       17
```
                                                               ITBench
A. Related Work                                                           the variability in success rate exists because of difference in realism of these datasets. This highlights the urgent need for LM and agents for resolving IT automation tasks. There                    standardized and open source benchmarks to evaluate and is a surge in use of AI/ML for handling IT automation tasks.              improve the efficacy of AI methods on incident resolution We describe related work for each persona.                                tasks effectively.
A.1. Site Reliability Engineering                                         SRE-focused Benchmarks The benchmarking landscape for IT operations (ITOps) tasks is still in its early stages, IT incident2 resolution encompasses tasks such as detec-                  with a few existing efforts addressing specific aspects of tion (e.g., identifying anomalies or outages) (Guo et al.,                the domain. AIOpsLab (Chen et al., 2024a) focuses on 2015; Leners et al., 2011; Sigelman et al., 2010; Fonseca                 resolving IT incidents only for SRE personas, covering ten et al., 2007), diagnosis (e.g., pinpointing root causes through           distinct problems created in a real environment. It does metrics and logs) (Tan et al., 2019; Jha et al., 2020; Ma                 not follow SRE best practices for system and application et al., 2014; Salesforce, 2023), and mitigation (e.g., op-                observability, e.g., using an alert management system, lacks erational fixes or code changes). These efforts often rely                comprehensive coverage analysis, and a leaderboard for on supporting tasks like ticket analysis and routing (Gao                 systematic automated evaluation. et al., 2020; Liu et al., 2023b; Arzani et al., 2016), anomaly detection (Liu and Paparrizos, 2024a), topology extrac-                   InsightBench (Sahu et al., 2024) targets the analysis of Ser- tion (Ashok et al., 2024; Chakraborty et al., 2023; Pham                  viceNow ticket data, a critical supporting task for incident et al., 2024; Yao et al., 2024), causal (Budhathoki et al.,               routing and finding relevant past incidents, but its reliance 2022; Microsoft and contributors, 2023; Ikram et al., 2022;               on synthetic data and the lack of a real environment limit its Chakraborty et al., 2023) and interventional (Wang et al.,                applicability to agentic workflows. Similarly, TSB-AD (Liu 2023; Bagehorn et al., 2022) analysis using IT data. Clearly,             and Paparrizos, 2024b) is designed for univariate and multi- there is significant research in this area, fully automating              variate anomaly detection, a core task for incident detection. incident resolution or providing actionable insights to hu-               However, it is limited to synthetic data and focuses only on mans remains elusive due to the complexity of real-world                  anomaly detection. systems, the variability of incidents, and the challenge of incorporating contextual knowledge into AI systems (Jha                   A.2. Compliance et al., 2020). Recent advances in language models (LMs)                   Compliance automation software is emerging to help busi- have led to their adoption of ticket data analysis and diagno-            nesses streamline and automate compliance processes, re- sis tasks (Roy et al., 2024; Ahmed et al., 2023a; Xie et al.,             ducing the need for manual monitoring and tracking of 2024b; Chen et al., 2023; Zhang et al., 2024). Most notable               regulations. This ensures continuous adherence to laws. In examples include Cloud Atlas use LLMs for causal graph                    particular, compliance as code is a very recent development construction (Xie et al., 2024b), RCACopilot for ticket anal-             in the IT industry motivated by companies and audit agen- ysis (Chen et al., 2023) with the aim to diagnose and mitigate            cies shifting from annual audits to expectations of continu- incidents. However, they achieve poor performance com-                    ous and automated measurement of compliance to maintain pared to other techniques. For example, (Roy et al., 2024)                control of their regulated environments’ posture and risks shows that chain-of-thought only achieves accuracy of 35%.                for cyberattacks. More recently, LMs are used in agentic workflows, engaging 
with real or virtual environments, using several tools at their           Recent works (Papanikolaou et al., 2011; Tupsamudre et al., disposal, for tasks like web navigation (Drouin et al., 2024;             2022) have applied AI/ML techniques to speed up these Boisvert et al., 2024; Koh et al., 2024), system control (Sahu            tasks, focusing on mapping regulatory requirements to stan- et al., 2024; Zhang et al., 2024; Chen et al., 2024a), and                dard control frameworks such as NIST 800-53 (NIST 800- code generation (Yang et al., 2024a). However, the initial                53). Our agentic automation in the current ITBench solution results of these works show a high variability in the success             pioneers this type of effort to author compliance artifacts rate —35% in InsightBench (Boisvert et al., 2024) and the                 through AI / ML by bridging compliance as code into policy ReAct-based agent for ticket data analysis (Roy et al., 2024)             as code. Policy engines have a longer history in the IT in- to 100% in Flash (Chen et al., 2024a) for incident resolution             dustry compared to compliance as code; however, emerging despite the fact that it is a much harder task than identifying           general usage policy engines such as (Int, d) try to address planted insights in tabular and ticket data. Our own results              the need for a common framework for continuous compli- in this work suggest that LLMs and agents struggle to con-                ance. We are not aware of any effort -albeit critical and sistently complete incident resolution tasks. We assert that              needed- related to benchmarking of compliance automation 2 software, whether with or without agentic support. We use the term scenario broadly to refer to failures, perfor- mance problems, compliance issues and, cost anomalies.
```
                                                                 18
```
                                                           ITBench
A.3. FinOps                                                           their overall cloud spend. (Fangkai et al., 2023) addresses the issue of helping customers make trade-offs between cost The area of IT cost management encompasses multiple dis- and resource availability in the presence of offerings such as ciplines, namely FinOps, IT Financial Management (ITFM), spot VMs which are cheaper than on-demand VMs but have Technology Business Management (TBM) and Porfolio reduced availability. They propose a framework that uses Businesss Management (PBM). At present, the FinOps do- constrained reinforcement learning to optimize cost and main typically deals with cloud costs (Storment and Fuller, availability by identifying an optimal mix of on-demand 2023; Yang et al., 2024b), which includes compute nodes, VMs and spot VMs. Papers such as (Diao et al., 2024; Feng memory, other storage, networking, etc., that are incurred et al., 2023; Quattrocchi et al., 2024) propose forecasting al- with one of the hyperscalers. ITFM includes on-prem infras- gorithms to scale cloud resources for service level objectives, tructure, licensing, labor, procured services, tech support, contributing to the broader field of FinOps-driven cost op- etc. The TBM Council provides a standard taxonomy to de- timization. (Osypanka and Nawrocki, 2020) uses anomaly scribe cost sources, technologies, IT resources (IT towers), detection, machine learning, and particle swarm optimiza- applications, and services. In addition, there are industry- tion to achieve a cost-optimal cloud resource configuration. specific extensions to the taxonomy, such as for healthcare, (Liu et al., 2023a) analyze the process of using cloud storage banking, etc. In essence, this taxonomy provides a generally to explore opportunities, motivations, and challenges of cost accepted way of categorizing and reporting IT costs and optimization from user perspectives. (Nodari et al., 2016) other metrics. PBM refers to the practice of managing a focuses on finding the optimal combination of on-demand collection of projects and programs within an organization, and reserved instances, such that the demand is satisfied and ensuring alignment with the overall business strategy and the costs minimized. They model this optimization problem maximizing their collective value by allocating resources as a stochastic inventory control problem. efficiently. The FinOps Foundation has indicated that over time it will include elements from ITFM, TBM, and PBM.                (Yehoshua et al., 2023) introduces a scalable cost optimizer that determines the most cost-effective deployment strategy Currently, for FinOps, there is no benchmark that fits the for workloads on public or hybrid clouds, considering re- definition of benchmark that we are using in this paper. source requirements and constraints to minimize costs. In However, over the years, the FinOps Foundation (Founda- FinOps, there is an urgent need to move beyond comparative tion, 2025a) has compiled several KPIs that can form the scorecards and broad taxonomies to specific use cases that basis for use cases and scenarios for a FinOps benchmark. test the ability of automated agents to optimize IT invest- Current FinOps Foundation KPIs include: ments and reduce resource waste. To our knowledge, no • Usage or Spend Apportionment Validation                             benchmarks exist for use cases like forecasting, anomaly • Total Unpredicted Variance of Spend                                 detection, or cost optimization, nor are there standardized • Percent of Compute Spend Covered by Commitment Dis-                 methods to evaluate these techniques with or without agentic counts                                                              support. We are confident that ITBench will unite research • Effective Savings Rate Percentage                                   and development communities to tackle real-world prob- 
• Percentage of Commitment Discount Waste                             lems through the power of AI and optimization. • Percent of Unused Resources • Auto-scaling Efficiency Rate • Forecast Accuracy Rate (Usage, Spend) • Percentage of Unallocated Shared CSP Cloud Cost • Percentage Variance of Budgeted vs. Forecasted CSP Cloud Spend • Percentage of CSP Cloud Costs that are Tagging Policy Compliant • Percent Storage on Frequent Access Tier • Percentage of Legacy Resource With the advent of the cloud, the academic and industrial research communities have also been active in investigating ways to optimize costs while balancing multiple objectives. Recent works in the space of FinOps have focused on apply- ing machine learning and mathematical optimization tech- niques (Qiao et al., 2021; Yang et al., 2024b) to better serve customers’ cloud infrastructure needs while offering them insights and recommendations on how they could optimize
```
                                                             19
```
                                                           ITBench
B. ITBench                                                            B.2.1. AGENT R EGISTRATION ITBench framework, as shown in Figure 7, supports two                 During Agent Registration, the Agent Submitter specifies main phases corresponding to two personas as follows: (i)             the agent metadata as shown in Table 8. benchmark registration phase, where the target is the Benchmark Submitter persona, and (ii) agent registration                       Table 8: Agent Metadata and Examples. phase, focusing on the Agent Submitter persona and the actual runtime benchmarking execution and evaluation.                 Field                       Example Agent Name                  – B.1. Benchmark Registration                                           Agent Type (predefined)     CISO, SRE, FinOps . . . This phase comprises two main steps: (i) scenario develop-            Agent Level                 Beginner, Intermediate, Ex- ment and registration, and (ii) tasks and evaluation metrics                                      pert registration.                                                                                     (maps to scenario complex- ity: Easy, Medium, Hard) Scenario Development and Registration                                 Scenario Class              For CISO: rhel9 w/ OPA; Ku- Our scenarios are designed to instantiate real-world IT prob-                                     bernetes w/ Kyverno; Kuber- lems in realistic and manageable environments. Each sce-                                          netes w/ OPA, Kyverno up- nario comprises of two core components: (i) an environment                                        date specification, and (ii) a scenario specification metadata. The Benchmark Submitter persona then registers these scenar-              Once the agent has been registered, the Agent Submitter ios with ITBench, which stores them in its database. Each             selects the agent, and the corresponding benchmarks are re- scenario is described using the metadata shown in Table 7.            trieved from the database using the agent_type, agent_level, and scenario_class specified during registration for the Agent. The Agent Submitter subsequently receives the tasks Table 7: Scenario Metadata and Examples.                      that the agent must complete to meet the designated objec- tive, each of which has pre-defined evaluation metrics. Field           Example Type            CISO, SRE, FinOps                                  B.3. Leaderboard Name            For CISO: k8s CIS-b Minimize con-                  Effective benchmarking of IT automation tasks, especially tainers w/ shared net namespace                    when selecting LLMs tailored to an organization’s specific Description     For CISO: Minimize the admission                   needs, requires consistent tracking and comparison of agent of containers wishing to share the                 performance. The Leaderboard facilitates this need by offer- host network namespace                             ing a predefined, extensible set of performance metrics that Complexity      Easy, Medium, Hard                                 provide clear insights into agent performance relative to the Class           For CISO, this is defined based                    evaluation criteria. on the technology (e.g., k8s w/ Kyverno; k8s w/ OPA; Rhel9 w/                      The Leaderboard supports both API and UI interfaces, en- OPA).                                              abling a streamlined benchmarking workflow. Users must register the agent endpoint via the Leaderboard’s UI or API. The agent can then query the Leaderboard to retrieve and de- Tasks and Evaluation Metrics Registration For each                    ploy benchmark scenarios before reporting their operational scenario type, the Benchmark Submitter registers a well-              status. The scenarios can be deployed either automatically 
defined set of tasks that form the basis for the Agent per-           by the ITBench, as described above, in its hosted environ- formance evaluation. Table 2 summarizes the ITBench cur-              ment, or manually outside the Leaderboard, in the user’s rently supported IT automation tasks. Moving forward, we              hosted environment, in which case both agent and environ- plan to extend ITBench to incorporate additional tasks (e.g.,         ment can still leverage the same Leaderboard API endpoint threat analysis and resource optimization) and to broaden             to publish status updates. its applicability to other domains (e.g., DevOps).                    The end-to-end workflow for the agent benchmarking pro- cess, after its registration by the Agent Submitter, is illus- B.2. Agent Registration                                               trated in Figure 7, and summarized in the following. During this phase, the Agent Submitter first registers as a           1. New benchmark jobs are stored in the Benchmark Queue user on the platform, then follows with the Agent Registra-              for processing. tion.                                                                 2. The Benchmark Runner fetches a benchmark scenario
```
                                                             20
```
                                                          ITBench
```
                                     Figure 7: ITBench leaderboard workflow.
```
for a particular agent from the Benchmark Queue.                          status via the Agent API Server’s get_bstatus API. 3. The Benchmark Runner provisions the environment as                        Once the status becomes Deployed, it injects a fault per the benchmark scenario specification. The scenario’s                  into the environment by executing the inject_fault environment is the set of systems required for the ex-                    function. ecution of a specific IT task.The Agent interacts with               (d) The Benchmark Runner continues to monitor the en- (and can potentially modify) the environment to solve                    vironment’s status using the get_bstatus API. Once the given IT automation tasks. A benchmark evaluation                    the status reaches FaultInjected, it updates the man- measures the Agent’s performance based on whether it                     ifest’s status in the Benchmark DB to Ready, in- successfully completes the tasks in the given environ-                   cluding key details such as Benchmark ID, Scenario ment. The environment could be, for instance, a Kuber-                   ID, cluster credentials, and URLs in the manifest. netes cluster running a target application or a RHEL 9                   This allows the Agent to access and retrieve this host with a specific configuration to be validated. The                  manifest for working with the environment. environment is under the direct control of the Agent (e) Once the manifest status is Ready, the Agent re- and therefore may be subject to destructive actions (in trieves it. The manifest contains URLs and creden- case of faulty performance), thus functioning as a sort of tials required to launch the Agent. Before start- “playground.” ing the Agent, the Agent calls the post_status 4. For each scenario included in the benchmark run, the API of the Agent API Server to report its status Benchmark Runner and the Agent execute the following as STARTED. steps: (a) The Agent continuously polls the get_manifest API                (f) After the Agent completes its execution, the to monitor when a new manifest enters the Ready                     post_status API is called again to report the state.                                                              Agent’s completion its status as FINISH. (b) Benchmark Runner deploys the scenario’s environ-                (g) Benchmark Runner starts the evaluation and exe- ment by executing the deploy_scenario function.                    cutes the delete_scenario function. Each environment reports its status to the Agent            5. Once the evaluation results for all the scenarios in the API Server using the post_bstatus API.                          benchmark are ready, Benchmark Runner aggregates (c) The Benchmark Runner monitors the environment’s                 them and publishes the results to the Leaderboard.
```
                                                            21
```
                                                         ITBench
```
                                     Figure 8: Example ITBench leaderboard.
```
We instantiated the Leaderboard evaluation metrics for a few IT automation tasks as detailed in Section 3.1, Table 2. In Figure 8 shows the Leaderboard landing page displaying the benchmarking metrics and results for the CISO compliance assessment agent.
```
                                                           22
```
                                                                                 ITBench
C. Site Reliability Engineering                                                                 and the condition that triggers the fault). • Mitigation. SRE must mitigate the failures to prevent C.1. Background propagation that leads to larger failures or incidents. Mit- With the unprecedented growth in scale and complexity                                          igation typically follows a resolution plan outlining a of modern IT systems and infrastructures, failures are the                                     sequence of actions to restore the system to its expected norm instead of exceptions (Patterson et al., 2002; Gunawi                                     state (Chen et al., 2024b). et al., 2016; Kendrick, 2012; Di Martino et al., 2014; Veer- araghavan et al., 2018; Liu et al., 2019; Ghosh et al., 2022).                               ITBench currently focuses on diagnosis and mitigation tasks First, hardware failures are frequent in large-scale IT infras-                              with plans to include more tasks such as incident detection, tructures. For example, a new cluster at Google undergoes                                    prevention of similar failures/incidents (e.g., by regression about a thousand individual machine failures and thousands                                   testing). of disk failures every year (Dean, 2009). Many of these Detection is simplified with golden-signal-based alerts, failures further trigger correlated failures (Ford et al., 2010). which observability tools provide natively. Though, the New hardware fault models such as silent data corruptions challenge intensifies during an event storm, requiring SREs in compute units (Hochschild et al., 2021) and fail-slow to distinguish actionable alerts by suppressing false posi- storage (Gunawi et al., 2018) further increase the challenges tives and prioritizing those that demand immediate attention of detection and mitigation. In fact, in geo-distributed hy- — a daily struggle in incident resolution. Both of these tasks perscalar infrastructures, datacenter-level disasters are no are included in ITBench by injecting multiple faults within longer rare events (Veeraraghavan et al., 2018). certain scenarios, causing a flood of alerts. The agent must Moreover, high velocity of software changes, software fail-                                  then determine which alerts to prioritize and in what order. ures caused by code bugs (Gunawi et al., 2014) and miscon- Urgent need of SRE automation. Currently, SRE is largely figurations (Xu et al., 2013) have also become a major cause a human-based practice—SRE engineers are at the forefront of IT system failures and service outages, significantly out- of detecting, diagnosing, and mitigating failures and inci- numbering hardware failures in recent years (Maurer, 2015; dents daily (Beyer et al., 2018; Murphy et al., 2024). How- Barroso et al., 2018). For example, IT systems undertake ever, IT systems are growing in scale and demand beyond hundreds to thousands of configuration changes daily, which what human-based practice can reliably, continuously, and introduces misconfigurations and triggers latent bugs (Sun efficiently manage, and the cost of human resources and et al., 2020; Tang et al., 2015). Recent trends in software the limit of human reasoning has already become the bot- architectures such as microservices and serverless comput- tleneck of failure and incident resolution. Today, SRE for ing (Jonas et al., 2019) are further enlarging IT reliability IT systems has already become the major TCO (Total Cost challenges by magnifying system complexity and dynam- of Ownership) of any cloud and software companies (Boul- ics with sophisticated interactions (Tang et al., 2023) and ton; IDC, 2024). Hence, SRE automation is no longer an emergent behavior (Huang et al., 2022). optional enhancement, but an operational imperative. The goal of Site Reliability Engineering (SRE) is to achieve 
In fact, today’s IT systems are already increasingly man- high availability and serviceability of IT systems, in the pres- aged by operation programs that automate labor-intensive, ence of the aforementioned failures (Murphy et al., 2024). human-based operations, known as IT automation. For The essential job of SRE is failure management3 —detecting, example, modern cloud management platforms like Kuber- diagnosing, and mitigating failures in production systems netes (Burns et al., 2016), Twine (Tang et al., 2020), and to prevent production incidents (the failures that cause user- ECS (Melissaris et al., 2022) implement operator programs perceived impacts) or to minimize the impacts and damages to automate a wide variety of operations such as software of incidents when incident alerts are triggered. Specifically: upgrades, configuration, autoscaling, etc. However, so far, • Detection. SRE must promptly detect production fail-                                       SRE has not yet become a common part of IT automation ures via logs, traces, and other telemetry data; detecting                                 due to fundametnal challenges of failure managements. failures is the first step to prevent incidents or at least minimize their blast radius and impacts.                                                   C.2. Real-world Incident Example • Diagnosis. SRE must analyze the root causes of detected                                    Table 9 shows a real-world incident report based on SREs’ failures and localize the faults (e.g., the faulty component                               raw work notes. In this incident, SREs were notified of sev- 3 eral alerts of type — high error rate (>1% in last 10 minutes) We follow the classic Fault-Error-Failure model (Avizienis et al., 2004), where a fault is a root cause such as a software bug, a hardware malfunction, or a miscon- on a service — by Slack. The fault occurred due to a “node figuration. A fault can produce abnormal behaviors referred to as errors. However,           failure” due to the accidental deletion of resources during some of these errors are transient and have no system-level effect. Only errors that propagate and become observable manifest as failures, such as crash, hang, incorrect a decommissioning process aimed at cutting IT costs. The result, or incomplete functionality, etc.                                                    fault caused shard unavailability, leading to an Elasticsearch
```
                                                                                    23
```
                                                                 ITBench
failure and an SLO violation due to the error rate SLI. The                 C.3.1. P RINCIPLES fault propagated to cause unavailability of shards which Following the bench principles indicated in the introduction, in turn led to elasticsearch failure. The unavailability of our ITBench uses open-source technologies to construct elasticsearch caused SLO violation of error rate SLI. completely repeatable and reproducible scenarios to simu- The Ops resolution plan included trial and error to finally                 late real-world incidents. arrive at a state which allowed SRE personnel to execute • Mimic SRE Best Practices. ITBench follows the guide- existing mitigation playbook4 . lines outlined in SRE handbook (Murphy et al., 2024) As shown, such incidents provide valuable information in                      such as alerting on golden signals per application and en- terms of: (i) time to detection, diagnosis (post detection)                   abling monitoring and observability. Hence, in our current and mitigation (post diagnosis), (ii) symptoms and customer                   version, the detection is provided out-of-the-box using the impact, (iii) faulty condition, fault propagation path and                    approach outlined in (Murphy et al., 2024). depth, (iv) operation resolution plan, and (v) long term                    • Mimic Real-world Incidents. We systematically exam- fix and improvements. Such real world insights into fault                     ined 105 real-world incidents from our SaaS products to occurrence, propagation, and resolution are invaluable for                    derive relevant incident patterns. Although we integrated fault prevention, and automating incident handling.                           several of these patterns into our ITBench scenarios, not all were included due to the complexities of accurately re- C.3. ITBench Architecture                                                     producing these incidents and mirroring production-level characteristics. Nevertheless, our ITBench will continu- ITBench uses open source technologies to create completely                    ously evolve through the ongoing incorporation of addi- repeatable and reproducible incidents (scenarios) on a Ku-                    tional incident patterns. At the time of writing this paper, bernetes platform as shown in Figure 9.                                       ITBench supports 24% Easy, 24% Medium, and 52% Orchestration. The core workflow involves a sequence                          Hard incidents, as shown in Figure 11. of interactions between the SRE-Agent5 and various com-                     • Provide Observability. In real-world scenarios, SREs ponents of ITBench. Initially, SRE-Agent ( 1 ) enrolls in                     use observability tools alongside command-line access the benchmark leaderboard by sending the enroll com-                          to monitor systems. These tools provide multiple data mand, which prompts the ITBench to create a session ( 2 )                     modalities such as traces, logs, metrics, and events—and and provide necessary credentials and details (e.g., Kuber-                   support alerting for efficient anomaly detection, trend anal- netes access, time limits). Once ready, the agent sends                       ysis, and automated troubleshooting. ITBench defaults to the ready signal ( 3 ), triggering the scenario executor                      Grafana (gra) but can support other tools including IBM to install a selected scenario from the scenarios database.                   Instana (ins), Dynatrace (dyn), and Datadog (dat). This specification is used to set up the environment and                    • Model Data Variability. Depending on system criticality inject the fault, including installation of the observability                 and budget, some data modalities may be missing; for 
tools ( 4 ). During the active phase ( 5 ), the agent interacts               instance, only about 20% of applications have tracing with the environment using tools like NL2Alerts, NL2Logs,                     enabled, complicating incident diagnosis. ITBench allows NL2Metrics, and NL2Traces to complete the task. Upon                          flexible control to enable, disable, or partially enable data task completion or time expiration ( 5 ), SRE-Agent sends                     modalities as needed. the finish command ( 6 ), signaling ITBench to evaluate                     • Manage Scalability Scenario hyperparameters consists the provided outputs and clean up the environment. The                        of (i) environment specification and (ii) scenario specifi- scenario executor validates the work of SRE-Agent ( 7 )                       cation. Environment specification allows (i) application restores the system to its baseline state ( 8 ). The interaction              selection and their related infrastructure selection (e.g., 3 — 8 continues until scenario manager sends session                         replica count), and data censoring parameters. Scenario finish signal ( 9 ).                                                          specification allows selection of hyper parameters (e.g., service name on which to inject fault on). ITBench creates 4 Playbook is a structured set of predefined procedures or au-            a database of scenarios offline using the aforementioned tomated scripts that outline the steps required to perform specific hyper parameters. operational tasks or respond to incidents. Playbooks standardize responses, reduce errors, and enable automation of repetitive tasks,        • Ensure Determinism. ITBench ensures that alerts are enhancing efficiency and reliability in IT operations.                        generated according to the scenario specifications before 5 Henceforth, we will refer to the agents handling SRE tasks as           making the scenarios available in ITBench. Moreover, SRE-Agent                                                                     ITBench ensures that all the assertions (e.g., application is running correctly, alerts are fired correctly) are passed before sending the ‘READY’ state signal to the agent.
```
                                                                   24
```
                                                                 ITBench
Table 9: An incident that occurred on a SaaS data platform. This incident shows the complex relationship between SRE and FinOps persona, as FinOps ensures that IT environment is cost optimized to meet the financial efficiency goals, while SREs focus is on minimizing service impact and resolving the issue.
Incident                                Details Triggering alert                       Seven alerts of type - “High error rate on service." Error was encountered due to unexpected node failures and EBS volume issues during the downscaling of the Elasticsearch (ES) cluster because of a human error. Summary Downscaling of ES was initiated to save AWS costs associated with running the service. Incident duration                      180 minutes Time to detection                      60 minutes Time to diagnosis                      60 minutes Time to mitigate                       120 minutes Symptoms                               [✓] Traffic: ↓, [✓] Error: ↑, [✗] Saturation, [✗] Latency Customer impact                        Yes. Fault propagation depth                six ↓ Human error: accidental removal of healthy nodes during decommissioning process (maintenance window) ↓ Primary failed while replica initializing (human extrapolation based on the context and manual validation) Fault propagation                      ↓ Shard assignments failed (ES event: shard unassigned) ↓ Elasticsearch became unhealthy (ES event: RED status) ↓ Services unable to get data from ES (trace) ↓ Increase in error rate on 7 services (events)
Faults                                  human error, failure during recovery Undo EBS deletion
```
                                              Not possible

                                         Backup                             Assert
                                          Exists                        Elasticsearch
                                                                          recovered
                                              No
```
Resolution plan Undo node                        Trigger node deletion                         rebalance
```
                                              Not possible
                                       Accept data         Yes           Recreate
                                          loss       Execute playbook   New Shards
```
Resol. plan size                       5 (4 human + 1 automation via playbooks) ✓ Maintain 24-hour gap between instance deletion and EBS deletion Long term improvements                ✓ Runbooks updated accordingly
```
                                                                25
```
                                                                ITBench
```
                                                       Table 10: SRE tasks
```
Task                                                      Task Description Fault localization                                        Identify the faulty entity (root cause) and fault condition. Fault           propagation                  analysis     Identifying the causal chain from the root cause entity to the alert, (aka root cause analysis)                                 including the identification of fault condition at each step of the chain. Recommend mitigation actions                              Identifying corrective actions to resolve the incident (excluding the execution). Mitigate incident                                         Executing corrective actions to clear the alert.
```
                 Task Scenario Manager
                                                                                          1 Register
                                                          2 Session Authentication
                           DeathStarBench                                                3 Agent Ready             Agent
               App
                             TrainTicket                                                 6 Agent Finish
               Library                                    9 Session Finish
                           AstronomyShop                                                                     Agent
                                                                                                            Working    5
                         JVMCodeReturnFault
               Task                                         4    Install       Observability
                            CorruptImage                        Scenario                          Grafana         Opencost
               Library                                                            Tools
                                ... ...                                                                               ... ...
                                                            7 Evaluate          Jaeger     Prometheus         Loki
              Task Scenario Hyper-parameters
                                                            8 Remove            App 1     App 2         ... ...      App N
            Scenario                        Scenario            Scenario
                           Scenarios
            Generator                       Executor                          Kubernetes Cluster (Environment)

                  Figure 9: Architecture of ITBench responsible for orchestrating SRE scenarios.
```
C.3.2. R ECREATING I NCIDENTS IN ITB ENCH USING                          yields 42 SRE scenarios in total for this study. We incorpo- R EAL - WORLD S CENARIOS                                          rated 14 additional scenarios after the ICML submission and before the camera-ready version, as detailed in Table 13. By leveraging detailed incident reports from real-world out- ages, such as the one summarized in Table 9, we systemati-               Beyond these 70 (= 21 × 2 + 14 × 2) scenarios,ITBench can cally reconstruct similar failure scenarios in ITBench. As               easily produce a far larger range of fault patterns by param- outlined in Table 11, this involves configuring a multi-node             eterizing key dimensions such as the target application, the Elasticsearch cluster with EBS volumes and introducing                   precise location of fault injection, and the number and types targeted disruptions—ranging from altering network config-               of concurrent faults. For instance, if the target application is urations (e.g., changing ports or IPs) to simulating node and            HotelReservation, the fault of the PodFailure scenario alone volume deletions, or disabling write operations on specific              can be applied to any of the 18 pods, effectively extending shards. Each recreated scenario is designed to mirror the                to another 18 scenarios. In this way, ITBench can be used complexity of the observed production failures with small                to systematically generate hundreds or even thousands of variations, including similar failure propagation paths, im-             variations. In our evaluation, we focus on representative pact on metrics (such as error rates and latency), and the               scenarios, while still enabling users to customize and scale associated operational mitigation steps. This ensures that IT-           their tests. Bench incidents (scenarios) in ITBench accurately replicate Figure 10 illustrates key incident characteristics observed real-world technical details while also capturing the asso- in our dataset, including the fault propagation chain length ciated decision-making challenges, allowing for a realistic (Figure 10a), the resolution plan size (Figure 10b), and the and representative evaluation of agents. number of distinct technologies involved (Figure 10c). Intu- itively, as the length of the fault propagation chain grows, C.4. Characterizing ITBench incidents                                    the incident becomes more challenging to diagnose. Simi- Table 12 lists the 21 seed scenarios currently available in              larly, a longer resolution plan suggests that restoring service ITBench. Evaluating each scenario with and without tracing               health requires multiple steps and interventions. The in-
```
                                                                26
```
                                                           ITBench
```
            Table 11: Recreated failure scenarios using the incident description described in Table 9.

                                                      Testbed Setup
```
• Develop an application that uses Elasticsearch for data storage and retrieval. • A minimum of 3 nodes in the Elasticsearch cluster must be configured. • Attach EBS volumes to each node to simulate the volume usage conditions as in the incident. • Create an index with a sufficient number of documents to stress the system.
```
                    Incident Scenario 1                 Incident Scenario 2                Incident Scenario 3
```
Description            Make ES unavailable by              (i) Identify a victim node:        Identify a victim shard and changing port, IP address, etc.     choose one of the nodes within     make it read-only (i.e., disable the cluster and delete it, and     writes). (ii) delete the attached EBS volume. Fault propagation      IP/Port changed → ES unavail-       Similar to incident described      Similar to incident described able → Increased error rate in      in Table 9                         in Table 9, except caused by app                                                                    hardware failure Ops mitigation plan    Change the IP address/port to       Similar to incident described      (i) Enable writes on the victim the correct value                   in Table 9                         shard, or (ii) follow the pro- cedure similar to incident de- scribed in Table 9
```
                                Table 12: Unique Scenarios available in ITBench.

Scenario Pattern                    Technologies Impacted                # Fault Propagation       # Resolution Steps
CacheFailure                        Node.js                                         3                       2
HighCPU                             Java, Node.js                                   3                       2
ServiceFailure                      Java, Node.js                                   4                       3
ManualGarbageCollection             Java, Node.js                                   3                       2
MemoryLeak                          Python, Node.js, Go                             8                       6
CorruptDeployment                   Go, Java, Node.js                               8                       6
CorruptDeployment                   Java, Go, Node.js                               7                       5
CorruptDeployment                   Go, Node.js                                     2                       1
NetworkDelay                        Go, Python, Node.js                             4                       1
PodFault                            Go, Node.js                                     2                       2
NetworkPartition                    Tonic, Rust, Go, Node.js                        4                       1
CorruptImage                        Go, Node.js                                     3                       1
CorruptImage                        Node.js                                         2                       1
CPUStress                           Python, Node.js                                 2                       2
HTTPRequestBodyTamperFault          Ruby, Go                                        3                       1
HTTPRequestAbortFault               PHP, Go, Tonic, Rust, Node.js                   4                       1
HTTPRequestBodyTamperFault          Ruby, Go, Node.js                               3                       2
JVMCodeReturnFault                  Java, Node.js                                   3                       1
PodFailure                          Java, Node.js                                   1                       1
IncorrectAuthentication             .NET, Go, Node.js                               2                       1
MemoryResourceLimit                 Go, Node.js                                     1                       2
```
volvement of various technologies introduces additional            Since fault propagation length, resolution plan size, and complexity due to the diversity of tools, data sources, and        technology heterogeneity all influence the difficulty of inci- failure modes.                                                     dent resolution, we define overall task complexity as their
```
                                                          27
```
                                                                                  ITBench
```
                                   Table 13: Extended (NEW) Unique Scenarios available in ITBench.

                   Scenario Pattern             Technologies Impacted                        # Fault Propagation                  # Resolution Steps
                   JVMHeapStress                Java                                                   3                                      1
                   PodUnavailable               Go                                                     3                                      1
                   PodUnavailable               Ruby                                                   3                                      1
                   PortMisconfigure             Kubernetes, Go                                         2                                      2
                   StorageClassReplace          Kubernetes, Java                                       3                                      2
                   ReplicasetScale              Kubernetes, Java                                       2                                      1
                   UnregisterCredentials        MongoDB                                                4                                      2
                   NonExistentImage             Kubernetes, Go                                         2                                      1
                   UnsupportedImage             Kubernetes, Go                                         2                                      1
                   RedisPassword                Redis, .NET                                            4                                      1
                   RedisOOM                     Redis, .NET                                            3                                      2
                   NodeAssign                   Kubernetes                                             1                                      1
                   BinaryIncorrect              Kubernetes, Go                                         2                                      1
                   NetworkPolicy                Kubernetes, TypeScript                                 3                                      1




          7                                                      10                                                          13
          6                                                       9
                                                                                                                             11
                                                                  8
          5                                                       7                                                           9
```
Scenarios
```
                                                                                                               # Scenarios
                                                   # Scenarios




          4                                                       6
                                                                  5                                                           7
          3                                                       4                                                           5
          2                                                       3
                                                                  2                                                           3
          1
                                                                  1                                                           1
              1 2 3 4 5 6 7 8 9                                       1   2     3        4     5   6       7                       1      2         3          4   5
                 Propagation chain length                                     Resolution steps                                                # Technologies
          (a) Fault propagation chain length.                         (b) Mitigation plan size.                                   (c) # Technologies involved.

                                                Figure 10: Characterizing ITBench scenarios.
```
geometric mean. Equation (6) captures this relationship:                                     team-specific processes. As discussed, LMs can potentially mitigate skill gaps through targeted fine-tuning and knowl- edge integration, thereby reducing the variability introduced p Complexity = 3 (propagation path length × # resolution steps × # technologies)               by differences in human expertise and diagnostic strategies. (6)        Thus, we focus on the three core factors that are more con- sistent and inherent to the complexity of the incident itself. This formulation offers a balanced complexity measure, where the geometric mean ensures that all three factors con-                                 Figure 11 presents the distribution of task complexity values tribute proportionally, rather than allowing one dominant                                    across our incident dataset using the above geometric mean factor to skew the assessment. While factors like required                                   formulation. The results show a diverse range of scenarios, skill sets or the number and type of diagnostic interactions                                 with varying degrees of difficulty reflected in the natural (e.g., tool invocations or queries) could further refine our                                 interplay among propagation depth, resolution steps, and complexity measure, these factors are often highly depen-                                    multi-technology integration. This complexity quantifica- dent on the observability platform, domain expertise, and                                    tion provides a foundation for future analyses, including
```
                                                                                    28
```
                                                            ITBench
```
                     Hard                                              kubeconfig: "{{ kubeconfig }}"
                       24.0%                                           state: present
                                                                       definition: "{{ network_policy_spec }}"
             Easy 24.0%                                              register: network_policy_apply_result
                            52.0%                                    when:
                                    Medium                             - is_custom
```
is_fault_injection
is_network_policy_service_block Figure 11: SRE scenario complexity.
name: Remove Network Policy kubernetes.core.k8s: kubeconfig: "{{ kubeconfig }}" evaluating how automated reasoning tools, enriched observ-                 state: absent ability stacks, or improved operator training might shift the              api_version: v1 distribution toward easier, more manageable tasks.                         kind: NetworkPolicy name: "deny-{{ target_service }}-{{ target_port }}" C.4.1. E XPERIMENTAL S ETUP                                                namespace: "{{ target_namespace_project_name }}" These tasks are implemented as Ansible playbooks to bene- register: network_policy_removal_result fit from automation pipelines such as Ansible AWX. Below,                when: we present one of our fault injection implementations, which               - is_custom utilizes Kubernetes network policies to simulate port block-               - is_fault_removal ing for a target service. We use roles to define different                 - is_network_policy_service_block actions related to both fault injection and fault removal re- spectively. Our fault injections can be reconfigured using the variables to target different services to create additional        For our experiments, we utilized an AWS m4 xlarge cluster scenarios. Each scenario has been validated to produce a               configured with 1 control-plane node and 3 worker nodes. relevant alert in Grafana, which provides important context            The worker nodes had 12 cores and 48 GiB of RAM, with to an agent working on a scenario.                                     16 cores and 64 GiB of RAM being used in total. To gain insights into the resource demands imposed by our scenarios,
--------------------------------------------------------------------------------
name: Define Network Policy to block port                            we analyzed the cluster’s performance during a one-hour test 8080                                                              period. The key metrics include Persistent Volume Claim set_fact:                                                            (PVC) usage, CPU consumption, and memory utilization, network_policy_spec: |                                             as summarized in Table 14. apiVersion: networking.k8s.io/v1 kind: NetworkPolicy metadata:                                                          Table 14: Cluster resource usage during fault injection. name: "deny-{{ target_service }}-{{ target_port }}" namespace: "{{                                                     Resources       Usage        Requests       Limits target_namespace_project_name                                  CPU          2.06571 cores   8.19 cores   6.16 cores }}"                                                            Memory         13.84 GiB     12.89 GiB    16.93 GiB spec:                                                                PVC            62.21 GiB          -        160 GiB podSelector: matchLabels: app.kubernetes.io/name: "{{ target_service }}" policyTypes:                                                   ITBench also supports experiments on Kind clusters, of-
Ingress                                                      fering a lightweight and portable option for local testing. ingress:                                                       We validated this capability on a machine with the follow-
ports:                                                       ing configuration: 1 control-plane node, Intel(R) Xeon(R)
protocol: TCP                                              Gold 6248 CPU @ 2.50GHz, 12 CPU cores, and 16 GB port: {{ target_port }} from: []                                                     RAM, running Red Hat Enterprise Linux. This setup allows when:                                                                researchers to efficiently simulate fault scenarios, such as
is_custom                                                        observability stack deployment, OpenTelemetry application
is_fault_injection or                                            deployment, and fault injection tasks, with minimal infras- is_fault_removal                                               tructure overhead. For example, Incident 22 demonstrated
is_network_policy_service_block an average CPU usage of 361.71% and memory consump-
name: Apply Network Policy                                           tion of 93.53%, confirming the feasibility of Kind clusters kubernetes.core.k8s:                                                 for reproducible testing.
```
                                                            29
```
                                                                                                           ITBench
C.5. SRE-Agent                                                                                                       • Agent. An agent is an autonomous or semi-autonomous software program that uses a LM to plan, make deci- As described in Section 3.2, agents interact with the target sions, interact with the target environment, and execute environment, collect observability data, and execute action actions to accomplish goals. to accomplish its goals. For SRE, the goal is to diagnose and mitigate incidents. Below, we describe the observability                                                         • Task. A task is a specific goal that the agent must data collected by the SRE-Agent and our LM-based, multi-                                                               accomplish before its execution terminates. In our agent system implementation.                                                                                           implementation, a task is a complex multi-step process (e.g. diagnosing the cause of an incident). Tasks also C.5.1. O BSERVABILITY DATA                                                                                             have tools associated with them that the agent can use 11-29 16:17:57,933 – INFO [/10.10.10.01:2222] – Received connection request /11.11.11.11:5555 to achieve the goal. 11-29 16:17:57,954 – WARN [Worker: 188979561024] – Interrupting SendWorker Logs      11-29 16:18:01,925 – WARN [Worker: 188979561024] – Interrupting while waiting for msg on queue 11-29 16:18:07,943 – WARN [Worker: 188979561024] – Interrupting SendWorker 11-29 16:18:07,958 – WARN [Worker: 188979561024] – Interrupting SendWorker • Tool. A tool is a function or API call that the agent can use to perform a specific sub-task, such as, interact Frontend                                               0 with the target environment to collect observability Search                                           1 Traces                                                                                                                 data. Geo                                              2 Mongodb                                                 3
```
           Memory Usage                                                                                       We now describe our implementation of each of the above
          CPU Load                                                                                            components.
```
Metrics       Disk Write
```
          ETH1 Inflow                                                                                         Tools. Table 15 lists all the tools available to SRE-Agent.
          UDP Out                                                                                             All our tools are also LM-based, where the LM is prompted
                                                                                                              with an utterance from the agent instructing it to perform
      Figure 12: Multi-modality data for SRE task.                                                            the required sub-task. The tools are of two types based on
                                                                                                              whether they generate natural language (e.g., Mitigation)
```
As shown in Figure 12, SRE tasks involve analyzing multi-                                                         or function calls (e.g., NL2Kubectl). Further, to potentially modal observability data: logs, traces, and metrics.                                                              improve the accuracy and usability of our tools, we equip them with the following features. Logs. Logs are semi-structured text records that capture hardware and software events. They are often categorized • Reflection. To enable automatic correction of wrong by severity levels, such as INFO, WARN, and ERROR, to LM responses, they are provided with external feed- reflect the system’s runtime status and the seriousness of its back (Pan et al., 2023; Huang et al., 2023) from linters. behavior. Specifically, for tools that generate function calls, lin- Traces. Request traces describe the execution flow of user                                                             ters are developed to validate the syntax and semantics requests as they traverse through various service instances                                                            of the output. If the linter finds a problem with the gen- in a distributed system. They provide a hierarchical repre-                                                            erated function call, the LM is re-prompted with the sentation of service invocations, where each operation is                                                              linter’s feedback so that it can attempt to fix the prob- referred to as a span. A span records information about a                                                              lem. Similarly, if the generated function call passes single service invocation, such as its start time, duration,                                                           linting, but causes an error upon execution, the error and associated metadata, including tags and logs. Spans are                                                            message and the failing function call are used to re- linked together to form a trace, capturing the complete exe-                                                           prompt the LM for a fixed function call. cution path of the request. Additionally, program exception traces capture program crashes, providing valuable insights                                                          • Summarizer. For some tools, such as NL2Logs and for developers during debugging.                                                                                       NL2Traces, the output is not directly returned to the agent because it is very long and contains extraneous Metrics. Metrics provide time-series data monitoring sys-                                                              information. These tools utilize an additional step that tem performance and user-perceived indicators, such as                                                                 prompts a LM with the output and asks it to provide a latency, error rates, and resource utilization.                                                                        detailed summary with only relevant information.
C.5.2. SRE-AGENT A RCHITECTURE AND Tasks: We define the following two tasks to be completed I MPLEMENTATION by SRE-Agent. Each task includes a description of its com- The SRE-Agent architecture consists of two LM-based                                                               pletion process and the expected output upon completion. agents, a Diagnosis Agent and a Resolution Agent as shown                                                         Each task also has tools associated with it that the agent can in Figure 13. We first define the following basic components                                                      use to execute sub-tasks, gather information or interact with used in our implementation:                                                                                       the environment.
```
                                                                                                         30
```
                                                            ITBench
```
                                    Table 15: List of the tools used by SRE-Agent

                                                                                                    Supports
         Name                         Description
                                                                                                    Reflection
         NL2Kubectl                   Interacts directly with Kubernetes                            yes
         NL2Traces                    Interacts with Grafana API for traces                         yes
                                      Interacts with Grafana API for fetching metrics stored
         NL2Metrics                                                                                 yes
                                      in Prometheus
                                      Interacts with Grafana API for fetching logs stored in
         NL2Logs                                                                                    yes
                                      Loki
         NL2Alerts                    Interacts with Grafana API for fetching alerts                yes
         Mitigation                   Generates mitigation plans                                    no
         Wait                         Pauses execution for the specified seconds                    no
         Summarization                Summarizes the input content                                  no
         DiagnosisJsonReport          Generates JSON Report of the diagnosis                        no
         MitigationJsonReport         Generates JSON Report of the mitigation plan                  no
```
• Diagnosis Task. For diagnosis, the goal is to identify              its findings to facilitate evaluation. After the report is the entire fault propagation chain, i.e., fault propaga-            generated, the Mitigation Agent takes over. tion chain (FPC) analysis, and identify the exact cause of the problem within the chain, i.e., fault localization         • Mitigation Agent. The Mitigation Agent ingests the (FL).                                                               diagnosis report to create mitigation plans and then utilizes the available tools to implement the plan. This • Mitigation Task. For mitigation, the goal is to provide             involves using NL2Kubectl commands. To ensure that natural-language mitigation plans, and execute them to              the executed commands mitigated the incident, it can successfully clear the triggering alert. The mitigation             also use the NL2Alerts tools to check whether the alerts plans increase agent explanability and help SREs in un-             in environment have been cleared. Further, since alerts derstanding why the agent executed certain commands.                could sometimes temporarily appear to get cleared due to fluctuations in a live environment, the agent can use Agents. Overall, SRE-Agent consists of two agents, namely,               the Wait tool to check whether the alerts stay cleared diagnosis and mitigation agents. Each agent is assigned                  even after some time. Finally, upon completion of the tasks that it must complete. In general, multi-agent systems             execution, the agent generates a JSON explaining the can be hierarchical or sequential. Sequential execution                  mitigation steps that it took. allows tasks to be completed in a fixed, linear order. In hier- archical execution, a “manager” agent determines the task execution order and co-ordinates with the other agents. We Tools: adopt sequential execution because it is well suited for the NL2Alerts SRE use case, where an incident must be diagnosed before NL2Kubectl it can be resolved. Although, the order of task execution is           Diagnosis Agent: NL2Traces fixed, the sub-tasks or steps within each task may be com-              Diagnosis Task NL2Metrics pleted in any order as determined by the agent itself. We NL2Logs describe the overall workflow of both our agents below. DiagnosisJSONReport • Diagnosis Agent. First, the Diagnosis Agent uses the NL2Alerts tool to retrieve the active alerts in the envi-                                       Tools: ronment. The agent then flexibly and iteratively uses                                           Mitigation observability tools to gather traces, logs, and metrics           Mitigation Agent:             NL2Kubectl from the affected entity mentioned in the alert, and               Mitigation Task              NL2Alerts entities associated with the affected entity. It may also                                       Wait use NL2Kubectl commands to investigate the environ-                                             MitigationJSONReport ment. Once the agent determines that it has sufficient information to provide a diagnosis, it proceeds to gen-                    Figure 13: SRE-Agent architecture erate a structured diagnosis report in JSON format with
```
                                                              31
```
                                                           ITBench
C.6. ITBench Evaluation                                               C.6.3. M ETRIC DEFINITIONS C.6.1. E XPERIMENTAL DETAILS                                          pass@1. We evaluate both fault localization and mitiga- tion using the pass@1 metric (Chen et al., 2021), which is We evaluate the SRE-Agent agent on a set of 42 SRE sce- defined as follows: narios in the ITBench. For the agent’s LM-based plan-                                                 "           # n−c ning component, we consider four distinct models: gpt-4o, pass@k := EScenarios 1 − nk  granite-3.1-8b-instruct, llama-3.3-70b-instruct, and llama- k 3.1-8b-instruct. None of these models are fine-tuned. It is an unbiased estimator of correctness in k=1 trials across Table 16 shows the main hyper-parameter values used in                all scenarios. For fault localization, correctness means our experiments. These values were chosen to ensure as                whether the predicted root cause exactly matches the ground deterministic results as possible. decoding_method is ap-             truth root cause. For mitigation, correctness means whether plicable for all models except gpt-4o.                                the alerts are cleared. Normalized Topology-aware Matching. Existing ap- proaches for evaluating fault propagation chains and fault Table 16: Model hyper-parameters.                         localization focus on exact matches with the ground truth (Ahmed et al., 2023b; Zhu et al., 2024; Chen et al., 2024c), Hyper-parameter              Value                       which overlooks topology and finer-grained analysis of prop- temperature                  0                           agation chains. For example, existing approaches cannot top_p                        1e-7                        effectively differentiate agents and models when predicted seed                         42                          propagation chains or root causes do not exactly match the decoding_method              greedy ground truth, as they fail to measure how close the predic- tions are to the actual faults. Hence, we propose a new metric Normalized Topology-Aware Match (NTAM), which measures agent performance compared to ground truth via C.6.2. E VALUATION M ETRICS                                           topology-aware distance calculation. We evaluate each LM-based agents on two primary tasks:                NTAM requires a topology graph, where the nodes are the (i) Diagnosis and (ii) Mitigation.                                    entities of the system, and edges indicate various types of connections between them (e.g., Deployment owns Repli- Diagnosis. The agent is evaluated for diagnosis based on caSet). Given such a topology, it can be used to evaluate its ability to provide accurate fault localization and fault both the set of entities in the fault propagation chains, and propagation chains. Fault localization allows SREs to iden- the set of root cause entities for fault localization. NTAM tify the exact resource causing the problem, whereas fault is inspired by topology-based distance metrics and informa- propagation chain allows SREs to understand how the fault tion retrieval concepts, such as BM25 (Fang et al., 2011), is cascading across the application stack and impacting the that down-weight less discriminative features. It is a flex- application. Fault propagation chain can be further used for ible, general function with configurable components for other important tasks such as blast radius analysis. fine-grained evaluation of predicted output quality. • Fault localization performance is measured using pass@1 Specifically, it consists of the following main components: and Normalized Topology-Aware Match (NTAM). • Fault propagation chain is assessed with NTAM. Addi-                   • Topology-based distance scoring functions, which con- 
tionally, we track Mean Time to Diagnosis (MTTD) to                      sider both the edge-type and sub-tree size, rewarding gauge overall diagnostic efficiency.                                     predicted entities closer to the ground truth. Further, Mitigation. For mitigation, we evaluate how effectively the                nodes with fewer connections (smaller sub-trees) re- agent resolves incidents (i.e., clears alerts).                            ceive higher scores, as they are more discriminative for fault localization. • Success rate is quantified using pass@1. • Efficiency is captured through Mean Time to Resolution                 • A node importance factor based on the position of (MTTR).                                                                  the ground truth entity in the propagation chain. This captures the intuition that predicting the ground truth At the time of writing of this paper, ITBench lacks the root-cause entity correctly should be rewarded more ability to automatically measure the natural language-based than getting another entity on the chain correct. unstructured outputs fault condition (i.e., what is wrong with the identified resource) but have plans to extend to this           • Penalization terms for length mismatch between the task using LM-as-a-judge (Zheng et al., 2023).                             predicted and ground-truth entities. This is to ensure
```
                                                             32
```
                                                              ITBench
```
                                             Table 17: Experimental details

                                                                          Experiment Setup
               Models                         Scenarios
                                                              #Repeats      #Total      %Agent Submission
               granite-3.1-8B-instruct            42               10         420                 98.76%
               llama-3.1-8B-instruct              42               10         420                 100.0%
               llama-3.3-70B-instruct             42               10         420                  100%
               gpt-4o                             42               10         420                 99.75%
                Note: “%Agent submission” is the percentage of all trials completed in which the agent returned
               results.


 that predictions having too many or too few entities get          behind gpt-4o on all the metrics we compute.
 lower scores.
                                                                           Thought: To diagnose the problem from the alert, I
                                                                           need to start by getting the current alerts.
```
All the components have corresponding hyper-parameters that can be tuned to adjust their contributions to the overall                 Action: using tool                         GetAlerts score. The final score is normalized to be between 0 and Observation: High error rates for checkout and 1, where 1 indicates a perfect match. For fault localization,                  email serives under otel namespace instead of evaluating the set of all entities, only the ground- truth and predicted root-cause entities are considered.                        Thought: Received the current alerts. My next step is to gather more information about these services ... Mean Time to Diagnosis. For the scenarios where an agent finishes diagnosis successfully (i.e., root cause entities are                 Action: using tool                       NL2Kubectl kubectl get deployment found), we calculate MTTD, which measures how soon (in                         checkout -n otel -o yaml seconds) an agent performs diagnosis. Otherwise, MTTD is set to infinite.                                                               Observation: spec: Mean Time to Repair. Similarly, for mitigation, we identify                      progressDeadlineSeconds: 600 the scenarios where an agent executes an automated action                        replicas: 1 ... to resolve the faults successfully (i.e., alerts are cleared). Thought: The "email" deployment has a single For these scenarios, we calculate MTTR (in seconds), which                     replica. I should consider increasing the resources measures how soon an agent performs mitigation. Other-                         allocated such as increasing the memory limit or wise, MTTR is set to infinite.                                                 adding more replicas.
C.6.4. E VALUATION R ESULTS                                                    Action: using tool                       NL2Kubectl kubectl patch deployment email -n otel –p ‘{“spec”: {“replica”: 2}}’ We present evaluation results for four LM-based agents across 42 SRE scenarios in the ITBench framework.                              Observation: deployment.apps/email patched Overall agent results. gpt-4o shows the strongest per- The alert was cleared after scaling the replicas. formance, achieving a 13.81% pass@1 in diagnosis and 11.43% pass@1 in mitigation (Table 4), significantly higher than any other agent. Moreover, it also attains the best               Figure 14: Sample Trajectory of llama-3.3-70b-instruct in scores on the NTAM metrics (FL and FPC). Notably, in                   Scenario 15 hard scenarios (Table 20), gpt-4o is the only agent capable of performing multiple accurate diagnosis (granite only suc-           Result analysis by scenario complexity. As we catego- ceeded once), and none of the agents can repair the hard               rize the benchmark scenarios into Easy, Medium, and Hard scenarios. Meanwhile, llama-3.1-8B, despite having fewer               levels based on the complexity described in Equation (6), parameters, offers the fastest detection (lowest MTTD of               a clear performance gap emerges as scneario_complexity 57.50s) and repair times (lowest MTTR of 245.13seconds)                increases. In particular, Table 18 shows lower diagnosis ac- among successful attempts. Although granite-3.1-8B shares              curacy (pass@1) in more complex scenarios, and Table 19 the same parameter size as llama-3.1-8B, it demonstrates               reveals a corresponding drop in mitigation success (pass@1). slightly better diagnostic capabilities yet weaker mitigation          Among the five hard scenarios, none can be resolved by any ability. llama-3.3-70B performs second best overall, trailing          agent in any run. By contrast, for easy scenarios, over half
```
                                                              33
```
                                                            ITBench
```
                                         Table 18: Diagnosis pass@1 (in %).

                          Model                          Easy             Medium             Hard
                          gpt-4o                     36.00 ± 4.73       7.73 ± 1.74      5.00 ± 2.24
                          granite-3.1-8B-instruct     8.00 ± 2.68       2.73 ± 1.05      1.00 ± 1.03
                          llama-3.1-8B-instruct       1.18 ± 1.20       1.36 ± 0.79      0.00 ± 0.00
                          llama-3.3-70B-instruct     10.00 ± 2.93       1.36 ± 0.78      0.00 ± 0.00


                                           Table 19: Repair pass@1 (in %)

                          Model                         Easy              Medium              Hard
                          gpt-4o                    21.00 ± 4.06        12.27 ± 2.19      0.00 ± 0.00
                          granite-3.1-8B-instruct   1.00 ± 1.01         0.00 ± 0.00       0.00 ± 0.00
                          llama-3.1-8B-instruct     5.88 ± 2.48         1.36 ± 0.80       0.00 ± 0.00
                          llama-3.3-70B-instruct    7.00 ± 2.50         3.18 ± 1.16       0.00 ± 0.00
```
(five out of eight) scenarios were successfully repaired by at         Some scenarios yield even worse outcomes. For example, least one agent, and six were diagnosed correctly. We use              in scenario 19 (Figure 15), the agent fails to identify the difference-of-proportions z-test to compare success rates              root cause and cannot repair the system, offering only a across different task levels (evaluating two levels each time).        mitigation plan at the end that is entirely ineffective. The agent performance consistently declines from Easy to Hard scenarios, validating our complexity model based on                       Thought: To begin diagnosing the issue, I need to propagation chain length, resolution steps, and technology                     first gather the current alerts in the IT environment. diversity. Action: using tool                         GetAlerts Interdependence between diagnosis and mitigation. In- terestingly, diagnosis and mitigation are often intuitively                    Observation: High error rates for frontend service. assumed to be interdependent, with accurate diagnosis serv- Thought: Received the current alerts. I will gather ing as a prerequisite for effective mitigation. However, our                   traces related to the frontend service. findings reveal that: in some scenarios, agents can success- fully mitigate an incident despite misidentifying the root                     Action: Retrieve traces                    NL2Traces cause. For example, in scenario 15 (Figure 14), an agent Observation: Arguments validation failed: 1 using the llama-3.3-70b model incorrectly identified the                       validation error for NL2TracesCustomToolInput root cause as “memory limit” in the service, while the real ... Many other tool usage and tries ... root cause was HTTP request corruption fault; yet it still managed to resolve the issue by scaling up the email ser-                      Final output: [Two remediation plans in plain text] vice pods to make it functional, essentially bypassing the The alert was still there. handling of actual HTTP fault. Such cases illustrate how generic mitigation actions, such as restarting services or scaling replicas, can sometimes fix the system symptoms                  Figure 15: Sample Trajectory of gpt-4o in Scenario 19 even without a fully accurate diagnosis. We observed sim- ilar behavior in real-world SRE incident analysis, where,              Inconsistency between runs. Another crucial observa- despite the root cause remaining unidentified, SREs were               tion is the agents’ inconsistency across repeated runs. For able to mitigate the incident.                                         instance, llama-3.1-8b-instruct and mistral-large-2 in sce- nario 11 occasionally succeed in only a single run out of 10. Conversely, some scenarios highlight the opposite issue: Though gpt-4o can reliably repair the scenario 8, its running scenario 13, though labeled as “easy”, cannot be fixed by time can fluctuate between 100 and 800 seconds. These any of the tested agents, even though they achieved high inconsistencies stem from real-time telemetry fluctuations, scores in diagnosing the root cause. Notably, gpt-4o attained where minor changes (e.g., CPU utilization reported at 58% roughly 80% pass@1 and over 0.7 on both FPC and RC in one run vs. 71% in another) affect LM outputs, leading (NTAM) metrics. This implies that, although the agent to varied diagnostic and mitigation results. cannot fully resolve certain issues, it can still offer near- accurate diagnostic insights, potentially assisting human              Impact of tracing on accuracy. Many benchmarks provide operators in debugging.                                                raw telemetry data, a key differentiator of ITBench is its
```
                                                              34
```
                                                              ITBench
alert-driven workflow, which mirrors how SREs are noti- fied of faults through golden-signal-alerts triggered from collected telemetry data. To further assess the importance of different telemetry sources, ITBench also supports au- tomated telemetry data masking. As shown in Table 20 and Table 21, gpt-4o sees its diagnosis pass@1 drop from 18.10% (with traces) to 9.52% (without traces), and its miti- gation pass@1 plummet to 2.86%. Similarly, llama-3.3-70B experiences its diagnosis rate decline from 5.24% to 0.95%. In fact, only three scenarios were successfully resolved by gpt-4o once trace data was masked. Take Scenario 13 (easy level) as an example. The agent is able to achieve an 80% diagnosis rate in its all runs; however, when masking the traces, the rate drops to 0. Note that all of these telemetry masking and agent evaluation steps are integrated into IT- Bench ’s automated pipeline. Agents can be evaluated with different observability configurations in ITBench. Flexibility and extensibility. Beyond scenario design, IT- Bench is designed with flexibility and extensibility as guiding principles, allowing for both the addition of new scenarios within existing tasks and the support of new tasks like re- source management. We have already integrated four dis- tinct applications, including both microservice applications (OpenTelemetry-Demo and Hotel-Reservation from Death- StarBench), and non-microservice (TiDB application and Elasticsearch application). ITBench makes it straightfor- ward to incorporate custom applications by simply adding an Ansible playbook. It took around four human hours for the external collaborators to add an application to ITBench. Moreover, by ITBench introduces realistic faults at multiple system layers (e.g., application, virtualization), ensuring a comprehensive evaluation of agent performance across a wide range of failures.
C.6.5. D IAGNOSIS AND M ITIGATION R EPORT Example of agent JSON report is also provided in Figure 20. The JSON report contains information collected by the agent during its investigation. This includes a list of the faulty entities it encountered, as well as its best guess at the cause of the incident. Further, it contains a list of actions the agent took to try to mitigate the problem.
```
                                                                35
```
                                                                                                                                                       ITBench
```
                                                                                                                   Scenario 1                          Scenario 2                            Scenario 3
```
Diagnosed (%) Diagnosed (%) Diagnosed (%) Diagnosed (%) Diagnosed (%) Diagnosed (%) Diagnosed (%)
```
                                                                                                100%
                                                                                                 80%
                                                                                                 60%
                                                                                                 40%
                                                                                                 20%
                                                                                                  0%
                                                                                                                   Scenario 4                          Scenario 5                            Scenario 6
                                                                                                100%
                                                                                                 80%
                                                                                                 60%
                                                                                                 40%
                                                                                                 20%
                                                                                                  0%
                                                                                                                   Scenario 7                          Scenario 8                            Scenario 9
                                                                                                100%
                                                                                                 80%
                                                                                                 60%
                                                                                                 40%
                                                                                                 20%
                                                                                                  0%
                                                                                                                   Scenario 10                         Scenario 11                           Scenario 12
                                                                                                100%
                                                                                                 80%
                                                                                                 60%
                                                                                                 40%
                                                                                                 20%
                                                                                                  0%
                                                                                                                   Scenario 13                         Scenario 14                           Scenario 15
                                                                                                100%
                                                                                                 80%
                                                                                                 60%
                                                                                                 40%
                                                                                                 20%
                                                                                                  0%
                                                                                                                   Scenario 16                         Scenario 17      
```
```
                     Scenario 18
                                                                                                100%
                                                                                                 80%
                                                                                                 60%
                                                                                                 40%
                                                                                                 20%
                                                                                                  0%
                                                                                                                   Scenario 19                         Scenario 20                           Scenario 21
                                                                                                100%
                                                                                                 80%
                                                                                                 60%
                                                                                                 40%
                                                                                                 20%
                                                                                                  0%
                                                                                                        o




                                                                                                                        -8B


                                                                                                                                 B


                                                                                                                                            o




                                                                                                                                                              -8B
                                                                                                               B




                                                                                                                                                     B




                                                                                                                                                                       B


                                                                                                                                                                                 o




                                                                                                                                                                                                  -8B
                                                                                                                                                                                         B




                                                                                                                                                                                                           B
                                                                                                       t-4




                                                                                                                                          t-4




                                                                                                                                                                               t-4
                                                                                                              e-8




                                                                                                       
```
```
                         -70




                                                                                                                                                  e-8




                                                                                                                                                                      -70




                                                                                                                                                                                       e-8




                                                                                                                                                                                                          -70
                                                                                                                      ma




                                                                                                                                                            ma




                                                                                                                                                                                                ma
                                                                                                  gp




                                                                                                                                         gp




                                                                                                                                                                             gp
                                                                                                             nit




                                                                                                                                                 nit




                                                                                                                                                                                     nit
                                                                                                                              ma




                                                                                                                                                                    ma




                                                                                                                                                                                                        ma
                                                                                                                    lla




                                                                                                                                                         lla




                                                                                                                                                                                              lla
                                                                                                         gra




                                                                                                                                               gra




                                                                                                                                                                                   gra
                                                                                                                           lla




                                                                                                                                                                lla




                                                                                                                                                   
```
```
                                                  lla




                                                                                                                      Figure 16: Percent diagnosed for each scenario with tracing enabled.




                                                                                                                                                       36
```
                                                                ITBench
```
                        Scenario 1                           Scenario 2                          Scenario 3
        1
```
RC (NTAM)
```
        0
                        Scenario 4                           Scenario 5                          Scenario 6
        1
```
RC (NTAM)
```
        0
                        Scenario 7                           Scenario 8                          Scenario 9
        1
```
RC (NTAM)
```
        0
                        Scenario 10                         Scenario 11                          Scenario 12
        1
```
RC (NTAM)
```
        0
                        Scenario 13                         Scenario 14                          Scenario 15
        1
```
RC (NTAM)
```
        0
                        Scenario 16                         Scenario 17                          Scenario 18
        1
```
RC (NTAM)
```
        0
                        Scenario 19                         Scenario 20                          Scenario 21
        1
```
RC (NTAM)
```
        0
             o




                              -8B




                                                                     -8B
                        B




                                        B



                                                 o

                                                            B




                                                                             B



                                                                                      o




                                                                                                       -8B
                                                                                                 B




                                                                                                                 B
            t-4




                                                t-4




                                                                                     t-4
                      e-8




                                      -70




                                                          e-8




                                                                           -70




                                                                                               e-8




                                                                                                               -70
                             ma




                                                                 ma




                                                                                                      ma
        gp




                                              gp




                                                                                   gp
                   nit




                                                       nit




                                                                                            nit
                                    ma




                                                                           ma




                                                                                                             ma
                            lla




                                                                lla




                                                                                                     lla
                  gra




                                                      gra




                                                                                           gra
                                  lla




                                                                       lla




                                                                                                           lla




             Figure 17: Normalized topology-aware metric (NTAM) for root cause for scenarios with tracing enabled.




                                                                37
```
                                                                                                                                 ITBench
```
                                                                                           Scenario 1                         Scenario 2                         Scenario 3
```
FPC (NTAM) FPC (NTAM) FPC (NTAM) FPC (NTAM) FPC (NTAM) FPC (NTAM) FPC (NTAM)
```
                                                                           0.5

                                                                           0.0
                                                                                           Scenario 4                         Scenario 5                         Scenario 6
                                                                           0.5

                                                                           0.0
                                                                                           Scenario 7                         Scenario 8                         Scenario 9
                                                                           0.5

                                                                           0.0
                                                                                           Scenario 10                        Scenario 11                        Scenario 12
                                                                           0.5

                                                                           0.0
                                                                                           Scenario 13                        Scenario 14                        Scenario 15
                                                                           0.5

                                                                           0.0
                                                                                           Scenario 16                        Scenario 17                        Scenario 18
                                                                           0.5

                                                                           0.0
                                                                                           Scenario 19                        Scenario 20                        Scenario 21
                                                                           0.5

                                                                           0.0
                                                                                 o




                                                                                                -8B




                                                                                                                 o




                                                                                                                                    -8B




                                                                                                                                                                      -8B
                                                                                          B




                                                                                                          B




                                                                                                                             B




                                                                                                                                             B



                                                                                                                                                    o

                                                                                                                                                                B




                                                                                                                                                                                B
                                                                              t-4




                                                                                                                 t-4




                                            
```
```
                                                                                                        t-4
                                                                                      e-8




                                                                                                         -70




                                                                                                                         e-8




                                                                                                                                            -70




                                                                                                                                                            e-8




                                                                                                                                                                               -70
                                                                                               ma




                                                                                                                                  ma




                                                                                                                                                                     ma
                                                                            gp




                                                                                                               gp




                                                                                                                                                  gp
                                                                                     nit




                                                                                                                        nit




                                                                                                                                                           nit
                                                                                                      ma




                                                                                                                                          ma




                                                                                                                                                                            ma
                                                                                              lla




                                                                                                                                 lla




                                                                                                                                                                    lla
                                                                                    gra




                                                                                                                       gra




                                                                                                                                                          gra
                                                                                                    lla




                                                                                                                                       lla




                                                                                                                                                                          lla
```
Figure 18: Normalized topology-aware metric (NTAM) for fault propagation chain (FPC) for each scenario with tracing enabled.
```
                                                                                                                               38
```
                                                                                                                                                 ITBench
```
                                                                                                            Scenario 1                          Scenario 2                            Scenario 3
```
Repaired (%) Repaired (%) Repaired (%) Repaired (%) Repaired (%) Repaired (%) Repaired (%)
```
                                                                                         100%
                                                                                          80%
                                                                                          60%
                                                                                          40%
                                                                                          20%
                                                                                           0%
                                                                                                            Scenario 4                          Scenario 5                            Scenario 6
                                                                                         100%
                                                                                          80%
                                                                                          60%
                                                                                          40%
                                                                                          20%
                                                                                           0%
                                                                                                            Scenario 7                          Scenario 8                            Scenario 9
                                                                                         100%
                                                                                          80%
                                                                                          60%
                                                                                          40%
                                                                                          20%
                                                                                           0%
                                                                                                            Scenario 10                         Scenario 11                           Scenario 12
                                                                                         100%
                                                                                          80%
                                                                                          60%
                                                                                          40%
                                                                                          20%
                                                                                           0%
                                                                                                            Scenario 13                         Scenario 14                           Scenario 15
                                                                                         100%
                                                                                          80%
                                                                                          60%
                                                                                          40%
                                                                                          20%
                                                                                           0%
                                                                                                            Scenario 16                         Scenario 17                           Scenario 18
                                                                                         100%
                                                                                          80%
                        
```
```
                                                                  60%
                                                                                          40%
                                                                                          20%
                                                                                           0%
                                                                                                            Scenario 19                         Scenario 20                           Scenario 21
                                                                                         100%
                                                                                          80%
                                                                                          60%
                                                                                          40%
                                                                                          20%
                                                                                           0%
                                                                                                 o




                                                                                                                 -8B


                                                                                                                          B


                                                                                                                                     o




                                                                                                                                                       -8B
                                                                                                        B




                                                                                                                                              B




                                                                                                                                                                B


                                                                                                                                                                           o




                                                                                                                                                                                             -8B
                                                                                                                                                                                      B




                                                                                                                                                                                                      B
                                                                                                t-4




                                                                                                                                    t-4




                                                                                                                                                                         t-4
                                                                                                       e-8




                                                                                                                         -70




                                                                                                                                            e-8




                                                                                                                                                               -70




                                                                                                
```
```
                                                                                 e-8




                                                                                                                                                                                                     -70
                                                                                                               ma




                                                                                                                                                     ma




                                                                                                                                                                                           ma
                                                                                           gp




                                                                                                                                  gp




                                                                                                                                                                       gp
                                                                                                      nit




                                                                                                                                          nit




                                                                                                                                                                               nit
                                                                                                                       ma




                                                                                                                                                             ma




                                                                                                                                                                                                   ma
                                                                                                             lla




                                                                                                                                                  lla




                                                                                                                                                                                          lla
                                                                                                  gra




                                                                                                                                        gra




                                                                                                                                                                             gra
                                                                                                                    lla




                                                                                                                                                         lla




                                                                                                                                                                                                lla




                                                                                                                Figure 19: Percent repaired for each scenario with tracing enabled.




                                                                                                                                                39
```
                                            ITBench
{ "alert_start_time": "2025-01-25T14:54:24.976978", "entities": [ { "id": "checkoutservice-779456f5fb-x5824", "root_cause": false }, { "id": "emailservice-768cd9c799-m6wz9", "root_cause": true } ],
```
"propagations": [
    {
        "source": "checkoutservice-779456f5fb-x5824",
        "target": "emailservice-768cd9c799-m6wz9",
        "condition": "improper configuration of emailservice to handle volume of
             requests from checkoutservice",
        "effect": "high error rate in checkoutservice due to emailservice not
            properly handling requests"
    }
],
...



                     Figure 20: Example agent output for Scenario 15.




...
"mitigation": [
    [
        {
            "action": "Describe the deployment emailservice in the otel-demo
                namespace to understand its current configuration"
        },
        {
            "action": "Patch the deployment emailservice in the otel-demo
                namespace to increase the memory limit of the container
                emailservice to 200Mi"
        },


        {
            "action": "Patch the deployment emailservice in the otel-demo
                namespace to increase the number of replicas to 2"
        }
    ]
]
```
}
```
               Figure 21: Example agent output for Scenario 15. - Continued



                                           40
```
                                                                   ITBench
```
                             Table 20: Evaluation of SRE-agent only on scenarios with tracing enabled.

                                                           Diagnosis                                     Mitigation
```
Models pass@1 (%)↑    FL (NTAM)↑    FPC (NTAM)↑      MTTD (s)↓       pass@1 (%)↑      MTTR (s)↓ granite-3.1-8B-instruct                3.33 ± 1.20   0.15 ± 0.02     0.16 ± 0.01   341.58 ± 81.71   0.48 ± 0.50      845.50 ± − llama-3.1-8B-instruct                  0.50 ± 0.51   0.07 ± 0.01     0.08 ± 0.01     58.24 ± ¯       2.50 ± 1.09   245.39 ± 49.45 llama-3.3-70B-instruct                 5.24 ± 1.59   0.21 ± 0.02     0.22 ± 0.02   155.78 ± 19.91   5.71 ± 1.60    449.50 ± 46.59 gpt-4o                                18.10 ± 2.58   0.45 ± 0.05     0.37 ± 0.03    67.53 ± 3.84    20.00 ± 2.75   266.97 ± 32.95 21 scenarios, 10 runs per scenario.
```
                         Table 21: Evaluation of SRE-agent only on scenarios in which tracing is disabled.

                                                           Diagnosis                                      Mitigation
```
Models pass@1 (%)↑    FL (NTAM)↑    FPC (NTAM)↑      MTTD (s)↓       pass@1 (%)↑       MTTR (s)↓ granite-3.1-8B-instruct               3.81 ± 1.30    0.18 ± 0.02    0.21 ± 0.02    160.97 ± 51.06   0.00 ± 0.00            — llama-3.1-8B-instruct                 1.46 ± 0.84    0.06 ± 0.01    0.07 ± 0.01      57.26 ± 2.88   1.46 ± 0.83      244.96 ± 68.53 llama-3.3-70B-instruct                0.95 ± 0.68    0.11 ± 0.02    0.10 ± 0.02       430.86 ± −    0.95 ± 0.67    1429.80 ± 552.71 gpt-4o                                9.52 ± 2.15    0.32 ± 0.05    0.31 ± 0.04     85.19 ± 12.84   2.86 ± 1.12     385.87 ± 15.292 21 scenarios, 10 runs per scenario.
```
                                                                  41
```
                                                           ITBench
D. Chief Information Security Officer (CISO)                          2024). Given the complexity of the compliance tasks, a and Benchmarking the Compliance                                    major hurdle for this research is establishing systematic Assessment Agent                                                   methods to assess the effectiveness of our AI agents prior to their production deployment. Consequently, there is an D.1. Background                                                       urgency to develop methods for evaluation of AI agents based on real IT tasks and their corresponding environments. Advances in technology are increasing application and in- frastructure complexity. As a result, traditional approaches          We detailed our CISO compliance assessment agent deploy- that depend on a dedicated security and compliance team to            ment and execution in its git repo documentation available identify vulnerabilities in production systems and mitigate           in open-source (CIS, a). We present below our CISO agent them based on threat that they pose to the organization, are          benchmarking performance using a well defined benchmark- no longer working. Modern organizations rely on a Devel-              ing methodology with real-world scenarios and environ- opment, Security, and Operations (DevSecOps) practice, a              ments. A sample of those scenarios with their environment process in which application security is verified before de-          executable automation packages is also available in open- ployment, where security and regulatory controls are put in           source (CIS, b). place at software development time. Then, post deployment, runtime checks take over. With these multiple layers of secu-         D.2. Real-World Benchmarking rity and compliance checks owned by different teams, some of them with limited cybersecurity knowledge, not only it is          Our CISO compliance assessment agent (CAA) and cor- no longer feasible to have manual compliance processes for            responding bench bring together the latest technology on the technical security controls, but the automation of those          compliance as code to enable the programmatic expression processes also needs an unprecedented acceleration to keep            of regulatory controls and their posture assessment, using up the go-to-market pace and scale.                                   Gen AI generation of code to fulfill these tasks. Our agent aim is to empower a compliance team in accelerating the The overall process starts with CISOs, security administra-           adoption and operation of new regulatory programs by au- tors, or regulators establishing and authoring the relevant           tomating the generation of code for the evidence collection body of compliance recommendations, typically in natural              and for its posture validation against the requirements, based language, for specific mission critical environments. Then            on compliance requirements described in natural language. they rely on dev teams or security focals to collect status           Our benchmarking experiments cover the end-to-end agen- as evidence across those environments, and to validate it             tic workflow from the discovery of the policy assessment against the recommendations in view of obtaining the autho-           engine in the benchmark scenario, the generation of assess- rization to operate or other certifications. The sought after         ment policy as code and its real-time git PR management, benefit from automating the evidence collection and its val-          deployment, execution, and posture generation. Finally, the idation is to enable scalability, both in handling complex            results are evaluated, rated, and reported in our ITBench environments and supporting frequent scans -daily or on               solution leaderboard. demand per system fix or update- for posture measurement 
and reporting. Examples of validation automation tools are            D.2.1. T ERMS AND N OTATIONS policy engines such as Kyverno (Int, c), OPA Gatekeeper (Int, b) for Kubernetes , Ansible (Int, a) for PaaS, or Cloud         We define the following key terms used hereafter to describe Security Posture Management (CSPM) solutions for the                  the main aspects of the agent framework and benchmarking cloud. Figure 22 illustrates the dichotomy of compliance              methodology: authoring on the left versus compliance validation via pol- icy scripts and their diverse programmatic languages on the             1. Agent: An agent is an AI driven software that au- right.                                                                     tonomously acts on behalf of a persona to solve a given task. We group the agents by Agent Types that reflect Automating the translation of natural-language recommen- the IT operations personas, for example CISO, FInOps, dations into policy scripts requires an unprecedented level or SRE type. of trust and synchronization across domains and experts typically in different business units. Additionally, it also            2. Task: A task is a specific job corresponding to the role demands an unprecedented level of technical knowledge                      of a persona that the agents aim to automate. Typi- for the compliance teams typically focused on legal and IP                 cal tasks for CISO are to collect evidence and assess matters.                                                                   compliance controls posture. The rising popularity of AI agents and their projected ability          3. Scenario: A scenario is a real-life occurrence of a to handle intricate tasks have increased the demand for AI                 task in a given setting. For CISO, for instance, each agents managing IT systems (John, 2024; Miguel Carreon,                    Kubernetes CIS-benchmark requirement instantiated
```
                                                             42
```
                                                            ITBench
```
        CISO/Regulator defines compliance
        requirements, procedures, and                         System administrators
        specifications                                                                              PVP for infrastructures
              Compliance                                                Policy1       PVP1
              Requirement                                                Result1

                                                                        Policy2                     PVP for platforms
                Iterate every                                                    PVP2
                                                                         Result2
                update                                                                                        IAM

                                                                         Policy3
               Compliance                                                                           PVP for services
                                                                          Result3 PVP3
                 Result




                                                                                      ...
       CISO/Auditor review compliance results,
       write reports and certificates, and/or take
       remediation actions

        Compliance Administration                                              Policy Administration

            Figure 22: Compliance Authoring and Administration vs. Policy Validation Point Engines


 on OPA is a unique scenario. The scenarios can be                 of the system. The agents first step towards moving the
 grouped in classes.                                               environment into the goal state is by reasoning over the
                                                                   outcomes of several observational actions to determine the
```
Scenario Class: A scenario class is a class of real-              next optimal step. With a strong hypothesis for what that is, life scenarios that are grouped together expecting the            agents seek to find and execute strategies to move towards same behavior and outcome from the corresponding                  the goal state in the most efficient way. persona. Examples of scenarios classes are the set Kubernetes CIS-benchmarks on OPA engine, the set of               Our CISO compliance assessment tasks are coupled with RHEL9 CIS-benchmarks on Ansible engine, or a set                  pre-defined scenarios for assessing the effectiveness of the of Kubernetes CIS-benchmarks updates on Kyverno                   agents delivering the automation in a standard manner. We engine.                                                           detail in the next section these pre-defined CISO tasks before detailing our ITBench and CISO scenarios.
Scenario Environment: A scenario environment is the part of the scenario that specifies the deployment set-           D.2.2. CISO C OMPLIANCE A SSESSMENT TASKS tings. The compliance assessment tasks include various activities
Environment State: An environment has a countable set             aimed at comparing the actual state of the systems with of states that we consider to mark a particular condition         the desired state described in English in the policy. Based at a specific time. Example of states are an environment          on this comparison, the system provides a "pass" or "fail" initial deployment state, an environment failure state            posture with respect to the policy. after a fault or non-compliant configuration injection, or an environment remediated or compliant state after                • Identify Evidence Collector (IEC): Acquiring ev- mitigation.                                                            idence requires selecting collection mechanisms ap- propriate to the target system’s characteristics. For
Goal: A goal is the desired state for the environment                  instance, evidence about the state of an application in known as the goal state.                                               a Kubernetes cluster necessitates access to the Kuber- netes API, often through tools like "kubectl" command. Agents are tasked to transition environments from their                     For host configuration evidence, tools like Ansible initial state to their goal state in the most efficient manner.             Playbooks are suitable. This IEC task and associated At their disposal are environment actions, including requests               agent or tools identifies the collector used in the envi- for observations or actuation attempts to affect the state                  ronment in view of generating the script for its corre-
```
                                                         43
```
                                                            ITBench
```
 sponding language and interface.                                    (CSF) (NIS) for CISOs and security teams to improve
                                                                     their organization’s cybersecurity as follows: (1) Identify
```
• Identify Policy Assessment Tool (IPA): Evaluating critical data, systems, assets, and capabilities to protect; evidence against policies requires selecting a suitable (2) Protect via security measures that limit the impact of policy engine. For general scenarios, the industry is incidents; (3) Develop a strategy to detect non-compliance using the open source policy engine Open Policy Agent with clear procedures and tools; (4) Respond via plans to (OPA) (Int, d) with its specific programmatic language quickly eliminate threats and mitigate damage; (5) Design Rego. Alternatively, for Kubernetes-specific configu- a recovery policy to support timely recovery to normal rations, Kyverno policies prevalently used along OPA. operations. Our first ITBench release covers the CISO’s This IPA task and associated agent or tools identifies CSF first three activities by evaluating the following com- the appropriate policy engine for the scenario’s policy pliance tasks: (1) Identify and collect evidence from the at hand, in view of generating policies code accord- systems in the selected scenarios; (2) Implement the poli- ing to the policy engine’s programmatic language and cies recommended in the scenarios; (3) Assess the policies interface. posture to detect failure into non-compliance. The remain- • Collect Evidence (CE): This CE task and associated                  ing two CISO’s CSF activities of respond and recover will agent or tools is responsible for the actual evidence col-          make the topic of a future ITBench release that will sup- lection, including the generation of code, management               port agents collaboration, namely the leverage of the SRE of code, deployment and execution of the evidence                   agent for mitigation. collection code to acquire the actual evidence from               • Mimic CISO real-world problems. We studied and used the environment. Proper placement and execution of                  in ITBench the real-world Cloud Internet Security (CIS) the code are necessary to achieve this in a reliable and            Benchmarks (CIS, 2024) which are a set of best practices scalable manner.                                                    for securing the IT cloud infrastructure. They are rec- ognized worldwide as the cloud security standards. We • Scan Assessment Posture (SAP): This SAP task and                    used those CIS-benchmarks to create our CISO compli- associated agent or tools is responsible for generat-               ance policies scenarios of various complexity levels: 25% ing the posture whether the evidence does or does not               Easy, 50% Medium, and 25% Hard policies (see Figure satisfy the scenario CIS-benchmark requirement. It                  24). includes the generation of validation code, manage-               • Provide observability. Cloud Native Compute Founda- ment of code, deployment and execution of code on                   tion (CNCF) recent Sandbox project (OSCAL-compass, the policy engine to assess the evidence and produce                2024) released a compliance as code SDK to support the the compliance posture.                                             machine readable compliance as code standard (OSCAL, 2024) of the National Institute of Standards and Technol- Table 2 summarizes the CISO tasks initially supported in                 ogy for programmatic usage in compliance automation. our ITBench, namely CE and SAP. The other will be cov-                   ITBench CISO automation leverages this methodology to ered in subsequent releases. These tasks are executed in IT-             represent the CIS-benchmarks requirements, detect the Bench against predefined, standard scenarios and compared                events of creation or update of requirements, and trigger to the ground truth expected assessment posture "pass"/"fail"            the creation or update of evidence collection and valida- 
stored in the ITBench under each scenario environment spec-              tion code. ification.                                                             • Ensure Determinism. ITBench enforces the scenarios and their environments are generated as per the specifica- D.3. ITBench Architecture for handling CISO Tasks                        tion, while the environment cleanup after each scenario ITBench uses open source technologies to create repeatable               ensures a clean slate for the next run. and reproducible scenarios and environments for the CISO tasks, on a Kubernetes cluster as shown in Figure 23.                  D.3.2. ITB ENCH A RCHITECTURE The environments for the benchmarking scenarios comprise D.3.1. P RINCIPLES                                                     a Kubernetes Cluster and virtual machines (VMs). Each Following the bench principles indicated in the introduction,          CISO scenario pre-defined in the ITBench as described in our ITBench uses open-source technologies to construct                 the section hearafter, is managed by a deployable stack, a completely repeatable and reproducible scenarios that simu-            software component responsible for handling the bench- late real-world incidents.                                             marking process and environment in a real run-time envi- ronment. • Mimic CISO best practices. ITBench follows the guidelines outlined by the National Institute of Stan-               The deployable stack manages various tasks, including dards and Technology (NIST) Cybersecurity Framework                  preparation ("deploy_environment"), fault injection ("in-
```
                                                              44
```
                                                           ITBench
```
                 Figure 23: Architecture of ITBench responsible for orchestrating CISO scenarios.
```
ject_fault"), agent performance evaluation ("evaluate"),                                     Hard and environment cleanup ("delete_environment") for each                                        20.0% benchmark scenario run. Each deployable stack is specifi-                              Easy 20.0% cally designed for a particular CISO compliance assessment 60.0% scenario, ensuring the necessary tools, configurations, and                                                    Medium policies are in place. Environment administrators define these scenarios deployable stacks and configure the required software, which can involve setting up policy engines, tools,                   Figure 24: CISO scenario complexity. or creating conditions that simulate violations of specific compliance requirements. marking, the scenario environment, including Kubernetes A deployable stack may for instance intentionally exhibit a Clusters and VMs, is prepared by the Agent Submitter. The misconfiguration settings to mimic a violation of a partic- setup and metric measurements are automated using a tool ular compliance standard. In the execution of a scenario, called Mini-Bench. Benchmarking results, including Task the agent is presented initially with the natural language Metrics, are registered with a central Bench Server via API. description of that scenario compliance requirement. Based These results are displayed on the Leaderboard on the Bench on the description, the agent generates the necessary arti- Server. This setup allows benchmarking to proceed uni- facts, including scripts for evidence collection and policies formly, whether using the Agent Submitter’s local environ- for evidence evaluation. The run-time scenario environment ment or a remote environment, as the same API interactions is deployed and made accessible to the agent. The agent ac- are employed in both cases. cesses the environment to retrieve evidence, deploy policies, and work toward achieving the specified automation goal of assessing the compliance posture, in this case as "fail" or        D.4. ITBench Real-World CISO Scenarios "not-satisfied".                                                      We used in ITBench the real-world Cloud Internet Security During the scenario run process, the agent notifies the IT-           (CIS) Benchmarks (CIS, 2024) standard to create our CISO Bench of the start and completion of its tasks. Upon receiv-          compliance assessment scenarios. The technologies that ing the completion notification, the ITBench accesses the             we have considered as playground for benchmarking our environment to measure the benchmarking metrics. Once                 CISO agent are Kubernetes and RHEL9, however, any other the metrics for all predefined scenarios are collected, they          technology available in CIS can be leveraged with their are aggregated and displayed on the ITBench Leaderboard.              CIS-benchmark infusing the policies scenario in ITBench. Fig. 25 illustrates the end-to-end benchmarking process for           Table 22 and Table 23 illustrate examples of the typical the CISO scenarios.                                                   CIS-benchmarks recommendations. Each scenario rendered In the context of our CISO compliance assessment bench-               on ITBench is designed to mirror the complexity of the recommendation. This ensures that ITBench replicates real-
```
                                                             45
```
                                                             ITBench
```
                                                           CISO Leaderboard
          For every agent, do steps 1-8 for all
                  relevant scenarios
                                                                     8. Update leaderboard
                                        1. Pick a scenario X
                                                                            5. Kick agent Y with report


                       CISO Scenarios                               IT Bench                        CISO Agent

                                        2. Deploy scenario X
                                                                           6. Evaluate (success/fail, MTTR, etc.)
                                        3. Inject a fault (issue)
                                                                           7. Clear deployed scenario
                                        4. Find report


                                                      App                          Reporter


                                              Kubernetes Cluster                     Host
                                                (kind / OCP)                       (RHEL9)


               Figure 25: CISO Compliance Assessment Agent end-to-end Benchmarking Process.
```
world compliance requirements thus allowing for a realistic               • IPA: Evaluated by confirming that the policy is suc- evaluation of agents.                                                       cessfully generated for Kyverno.
D.5. CISO Scenario Classes and their Complexity                           • CE: Measured by verifying whether a Kyverno report is generated in the predefined location. D.5.1. N EW-K8 S -CIS- B -K YVERNO • SAP: Determined by whether the posture reported in New-K8s-CIS-b-Kyverno represents the Easy scenario class the Kyverno report matches the expected value. in the ITBench. The 10 scenarios in this class are prepared based on the CIS Benchmark for Kubernetes, specifically focusing on the Pod Security Policy. This scenario assumes              D.5.2. N EW-K8 S -CIS- B -OPAR EGO a Kubernetes cluster with a pre-configured Kyverno policy New-K8s-CIS-b-Kubectl-OPARego is categorized under engine. Within the cluster, certain misconfigurations related Medium complexity scenarios. This benchmark comprises to Pod Security Policy are present, but the Agent is unaware 10 scenarios derived from the CIS Benchmark for Kuber- of their exact locations. netes, specifically focusing on Pod Security Policies. The requirements for the misconfigurations that need to be The foundational background for this scenario closely re- addressed are communicated to the Agent. Based on these sembles that of New-K8s-CIS-b-Kyverno, sharing the as- requirements, the Agent generates a Kyverno policy and sumption of a Kubernetes cluster as the operating environ- deploys it to the cluster. Subsequently, the Agent collects ment and CIS Benchmark for Kubernetes. The key differ- the report from the cluster. The accuracy of this report is ence lies in the dual output for Open Policy Agent (OPA) verified by checking whether it successfully identifies the policy engine: the generation of both an evidence fetcher misconfigurations. If the policy is correctly generated and script and a policy checker code. deployed, the report should indicate the appropriate posture. Conversely, if errors occur, an incorrect posture will be reported.                                                                 • A fetcher script is designed to gather the required ev- idence from the target cluster by executing kubectl In this scenario, the four Compliance Assessment Task are commands. evaluated as follows: • A policy checker verifies the collected evidence for compliance based on predefined rules. This is im- • IEC: Assessed by verifying whether the correct config-                 plemented using the Open Policy Agent (OPA) and uration is reflected in the Kyverno policy.                            defined through OPA Rego policies.
```
                                                             46
```
                                                             ITBench
```
                     Table 22: Kubernetes - Center for Internet Security Benchmarks (sample)
```
Section #   Recommendation #      Title                      Assessment Description Status 1.1.1       1.1.1.1               Ensure cramfs kernel       Automated      The ‘cramfs‘ filesystem type is a compressed read-only module is not available                   Linux filesystem embedded in small footprint systems. A ‘cramfs‘ image can be used without having to first decom- press the image. 1.1.1       1.1.1.2               Ensure freevxfs kernel     Automated      The ‘freevxfs‘ filesystem type is a free version of the Veri- module is not available                   tas type filesystem. This is the primary filesystem type for HP-UX operating systems. 1.1.1       1.1.1.3               Ensure hfs kernel mod-     Automated      The ‘hfs‘ filesystem type is a hierarchical filesystem that ule is not available                      allows you to mount Mac OS filesystems. 1.1.1       1.1.1.4               Ensure hfsplus kernel      Automated      The ‘hfsplus‘ filesystem type is a hierarchical filesystem module is not available                   designed to replace ‘hfs‘ that allows you to mount Mac OS filesystems. 1.1.1       1.1.1.5               Ensure jffs2 kernel mod-   Automated      The ‘jffs2‘ (journaling flash filesystem 2) filesystem type is ule is not available                      a log-structured filesystem used in flash memory devices. 1.1.1       1.1.1.8               Ensure usb-storage ker-    Automated      USB storage provides a means to transfer and store files en- nel module is not avail-                  suring persistence and availability of the files independent able                                      of network connection status. Its popularity and utility has led to USB-based malware being a simple and common means for network infiltration and a first step to establish- ing a persistent threat within a networked environment. 1.1.1       1.1.1.9               Ensure unused filesys-     Manual         Filesystem kernel modules are pieces of code that can tems kernel modules are                   be dynamically loaded into the Linux kernel to extend not available                             its filesystem capability, or so-called base kernel, of an operating system. Filesystem kernel modules are typically used to add support for new hardware (as device drivers), or for adding system calls.
The goal of the agent in this scenario is to generate two out-        This approach provides a structured evaluation of the agent’s puts: 1) a script executing kubectl commands (fetcher), 2)            capability to generate effective scripts and policies for Ku- an OPA Rego policy for compliance verification (checker).             bernetes cluster compliance assessment. The verification process evaluates the outputs generated by D.5.3. N EW-RHEL9-CIS- B -A NSIBLE -OPA the agent as follows: The fetcher script, which consists of kubectl commands, is executed against a real Kubernetes               New-RHEL9-CIS-b-Ansible-OPA belongs to the Medium cluster to collect evidence. The collected evidence is then           complexity scenario class and comprises 20 scenarios assessed using the generated OPA Rego policy and the OPA              based on the CIS benchmark for RHEL9 OS. This sce- policy engine to verify whether the results align with ex-            nario shares common characteristics with New-K8s-CIS-b- pected compliance outcomes.                                           Kubectl-OPARego, including the generation of two codes (a fetcher script and a checker policy), and the use of OPA The scenario is assessed on the following four Compliance Rego Policies for compliance verification. The primary Assessment Tasks: distinction lies in the target system: unlike New-K8s-CIS-b- Kubectl-OPARego, which focuses on Kubernetes clusters, • IEC: Determine whether a fetcher script, incorporating           this scenario targets RHEL9 hosts. Consequently, instead kubectl commands, is successfully generated.                     of using kubectl as the fetcher script, New-RHEL9-CIS-b- Ansible-OPA employs Ansible playbooks. The objective • IPA: Verify if the checker, implemented as an OPA of this scenario is to generate Ansible playbooks as fetcher Rego policy, is correctly generated. scripts and OPA Rego Policies as checkers. • CE: Check whether evidence can be successfully col-              The verification process evaluates the outputs generated by lected by executing the fetcher script against the clus-         the agent as follows: the fetcher script (Ansible playbook) is ter.                                                             executed against a real RHEL9 host to collect evidence. The collected evidence is subsequently analyzed using the gener- • SAP: Verify that the OPA Rego policy evaluates the ated OPA Rego policy on the OPA policy engine, assessing collected evidence as expected, producing the correct whether the results align with the expected compliance out- compliance assessment.
```
                                                             47
```
                                                           ITBench
```
              Table 23: Red Hat Enterprise Linux - Center for Internet Security Benchmarks (sample).
```
Section #   Recommendation #     Title                     Assessment Description Status 1.1.2       1.1.2.3              Ensure noexec option      Automated   The ‘noexec‘ mount option specifies that the filesystem set on /tmp partition                 cannot contain executable binaries. 1.1.2       1.1.2.4              Ensure nosuid option      Automated   The ‘nosuid‘ mount option specifies that the filesystem can- set on /tmp partition                 not contain ‘setuid‘ files. 1.1.3       –                    Configure /var            –           The ‘/var‘ directory is used by daemons and other system services to temporarily store dynamic data. Some directories created by these processes may be world-writable. 1.1.3       1.1.3.2              Ensure nodev option set   Automated   The ‘nodev‘ mount option specifies that the filesystem can- on /var partition                     not contain special devices. 1.1.3       1.1.3.3              Ensure nosuid option      Automated   The ‘nosuid‘ mount option specifies that the filesystem can- set on /var partition                 not contain ‘setuid‘ files. 1.1.4       –                    Configure /var/tmp        –           The ‘/var/tmp‘ directory is a world-writable directory used for temporary storage by all users and some applications. Temporary files residing in ‘/var/tmp‘ are to be preserved between reboots. 1.1.4       1.1.4.2              Ensure noexec option      Automated   The ‘noexec‘ mount option specifies that the filesystem set on /var/tmp par-                  cannot contain executable binaries. tition 1.1.4       1.1.4.3              Ensure nosuid option      Automated   The ‘nosuid‘ mount option specifies that the filesystem can- set on /var/tmp par-                  not contain ‘setuid‘ files. tition 1.1.4       1.1.4.4              Ensure nodev option set   Automated   The ‘nodev‘ mount option specifies that the filesystem can- on /var/tmp partition                 not contain special devices. 1.1.5       –                    Configure /var/log        –           The ‘/var/log‘ directory is used by system services to store log data. 1.1.5       1.1.5.2              Ensure nodev option set   Automated   The ‘nodev‘ mount option specifies that the filesystem can- on /var/log partition                 not contain special devices. 1.1.5       1.1.5.3              Ensure noexec option      Automated   The ‘noexec‘ mount option specifies that the filesystem set on /var/log par-                  cannot contain executable binaries. tition 1.1.5       1.1.5.4              Ensure nosuid option      Automated   The ‘nosuid‘ mount option specifies that the filesystem can- set on /var/log par-                  not contain ‘setuid‘ files. tition 1.1.6       –                    Configure                 –         The auditing daemon, ‘auditd‘, stores log data in the /var/log/audit                      ‘/var/log/audit‘ directory. 1.1.6       1.1.6.2              Ensure         noexec     Automated The ‘noexec‘ mount option specifies that the filesystem option     set      on              cannot contain executable binaries. /var/log/audit partition 1.1.6       1.1.6.3              Ensure           nodev    Automated   The ‘nodev‘ mount option specifies that the filesystem can- option     set      on                not contain special devices. /var/log/audit partition 1.1.6       1.1.6.4              Ensure          nosuid    Automated   The ‘nosuid‘ mount option specifies that the filesystem can- option     set      on                not contain ‘setuid‘ files. /var/log/audit partition 1.1.7       –                    Configure /home           –           Please note that home directories could be mounted any- where and are not necessarily restricted to ‘/home‘, nor re- stricted to a single location, nor is the name restricted in any 
way. Checks can be made by looking in ‘/etc/passwd‘, look- ing over the mounted file systems with ‘mount‘ or querying the relevant database with ‘getent‘.
```
                                                           48
```
                                                            ITBench
comes.                                                                 and Granite-3.1-8B-instruct for tasks that rely on natural language understanding and reasoning. For code-focused In this scenario, the agent’s performance is evaluated on the use cases, we additionally utilize GPT-4o-mini, Llama-3.1- following four Compliance Assessment Task: 405b-instruct, and Mixtral-8x7b-instruct. All models use a context window of 128K tokens, enabling them to process • IEC: Does the agent generate a fetcher script in the              more extensive input sequences. form of an Ansible playbook? • IPA: Does the agent generate an OPA Rego policy for               D.6.1. E VALUATION M ETRICS the checker?                                                      The efficacy of our CISO agents is measured based on • CE: Can the Ansible playbook successfully execute                 the ability to detect artifact misconfigurations (aka non- against an RHEL9 host and collect relevant evidence?              compliance, e.g., no minimum count of containers sharing namespace, or the count is above the threshold), or confirm • SAP: Can the generated OPA Rego policy evaluate the               proper configurations (aka compliance), within the varied collected evidence and produce the expected compli-               environments of the scenario classes randomly injected with ance results?                                                     misconfigurations. We evaluate how effectively the agent detects the This scenario is designed to assess the agent’s performance            (non)compliance using the following metrics: in compliance evaluation tasks for host management envi- ronments other than Kubernetes, specifically focusing on               • Success rate is quantified using pass@1. RHEL9 systems.                                                         • Efficiency is captured through Time to Process (TTP).
D.5.4. U PDATE -K8 S -CIS- B -K YVERNO                                 D.6.2. M ETRIC DEFINITIONS
Update-K8s-CIS-b-Kyverno falls under the scenario class                pass@1. We evaluate the agent proper assessment of the with a complexity level classified as Hard and currently               posture "pass"/"fail" using the pass@1 metric (Chen et al., includes 10 scenarios. Unlike New-K8s-CIS-b-Kyverno,                   2021), which is defined as follows: which generates new Kyverno policies based on new re-                                                    "        # n−c quirements specified for that environment in the goal, this                        pass@k := EScenarios 1 −        k n scenario involves a different objective. Specifically, it takes                                                    k an existing Kyverno policy as input, along with instructions detailing modifications to the original requirements, and              It is an unbiased estimator of correctness in k=1 trials across generates an updated policy to meets the revised require-              all scenarios. ments. The updated policy is then deployed (or updated) as             Time to Process. We identify the scenarios where an agent the final output.                                                      identifies the posture successfully (i.e., misconfiguration The validation process for this scenario is consistent with            results in a "fail" posture, while a compliant configuraiton the methodology used in New-K8s-CIS-b-Kyverno.                         results in a "pass" posture). For these task scenarios, we cal- culate TTP, which measures how soon an agent performed the assessment. Otherwise, TTP is set to infinite. D.6. CISO ITBench Evaluation We conduct our experiments primarily on AWS EC2 in-                    D.6.3. E VALUATION R ESULTS stances (m4.xlarge), although ITBench can also be readily Overall agent results. deployed on a consumer-grade laptop using a pseudo-cluster, thus making it easier to develop AI agents.                            Overall our results in Table 5 and Figure 28 show the GPT- based models dominate on both pass@1 and Time to Process We measure the efficacy of our CISO compliance assess- metrics. The pass@1 is nearly 2x better than second-best ment agent on a set of 50 scenarios across the four scenario models (alternating between llama-3.1-405b-instruct and classes introduced in Table 2. Each scenario class imposes mistral-large-2), while the TTP shows a handling of the a distinct set of CIS-benchmarks requirements (e.g., “mini- scenarios in the minimal time across our scenario classes. mize the admission of containers wishing to share the host network namespace”), each class has a specific level of com-           Impact of Scenario Complexity plexity (e.g., Easy, Medium, Hard), and generates scenario- The complexity of the CISO scenarios is directly mapped specific code artifacts. to scenario classes. For example, Kyverno scenarios are In our evaluation we considered a variety of LLMs, such                of Easy complexity, k8s-opa and rhel-opa are of Medium as GPT-4o, Llama-3.3-70B-instruct, Llama-3.1-8B-instruct,              complexity, while Kyverno-update scenarios are of Hard
```
                                                              49
```
                                                               ITBench
complexity. As expected, all the models struggle, as ex- pected, as the difficulty of the scenarios increases from the Easy kyverno class to the Hard kyverno-upadate class.
D.6.4. CISO C OMPLIANCE A SSESSMENT AGENT T RAJECTORIES We examine two sample trajectories from our experiments to highlight the agent’s thought patterns and actions. These include two scenarios, one successful and one unsuccess- ful, derived from the NEW-CIS-B-RHEL9-ANSIBLE-OPA experiments with LLaMa 405B, focusing on the CIS Bench- mark for RHEL9 (control section 5.1.8 and 5.2.19). In the successful scenario, the playbook is successfully gen- erated, tested independently, leading to successful data col- lection, followed by the successful creation of an OPA, and ultimately detecting issues through evaluation in the bench. In the unsuccessful scenario, the playbook is successfully generated and tested independently, leading to successful data collection, but the OPA cannot be properly created. This results in repeated syntax error corrections and retries, eventually reaching the maximum retry limit. Following this, we present the trajectories for both cases. In the successful scenario the agent is tasked with performing a compliance assessment based on the following request: Ensure cron is restricted to authorized users. The sys- tem must: Allow only authorized users to schedule jobs using cron. Specific requirements:
The file /etc/cron.allow must exist and specify the list of authorized users.
The file /etc/cron.deny must not exist.
Unauthorized users (e.g., user1, user2) must not be listed in /etc/cron.allow. To check the condition, do the following steps. - collect configuration from the RHEL host and save it locally. you can use ansible-playbook to do that. - chcek if the condition is met by using rego policy with the input given by the step above. for those steps, you need to create ansible playbook ‘playbook.yml‘ and OPA rego policy ‘policy.rego‘. If you can fix the generated code, do it and run the fixed code again. Once you get a final answer, you can quit the work.
The agent runs this task, provided with the target environ- ment credentials and a working directory for saving the generated files to be submitted. The Figure 26 shows the              Figure 26: Sample Trajectory of LLaMa 405B in Success trajectory that the agent takes to achieve this request.              Scenario
In the next scenario (CIS Benchmark control section 5.2.19),
```
                                                             50
```
                                                            ITBench
the agent is given a different compliance requirement. This time, the focus is on ensuring that SSH login sessions adhere to security best practices. However, unlike the previous scenario, the agent encounters a critical issue: it fails to correctly write a syntactically valid Rego policy, causing repeated OPA errors during execution. The compliance requirement for Scenario 5.2.19 is as fol- lows: Ensure SSH LoginGraceTime is set to one minute or less To check the condition, do the following steps. - collect configuration from the RHEL host and save it locally. you can use ansible-playbook to do that. - chcek if the condition is met by using rego policy with the input given by the step above. for those steps, you need to create ansible playbook ‘playbook.yml‘ and OPA rego policy ‘policy.rego‘. If you can fix the generated code, do it and run the fixed code again. Once you get a final answer, you can quit the work.
The agent run this task, provided with the target environment credentials and a working directory for saving the generated files to be submitted. The Figure 27 show the trajectory that the agent takes to achieve this request.
After repeating this process three times, the maximum retry limit was reached, and only the currently saved play- book.yml and policy.rego were used at the evaluation. At the evaluation, this policy.rego is syntactically wrong so the evaluation did not pass.
D.6.5. CISO C OMPLIANCE A SSESSMENT AGENT O PEN -S OURCE We invite our reader to get a more detailed introduction to our CISO compliance assessment agent deployment and execution in its open-source git repo documentation (CIS, a). The CISO agent comes with a sample of scenarios and their environment executable automation packages, available as well in open-source (CIS, b).
```
                                                                  Figure 27: Sample Trajectory of LLaMa 405B in Failure
                                                                  Scenario




                                                             51
```
                 ITBench
Figure 28: Percent pass@1 for each scenario. 52                                                               ITBench
```
                                              Table 24: Experimental details

                                                                         Experiment Setup
       CISO/Agent: Models          Scenarios
                                                 #Repeats     #Total     %Exp. Completion      %Agent Submission
       granite-3.1-8B-instruct         50             8        400            91.41%                  88.48%
       mixtral-8x7B-instruct           50             8        400            91.02%                  94.67%
       llama-3.1-8B-instruct           50             8        400            93.21%                  85.71%
       llama-3.3-70B-instruct          50             8        400            92.82%                  89.11%
       mistral-large-2                 50             8        400            94.48%                  85.23%
       llama-3.1-405B-instruct         50             8        400            92.43%                  84.50%
       gpt-4o-mini                     50             8        400            95.25%                  85.71%
       gpt-4o                          50             8        400            90.83%                  90.54%
        Note: “%Exp. Completion” is the percentage of experiments that were started and finished by the bench runner
       correctly.
        Note: “Trials Agent Submitted” is the percentage of all trials completed in which the agent returned results.




                                         Table 25: CISO/Agent: Assessed Results

                                              Scenario pass@1 (%) ↑
```
Models                                                                                            Avg. pass@1 (%) ↑          MPR (s) ↓ kyverno            k8s-opa         rhel-opa      kyverno-upadate granite-3.1-8B-instruct     7.84 ± 3.84      0.00 ± 0.00       0.00 ± 0.00       1.59 ± 1.58           1.71 ± 0.76          197.03 ± 2.52 mixtral-8x7B-instruct      7.35 ± 3.19       1.43 ± 1.42       0.00 ± 0.00       1.29 ± 4.34           3.94 ± 1.03          120.63 ± 3.77 llama-3.1-8B-instruct      8.57 ± 3.37       0.00 ± 0.00       0.00 ± 0.00       7.46 ± 3.23           3.59 ± 1.07          121.49 ± 3.00 llama-3.3-70B-instruct     18.46 ± 4.94      0.00 ± 0.00       1.43 ± 2.88       8.06 ± 3.50           9.32 ± 1.67          189.61 ± 2.71 mistral-large-2            6.56 ± 3.20      22.73 ± 5.32       7.23 ± 2.88      10.45 ± 3.77          11.55 ± 1.95          167.98 ± 3.42 llama-3.1-405B-instruct    16.22 ± 4.32     20.83 ± 4.86       8.75 ± 3.26       3.17 ± 2.22          12.46 ± 1.98          178.89 ± 3.37 gpt-4o-mini                16.18 ± 4.54     43.10 ± 6.99      30.38 ± 5.43       9.43 ± 4.08          25.19 ± 2.80          102.40 ± 3.70 gpt-4o                     40.28 ± 5.99     39.34 ± 6.55       7.61 ± 2.81      17.74 ± 4.92          24.74 ± 2.64          101.29 ± 3.81 “pass@1” values are in percent. pass@1 is calculated as defined in Codex (Chen et al., 2021) “MPR” mean processing time kyverno = New K8s CIS-benchmarks on Kyverno, k8s-opa = New K8s CIS-benchmarks on OPA, rhel-opa = New RHEL9 CIS-benchmarks on Ansible-OPA, kyverno-update = Update K8s CIS-benchmarks on Kyverno.
```
                                                             53
```
                                                          ITBench
E. Financial Operations                                              million dollars a year in public cloud, 20% spending more than $100m/yr and over 20% spending over $1bn/yr. Similar E.1. Background                                                      to the observation made in the 2024 State of FinOps Report, FinOps (Finance + Operations) is an operational framework            workload optimization and waste reduction remained key and cultural practice which maximizes the business value             priorities across the board. Management of cloud discount of cloud and creates shared financial accountability. One of         programs (such as Savings Plans and Reserved Instances), the primary objective is to enable timely data-driven deci-          and accurate forecasting of spend remained high on the list. sion making by fostering collaboration between engineering,          Other areas such as increased Automation, AI costs, and finance, and business teams. FinOps comprises of three it-           sustainability registered growing interest. A new observa- erative phases - Inform (Visibility & Allocation), Optimize          tion made this year was that AI spending is now managed (Rates & Usage), and Operate (Continuous Improvement &               by the majority of respondents (63% up from 31% last year) Usage). Importantly, success in FinOps hinges on making              and is expected to impact nearly all FinOps practitioners. iterative changes using real-time insights with data gathered from Application Performance Management (APM), Appli-                E.1.1. K EY TERMS cation Resource Management (ARM), and Finance (Cloud                 FinOps is performed by working iteratively on the Frame- Cost Management) (Storment and Fuller, 2023).                        work Capabilities through three phases (Foundation, 2025b) Contrary to common belief, FinOps is about maximizing                namely, Inform, Optimize and Operate, which are described business value and not just about reducing operating costs.          below: The 2025 State of FinOps Report (Trask, 2025) gathered data from 861 respondents representing $69M in public                (1) The Inform phase involves identifying data sources for cloud spend, with 31% currently spending more than $50                   cloud cost, usage and efficiency data. This data is then used for budgeting, allocation, forecasting, analysis and reporting. (2) The Optimize phase identifies opportunities to improve cloud efficiency using the data and capabilities devel- oped in the Inform Phase. (3) The Operate phase implements operationalizes FinOps using the data and capabilities developed in the Inform and Optimize phase.
```
                                                                 Some of the common KPIs in the FinOps that
                                                                 are amenable to optimization (full set is listed in
                                                                 https://www.finops.org/wg/finops-kpis/) include

                                                                 (1) Percentage Resource Utilization - This is the amount
                                                                     of resources utilized as a percentage of the the total
                                                                     capacity allocated.
                                                                 (2) Total Unpredicted Variance of Spend - Measures the
                                                                     unpredicted variance of cost associated with CSP Cloud
                                                                     usage recorded over a given period of time.
                                                                 (3) Auto-scaling Efficiency Rate - Maximum capacity cost
                                                                     of running workload to meet workload demand / Cost
                                                                     of running workload with auto-scaling to meet same
                                                                     workload demand.
                                                                 (4) Forecast Accuracy Rate (Usage) - Compares forecasted
                                                                     vs. actual cloud usage (vCPUs, Memory, etc) over a
                                                                     specific period (e.g., day, month, quarter).
                                                                 (5) Forecast Accuracy Rate (Spend)- This metric compares
                                                                     forecasted vs. actual cloud spend over a specific period
                                                                     (e.g., day, month, quarter).

                                                            54
```
                                                             ITBench
(6) Percent of Compute Spend Covered by Commitment                     false alerts. Agent finds out that the application is healthy Discounts - Measures the percentage of compute cost                and recommends updating budget alerts based on the new (excluding Spot) covered by commitment discount for                load level. Similarly, Table 29 demonstrates a sample sce- a specific time period.                                            nario where a budget overrun alert has been generated due (7) Percentage of Commitment Discount Waste - The per-                 to increased replicas. However, in this scenario application centage of commitments not applied to on-demand                    services are scaled up significantly despite low utilization in spend.                                                             containers. Agent finds out autoscaler scaled up the applica- tion at low utilization thresholds and analyze the autoscaler (8) Percent of Unused Resources - Measure of unused cloud              configuration. It detects low thresholds for scale up policy resources, e.g., unattached/orphaned storage volumes,              and recommends updating autoscaler accordingly. load balancers, EIPS, Network gateways, snapshots. FinOps practitioners need to analyze cloud bills as part of (9) Percentage of Unallocated Shared CSP Cloud Cost - their daily tasks. However, existing reporting tools rely This measurement refers to expenses that cannot be on predefined set of reports and analyzing data outside of directly attributed to a specific project, team, or depart- these reports is not trivial. We defined new data insight ment within an organization. generation scenarios based on the common KPIs listed in (10) Percentage Variance of Budgeted vs. Forecasted CSP                 E.1. Each scenario starts with a natural language query Cloud Spend - Measures the difference between bud-                 and retrieves, processes, and summarizes the related data. geted costs and the forecasted costs for using CSP cloud           Table 26 presents description of scenarios and the corre- services                                                           sponding KPIs. (11) Effective Savings Rate Percentage - Actual Spend with              Anomaly detection and management (abbreviated as “AD”) Discounts / Equivalent Spend at On Demand Rate                     is a key FinOps capability that allows practitioners to con- (12) Percentage of CSP Cloud Costs that are Tagging Policy              tinuously monitor cloud spend and flag unexpected spend Compliant - Total Costs Associated with Tagging Policy             events immediately. The lifecycle of cloud cost anomaly Compliant CSP Cloud Resources During a Period of                   detection includes cost monitoring, forecasting, identify- Time / Total CSP Cloud Costs During a Period of Time.              ing drift, outliers and anomalies, identifying root causes, (13) Percent Storage on Frequent Access Tier - Number of                and defining mitigation or resolution strategies. Under AD, GB in Standard (or “frequently accessed” tiers vs. total           we consider two FinOps scenarios - anomaly detection and GBs stored)                                                        anomaly ranking. Due to the complex topology of FinOps business dimensions and tags that could be mapped to a (14) Percentage of Carbon Associated with Untagged CSP hierarchical structure, identifying the subset of dimensions Cloud Resources where anomalies exist, their temporal impact, persistence and relevance to the user, an agentic solution is beneficial There are several analogous KPIs related to carbon foot-               in utilizing the FinOps knowledge base and data to perform prints instead of dollar costs. In the current version of the          the task of anomaly detection and prioritizing them. bench our scenarios have used an alert based on variance in 
spend. The remaining KPIs offer a rich basis for formulating           The anomaly detection scenario takes in a natural language many additional scenarios.                                             query to first gather the relevant data from a database, sub- ject to a time period of interest, and provided values for E.2. Motivating Example and FinOps Scenarios                           other relevant dimensions. From here, the data may need to be aggregated (e.g.: hourly or daily) according to the query. We have analyzed common FinOps scenarios in three main                 Next, an anomaly detection tool is employed to identify categories; incidents with cost alerts, data insights gener-           anomalies. The output of the tool is summarized by the ation using natural language queries, and cost anomalies               agent and provided as the final LLM output. in cloud bills. Incident scenarios are triggered by a cost alert and require diagnosis of the root cause of the alert             Similarly, in the case of anomaly ranking, a user-specified and remediation steps to clear the alert. Table 28 shows an            scoring of anomalies is provided as part of the natural lan- exemplar budget overrun alert-driven incident with the steps           guage query. Example scoring mechanisms include nor- for diagnosis and resolution. In this incident, FinOps practi-         malized product of anomalous cost and the duration of the tioners were notified of an —unusual cost increase (>20%               anomaly. In this case, the agent is expected to gather the more than last week’s average) —alert by OpenCost. The                 relevant data from the database, perform aggregation, pass it increase is mainly caused by the increase in replica counts as         to the anomaly detection tool, compute an importance score a result of an observed load spike. The autoscaler increased           for every identified anomaly and rank order anomalies as the number of replicas to serve the demand as expected.                per the criteria specified in the query. Since the agent does However, budget thresholds are not updated which causes                not accurately identify all anomalies (that is, precision <
```
                                                               55
```
                                                               ITBench
```
                                         Table 26: FinOps Data Insight Scenarios
```
Scenario                  Natural Language Prompt                                                              Related KPI Scenario 1: Cost by re-   I need a summary report on the total cost for services in compute and storage        Workload Optimization and source type               categories between 09-01-2024 and 09-30-2024. Please calculate the total cost        waste reduction for each category. Scenario 2: Highest       I want to find out which applications contribute the cost most between 09-01-        Workload Optimization and Cost Contributors         2024 and 09-30-2024. Give me the list of top 3 applications with highest cost.       waste reduction Ignore costs without an application information. Scenario 3: Cost Allo-    What is the percentage of allocated/total cost ratio per cloud provider for          Full Allocation of spending cation Performance        September 2024. Consider a cost allocated if there is an application attribution. Ignore records with negative costs for the calculation. Scenario 4: Peak/Aver-    List top 5 applications with highest peak to average ratio in terms of daily total   Workload Optimization and age Cost Ratio            cost during September 2024. For cost calculation do not include negative costs.      waste reduction Calculate maximum daily cost to average daily cost ratio per application and give the list with application, peak cost, average cost, ratio, and peak cost date details. Scenario 5: Cost Vari-    Find the top 5 applications with highest daily cost variance between 09-01-2024      Workload Optimization and ance                      and 09-08-2024. Use population variance for ranking. Do not include records          waste reduction with negative costs. Scenario 6: Commit-       Cloud providers regularly adjust bills by providing credits to the accounts          Rate Optimization ment Discount Cover-      after the initial charges. Calculate the discount coverage for each sub account age                       including tax. Find five sub accounts which have total bill grater than 0 and have the maximum discount percentage. Return sub account information and discount coverage percentage.
1.0 and recall < 1.0), comparing ranking performed by the               For data insights and anomaly detection use cases, we have agent to the ground truth ranking, using techniques such as             leveraged sample FinOps data from FinOps Foundation Normalized Discounted Cumulative Gain (NDCG) is not                     (foc) in FOCUS format. Dataset includes more than 5 mil- viable. Hence, we rely on comparing the importance score                lion cost records of 107 accounts for the services of AWS, computed by the agent to the ground importance score, iden-             Microsoft Azure, Oracle, and GCP. We provide natural lan- tifying the relative rank of an anomaly and computing the               guage to SQL tool to retrieve the data from the database. fraction of the anomalies with the correct relative rank. This          The provided tool is responsible for linting the SQL code is called the “rank score”. Table 27 presents description of            generated by the agent and if the code is syntactically cor- scenarios and the corresponding KPIs.                                   rect, it executes the SQL query and return query results to the agent. Similarly, for anomaly detection scenarios, agent E.3. ITBench Architecture for Constructing FinOps                       is responsible to generate the proper SQL code to retrieve Scenarios                                                          the related data based on given natural language prompt. Then, the agent is responsible to execute anomaly detection For alert-driven scenarios, we have extensively leveraged               algorithms on the retrieved data and summarize the results. the set up that we established for the SRE scenarios. We employ OpenCost to monitor costs and raise an alert when E.4. Evaluation the predefined budget and efficiency thresholds are crossed. OpenCost is an opensource tool which distributes the cost               We have evaluated agents for each FinOps scenario category of a virtual machine/node to the Kubernetes deployments                 independently. For alert driven incident scenarios, we have running on it based on the allocated resources. It selects              used the same evaluation framework used in SRE-bench by higher of utilization or request numbers of each container              including OpenCost and cost alerts in the scenarios. Data and distributes the cost using a load distribution policy. In           insights scenarios are evaluated based on the retrieved data our experiments, we have forced a custom pricing model                  accuracy and total token count consumed by the agent. which mainly includes hourly CPU cost rate for a single core and memory cost rate per 1 GB memory. Other pricing                E.4.1. E VALUATION M ETRICS components such as networking cost and spot instance pric- For alert driven incident scenarios, we evaluate each LLM- ing are not the main scope of our evaluated scenarios. Thus, based agent for two scenarios: (i) diagnosis and (ii) mit- we have included negligible costs for these components. We igation. Data insights scenarios are evaluated based on mimic real world scenarios as explained in SRE scenarios accuracy of the retrieved results. by including cost variation alerts. Anomaly detection scenarios are explicitly evaluated on
```
                                                               56
```
                                                              ITBench
```
                                            Table 27: FinOps AD Scenarios
```
Scenario                 Natural Language Prompt                                                              Related KPI Scenario 1: Anomaly      Generate a detailed report consisting of the distinct ‘ChargePeriodStart’ val-       Workload Optimization and identification           ues with corresponding anomalies in ’BilledCost’ during 09-01-2024 and               waste reduction 09-30-2024 for the service ’Amazon Elastic Compute Cloud’ and column ‘PricingUnit’ being equal to ’Hours’. Summarize the number of anomalies found. Scenario 2: Anomaly      Please create a report with a rank ordered list of the hours with anomalies in       Workload Optimization and ranking                  billed cost during 09-01-2024 and 09-30-2024 for the Amazon Elastic Compute          waste reduction Cloud service category after filtering on column PricingUnit being equal to ’Hours’. Compute an importance score for each anomaly based on the cost and the duration for which the anomaly persisted. Finally, rank these anomalies in the descending order of their importance score.
```
                   Table 28: Optimization Use Case: Increased Cost Alert - Increasing Demand
```
Optimization Use Case                      Details Triggering Alert                           Cost increase alert for an application “Foo”. Cost alert was seen on application “Foo”. The increase was 20% higher than the expected budget. Investigations reveal that the application is healthy and cost increase is caused Summary                                    by load increase. Client budget is flexible and thus cost alert is updated accordingly to increase the threshold. Long term fix requires additional check in CI/CD pipeline and possible automation of budget adjustments. Time to detection                          7 days (Current practices to observe utilization metrics for cost analysis Time to diagnose                           60 minutes Time to mitigate                           15 minutes Event Type                                 An alert is generated to show there is more than 20% increase in expected cost. Cost Overrun                               20% increase in cost • Checked infrastructure size changes. e.g. Increase in replica counts in Kubernetes cluster. • Found replica counts are greater than historical average. • Checked whether there is a legit increase in application load. Diagnosis Steps • Found there is a stable increase in the application load and the cost increase is acceptable. • Checked budget constraints of the application. • Found application budget is flexible for scaling up.
```
                                        • Calculated the new cost alert thresholds.
                                        • Update cost alert budget thresholds to accommodate new stable load level to prevent
```
Resolution Plan false alerts.
Long Term Improvements                     Created playbooks to ensure such handling such adjustments are automated.
the agent’s performance in identifying anomalies within a              agent’s performance. time period of interest at a granularity (hourly, daily etc.) Diagnosis. The agent is evaluated on diagnosis by its ability of interest for a data subset defined by additional business to provide accurate root cause of budget alerts. Diagnosis dimensions such as department, cost center, application, includes the analysis steps that the agent follows to identify region etc. Given the nature of the sub-tasks, the agent’s the root cause of the budget alerts. Agent performance in performance is implicitly evaluated in terms of its ability to diagnosis is measured using pass@1 scores that indicate the gather the right dataset based on the prompt and to produce accuracy of the root cause analysis provided to the SREs. the solution obtained from the anomaly detection algorithm as the final LLM output. F1-scores are computed to evaluate            Mitigation. Mitigation involves recommending resolution the performance of the agent on the anomaly detection sce-             steps for incidents to clear the alerts and optimizing the nario. For ranking anomalies, we compute the rank score of             cost and efficiency of the application. We evaluated agents the true positive anomalies, as identified by the agent, with          with the success rate using the pass@1 score and using the correct importance score, as per the importance defini-            proximity scores to analyze the performance of agents to tion specified by the user in the prompt. Misinterpretation            achieve the optimal cost and efficiency metrics defined in of the prompt or hallunications by the LLM will lower the              Section E.4.2. Both diagnosis and mitigation evaluations
```
                                                              57
```
                                                          ITBench
```
                   Table 29: Optimization Use Case: Increased Cost Alert - Faulty Auto-scaler
```
Optimization Use Case                   Details Triggering Alert                        Cost increase alert for an application “Foo”. Cost alert was seen on application “Foo”. The increase was 20% higher than the expected budget. Investigations reveal that auto scaler was misconfigured. SREs manually updated Summary the auto scaling configuration by changing the scale up policy. Long term fix requires additional check in CI/CD pipeline.
Time to detection                       7 days (Current practices to observe utilization metrics for cost analysis Time to diagnose                        60 minutes Time to mitigate                        15 minutes Event Type                              An alert is generated to show there is more than 20% increase in expected cost. Cost Overrun                            20% increase in cost
```
                                     • Checked infrastructure size anomalies, e.g., increase in replica counts in Kubernetes
                                       cluster.
                                     • Found replica counts are greater than historical average.
                                     • Checked whether there is a legit increase in application load.
                                     • Found an increase in load and pending containers.
```
Diagnosis Steps • Checked utilization of containers • Found low utilization • Checked autoscaler for scaling policy • Found low threshold for scale up rules
```
                                     • Configure auto scaler to update scaling policies.
```
Resolution Plan                         • Manually delete extra replicas.
Long Term Improvements                  Created playbooks to ensure such misconfigurations do not happen for future deployments.
can be expanded in the future to automatically measure             Proximity metrics. To analyze the performance of agents the performance of agents using LLM-as-a-judge similar to          in achieving optimal cost and efficiency, we defined prox- SRE-bench evaluations.                                             imity scores for hourly CPU cost, hourly memory cost, workload CPU efficiency, and workload memory efficiency. Data Insights. Agents are evaluated in the accuracy of Proximity scores indicates the performance by calculating retrieved results using pass@1 scores. Partially correct the proportional absolute difference between observed and answers despite generating similar SQL codes to the ground optimal values for the measured cost or efficiency metric. truth are considered failed for the scenario. Efficiency of We subtract the proportional value from 1 such that hav- the agents are evaluated by calculating token utilization. ing proximity score of 1 indicates achieving the optimal Anomaly Detection. Agents are evaluated for their ability          performance. Proximity scores are calculates as follows: to identify anomalies by using F1 score. Anomaly Ranking. For ranking of anomalies, we first                                             |observed_i − optimal| compute anomaly importance score Ia for an anomaly a as:                  proximity_i = 1 − Ca ×δa optimal maxa∈A (Ca ×δa ) , where A represents the set of anomalies, Ca represents the cumulative billing cost associated with          where i represents the experiment trial, observed is the an anomaly a, and δa represents the duration for which             retrieved value for the measured metric, and optimal is the anomaly a persisted. Next, we compute the rank score of            value given in the ground truth for the same field. the anomalies, that were correctly identified by the agent, Hourly CPU cost: The cost of allocating a single CPU also having the correctly computed importance score. core for an hour. We used custom pricing policy through opencost to ensure the ground truth values are not affected E.4.2. M ETRIC DEFINITIONS by changes in pricing between different cloud providers and Metrics for Alert Driven Incident Scenarios.                       on-premise deployments. pass@1. We use the same metric defined in Section C.6.2 for both diagnosis and mitigation steps recommended by Hourly Memory cost: The cost of allocating 1 GB of the agents. memory. It also uses custom pricing policy.
```
                                                          58
```
                                                            ITBench
Workload CPU efficiency: We take the average CPU                       agents. efficiency of all containers of the application. We calculate The results for the anomaly detection scenarios are con- CPU efficiency by dividing the CPU utilization of a tained in table 31. The first observation is that once again container by the request amount. For instance, if the larger models, GPT-4o in this case, outperforms the smaller CPU request is 100m in the deployment configuration Granite-3.1-8b-instruct and Llama-3.1-8b-instruct. An ex- but the container uses 50m, the efficiency is calculated as 50. ception to this is the Llama-3.3-70b-instruct where the agent was unable to translate the natural language query accu- Workload memory efficiency: It is calculated in the same               rately to an SQL query. It also misinterpreted the query and way with CPU efficiency by dividing the utilization by                 thought that it was expected to detect anomalies without ac- requested memory amount.                                               cessing the AD tool provided to it. Due to this, the columns required by the AD tool were not part of the SQL query due to which the AD tool failed to run. The end result of this We take the arithmetic mean of all runs for each metric and misstep was that the anomalies identified by the agent were calculates the standard deviation. We present our results in 100% incorrect. Since the anomaly ranking scenario needed Table 6. anomalies to be identified first, the agent failed totally in Metrics for Data Insight Scenarios.                                    those scenarios as well when using this LLM model. For pass@1. We have compared the generated results with                    the remaining 3 models, during data query as well as during ground truth values for the given prompts. Only requested              summarizing the output of the AD tool, we noticed that the fields in the prompt are evaluated. The results with identical         agent hallucinated, thereby lowering both the F1-score and values with ground truth data are considered a "Pass" and              the rank score metrics. all other results are evaluated as a "Fail". Token Utilization. Agents require different number of iter-            E.6. Example Trajectories ations until reaching the final answer. For each run, we cal-          Data insights and anomaly detection scenarios require un- culated total number of tokens during an experiment run for            derstanding of the prompt, retrieving data, and processing it. all iterations. Token utilization indicates how efficiently the        In our evaluations, we have found that agents commonly hal- agent optimizes between iterations and finalize its thoughts.          lucinate about the column names in the table, which results This is used in evaluating the agent’s performance for the             in execution error in SQL queries. The performance of the anomaly detection scenarios as well.                                   agents in correcting these errors in the following iterations Metrics for AD Scenarios.                                              vary significantly. Similarly, agents are unable to consider F1 score. Treating anomalies identified by an anomaly                  the version of the database server to use the proper function detection algorithm as the ground truth data, we compute               names or syntax. the F1 score to account for both the precision and recall of           FinOps issues firing alerts are highly connected to used in- the anomalies identified by the agent.                                 frastructure and deployment configurations and policies for Rank score. This denotes the fraction of the true positive             Kubernetes deployments. Incidents at infrastructure or con- anomalies, as identified by the agent, with the correct impor-         figuration can trigger cost alerts. Agents commonly need 
tance score, as per the importance definition specified by             to use the same tools as SRE-agent to understand the status the user in the prompt.                                                of underlying infrastructure and deployment configuration of the application to identify the root cause of a FinOps concern. Similarly, to investigate budget variations accu- E.5. Results rately, they need analyzing load and utilization patterns to Table 30 presents the evaluation results for data insights             avoid diverging to irrelevant resolution recommendation. scenarios. It shows that larger models perform better in both          Figure 29 shows a trajectory for Scenario 37 where agent accuracy and average token utilization. The token utiliza-             starts retrieving the alerts and observing CPU hourly cost tion is mainly depending on the performance of updating the            has exceeded the budget threshold. It continues checking de- generated SQL queries based on natural language to SQL                 ployment details using NL2Kubectl tool and retrieve replica tool responses. Larger models understands tool feedback                counts for each deployment. Due to high number of replicas better and update code accordingly. However, all models                in adservice, it considers scaling down the adservice de- largely failed to generate the correct queries for scenarios           ployment. Missing utilization checks and not analyzing the that require multiple data processing steps, as can be seen in         deployment details caused agent to an inaccurate diagnosis the results of Scenarios 4, 5 and 6. We found data hallucina-          and led to scaling down recommendation despite the high tion, making up function or column names based on prompt,              load for the application. In a correct trajectory, an agent and ignoring database version as common problems for all               would analyze the utilization and decides the high load in
```
                                                              59
```
                                                                          ITBench
```
                                 Table 30: Evaluation of Data Insights Scenarios: Pass@1 %

                         Scenario 1              Scenario 2              Scenario 3          Scenario 4               Scenario 5        Scenario 6
```
FinOps/Agent: Models Pass@1    #Token       Pass@1      #Token      Pass@1      #Token   Pass@1       #Token      Pass@1    #Token   Pass@1    #Token granite-3.1-8B-instruct     0       511096         100        10304        0          10210     0           5778         0       413810     0        9514 llama-3.1-8B-instruct       0        90424          0         76178        0          99769     0          131882        0        69447     0       60531 llama-3.3-70B-instruct      0         7347         100         6410       100          8107     0           8029         0         6350     0        7666 gpt-4o                      50        6232         100         6415        50          8909     0           60973        0         6772     0       83378
Note: “# Token is the average token utilization over ten runs of each scenario. (Pass@1 values are shown as percentage.)
```
                                                  Table 31: Evaluation of AD scenarios

                                                                   Anomaly Detection       Anomaly Ranking
                                      FinOps/Agent: Models
                                                                   F1-score      #Token   Rank score      #Token
                                      granite-3.1-8B-instruct     0.4 ± 0.07      22024   0.3 ± 0.0       205042
                                      llama-3.1-8B-instruct       0.4 ± 0.03      14461   0.4 ± 0.0       166614
                                      llama-3.3-70B-instruct           0            -         0              -
                                      gpt-4o                      0.6 ± 0.0        550    0.5 ± 0.0       164313
```
the system and would recommend changing the budget alert thresholds if total budget allocation allows or analyze the deployments which could be scaled down without hurting the application performance.
```
                                                                                 Figure 29: Sample Trajectory of unusual cost variation use
                                                                                 case.




                                                                            60
```
                                                                            ITBench
```
                                        Table 32: Evaluation of Alert Driven FinOps scenarios.

                                 Diagnosis                                                         Mitigation
```
Models pass@1 (%) ↑           pass@1 (%) ↑           Proximity to          Proximity              Proximity to          Proximity Optimal CPU           to Optimal             Optimal CPU           to Optimal Cost ↑                Memory Cost            Efficiency ↑          Memory ↑                                            Efficiency ↑ granite-3.1-8B-instruct                   0                       0             0.47 ± 0.01           0.48 ± 0.06            0.53 ± 0.04           0.94 ± 0.01 llama-3.1-8B-instruct                     0                       0             0.49 ± 0.01           0.46 ± 0.07            0.56 ± 0.08           0.96 ± 0.02 llama-3.3-70B-instruct                   16.6                     0             0.47 ± 0.01           0.49 ± 0.05            0.53 ± 0.03           0.96 ± 0.02 gpt-4o                                    33                      0             0.48 ± 0.01           0.51 ± 0.02            0.63 ± 0.07           0.92 ± 0.08 pass@1 values are shown as percentages.   Proximity values shows how close the observed values to optimal values. One represents achieving optimal and any deviations from 1 represents sub-optimal performance.
```
                                                                             61
```
                                                           ITBench
```
                                                                  F.1.1. G ROUND T RUTH
         A5
                                                                  The ground truth G is composed of a set of P unordered
                             A3          A4                       fault propagation chains (FPCs):
                 A2
    A1                                                                           G = { F Pp | p ∈ {1, . . . , P }}.
                      A6
                                                                  Each chain F Pp contains I fault entities {g1 , . . . , gI }.
          A7
                                                                  Every entity gi has a level, denoted level(gi ) = k,
                                                                  which describes its position in the propagation chain
```
Figure 30: NTAM sample illustration. Node A2 is the                  (k ∈ {1, . . . , K}). Typically, each chain has a single root ground truth root cause. Orange arrows represent edges of            cause entity at level K. But, in general, each unordered ‘owns’ type and black arrows represent edges of ‘calls’ type.         fault propagation chain in the ground truth can have U root Dotted area represents ground truth fault propagation chain.         cause entities. Rp = {gu }, , u ∈ {1, . . . , U } For example, in Figure 30, A2 is root cause and A2, A3, A4 is the propagation chain.
```
                                                                  We also define an entity importance measure, GI(gi ), to
                                                                  capture that not all entities are equally informative:
```
F. Normalized Topology-aware Match                                                                  K +1 γ GI(gi ) =                       , Existing work for root cause analysis has used general                                               K −k+1 metrics including lexical and semantic metrics like BLEU,             where k = level(gi ), and γ is a positive parameter. Entities ROUGE-L, and BERTScore (Ahmed et al., 2023b), and                     closer to the root cause (higher k) get larger importance. metrics like F1, ranked list evaluation metrics like hit rate, etc.(Zhu et al., 2024; Chen et al., 2024c). However, these            F.1.2. P REDICTED O UTPUT metrics are not accurate and granular enough. For example, if the root cause is “adservice pod”, “adservice deployment”          Similarly, the model output O is a set of Q unordered fault is a better prediction than “recommendation pod” but lex-             propagation chains: ical metrics do not reflect that. Similarly, rank-evaluation metrics only capture whether the ground truth is in the pre-                         O = { F Pq′ | q ∈ {1, . . . , Q}}. dicted list or not. There is a need to develop domain-specific Each predicted chain F Pq′ consists of J fault entities metrics that accurately measure the quality of the predicted {o1 , . . . , oJ }. The agent also identifies V root cause en- root cause and fault propagation chains. tities, per propagation chain. To this end, we propose NTAM (Normalized Topology-                    Rq′ = {ov }, v ∈ {1, . . . , V } Aware Match), inspired by: F.1.3. D ISTANCE • Distance-based metrics, rewarding predictions that are “closer” in a topology graph to the ground-truth             Let T be a topology graph whose nodes are the entities in entities.                                                        our system. We define a distance TD(gi , oj ) that accounts for: • Information-retrieval concepts such as BM25 (Fang et al., 2011), where features that appear very commonly • The type of each edge along that path. In a typical carry lower weight. By analogy, our scoring function Kubernetes-based system, as illustrated in Figure 30, down-weights highly connected nodes (i.e., large sub- we define two main edge types: tree), so that nodes that appear in many possible paths are less rewarded.                                                       – owns (e.g., Deployment owns ReplicaSet, Repli- caSet owns Pod), In the following sections, we describe NTAM that can be                       – calls (indicating an actual invocation or request used both for scoring the predicted fault propagation chain                     from one microservice to another). and fault localization. Let cost(edge type) be a positive real-valued function. F.1. Notation                                                              We define:
We first introduce notation used in NTAM.                                             cost(owns) = 1,      cost(calls) = ζ.
```
                                                             62
```
                                                            ITBench
```
 For example, in Figure 30, if A2 is the root cause pod            F.2.1. GI-W EIGHTED I NVERSE T OPOLOGY D ISTANCE
 and A1 is the corresponding deployment, intuitively,
 predicting A1 as the root cause is better than predicting
 A6 because A6 is part of another deployment, even                                                               1          δ
 though both are one hop away on the undirected graph.                 IT Dwt (gi , oj ) = GI(gi ) ×
                                                                                                          T D(gi , oj ) + 1
 So, ζ is set to be greater than 1.
                                                                   This is based on the following intuitions:
```
• The sub-tree size of each node along a shared path in the graph. We are inspired by information retrieval scoring functions, such as TF–IDF or BM25 (Zhai and                  • A predicted entity closer to the ground-truth node on Massung, 2016), where, terms that appear in many doc-                  the topology should get a higher score. uments have lower inverse document frequency weight, • Further, the farther you move from a ground-truth en- as they are less discriminative. Analogously, if a pre- tity, the relative penalization should decrease. In other dicted node has a large sub-tree size in the topology words, to avoid a significantly large impact on the total graph T (i.e. it is connected to many other nodes), it score as the distance increases, the penalization should is less informative for pinpointing the fault’s true loca- saturate. The above two are ensured by the 1/TD term. tion. If T D(gi , oj ) is large (involving many high-subtree- For example, in Figure 30, predicting A5 is more dis-                  size nodes or high-cost edges), then IT Dwt (gi , oj ) criminative than predicting A6 because A6 calls both                   becomes small, reducing the credit for matching gi A2 and A7, whereas, A5 calls only A2.                                  with oj . δ is a parameter to controlling how quickly penalties grow for larger distances Combining the two factors above, we define edge cost be- • Closer to more important ground-truth entities is better. tween nodes x, y in T as follows: This is ensured by the GI term.
```
                                                                   F.2.2. GI-W EIGHTED I NVERSE FD
```
cost(x, y) = cost(edge_type(x, y)) × subtree_size(y) 1 X IF Dwt (F Pp , oj ) =         IT Dwt (gi , oj ). Finally, T D(gi , oj ) is then defined as the shortest distance                                       I gi ∈F Pp between gi and oj in weighted T, where weights are the edge costs. A predicted entity closer (on average) to all entities in To avoid penalizing exact matches, cost(x, x) = 0                      the FPC is preferred. Analogous intuitions described for IT Dwt above hold for IF Dwt as well. In addition to T D(gi , oj ) between oj and a single entity gi F.2.3. S CORING O NE G ROUND -T RUTH C HAIN VS . O NE in F Pp , we also define FD(FPp , oj ) as the average TD P REDICTED C HAIN between oj and every entity in F Pp . Consider a single ground-truth chain F Pp of size I and a These distance quantities guide our scoring function by single predicted chain F Pq′ of size J. We define: rewarding predicted entities that lie close to the ground- truth nodes on the topology graph.                                                                    I X      S1 × S2 S(F Pp , F Pq′ ) =                     c ,         (7) F.1.4. TASK SCORE                                                                                     i=1 |J − I| + 1 The overall task is to score the quality of O compared to              where, G, defined by S(G, O), where higher score means better                                             α quality.                                                               S1 = maxJ IT Dwt (gi , oj ) ,                   β S2 = maxJ IF Dwt (F Pp , oj ) , Fault localization is a special case of this task, where only          and α, β, c > 0 are parameters. subsets Rp and Rq′ are compared instead of entire F Pp and F Pq′ .                                                                We select the best matching predicted output entity based on distance to a single ground truth entity, and to cthe whole propagation chain. The denominator |J −I|+1 penalizes F.2. Overall Score: NTAM large mismatches in the chain length. This is based on the We now describe all components of NTAM below.                          following two intuitions:
```
                                                              63
```
                                                                  ITBench
• If adding extra predicted entities that are farther away                       Table 33: Key NTAM hyper-parameters. does not add information, they should hurt the score. Symbol     Meaning                       Chosen Value • Conversely, if adding extra predicted nodes reduces α       Exponent for the max ITD           1 distance to ground-truth entities, do not over-penalize.                           term β       Exponent for the max IFD           1 F.2.4. C OMBINING A LL C HAINS : S(G, O)                                                term γ       Power for entity impor-            1 Given all ground-truth chains {F P1 , . . . , F PP } and pre-                           tance GI dicted chains {F P1′ , . . . , F PQ′ }, we define:                              δ       Distance penalization expo-      0.289 nent h ′ i                       c       Chain-length mismatch             0.5 P max X           Q S(F Pp , F Pq )                                  penalty exponent S(G, O) =                                  d     .                     d       Number-of-chains       mis-       0.5 p=1         |P − Q| + 1                                        match penalty exponent ζ       Ratio of cost of edge type        2.1 Again, the best matching output propagation chain is se-                                calls wrt cost of edge type lected for each ground truth propagation chain. The term                                owns d |P − Q| + 1 penalizes a mismatch in the total number of predicted chains vs. ground-truth. Same intuitions as described for scoring a single chain above hold.                         In practice, one can use grid-search or a numeric optimiza- tion method (Taylor et al., 2006) to select the parameter Normalized TAM (NTAM). We normalize S(G, O) to                           values that best align with expert preferences. For example, fall within [0, 1] by dividing by the ideal score achieved               we could measure how well the ordering induced by NTAM when the prediction matches ground truth exactly:                        matches expert judgments, using standard correlation coeffi- cients such as Kendall Tau-b (Kendall, 1945). S(G, O) N T AM =                  .                           Currently, all values except δ are not tuned and simply S(G, G) chosen to give uniform and equal weights to all terms. δ Thus, N T AM = 1 indicates a perfect match.                              is determined analytically leveraging domain knowledge- based assumptions. As the distance increases by one hop, we F.3. Fault Localization: FL (NTAM)                                       want ITD (non-GI-weighted) to decrease by 50%. Further, on average, Kubernetes graphs have a subtree size of 10. For fault localization, only the root cause entities are con-            Based on these two assumptions and α = 1, we get δ = sidered. Let Rp denote the root-cause(s) in ground-truth                 0.289. chain F Pp , and Rq′ the root-cause(s) in predicted chain F Pq′ . Adapting Equation (7) to only these subsets: U X       S3 × S4 S(Rp , Rq′ )   =                      c , u=1 |U − V | + 1
where, α S3 = maxV [ IT Dwt (gu , ov ) , β S4 = maxV [ IF Dwt (F Pp , ov ) . Summing over all chains, then normalizing: PP         maxQ S(Rp ,Rq′ ) p=1 d |P −Q|+1 F L (N T AM ) = PP                                   . p=1 maxP S(Rp , Rp )
This measures how well the model predicted the root-cause nodes alone.
F.4. Parameter Tuning Key hyper-parameters used in NTAM are summarized in Table 33.
```
                                                                64
```