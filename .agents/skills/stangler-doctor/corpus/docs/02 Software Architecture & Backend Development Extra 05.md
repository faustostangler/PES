Source: Designed to Fail Well: Resilience, State and Consistency - J. Cardena
URL: https://blog.jcardena.com/ebooks/designed-to-fail-well.pdf
EVERY BOUNDARY HOLDS                                                                BOOK 6
THE ARCHITECTURE SERIES, RESILIENCE
Designed to Fail Well Resilience, State and Consistency
A distributed system is always partly failing, and the outages that matter are usually made worse by the system's own reactions: retries, waiting work, failovers and restarts that all happen at once. Failing well means four choices made on purpose at every door: how long to wait, how often to try again, how much to admit, and what to promise about state when the answer is late or missing. Recovery is a failure mode of its own, and rehearsal shows whether the promises hold before a storm does.
Juan Cardena Enterprise AI & Agentic Systems Architect · blog.jcardena.com CONTENTS B E F O R E Y O U S TA R T Reader's Brief PROLOGUE The Afternoon the Portal Retried Itself PA R T I · T H E S T O R M 01     Failure Is the Normal Case PA R T I I · T H E R E Q U E S T PAT H 02     Timeouts and Deadlines 03     Retries, Backoff and Budgets 04     Overload, Admission and Metastability 05     Isolation and Degraded Modes PA R T I I I · S TAT E 06     What a Database Can Promise 07     Consistency Across Services PA R T I V · C O N TA I N M E N T , R E C O V E R Y , R E H E A R S A L 08     Blast Radius: Cells, Zones and Regions 09     Recovery Is a Failure Mode 10     Rehearsing Failure PA R T V · T H E I N S U R E R A N D T H E F I E L D 11     The Status Path, Redesigned 12     Consistency in the Claims System 13     Mapping It: Azure, AWS, Google Cloud, Kubernetes 14     Where the Principle Failed or Cost Too Much 15     The Field Method for Failing Well CLOSING Epilogue: The Next Binding Constraint APPENDICES A      The Decision Card and the Worked Cards B      Failure-Mode Library C      Glossary D      Platform Mapping, as of November 2026 E      Sources B E F O R E Y O U S TA R T
Reader's Brief This book follows one request path in one insurer's claims system: a status inquiry that leaves a web portal, crosses an enterprise service bus and lands in a CICS region over the 1974 core. On a weekday afternoon in May 2026 that path stopped working for about two hours, and the cause that started it had cleared after ten minutes. The insurer is invented and illustrative; its practices and the public cases beside it are sourced.
Four choices at every call, and a fifth that waits A distributed system is always partly failing. The outages that matter are usually made worse by the system's own reactions: retries, waiting work, failovers and restarts that all happen at once. Failing well means making four choices on purpose wherever one part of the system calls another, set as defaults for each class of call, with the exceptions written down.
Choice                                      The question it answers           Chapters
Wait                                        How long will the caller wait     2 for an answer, and does the callee learn when the caller has given up?
Retry                                       How often will the caller try     3 again, at which layer, with what spacing, and inside what budget?
Admit                                       How much work will the callee     4, 5 accept, and what does it refuse first when it is full?
Promise                                     What does the answer promise      5, 6, 7, 12 about state when it is late, missing or old: correct now, correct as of a stated time, or stale within a stated bound?
The fifth concern is recovery, and the book treats it as a failure mode of its own. A region that restarts, a cache that comes back empty, a replica promoted in a hurry: each is a moment when every caller arrives at once against a system at its weakest (chapters 8 to 10).
Designed to Fail Well · Every Boundary Holds                                                      3 Three terms carry the book, and they are defined here once. A deadline is the point in time after which an answer is no longer useful to the person or process that asked. The first caller sets one deadline for the whole path, and each callee gets the time that remains minus a margin, so response waits fit inside the caller's budget; a timeout is one layer's local share of the deadline. Stopping a wait does not prove that backend work stopped. A retry budget is a limit on retries as a share of original requests in this book, so that a failing callee receives a little more work, not several times more. An error budget is the amount of unreliability a service's reliability objective allows over a period; it is covered later in this series, and retries affect its consumption through the measured availability or latency outcome.
The six questions, asked of a failing call Every book in this series asks the same six questions of a design. This one asks them of a call between two parts of a running system, on the day the callee slows down.
Designed to Fail Well · Every Boundary Holds                                                            4    Question                                    Asked of a failing call            Chapters
What outcome does it                     Which business service does        9, 11 serve?                                      this call belong to, and how long can that service be impaired before customers are harmed?
Where are its boundaries?                Where does one failure stop:       5, 8 one thread pool, one region, one cell, one zone?
Who can change it?                       Who sets the timeout, the retry    3, 4, 11 count and the admission limit, and who can switch a flow off in the middle of an incident?
How does it fail, and what               Does it crash, slow down,          1, 4 would show us?                              answer wrongly or answer late, and would the health check notice before a customer does?
What does it cost to run and             What do spare capacity,            6, 10 to change?                                  stronger consistency and rehearsal cost, against the hours of the afternoon they prevent?
What assumption, if it                   That failures are brief and        1, 3, 9 changed, would make it                      independent, that only one wrong?                                      layer retries, that a restart is cheap.
The Decision Card, and three principles Each choice is recorded on a Decision Card: one page, ten fields, the same in every book of the series (1 Decision; 2 Outcome and binding constraint; 3 Boundaries and doors; 4 Options rejected; 5 Quality, Security, Visibility, Cost; 6 How it fails, and how we would see it; 7 Run; 8 Reversal cost; 9 Assumptions and Revisit when; 10 Change guide). In this book the timeout, the retry budget, the admission limit and the consistency promise are written into field 3 as terms of the agreement on each call. Appendix A holds the blank card and the nine worked cards.
The series has eight principles. This book leads with three and names them only here.
Designed to Fail Well · Every Boundary Holds                                                    5       P5, no silent failure. A part that cannot do its job should say so and stop, not answer late and wrong. The ancestors are Tandem's fault-tolerant computers (Bartlett, 1981) and Jim Gray's fail-fast modules (1985): "either it does the right thing or stops". P2, an agreement on every call. The deadline, the retry budget, the admission limit and the consistency promise are terms, written down and owned, not library defaults nobody chose. P7, design for the run. A design is judged by how it behaves in operation, under load, with people in the loop. The ancestors are Van Jacobson's 1988 work on congestion, Richard Cook's How Complex Systems Fail (1998, revised 2000) and Google's Site Reliability Engineering (2016).
Reading paths If you are                                       Read first
A CTO                                            Prologue, chapters 1, 4, 9 and 14
An architect                                     Parts II and III, then chapter 11
An SRE or platform lead                          Chapters 3, 4, 8, 10 and 13
A CISO or head of operations                     The security lens in every chapter, then chapters 9 and 10
The free download for this book contains the blank Decision Card, the door review sheet (wait, retry, admit, promise), the recovery targets sheet and the platform mapping.
Designed to Fail Well · Every Boundary Holds                                                     6 PROLOGUE
The Afternoon the Portal Retried Itself wait and retry                admit and shed   promise     contain and recover the caller                   the door      the state        the estate
```
W H E R E A D O O R FA I L S
```
On a weekday afternoon in May 2026, the insurer's web portal stopped answering a simple question from policyholders and brokers: where is my claim? The cause that started it lasted about ten minutes. The portal stayed unusable for about two hours, held down by the system's own attempts to help. This book is about the four choices that decide whether a slow part becomes a dead path, and about the fifth concern that waits behind them, recovery.
The path The insurer is a property and casualty company founded in 1898; it is invented and illustrative, and its practices are sourced. Its claims system has grown by accretion, and almost every layer since the 1974 COBOL core still runs. The years in its story are the insurer's adoption years, not release years: IBM first shipped CICS, as PU-CICS, in 1968, and the insurer adopted it in 1982.
Today a status inquiry crosses four layers. A policyholder or a broker opens the web portal, built in 2003. The portal calls the enterprise service bus, added in 2007, for two things: claim status inquiry and document upload. The bus calls a CICS transaction in the region that serves status inquiries, and that transaction reads the core's data, the open-claim master records in IMS and the tables in DB2. In May that region also ran the document upload transaction. Broker callers also retry the portal status flow. The public broker API is a separate interface; this incident does not establish its current backend routing. Claim entry is not on this path. Intake (services since 2016, the modular monolith since 2024) reaches the core through the CICS entry transaction (adopted 1982), which stages an intake record that the nightly batch reads; intake never writes core files. That transaction runs in a CICS region of its own, and it never passes the bus. The triage agents, live since September 2025, are not on this path either.
Each hop had a timeout and a retry setting, and each had been chosen locally. The bus waited 30 seconds for CICS and then tried again, three times, so four attempts in all. That setting dated from 2007, when the bus was new and one setting served every flow. The
Designed to Fail Well · Every Boundary Holds                                                      7 portal waited 20 seconds for the bus and tried again twice, three attempts in all. Nobody had written down how the two settings combined.
Ten minutes of trouble In the status region a long unit of work, work that keeps its locks until it commits at its end, took locks on IMS open-claim master records, the very records the status inquiry reads. The inquiry reads only committed data, so an inquiry that touched a locked record waited for the lock, and status answers slowed.
Twenty seconds into a click, the portal gave up on the bus and sent the request again. The bus had not given up: its first attempt still had ten seconds to run against CICS. So the portal's second attempt arrived while the first was still working, and the bus treated it as new work, with four attempts of its own. Three portal attempts times four bus attempts is twelve attempts at the region for one click. Brokers' systems, seeing errors, polled again on their own schedules. People pressed refresh.
Designed to Fail Well · Every Boundary Holds                                                       8        F I G U R E P.1
```
   One click became twelve attempts, and the region kept working
   for callers who had gone
              Policyholder                           Portal                        Bus (ESB)                     CICS status                       Operator
               or broker                                                                                           region


                                                                     Trigger: a long unit of work holds locks on open-claim records
                               status click

                                                                attempt 1 (20 s)
                                                                      no budget
                                                                                               attempt 1 (30 s)
                                                                                                     no cancel
                                                                 20 s: gives up, retries
                                                                portal attempt 2

                                                                                               attempts 2 to 4


                                                              3 portal attempts x 4 bus attempts = 12 per click

                       Brokers' systems poll and retry; people press refresh

                                                                                                                               at its task limit
                                                                                           new work queues

                         status and upload fail


                                                                         About 10 minutes: the lock clears; the region stays full

                                                                            About two hours in
                                                                                                           disable status flow


                                                                                                                               region drains
                      upload back within minutes


        gap: no contract                   failure



   The portal gave up after 20 seconds and retried while the bus was still on its first 30-second
   attempt, so each click reached the CICS region up to twelve times and nothing told the region
   to stop.
   Author's diagram of the insurer's May 2026 incident (illustrative; all figures illustrative).
```
Why the end of the trigger changed nothing Nothing told CICS that a caller had left. No cancellation crossed the bus, so when the portal timed out, the bus kept its call to CICS open, and when the bus timed out, the transaction it had started in CICS kept running. The region spent its capacity finishing work whose callers had gone. The bus's pool of connections to CICS filled with that orphaned work. The region
Designed to Fail Well · Every Boundary Holds                                                                                                                      9 reached its maximum task limit, the number of tasks CICS will run at once; beyond it, CICS queues new work instead of starting it. Every new request queued behind work nobody was waiting for, timed out at the bus or the portal, and was retried.
After about ten minutes the long unit of work ended and released its locks. The cause was gone. The region never drained. The retries had become a load of their own, enough to keep the region at its limit, and the region at its limit kept producing timeouts, which produced more retries. The system had found a second stable state, a bad one, and stayed in it.
Document upload failed too. Its own work was not the cause; it failed because every pool it needed was full. It shared three things with status inquiry: the portal's thread pool, the bus's connection pool to CICS and the status region itself, and status had filled all three. The bus's 2007 setting applied to every flow, so the bus retried upload too. Intake and triage were unaffected: they do not use this path, and claim entry ran in its own region. New claims kept arriving at intake and being triaged while their owners could not check on them.
```
   F I G U R E P. 2
   Offered load stayed high after the cause had gone; useful work
   came back only when load was shed
        Before                             First 10 min           10 min to 2 h               About 2 h              Minutes later

             Offered load                       Rises: up to           Stays high:                   Status flow        Offered load
                normal                      12 attempts a click     retries of retries             shed at the bus         normal


                                                 LOCKS                 ORPHANS


              Useful work                     Falls: answers       Near zero, though               Region drains         Useful work
                normal                        arrive too late       the lock is gone                                       normal




    Red chips: what turned offered load into wasted work. Shapes are illustrative, not measured.



   The trigger lasted about ten minutes, but retries kept the region full of work nobody was
   waiting for until an operator disabled the status flow, about two hours in.
   Author's diagram of the insurer's May 2026 incident (illustrative; shapes, not measurements).
```
The switch After about two hours an operator disabled the status flow at the bus. Status requests were now refused at once instead of queued. With no new status work arriving, the region finished what it held and drained. Upload and the rest of the portal recovered within minutes; status answers came back when the flow was switched on again.
Designed to Fail Well · Every Boundary Holds                                                                                               10 The harm was ordinary (the examples are illustrative). A policyholder who got no answer, and no time at which the status had last been known, called three times. A broker filed a claim a second time; intake's duplicate check caught the copy.
```
    The cause lasted ten minutes. The system's reaction to it lasted
    two hours.
```
What the insurer changed The review that followed did not find a single bad setting. It found four choices that nobody had made for the path as a whole: how long each layer waits, how often each retries, how much the region admits, and what the portal may show when the answer is late. It also found the fifth concern, recovery: nobody had rehearsed recovering from a full region. The long unit of work was treated as one trigger among many; the fixes aim at the loop that outlived it. After May the insurer changed the status path in these ways, each worked through later in the book.
```
  One deadline for the whole status path, set by the portal: each callee gets the time that
  remains minus a margin, so response waits fit the caller's budget, and every outstanding
  backend attempt remains counted against admission until completion or confirmed
  termination (chapter 2).
  One retry layer, at the bus: at most one retry per request, with jitter, and retries capped at
  one per ten original requests; none at the portal; a per-broker limit at the caller-facing
  gate that tells brokers when to come back (chapter 3).
  An admission limit and a shedding order at the bus, status first, then upload, with the
  operator's switch documented and logged, to be practiced at the first game day; claim
  entry never passes the bus, so it is never shed there (chapter 4).
  Status inquiry in its own CICS region with its own task limit, apart from upload, and the
  portal's thread pools split so upload no longer shares with status (chapter 5).
  A status cache, filled by the status owner from every live read and from the nightly cycle
  for the claims open at that cycle; when it answers, the portal always shows the as-of time,
  a live read at most 15 minutes old or else a completed nightly snapshot at most 24 hours
  old (chapters 5 and 12).
  A game day that would replay the afternoon against the new design, with stop conditions;
  it is planned, not yet run (chapter 10).
```
Chapter 11 assembles these into one redesign and replays the afternoon against it.
Designed to Fail Well · Every Boundary Holds                                                       11 These fixes covered the status path, and only that path. In August 2026 a storm tripled claim volume and found other limits. The payment queue filled and the payment side reached the CICS task limit (that side of the storm is covered earlier in this series, with queues and back- pressure). The nightly batch overran its window, which is the story of the core's modernization, also covered earlier in this series. A path made to fail well protects that path; the other paths still need their own four choices.
What this book does Chapter 1 starts from the premise the afternoon proved: in a system of many parts, some part is always failing, and the question is what the rest does about it. Part II follows a request across the path: waiting, retrying, admitting and isolating. Part III turns to state: what a database can promise, and what a set of services can promise together. Part IV contains failure, recovers from it and rehearses it. Part V brings the insurer's path and its data back, maps the capabilities onto the major cloud platforms and container orchestration as of November 2026, and ends with the cases where the principle failed or cost too much, and a field method.
Designed to Fail Well · Every Boundary Holds                                                      12 PA R T I · T H E S T O R M CHAPTER ONE
Failure Is the Normal Case wait and retry                admit and shed   promise        contain and recover the caller                   the door      the state           the estate
```
W H E R E A D O O R FA I L S
```
In June 1985 Jim Gray, then at Tandem Computers, published an analysis of the failures reported over seven months by the users of a computer built not to stop: more than 2,000 systems, over 1,300 system years. Tandem's design duplicated every module, and systems built that way, Gray wrote, have "hardware MTBF measured in decades or centuries" (mean time between failures). The systems still stopped, 166 times in the sample. The main cause was not hardware. It was system administration, at 42 percent of the failures he analyzed, and software came next, at 25 percent. The decision this chapter changes is the first one a design makes: whether failure is an exception to be prevented or a normal condition to be designed for.
A system that is always partly broken Gray's numbers came from a system built to the highest standard of its day, by a company whose whole product was not stopping. He was clear about the limits of his sample: he estimated that the reports covered about half of all total failures, with failures caused by customers and the environment under-reported. Even so, later studies found the same shape. Duplicated hardware removed most hardware outages. What remained were people changing the system, software doing something unexpected, and the combinations of the two.
His second finding mattered as much. Most production software faults, he argued, are soft: they come from rare conditions, limits and races, and they go away when the work is tried again. He called them Heisenbugs, "that go away when you look at them", and the solid faults that recur every time Bohrbugs. In one experiment, on the error logs of a fail-fast spooler in several dozen systems, one software fault in 132 was a Bohrbug; the rest were Heisenbugs. That observation is the root of a great deal of resilience engineering, including the retry setting the insurer put on its bus in 2007. It is also, as the prologue showed, half true in a way that matters. A retry fixes a fault that is local and transient. It does not fix a part that is slow because it is overloaded; it adds to the load.
Designed to Fail Well · Every Boundary Holds                                                         13 Three decades later the same question was asked of cloud services. Haryadi Gunawi and colleagues studied 1,247 news reports and public post-mortems describing 597 unplanned outages of 32 popular Internet services between 2009 and 2015 (published at the ACM Symposium on Cloud Computing in 2016). They asked why outages still happened when redundancy was everywhere. Their answer was that redundancy is only as good as what they called the failure recovery chain: "complete failure detection, flawless failover code, and working backup components." They found outages at every link: failures nobody detected, so failover never started; failover code that did not work; backups that failed with the primary. They also described recovery code that works as written but, in some situations, generates so much extra traffic that it creates "a positive feedback loop", a recovery storm, and a failover that sent a load spike to a database because the caches in the new data center were cold.
Richard Cook, a physician at the University of Chicago's Cognitive Technologies Laboratory, put the general case in a short paper in 1998, revised in 2000, called How Complex Systems Fail. Its points read like a summary of both studies. "Complex systems are heavily and successfully defended against failure." "Complex systems contain changing mixtures of failures latent within them." "Complex systems run in degraded mode", or as the paper puts it, they "run as broken systems." And because an overt failure needs several faults at once, "Post-accident attribution to a 'root cause' is fundamentally wrong." Cook was not writing about software; that is why the paper travels well. A claims system with a 1974 core, a 2007 bus and a 2025 triage layer is a complex system in his sense, and on any given afternoon something in it is degraded.
Taken together, the three sources change the design question. Asking whether a part will fail has a known answer. The useful questions are how it will fail, who will notice, and what everything around it will do in the meantime.
Eight assumptions that prove false The best-known list of what goes wrong in that meantime is the fallacies of distributed computing. A Sun Microsystems web page, in a copy from 1999, sets them out under Peter Deutsch's name: "Essentially everyone, when they first build a distributed application, makes the following eight assumptions. All prove to be false in the long run and all cause big trouble and painful learning experiences."
The history of the list is less tidy than the page. In his own account, given in a 2021 interview on Software Engineering Radio, Deutsch said the first four were already known at Sun when he was there, from the latter part of 1991 to the earlier part of 1993; he remembered that they came from one of the two Lyon brothers, and said he did not know their exact origin. He added the next four and presented them at Sun. Later accounts credit others, among them Bill Joy and James Gosling; this book follows Deutsch's own account.
Designed to Fail Well · Every Boundary Holds                                                      14 The fallacies are often read as a critique of remote procedure calls that pretend a network call is a local one; that reading is covered earlier in this series. Here they are used differently, as design rules. Each false assumption becomes a rule a design can be checked against, and each rule maps onto a chapter of this book (figure 1.1).
Designed to Fail Well · Every Boundary Holds                                                       15     F I G U R E 1 .1 The eight fallacies, each turned into a rule a design can be checked against
```
   Fallacy                                 Design rule                      Chapters

   1. The network is reliable              Every call can fail or vanish;   2, 3
                                           decide what the caller does
                                           then, and make a repeated
                                           request safe

   2. Latency is zero                      Every call has a deadline;       2
                                           each callee gets the time that
                                           remains minus a margin, so it
                                           gives up before its caller

   3. Bandwidth is infinite                Every callee has an              4
                                           admission limit and an order
                                           in which it refuses work

   4. The network is secure                Every call carries an identity   Security lens
                                           that can be checked and an
                                           owner who can switch it off

   5. Topology doesn't change              Failover, restarts and moved     8, 9, 10
                                           endpoints are planned and
                                           rehearsed, not improvised

   6. There is one administrator           Every setting on a path has a    3, 11
                                           named owner, and the path's
                                           settings are reviewed
                                           together

   7. Transport cost is zero               Retries, replicas and stronger   3, 6
                                           consistency are priced, not
                                           assumed free

   8. The network is                       Old and new parts on one         5, 11
   homogeneous                             path get the same four
                                           choices, written in each
                                           one's terms

Each assumption on the left is false at some point in a system's life; the rule in the middle is what
a design does instead.
Fallacies: Peter Deutsch, The Eight Fallacies of Distributed Computing (Sun page, 1999 copy). Rules: author's.
```
Designed to Fail Well · Every Boundary Holds                                                                         16 Two of the rules carry the prologue. "Latency is zero" is the assumption behind a portal that waited 20 seconds for a bus that waited 30: each layer chose its wait on its own, as if the layers beneath it would always answer in time. "There is one administrator" is the assumption behind two retry settings, chosen separately by different teams, that multiplied into twelve attempts per click. Neither team was wrong about its own layer. Nobody owned the path.
How a part fails To design for failure, it helps to name the ways a part can fail. The research literature on distributed systems uses a small set of failure models, ordered from the easiest to handle to the hardest (figure 1.2).
```
  Crash. The part stops and stays stopped. Its callers see no answer, and a health check
  eventually sees it too. This is the failure that redundancy was built for.
  Omission. The part drops some requests or some replies and handles the rest. A caller
  cannot tell a lost request from a lost reply, which is why a repeated request must be safe
  to repeat.
  Timing. The part answers, correctly, but outside the time allowed. To the caller, a late
  answer and no answer look the same until the answer arrives; by then the caller may have
  retried.
  Byzantine. The part sends wrong or conflicting answers. Leslie Lamport, Robert
  Shostak and Marshall Pease named this case in "The Byzantine Generals Problem" (ACM
  Transactions on Programming Languages and Systems, July 1982), which begins:
  "Reliable computer systems must handle malfunctioning components that give
  conflicting information to different parts of the system." They showed that with oral
  messages agreement is possible only if more than two-thirds of the generals are loyal, so
  a single traitor can confound two loyal generals.
```
A fifth model, crash-recovery, lets a crashed part come back, with some of its memory lost or out of date. Restarts and cold caches live in that model, and chapter 9 takes it up.
Designed to Fail Well · Every Boundary Holds                                                       17        FIGURE 1.2
```
   Four ways a part fails, and the one its own health check may
   miss
      FAILURE MODELS: HOW A PART FAILS



                     Crash                      Omission                        Timing              Byzantine
                stops and stays            drops some requests           answers, but outside    sends conflicting
                    stopped                     or replies                 the time allowed          answers




      GRAY FAILURE: WHO NOTICES



                  Failure detector                                                                Its callers
                 health check: up,          healthy          The same part           failing    answers late or
               accepting connections                                                               not at all




   From left to right the failure models get harder to handle; gray failure is the case where the
   part's own failure detector says healthy while its callers suffer.
   Author's diagram based on Lamport, Shostak and Pease (1982) and Huang et al. (2017).
```
The CICS region in the prologue had a timing failure. It never crashed. It accepted connections, ran transactions and returned correct answers, too late for any caller still waiting. It is a common shape of trouble in a request path, and the one least served by designs built for crashes; the paper in the next section reports that the major breakdowns its authors saw tend to come from faults of this subtle kind. A callee whose process has crashed on a live host refuses the connection at once, and one whose host has gone is silent until the caller's timeout; a slow callee accepts the work, holds the caller's thread, and invites a retry.
Gray failure: up, by its own account In 2017 a group of researchers from Microsoft Research, Microsoft Azure and Johns Hopkins University gave this shape a name; the gray is a color, the shade between working and failed, not a reference to Jim Gray. In "Gray Failure: The Achilles' Heel of Cloud-Scale Systems" (Peng Huang and colleagues, HotOS, May 2017), they wrote that the major availability breakdowns and performance anomalies they saw in cloud environments "tend to be caused by subtle underlying faults, i.e., gray failure rather than fail-stop failure." Their key observation was about who notices: "a key feature of gray failure is differential observability: that the system's failure detectors may not notice problems even when applications are afflicted by them."
Designed to Fail Well · Every Boundary Holds                                                                             18 Differential observability is the heart of the problem. A health check asks a part whether it is alive. A caller asks whether it got a useful answer in time. In a gray failure the two disagree, and the system's own machinery for detecting failure, built to act on the first answer, does nothing while customers live with the second. Gunawi's study found the same gap from the other side: failover that never started because nothing detected the failure.
Three design consequences follow, and the later chapters take each in turn.
```
  Measure from the caller's side. Whether a part is healthy is decided by the answers
  its callers get, in time, not by whether it responds to a ping. How that is observed is
  covered later in this series; what this book needs is that every call has a deadline against
  which "in time" can be judged (chapter 2).
  Prefer a fast refusal to a slow answer. A part that knows it cannot answer in time
  should say so at once. That is Gray's fail-fast rule from 1985, applied to time (chapters 4
  and 5).
  Treat a health check as a decision, not a fact. A shallow check can keep a failing
  part in service; a deep check that fails when a shared dependency is slow can take every
  part out at once. Which to use, and when to fail open, is a choice with a cost on both sides
  (chapters 8 and 9).


    W H AT H A S N ' T C H A N G E D

    Gray's reasoning of 1985 still holds for the faults he measured: a transient fault in
    one process, retried by its partner, usually succeeds. So does the condition it rests
    on: the fault is local and the retry is cheap. The insurer's 2007 bus applied the
    reasoning to every flow at once, without the condition. On the afternoon in May the
    fault was load, and the retry was the load.
```
The system's reaction is part of the failure The prologue's afternoon had a trigger that lasted ten minutes and an outage that lasted two hours. The difference was the system's own reaction: retries at two layers, work nobody had canceled, a task limit that turned waiting into queueing. Every one of those reactions was there for a good reason. Each was designed to help in a small, independent failure, and each made a large, shared one worse.
This is the thesis of the book, set out in the reader's brief: the outages that matter are made worse by reactions that all happen at once, and failing well means making the four choices on purpose at every call. Here is what each choice did in May.
Designed to Fail Well · Every Boundary Holds                                                         19    Choice                                      The design question              What it did in May
Wait                                        How long does the caller wait,   The portal waited less than the and does the callee learn        bus, and no cancellation when the caller gives up?        crossed the bus
Retry                                       How often does the caller try    Two layers retried, three times again, at which layer, inside    four, with no budget what budget?
Admit                                       How much work does the           The region accepted work callee accept, and what does     until its task limit, then queued it refuse first?                 it
Promise                                     What does an answer promise      The portal could show nothing, about state when it is late or   not even a dated answer missing?
Behind the four choices sits a fifth concern: recovery. Gunawi's recovery storms and cold caches, and the insurer's region that would not drain after its cause had gone, are the same lesson. A system coming back from failure is at its weakest and its busiest at the same moment. Recovery is a failure mode of its own, with its own design (chapter 9) and its own rehearsal (chapter 10).
The counterargument deserves a hearing from the start: resilience machinery causes outages, and often it does. Chapter 4 gives the objection its full weight and the answer this book draws from it.
```
    JUAN'S LENS

    When I review a design, I ask for the failure path before the happy path. Not "is it
    redundant?" but "draw me what every caller does when this part is slow for ten
    minutes." Most teams can draw their own layer. Few can draw the path, and the path
    is where the afternoon in May happened.
```
Designed to Fail Well · Every Boundary Holds                                                                        20         SECURITY LENS
```
    Who can change it. Timeouts, retry counts and health check settings are
    configuration, often changed with less review than code, yet they decide how the
    system behaves under stress. In the insurer's case one bus setting from 2007
    applied to every flow; whoever can change such a setting can change the behavior
    of every path through it. How fast it is fixed. The fastest fix on the afternoon was an
    operator switch that disabled one flow; a switch like that is a powerful control and
    needs an owner, an audit trail and a rehearsal, like any privileged action. What AI
    changes. Software agents are now callers too. An agent that calls a tool, gets an
    error and tries again is another retry layer, often one nobody counted, and a model
    provider that throttles many agents at once can set them all retrying at the same
    moment. Agents get the same four choices as any other caller (chapter 3).
```
Monday rule: pick your most-used customer path, list every layer's timeout and maximum attempt count (one plus retries), multiply only the attempt counts along the nested path, and review timeout ordering separately; if nobody owns the product, give it an owner this week.
Designed to Fail Well · Every Boundary Holds                                                      21 PA R T I I · T H E R E Q U E S T PAT H CHAPTER TWO
Timeouts and Deadlines wait and retry the caller                            admit and shed   promise     contain and recover the door      the state        the estate T H I S C H A P T E R : W H E R E A D O O R FA I L S
On the afternoon in May 2026, the portal gave up on the bus after 20 seconds. The bus gave up on CICS after 30. For ten seconds of every attempt, and for much longer once the bus began its own retries, the bus was waiting on behalf of a caller that had already left, and CICS was doing work nobody would read. No single setting was wrong by itself. Each hop chose how long to wait without asking how long its caller would wait. This chapter changes one decision: who sets how long a request may live, and how that limit travels to every callee below.
A timeout is a guess about the callee A timeout is the longest a caller will wait for one reply before it stops waiting. It is the first of the four choices in this book, the choice of how long to wait, and it is usually made by whoever wrote the client code, often by not making it at all.
A timeout tells the caller one thing: no reply arrived in time. It does not say whether the callee received the request, finished the work, or is still doing it. The HTTP standard is careful on this point. RFC 9110 (June 2022) defines 504 Gateway Timeout as a gateway that "did not receive a timely response" from the server behind it; nothing in that status says the work behind it stopped. Everything this book says about retries in chapter 3 follows from that gap.
Choosing the number is an estimate about the callee's latency. Marc Brooker's guidance in the Amazon Builders' Library (2019) is to "choose an acceptable rate of false timeouts (such as 0.1%)" and then set the timeout at the matching latency percentile of the callee, the 99.9th in that example. A false timeout is one that fires on a request that would have succeeded. The method has two inputs: a measured latency distribution, and a decision about how many good requests you are willing to abandon.
Both directions hurt. A timeout set too short abandons work that was about to finish and invites a retry that costs the callee twice. A timeout set too long ties up the caller's threads and connections while the callee is sick. Google's SRE book (2016) puts the second case
Designed to Fail Well · Every Boundary Holds                                                                  22 plainly: "Having deadlines several orders of magnitude longer than the mean request latency is usually bad." On the status path, the bus's 30 seconds came from the 2007 integration program, one value for every flow on the bus, chosen on the assumption, recorded on the 2007 card, that callers above the bus did not also retry.
The caller must outlast its callees The May arithmetic shows the rule. The portal waited 20 seconds per attempt. Below it, the bus could spend 30 seconds on one call to CICS and then try three more times: up to two minutes for a single portal attempt. When the portal's 20 seconds ran out, it retried, so a second bus call started while the first was still running. The caller was shorter than its callee, and every expired wait left work behind.
```
   F I G U R E 2 .1
   Wrong: the caller gives up before its callee. Right: every callee's
   wait fits inside its caller's
      WRONG: MAY 2026                                       RIGHT: ONE DEADLINE

                                      Portal                                          Portal
                            waits 20 s, then tries again                     sets deadline D, no retry

                                           20 s                                         D

                                        Bus                                            Bus
                             waits 30 s, four attempts                       gets D minus time spent

                                           30 s                                     less than D

                                  CICS region                                    CICS region
                            keeps working for nobody                     gets what is left, less a margin


                             Bus can work up to 120 s                           Response waits fit
                             for a caller gone at 20 s                           the caller budget



   In May the bus could work for two minutes on a portal attempt that had ended at 20 seconds;
   a propagated deadline nests each wait inside the one above it.
   Author's diagram; the May 2026 values are the insurer's (illustrative).
```
One response-budget rule follows: each callee ends its response wait before its caller does, with time reserved for returning the reply and any retries. Backend execution is a separate question; the caller may leave before that work ends. Written as fixed timeouts per hop, the rule breaks the first time a team changes one value without seeing the others. That is why most designs move from timeouts to deadlines.
Designed to Fail Well · Every Boundary Holds                                                                    23 Deadlines that travel A deadline, as the reader's brief defines it, belongs to the whole request, where a timeout is local to one hop. The first caller sets it, and every hop below inherits what is left of it, minus a margin.
The SRE book calls this deadline propagation and gives the arithmetic. If server A "selects a 30-second deadline, and processes the request for 7 seconds before sending an RPC to server B," then "the RPC from A to B will have a 23-second deadline." If B "takes 4 seconds to handle the request and sends an RPC to server C," then "the RPC from B to C will have a 19- second deadline." No hop invents its own limit; each subtracts the time already spent.
```
   FIGURE 2.2

   Response deadlines shrink at each hop; backend work remains
   counted until it ends
              Policyholder                    Portal                           ESB                       CICS region                 IMS records


                               claim status

                                                       inquiry, deadline set
                                                       time left in request
                                                                                     time left, less a margin
                                                                                     time left passed on
                                                                                                                checks time, reads claim


                                                                                                   Record locked by a long unit of work: the read waits

                                                                                        Bus wait expires; backend permit stays held
                                                        no answer in time

                     eligible cache or unavailable


                                                          No late starts; task completion, not caller timeout, releases the permit

        door with a contract



   A timeout ends the wait, not the IMS task. Its admission permit remains held until completion
   or confirmed termination.
   Author's diagram based on Google, Site Reliability Engineering (2016), chapter 22, and the insurer's status
   path (illustrative).
```
Three details make propagation work in practice.
Designed to Fail Well · Every Boundary Holds                                                                                                                  24       Send the time left, not a clock reading. Machines disagree about the time. A remaining duration avoids relying on synchronized wall clocks. Measure it at send time; deduct locally measurable transport and receive-queue time, and reserve an allowance for transit that cannot be measured. A fresh timer started only when application code runs would extend the budget. Protocol-level deadline handling must preserve these deductions. Keep a margin at each hop. A callee that uses every millisecond of the remaining time replies after its caller has stopped listening. Subtract the time a reply needs to travel back. Check before starting, not only while waiting. The cheapest work to cancel is work never begun. A hop that receives a request with no time left answers at once with a clear failure and starts nothing.
On the status path this means one number owned by the portal: the time a policyholder or broker will reasonably wait for a status answer. The bus receives what remains and passes on less; each attempt uses at most half the remaining budget, after reserving backoff, transit and cleanup margins. A retry starts only if enough useful execution time remains; halving a timeout alone does not guarantee that a retry fits. CICS receives what remains after the bus, and the inquiry transaction checks it before it reads an IMS record. Over HTTP the value travels in a header; the bus is the hop most likely to drop it, because it translates between protocols that were never designed to carry one, and the redesign in chapter 11 makes the bus carry it explicitly. The number itself is set the way any timeout is, from measured latency and the time a policyholder will wait; what the design fixes is the relation between the hops, not one value.
```
    A timeout is a guess one hop makes about the next. A deadline is a
    promise the first caller makes about the whole request.
```
Cancellation: work for callers who have gone A deadline prevents new work from starting late. It does not stop work already running. For that the caller needs cancellation: a message down the path that says "stop; nobody is waiting." The SRE book notes that propagating cancellations "reduces unneeded or doomed work", and that, when requests fan out, "cancellations should be propagated throughout the entire stack".
In May no cancellation crossed the bus. When the portal's wait expired, the portal closed its side and moved on. The bus did not know; it kept its call to CICS open until its own 30 seconds ran out. The CICS task did not know either; it kept waiting on locked IMS records. Each orphaned task held one of the region's task slots and one of the bus's pooled
Designed to Fail Well · Every Boundary Holds                                                        25 connections. By the time the long unit of work ended, about ten minutes in, the region was full of tasks whose callers had gone, and the queue behind them was full of retries from callers who had not yet given up. Chapter 4 tells how that loop sustained itself for two hours; this chapter's point is that it began with waits that did not end together.
Cancellation is harder than a deadline because the callee must be able to stop cleanly. A read can be abandoned only at a cancellation point its implementation and dependencies support, with resources released afterward. A write may have to finish or roll back, which is why the unit of work, not the network call, decides where cancellation can land. A practical order for an estate like the insurer's is: deadlines on every hop first, because they cost little and need no new protocol; cancellation on reads next; cancellation on writes only where the callee can roll back.
A mainframe hop adds a limit that deadlines alone cannot solve. A bus timeout does not end a CICS task, and a task blocked on an IMS lock cannot check a deadline. For the CICS-to- IMS database-control path examined here, IBM documents waits that the CICS deadlock timeout cannot purge (figure 5.3). The redesign therefore bounds outstanding work rather than claiming a task-lifetime bound: every dispatched attempt keeps its admission permit until completion or confirmed termination, even after its caller times out. Unknown outcomes keep their permits and stop new admission until the outsourcer reconciles them. The outsourcer owns the database-side diagnosis and termination procedure; its behavior must be verified for the actual access path. No automatic termination time is established by this design.
The tail, and asking twice Timeouts are set against the slow end of the latency distribution, the tail, and the tail matters more than its size suggests. Jeffrey Dean and Luiz André Barroso's "The Tail at Scale" (Communications of the ACM, volume 56, 2013) gives the example of servers that typically respond in 10 milliseconds "but with a 99th-percentile latency of one second." A request handled by one such server is slow one time in a hundred. A request that must wait for many of them is slow far more often, because it waits for the slowest. The authors report a Google service where the 99th-percentile latency for one leaf request was 10 milliseconds but for all leaf requests to finish was 140 milliseconds.
Their remedy is to ask twice, carefully. A hedged request sends a second copy to another replica only when the first is late. In their words, one approach is "to defer sending a secondary request until the first request has been outstanding for more than the 95th- percentile expected latency," which "limits the additional load to approximately 5%." In a Google benchmark reading 1,000 keys across 100 servers, a hedge after 10 milliseconds cut the 99.9th-percentile latency "from 1,800ms to 74ms while sending just 2% more requests."
Designed to Fail Well · Every Boundary Holds                                                        26 The client "cancels remaining outstanding requests once the first result is received." Their tied requests go further: each copy knows of the other, and "When a request begins execution, it sends a cancellation message to its counterpart."
Hedging is a retry that does not wait for failure, so it carries every risk of chapter 3. It is safe only for reads, or for writes made idempotent; it needs a second replica that does not share the first one's trouble; and it needs a hard cap on extra load. The insurer's status inquiry ran in one CICS region reading one set of IMS records, so a hedge would have doubled the load on the very thing that was slow. Hedging helps when the cause of slowness is local to one server, and harms when it is shared.
```
    JUAN'S LENS

    When I review a design I ask one question about every call: who decided how long
    this waits, and do they know how long their caller waits? In most estates the honest
    answer is "the library did, and no." A deadline is the cheapest piece of resilience
    there is. Over HTTP it costs a header and a subtraction; over the bus it costs a field
    the bus must carry into the region. It bounds the caller's wait and prevents late
    starts; cancellation and resource release still need their own controls.


    SECURITY LENS

    Who can change it. Timeout values live in configuration at every hop: the portal's
    client settings, the bus's flow defaults, the region's transaction definitions, run by the
    outsourcer. A caller that may set its own deadline could ask the path to hold
    resources for an hour, so the path caps any deadline it receives at its own limit; a
    hostile or broken caller then cannot pin threads open. How fast it is fixed. A timeout
    is a setting, changed in minutes on the bus and the portal; the CICS side moves
    through the outsourcer's change process, so agree on the values before the
    incident, not during it. What AI changes. Agents and the code assistants that write
    client code inherit library defaults; one model provider's official SDK documents a
    default timeout of 10 minutes. An agent's tool call needs its own deadline, set from
    the task the agent is serving, not from the library.
```
Designed to Fail Well · Every Boundary Holds                                                           27     D E C I S I O N CA R D · D C -2 0 2 6 - 6 1
```
May 2026               Accepted            Owner: Chief architect, claims platform    Supersedes: none
                                                 The portal sets a response deadline; each hop passes less remaining time.
```
1     Decision                                    Outstanding backend work retains its admission permit until completion or confirmed termination. A status answer or a clear failure within the time a policyholder waits. 2 Outcome and binding                             Binding constraint: Region capacity during a surge; work for callers who constraint have gone. Portal to bus: deadline in the request; the bus drops work past it 3 Boundaries and doors                            Bus to CICS: reserve backoff and transit; retry only with useful time left; retain permits until backend completion Longer timeouts everywhere: keeps more orphaned work 4 Options rejected                                Fixed timeouts per hop: callees outlive callers without a shared response budget Quality. Caller waits are bounded; residual backend concurrency stays counted. 5 Quality · Security · Visibility ·               Security. Deadlines cannot be raised by the caller beyond the path's limit. Cost Visibility. Late starts and outstanding permits counted per hop. Cost. Configuration and tests per flow. A hop ignores the deadline, or a task blocked on a lock keeps running in 6 How it fails, and how we                        the region. would see it                                      Evidence: Zero late starts; timed-out tasks remain counted until confirmed complete. 7 Run                                             Integration team owns the bus side; the outsourcer applies the CICS side. 8 Reversal cost                                   Low. Every hop checks remaining time before starting; blocked database work 9 Assumptions and Revisit                         may outlive the caller. when Revisit when: a new hop joins the status path. 10 Change guide                                   1. No late starts; no permit released merely because a caller timed out. Part of the replacement design; DC-2026-62 formally supersedes DC-2007-01.
Monday rule: for your three busiest request paths, write down each hop's timeout and retries, and check response-time ordering and account for any backend work that survives a caller timeout.
Designed to Fail Well · Every Boundary Holds                                                                                       28 CHAPTER THREE
Retries, Backoff and Budgets wait and retry the caller                            admit and shed   promise     contain and recover the door      the state        the estate T H I S C H A P T E R : W H E R E A D O O R FA I L S
In 2007 the insurer's integration team set the bus to retry a failed call to CICS three times, so that a short slowdown in the region would not fail a portal request. Separately, the portal was given its own retries for the same reason. Each choice was sensible alone. Together, on the afternoon in May 2026, they turned one click into twelve attempts at a region that was already struggling, before any broker system or impatient user added theirs. This chapter changes the decision about how often to try again: where the one retry lives on a path, how it waits, and what limits it.
An old lesson: back off, or collapse A retry is a bet that the failure was brief and independent: the packet was lost, the server restarted, the lock was released. When that is true, a retry turns a failure into a success the user never sees. When it is false, when the callee failed because it is overloaded, a retry adds load to the thing that is already short of capacity.
Network engineers met this in the 1970s. Robert Metcalfe and David Boggs's Ethernet paper (Communications of the ACM, July 1976) had colliding stations "each generate random retransmission intervals to avoid repeated collisions." Each time an attempt collided, the controller waited "an interval of random length with a mean twice that of the previous interval," a heuristic the authors said "approximates an algorithm we have called Binary Exponential Backoff."
A decade later the lesson arrived at internet scale. Van Jacobson presented "Congestion Avoidance and Control" at SIGCOMM in August 1988; it is quoted here from the very slightly revised version of November 1988, which names Michael Karels as co-author. It opens with the event: "In October of '86, the Internet had the first of what became a series of 'congestion collapses'." Throughput between two sites 400 yards apart "dropped from 32 Kbps to 40 bps." Among the fixes was "exponential retransmit timer backoff," and the paper says of a sender facing an unknown and changing population of competitors that "only one scheme has any hope of working," exponential backoff. Judged by its era's constraint, a
Designed to Fail Well · Every Boundary Holds                                                                  29 shared medium and scarce bandwidth, the answer was right then and is still right now: when many callers share one callee, each must slow down as failures rise, and they must not slow down in step.
Amplification: retries multiply across layers The danger in a layered estate is not one retry. It is retries at several layers, because their attempts multiply. On the status path the bus made up to four attempts on CICS for each call it received, and the portal made up to three calls to the bus for each click: twelve attempts per click. Broker callers polling the portal status flow added their own retries, and users pressed refresh above the portal.
```
   F I G U R E 3.1

   Retries at two layers turned one click into twelve calls on CICS;
   one retry layer with a budget keeps it near one
        May 2026
                                    x3                   x4                      =12                        MORE
               One click                     Portal                 Bus                      CICS                   Plus brokers
                                           3 attempts         4 attempts each          12 calls per click           and refresh




        After May

               One click                     Portal                  Bus                    CICS                       Brokers
                                           1 attempt          retry budget 10%          at most 2 calls            told Retry-After




    Red arrows and chips mark where attempts multiply.



   In May 2026 the portal's three attempts times the bus's four gave twelve calls per click before
   brokers and refresh; after May only the bus retries, within a budget.
   Author's diagram; the May 2026 values are the insurer's (illustrative). Multiplication rule: Google, Site
   Reliability Engineering (2016), chapter 22.
```
Two published sources make the same point, though they count differently. Google's SRE book (2016) warns against "issuing retries at multiple levels": if "the backend, frontend, and JavaScript layers all issue 3 retries (4 attempts), then a single user action may create 64 attempts (4^3) on the database." Marc Brooker's Builders' Library article (2019) takes "a five-deep stack of service calls" with "three retries at each layer" and concludes that "the load on the database will increase 243x, making it unlikely to ever recover." His 243 is three to the fifth power, so his "three retries" counts three attempts per layer; the SRE book, like this
Designed to Fail Well · Every Boundary Holds                                                                                              30 book, counts the first attempt as well. He also names the reason retries are tempting: "Retries are 'selfish'": a client that retries "spends more of the server's time to get a higher chance of success."
Amplification is worst at exactly the wrong moment. When the callee is healthy, almost nothing is retried and the multiplier is invisible. When the callee is slow, every layer's timeouts fire and every layer's retries start together. The extra load arrives when capacity is lowest, which is the mechanism chapter 4 calls metastable: the retries keep the callee overloaded after the original trigger has gone. In May the long unit of work ended after about ten minutes; the retries kept the region at its task limit for about two hours.
The 2007 decision deserves a fair reading. The integration program needed one setting it could apply to every flow, and it assumed that callers above the bus did not also retry. The card below records the decision and that assumption as they were known then.
Designed to Fail Well · Every Boundary Holds                                                       31     D E C I S I O N CA R D · D C -2 0 07 - 0 1
```
2007           Superseded                  Owner: Head of integration    Supersedes: none
                                                   The bus retries a failed call to CICS three times after a 30-second timeout,
```
1     Decision so a slow region does not fail a portal request. Status inquiries from the portal through the new bus succeed despite short 2 Outcome and binding                               CICS slowdowns. constraint                                          Binding constraint: Integration effort in the SOA program; one setting for every flow on the bus. 3 Boundaries and doors                              Bus to CICS: 30-second timeout, three retries, same for every flow No retry: a brief slowdown would fail the user 4 Options rejected Per-flow settings: too much configuration for the program's team Quality. A transient failure is hidden from the portal. 5 Quality · Security · Visibility ·                 Security. Calls use the bus's service identity. Cost                                                Visibility. Failed calls are logged by the bus. Cost. No extra components. 6 How it fails, and how we                          Assumed: failures are brief and independent. would see it                                        Evidence: The bus's error log. 7 Run                                               Integration team; the outsourcer runs CICS. 8 Reversal cost                                     Low: a setting. 9 Assumptions and Revisit                           Slowdowns are short; callers above the bus do not also retry. when                                                Revisit when: a caller above the bus adds its own retries. 1. Every flow uses the bus default unless the integration team approves an 10 Change guide exception. As known in 2007. Superseded in May 2026 by DC-2026-62: the portal also retried, and the retries kept the region at its task limit.
Backoff, jitter and the retry budget Three tools keep a retry from becoming load. Backoff waits longer before each new attempt, usually doubling the wait up to a cap. Jitter makes the wait random, so callers that failed together do not retry together. The third is the retry budget of the reader's brief: once retries pass their allowed share of original requests, the caller stops retrying and fails fast instead.
Brooker's post "Exponential Backoff and Jitter" (AWS Architecture Blog, 4 March 2015) compared variants in a simulation of competing clients. Of plain exponential backoff without jitter he wrote: "The no-jitter exponential backoff approach is the clear loser." Of the jittered variants, "Full Jitter" (a random wait between zero and the backoff) and "Decorrelated Jitter" both "present a substantial decrease in client work and server load," while "Equal Jitter" did "slightly more work than 'Full Jitter', and takes much longer." In a post on his own blog, "Jitter: Making Things Better With Randomness" (March 2015), he gave the bottom line: "exponential backoff is good, but not sufficient to prevent both wasted time and wasted effort."
Designed to Fail Well · Every Boundary Holds                                                                                          32        F I G U R E 3. 2
```
   Backoff spreads retries out, jitter breaks them apart, and only a
   budget limits how many there are
      BACKOFF                              JITTER                            BUDGET


                 Wait 1 unit, then retry        Many callers fail together            Count retries against
                                                                                       original requests


                Wait 2 units, then retry       Each waits a random time          Below 10%: retry allowed
                                               between 0 and the backoff


               Wait 4 units, up to a cap        Retries arrive spread out         Budget spent: fail fast



                  Answers: how long                 Answers: how not              Answers: when to stop
                      to wait                        to retry in step




   Each tool answers a different question: how long to wait, how to avoid waiting in step, and
   when to stop retrying and fail fast.
   Author's diagram based on Brooker, "Exponential Backoff and Jitter" (AWS Architecture Blog, 2015) and
   Google, Site Reliability Engineering (2016), chapters 21 and 22.
```
Backoff and jitter spread retries out in time; a budget limits how many there are. Google's SRE book describes per-request and per-client caps, including a 10 percent retry ratio. The denominator must be explicit: retries divided by all attempts caps amplification at about 1.111, while retries capped at 10 percent of original requests cap it at 1.1. This book uses the latter convention for the insurer. Brooker's token-bucket example allows a fixed retry rate after the bucket empties; a success-replenished quota that stops retries when empty is another design, used by the AWS SDKs. Neither policy replaces an end-to-end deadline or an admission limit.
Budgets work best with two more rules. Retry at one layer only: Brooker's "best practice is to retry at a single point in the stack," and the SRE book says requests "should only be retried at the layer immediately above the layer that is rejecting them," with an explicit "overloaded; don't retry" error passed up so higher layers do not add their own. And let the callee speak: HTTP's 429 Too Many Requests may carry a Retry-After header that says how long to wait (chapter 4 gives the standards' words). A caller that honors Retry-After lets the callee set the pace of its own recovery. On a path with a deadline, one more rule applies: a retry and its backoff are attempted only if they fit in the time that remains; otherwise the caller fails at once. At the insurer's bus, attempt budgets reserve backoff and transport margins. At most one retry is allowed, and it starts only when useful execution time remains.
Designed to Fail Well · Every Boundary Holds                                                                      33 Defaults you did not choose, and retries that are safe Most retries in a modern estate were never designed. They come with the client library. The software development kits (SDKs) that cloud and model providers publish retry by default, and each makes a sensible choice in isolation. One large cloud provider's SDK reference, as of November 2026, documents a "standard" retry mode in which "A max attempts value of 3 means the SDK makes one initial request and up to two retries," with a shared retry quota of 500 tokens that "only blocks retries when the budget is depleted." One model provider's documentation says its official SDK "automatically retries transient failures (such as connection errors, rate limits, and 5xx server errors) with exponential backoff, twice by default"; another's SDK says that "Certain errors are automatically retried 2 times by default." Put such a client inside a service that has its own retry loop, behind a gateway that also retries, and the May arithmetic returns without anyone writing a retry. The fix is an inventory: for each path, list every layer that retries, including libraries, and turn off all but one.
A retry is safe only if doing the work twice has the same effect as doing it once. RFC 9110 calls such a method idempotent: "PUT, DELETE, and safe request methods are idempotent," and "A client SHOULD NOT automatically retry a request with a non-idempotent method unless it has some means to know that the request semantics are actually idempotent ..." A status inquiry is a read and safe to repeat. Document upload is not: after a timeout the caller cannot tell whether the document was stored, because, as chapter 2 explained, a timeout says nothing about whether the work was done.
The tool for synchronous writes is an idempotency key: a unique value the caller generates once per intended operation and sends with every attempt of it. The callee atomically coordinates the key, mutation and saved result, or uses an equivalent durable protocol, so concurrent duplicates and a crash cannot leave a committed effect without its deduplication record. The key is scoped to the caller and payload, and its record survives for the documented retry/replay horizon. A repeat returns the saved result; an operation still in progress returns its documented pending response. Amazon's Builders' Library article "Making retries safe with idempotent APIs" (Malcolm Featonby) describes "a unique caller- provided client request identifier" and treats requests from the same caller with the same identifier as duplicates. If the same identifier arrives with different parameters, "it is safest to assume that the customer intended a different outcome," and the service returns a validation error. The IETF is standardizing a header for this: the Internet-Draft "The Idempotency-Key HTTP Header Field" (version 09, 21 November 2026; not yet an RFC) says a key "MUST NOT be reused with another request with a different request payload," and recommends 422 for that misuse. It recommends 409 if the original request is still being processed when a retry arrives.
Designed to Fail Well · Every Boundary Holds                                                         34 The border with messaging is simple. On a synchronous call, the key lives in the request and the callee's store; on an asynchronous path, the receiving side's inbox does the same job, which is covered earlier in this series. In the prologue's illustrative example, a broker who could not see a status filed the claim again; intake's duplicate check caught it. In May the bus's 2007 setting applied to upload as well, so a slow region could be sent the same document more than once; an idempotency key on upload is the tool that makes such a retry harmless in the same way.
Agents as callers An AI agent is a caller with an unusual retry policy: it reasons about failure. When a tool call fails, the model may call it again, call it with different arguments, or call a different tool. Underneath, the agent's SDK may retry the model provider on its own, and the tool's client library may retry the service behind the tool. These form two paths: model-generation retries repeat inference; agent-loop retries and the tool client can repeat the tool operation. Multiply only nested attempts that actually re-execute that same operation. A provider- managed tool execution needs its own documented replay semantics.
Anthropic's engineering post "Building effective agents" (19 December 2024) notes that "it's also common to include stopping conditions (such as a maximum number of iterations) to maintain control," and that "The autonomous nature of agents means higher costs, and the potential for compounding errors." A maximum number of iterations is an attempt cap for the reasoning layer, the per-request half of a budget; a share for the whole fleet of agents is the other half. Both belong in the agent's tool contract, with a count per task, not left to the framework's default.
Model providers are also callees under load. They answer an overloaded or over-quota caller with 429; one provider's documentation says "When the response has a retry-after header, wait that many seconds before retrying," and adds that a 429 for a reached spend cap has no such header, so retrying "fails until access resumes." A fleet of agents that all hit the same provider limit at the same moment, and all retry with the same backoff, is a retry storm with a bill attached. The same three tools apply: jitter, a budget per agent and per fleet, and honoring Retry-After.
The insurer's triage agents do not call the bus and were not on the May path. They do call a model provider and the CICS policy-lookup transaction, so the review in this chapter applies to their two callees as well: one retry layer, a budget, a deadline taken from the claim's own clock. How the triage run itself is designed is covered earlier in this series; this chapter specifies the retry values.
Designed to Fail Well · Every Boundary Holds                                                       35         O U R V I E W, A S O F N O V E M B E R 2 0 2 6
```
    Agents will become the largest population of callers in many estates, and they will
    arrive with library defaults, generated client code and loops whose length depends
    on a model's judgment. We expect agent frameworks to ship a per-task attempt cap
    and a per-fleet retry share as defaults that an estate must set, not inherit, because a
    loop whose length a model decides is the one retry layer no library default can see.


    JUAN'S LENS
    A retry borrows capacity from the callee and promises to pay it back with a success.
    When the callee is healthy the loan is tiny. When it is sick, every caller borrows at
    once, and the callee cannot lend. I want each path to name the one layer allowed to
    borrow and how much it may borrow, in writing, before the first slow afternoon.


    SECURITY LENS

    Who can change it. Retry behavior is set in many places at once: library defaults
    chosen by vendors, client code, gateway and bus settings, and partners' systems
    you do not run. Treat a retry setting as a change to the path's capacity and review it
    like one; publish limits to partners and enforce them with 429, so an outside caller
    that retries too often is refused, not served. A retry storm and a denial-of-service
    attack can look the same from the callee. How fast it is fixed. Turning off a retry
    layer is a configuration change; finding every hidden layer is not, so the inventory
    has to exist before the incident. What AI changes. Code assistants generate client
    code with library defaults, and agents retry by reasoning. Cap attempts per task in
    the tool contract, make every write tool require an idempotency key, and count
    retries per agent identity so one looping agent is visible.
```
Designed to Fail Well · Every Boundary Holds                                                      36     D E C I S I O N CA R D · D C -2 0 2 6 - 6 2
```
May 2026               Accepted            Owner: Chief architect, claims platform    Supersedes: DC-2007-01
                                                 Only the bus retries on the status path: at most one retry per request, with
```
1     Decision                                    jitter, and retries capped at one per ten original requests; the portal does not retry. 2 Outcome and binding                             A slow region is not multiplied into twelve attempts per click. constraint                                        Binding constraint: Region capacity under retry amplification. Bus to CICS (status): one retry; jitter; retries at most 10% of originals; admission required 3 Boundaries and doors Bus (upload): no automatic retry; user retries keep the upload key Broker caller gate: per-broker limit; 429 and Retry-After Retries at every layer: four attempts times three in May 4 Options rejected No retries: fails users on brief slowdowns Quality. Brief slowdowns still hidden from users. Security. A per-broker limit at the caller-facing gate refuses brokers that 5 Quality · Security · Visibility ·               retry too often. Cost Visibility. Retry rate and budget use per flow on the run board. Cost. Small. 6 How it fails, and how we                        A new caller adds its own retries above the bus. would see it                                      Evidence: Attempts per click measured from logs: at most two. 7 Run                                             Integration team. 8 Reversal cost                                   Low. 9 Assumptions and Revisit                         Callers honor Retry-After. when                                              Revisit when: attempts per click rise above two. 10 Change guide                                   1. No new retry layer on the status path without the architect's approval.
Monday rule: for each critical request path, list every layer that retries, including client libraries, and leave exactly one, with jitter and a budget derived from spare capacity and overload tests; the insurer's one retry per ten original requests is an illustrative choice.
Designed to Fail Well · Every Boundary Holds                                                                                        37 CHAPTER FOUR
Overload, Admission and Metastability admit and shed wait and retry                               the door      promise     contain and recover the caller                                             the state        the estate T H I S C H A P T E R : W H E R E A D O O R FA I L S
Ten minutes into the May afternoon, the long unit of work in the status region ended and released its locks on the IMS open-claim records. The cause was gone. The region did not recover. It stayed at its maximum task limit until about two hours from the start, full of requests whose callers had already given up, until an operator turned the status flow off at the bus. This chapter is about that gap between the end of the trigger and the end of the outage, and about the one decision that closes it: how much work a callee admits, and what it refuses first.
The arithmetic of a full region Every service that does work in parallel has a limit on how much work it can hold at once. A CICS region has a maximum number of user tasks. An application server has a thread pool. A database has a connection limit. The limit is not the problem; it is what keeps a machine from running out of memory. The problem is what happens to the work that arrives when the limit is reached.
One relation explains most of it. John Little published a proof in Operations Research in 1961 (volume 9, number 3, pages 383 to 387) that, for a stable system, the average number of items inside equals the average arrival rate times the average time each item spends inside: L = λW. It needs no assumptions about the shape of the traffic, which is why it holds for a CICS region as well as for a checkout line.
Apply it to the status region with illustrative numbers. At the afternoon's peak about 10 status inquiries arrive each second from policyholders and brokers. If each one finishes in 0.2 seconds, about 2 tasks are in the region on average. Now let each inquiry wait 30 seconds on a lock. The arrival rate has not changed, but the region would need about 300 tasks to hold them all. Nothing about the callers changed; only W did. A slowdown is an overload by another name.
Then the callers react. In May the portal gave up on the bus after 20 seconds and tried twice more; the bus gave up on CICS after 30 seconds and tried three more times. Twelve attempts per click, with the portal's second attempt starting while the bus's first was still running: 10
Designed to Fail Well · Every Boundary Holds                                                                  38 clicks a second can become up to about 120 attempts a second. Retries raise λ at the exact moment W has risen. Little's law multiplies the two.
The same arithmetic shows why the region stayed full after the lock cleared. Suppose, again for illustration, that the region's task limit is 20 and that the bus's connection pool to CICS holds 3,000 connections. At 0.2 seconds an inquiry, a region running 20 tasks completes at most 100 inquiries a second. During the ten locked minutes it completed almost none, while retries offered up to about 120 attempts a second. Those attempts could not all reach the region. Each one held a bus connection while it waited in the region's queue, so the bus's pool filled, and the portal's threads filled behind it; the pools capped how much was in flight, not how much was offered. When the lock cleared, the backlog was already there: close to 3,000 requests queued in front of a region that clears 100 a second. A request joining the back of that FIFO backlog waits roughly 30 seconds before it starts (3,000 divided by 100), ignoring new arrivals ahead of it and variation in service time. That is backlog arithmetic, not a steady-state mean from Little's law: while offered load exceeds service capacity there is no finite steady-state queue average. The wait exceeds the portal's 20 seconds and reaches the bus's 30. The binding limit is the region's 100 a second; the pools only decide where the excess waits. Every request that reaches the front belongs to a caller who has given up, and that caller's retry joins the back of the queue, so the queue never shrinks while offered load stays above 100 a second. The region is busy at its limit, and goodput, the rate of useful, completed work, which here means answers someone is still waiting for, stays near zero.
IBM's documentation for the CICS task limit says what happens next: CICS "queues requests for tasks greater than this number but does not action (attach) them" until the count drops. A queue in front of a full callee is useful for a burst that will pass. It is harmful when every queued request will outlive its caller. Google's site reliability engineers put the point plainly in the chapter "Addressing Cascading Failures" of their book: "servers spend resources handling requests that will exceed their deadlines on the client", and they advise "small queue lengths relative to the thread pool size (e.g., 50% or less)".
So the first part of admission is a concurrency limit that is set on purpose, estimated from stable-load averages, then validated with latency distributions, headroom and overload tests, with a short queue behind it. The second part is deciding what happens to the work that does not fit.
Admission and the shedding order Admission control means a callee, or a gate in front of it, decides for each arriving request whether to take it on now, queue it briefly, or refuse it at once. Load shedding is the refusing. Both protect useful completions. Throughput counts completed work per unit time; goodput counts the useful subset. Started work is the admission rate, a different measure.
Designed to Fail Well · Every Boundary Holds                                                        39 Refusing well needs two things written down before the surge: what each refused caller is told, and the order in which kinds of work are refused.
HTTP already has the words for the first. RFC 6585 (April 2012) defines status code 429: it "indicates that the user has sent too many requests in a given amount of time ("rate limiting")", and the response "MAY include a Retry-After header indicating how long to wait before making a new request." RFC 9110 (June 2022) adds that a server sends Retry-After "to indicate how long the user agent ought to wait before making a follow-up request", and that with a 503 (Service Unavailable) it says how long the service is expected to be unavailable. A refusal that carries a time is a promise the caller can plan around. A refusal without one invites the very retry storm admission was meant to stop.
For the second, the shedding order, Google's chapter "Handling Overload" describes four request criticality values. CRITICAL_PLUS is "Reserved for the most critical requests, those that will result in serious user-visible impact if they fail"; CRITICAL is "The default value for requests sent from production jobs"; SHEDDABLE_PLUS is "Traffic for which partial unavailability is expected"; SHEDDABLE is "Traffic for which frequent partial unavailability and occasional full unavailability is expected." The names matter less than the idea: every request carries its own answer to "may I be refused?", set by the caller's owner in advance, so that nobody has to decide it during the outage.
The same chapter describes a client that throttles itself. Each client counts the requests it sent and the ones the callee accepted, and once requests run ahead of accepts it starts to refuse locally. The client "can continue to issue requests to the backend until requests is K times as large as accepts", and the team writes that "We generally prefer the 2x multiplier." Admission then happens on both sides of the call: the callee refuses what it cannot hold, and the caller stops sending what is likely to be refused.
For the insurer, the June 2026 decision put an admission limit per flow at the bus and wrote the shedding order into the operations runbook (figure 4.1): status is shed first, then upload. Each flow is refused at its own limit; the order matters where the flows still share something, the bus's own capacity and the mainframe's capacity overall, and when those run short the bus refuses status before upload. A refused policyholder gets eligible cached status with its as-of time, or explicit temporary unavailability (chapter 5). Broker callers meet a second gate on the portal status flow: a per-broker limit refuses a broker that retries too often, with a 429 and a Retry-After. A broker's system cannot be stopped from retrying, only refused. Claim entry is never shed by the bus, because it never passes the bus: it runs in its own CICS region through the 1982 entry transaction. What May lacked was not a switch to turn status off; an operator found one. It lacked a switch that was known, owned and written down, so that it could be turned in minutes rather than hours. After May the switch is documented and logged, to be practiced at the first game day.
Designed to Fail Well · Every Boundary Holds                                                    40        F I G U R E 4.1
```
   Admission at the bus protects each flow and its destination
        WHAT ARRIVES

                Broker portal status                                              Admitted to separate regions:
                per-broker limit, 429                                               status to status region;
                                                                                    upload to upload region
                                                                   within limit
                                                   Admission
                 Policyholder status               at the bus:
                       (portal)                 a concurrency
                                                 limit per flow
                                                                   over limit

                  Document upload                                                 Refused: eligible cached status
                      (portal)                                                       or explicit unavailability;
                                                                                         upload: try later


        PRIORITY UNDER SHARED-RESOURCE PRESSURE


                        1 shed first               2 shed next                       never shed by the bus
                   status: policyholders         document upload                     claim entry: own CICS
                        and brokers                                                  region, not on the bus




   Each flow has its own aggregate outstanding-attempt limit, including orphaned work. Shared-
   resource pressure sheds status before upload; a flow reaching its own limit does not require
   shedding an unrelated flow. Claim entry is off the bus.
   Author's diagram of the insurer's design after May 2026 (illustrative), following the idea of request
   criticality in Google's Site Reliability Engineering book, chapter 21.
```
Admission at a synchronous call is not the same as back-pressure in a queue, where a slow consumer makes a producer wait; queue back-pressure is covered earlier in this series. The difference is the caller. A queue's producer can wait. A policyholder at a browser cannot, so the kind answer to them is a fast one.
Metastable failure: when the reaction outlives the cause In 2021 Nathan Bronson, Abutalib Aghayev, Aleksey Charapko and Timothy Zhu gave the May afternoon its name. Their paper "Metastable Failures in Distributed Systems", presented at the Workshop on Hot Topics in Operating Systems (HotOS '21, held online 1 to 3 June 2021), drew on, in the authors' words, "experiences from a decade of operating hyperscale distributed systems". They define the pattern this way: metastable failures "occur in open systems with an uncontrolled source of load where a trigger causes the system to enter a bad state that persists even when the trigger is removed." In that state "the goodput (i.e., throughput of useful work) is unusably low, and there is a sustaining effect", often work amplification, that keeps the system there.
Designed to Fail Well · Every Boundary Holds                                                                            41 The paper describes three states. A system is stable at low load. Above a threshold, which the authors call "implicit and invisible", it becomes vulnerable: still healthy, but one trigger away from the third state, metastable. They add a point every capacity planner should read twice: "many production systems choose to run in the vulnerable state all the time because it has much higher efficiency than the stable state."
Their first worked example is a retry storm. A web application sends one query to a database and one retry if the first does not return in a second; a ten-second network outage sends the database into high latency, and "So long as latency is high, client queries will continue at 560 QPS due to retries. This will prevent the database from recovering." The system "will remain there until the load is significantly reduced or the retry policy is changed." Replace the database with a CICS region and the one retry with eleven, and the paper describes May (figure 4.2).
```
   F I G U R E 4. 2

   Stable, vulnerable, metastable: the trigger lasted ten minutes,
   the loop it started lasted two hours
         Normal                                  Busy                                 Minute 0                           During the trigger
               Stable: status                        Vulnerable: healthy,               Trigger: a long unit     RETRY      Overloaded: region
                  answers in                          but with no room                   of work locks IMS                    at its task limit,
             well under a second                      for slow answers                  open-claim records                  almost no goodput




         Minute 10                               Minute 10 to 2 h                     About 2 hours                      Minutes later
                 Trigger clears:           ORPHANS    Metastable loop:                   Operator sheds the                   Region drains;
                locks released,                       requests queue,                   status flow at the bus               portal recovers;
                 region still full                     time out, retry                   (admission to zero)                  status returns




    Red boxes and chips: the failure and what sustained it. Times are illustrative.


   A metastable failure in the May 2026 afternoon: the trigger cleared, the sustaining loop of
   retries and orphaned work did not, and only shedding the status flow let the region drain.
   Author's diagram based on the stable, vulnerable and metastable states of Bronson et al., HotOS 2021,
   applied to the illustrative insurer; times illustrative.
```
Two of the paper's claims change how an incident is reviewed. First, the root cause is the loop, not the trigger: "It is common for an outage that involves a metastable failure to be initially blamed on the trigger, but the true root cause is the sustaining effect." A review that ends at "a long unit of work held locks" has fixed one trigger out of many. This does not contradict Cook's warning in chapter 1 that no single root cause explains a failure; the paper's point is narrower. Of the contributing causes, the loop is the one a fix must break.
Designed to Fail Well · Every Boundary Holds                                                                                                           42 Second, recovery needs "a strong corrective push, such as rebooting the system or dramatically reducing the load." Waiting does not help; the loop is self-sustaining by definition.
A year later a larger study cataloged the pattern in the wild. "Metastable Failures in the Wild" by Lexiang Huang and seven co-authors (OSDI '22, Carlsbad, July 2022) studied "22 metastable failures from 11 different organizations" and found that "at least 4 out of 15 major outages in the last decade at Amazon Web Services were caused by metastable failures." On the sustaining effect, the authors write: "By far, the most common sustaining effect is due to the retry policy, affecting more than 50% of the studied incidents."
The practical tests follow from the definition. Is the callee running in its vulnerable state on a normal busy day, with little room between normal latency and its limit? Which features multiply work when latency rises: retries, failover, cache misses, slow error paths? And what is the strong corrective push, who is allowed to apply it, and how quickly? For the insurer the push was always available: shed the status flow at the bus. The design question was to make it a limit that acts by itself, with an operator switch behind it.
Two outages in the provider's own words Large providers publish post-event summaries, and two of Amazon Web Services' summaries show the pattern at a scale no insurer runs. The quotations below are from those summaries, dated as AWS lists them on its post-event summaries page; the reading of them as metastable is this book's.
Designed to Fail Well · Every Boundary Holds                                                       43         AWS DYNAMODB, 20 SEPTEMBER 2015: RETRIES THAT HELD A SERVICE DOWN
```
    In AWS's "Summary of the Amazon DynamoDB Service Disruption and Related Impacts in
    the US-East Region" (20 September 2015, aws.amazon.com/message/5467D2), the trigger
    was small: at 2:19am PDT "there was a brief network disruption" affecting a portion of
    DynamoDB's storage servers. Those servers then asked the internal metadata service for
    their membership, the list of partitions each one serves. The responses had grown, because
    global secondary indexes "have their own set of partitions on storage servers and therefore
    increase the overall size" of that data, and "a portion of the metadata service responses
    exceeded the retrieval and transmission time allowed by storage servers." Servers that
    could not get their membership "removed themselves from taking requests", and
    "Unavailable servers continued to retry requests for membership data, maintaining high
    load on the metadata service." Adding capacity did not work at first. At 5:06am PDT, "After
    several failed attempts at adding capacity", AWS "decided to pause requests to the
    metadata service", an action that "decreased retry activity, which relieved much of the
    load". Among the changes AWS listed: "we are reducing the rate at which storage nodes
    request membership data".

    The structure is the May afternoon in another vocabulary: a brief trigger, a timeout shorter
    than the slowed work, retries that kept the callee overloaded, and recovery only when the
    incoming work was cut off. The fix AWS chose first, more capacity, could not be applied
    while the overload lasted.
```
Designed to Fail Well · Every Boundary Holds                                                           44         AWS US-EAST-1, 19 TO 20 OCTOBER 2025: A RECOVERY HELD DOWN BY ITS OWN RETRIES
```
    The second summary, "Summary of the Amazon DynamoDB Service Disruption in the
    Northern Virginia (US-EAST-1) Region" (listed under 19 October 2025,
    aws.amazon.com/message/101925), covers 11:48 PM PDT on 19 October to 2:20 PM PDT
    on 20 October 2025. AWS states that "The root cause of this issue was a latent race
    condition in the DynamoDB DNS management system", which left "an incorrect empty
    DNS record for the service's regional endpoint". DynamoDB itself recovered in the early
    hours of 20 October. The part that bears on this chapter came after. A subsystem of AWS's
    compute service that keeps a lease on each physical server, which AWS calls the
    DropletWorkflow Manager (DWFM), fell behind on those leases while DynamoDB was
    unavailable. As it tried to restore them, "efforts to establish new droplet leases took long
    enough that the work could not be completed before they timed out", and "Additional work
    was queued to reattempt establishing the droplet lease." AWS writes that "DWFM had
    entered a state of congestive collapse" and "was unable to make forward progress in
    recovering droplet leases." The recovery, by AWS's account: "at 4:14 AM engineers
    throttled incoming work and began selective restarts of DWFM hosts", and "Restarting the
    DWFM hosts cleared out the DWFM queues, reduced processing times".

    The same summary describes a health check that made things worse. The network load
    balancer's health checks brought new instances into service before their network state had
    propagated, and "This resulted in health checks alternating between failing and healthy",
    which led to capacity being taken out of service; automatic failover of those checks was
    disabled during the recovery. Among the changes AWS lists are a velocity control that
    limits how much capacity a single load balancer can remove, and a throttle that will "rate
    limit incoming work based on the size of the waiting queue". Both are admission controls:
    one on how fast a safety mechanism may act, one on how much work a recovering system
    may accept.
```
Neither summary says the word metastable. Both describe work that timed out, was queued again and kept a system from recovering after its trigger was gone, and both describe the same cure: throttle what comes in, clear what is queued, then let capacity return.
When the safety machinery is the load The fair objection to this book is that resilience machinery causes outages. Retries, failover, health checks and caches are each added to make a system more reliable, and each appears above as part of a sustaining loop. Bronson and his co-authors say it directly: "Paradoxically, the root cause of these failures is often features that improve the efficiency or reliability of
Designed to Fail Well · Every Boundary Holds                                                           45 the system." They describe one geo-distributed system "that added additional retries and failover destinations to improve its steady-state reliability" and reached "a worst-case work amplification of over 100×."
The objection is often right, and it does not lead to removing the machinery. It leads to asking one more question of every mechanism: what does it do when everything fails at once? A retry helps when failures are rare and independent; under overload it multiplies load, so it needs a budget. A failover helps when one replica is sick; when all are slow it moves the overload around, so it needs a limit on how much it may move. A health check helps when it removes a broken node; when it removes healthy nodes in a flapping cycle it becomes the outage, so it needs a velocity limit like the one AWS added. A cache helps until it is cold (chapter 5).
The paper's own list of remedies (references omitted) reads as a set of admission choices: "disable failover and retries or set a retry budget, switch to LIFO scheduling to allow some requests to meet their deadline, reduce internal queue sizes, enforce priorities during overload, shed load by rejecting a fraction of requests or clients, or even use the Circuit Breaker pattern to block all requests." It also warns that small tests rarely show the loop, because "the strength of the feedback loop is affected by constant factors that vary with scale"; rehearsal at realistic load is the subject of chapter 10.
```
    A metastable failure is not fixed by finding its trigger. It is fixed by
    breaking the loop that outlives the trigger.


    JUAN'S LENS
    I read incident reviews for one sentence: "the system recovered once the trigger
    cleared." When it is missing, the review is about a loop, and the action list should
    name the limit that breaks it and the person who may apply it. A switch nobody is
    sure they may turn is not a control. In May the switch existed for two hours before
    anyone used it.


    O U R V I E W, A S O F N O V E M B E R 2 0 2 6

    We expect admission limits, with explicit refusals and Retry-After, to move from an
    operations setting to a published term of every synchronous interface contract, in
    the same place as its schema, so that a caller learns its limit from the contract and
    not from an outage.
```
Designed to Fail Well · Every Boundary Holds                                                    46         SECURITY LENS
```
    Who can change it. The admission limits and the shedding order are as powerful as
    any firewall rule: set to zero, they take a service offline. At the insurer only operations
    may change them, every change is logged, and the operator switch for the status
    flow is documented and logged, to be practiced at the first game day. A broker
    cannot raise its own share; its credentials carry its limit at the broker API. How fast it
    is fixed. A limit is a setting, so it can change in seconds, which is the point in a surge
    and the risk at any other time; a change outside an incident needs a second
    approver. What AI changes. An agent that calls a tool, gets a refusal and tries again
    is a retrying caller like any other, and it can generate load faster than a person
    pressing refresh. Agents get their own flow label and limit at each gate, honor Retry-
    After, and never hold a credential that bypasses admission. Overload as a deliberate
    attack belongs to security operations; the same limits blunt it.
```
Designed to Fail Well · Every Boundary Holds                                                          47     D E C I S I O N CA R D · D C -2 0 2 6 - 6 3
```
June 2026               Accepted           Owner: Head of claims operations     Supersedes: none
                                                The bus admits status requests up to a set concurrency and sheds them
```
1     Decision first, before document upload; claim entry does not pass the bus. Upload keeps working when status demand spikes. 2 Outcome and binding                            Binding constraint: The region's task limit and the attention of operations constraint in a surge. Bus admission: one aggregate cap per flow; retain permits until completion; status shed first, then upload 3 Boundaries and doors Operator switch: documented, logged, to be practiced at the first game day Queue everything: requests wait past their deadline 4 Options rejected Shed at random: upload fails with status Quality. Upload keeps its allocation during a status surge; shared dependencies can still fail. 5 Quality · Security · Visibility ·              Security. Only operations may change the limits. Cost Visibility. Shed counts by flow, alarmed when above zero for ten minutes. Cost. Some users see 'try later' in a surge. Limits set too high to protect anything. 6 How it fails, and how we                       Evidence: The planned game day replays the May afternoon; upload would see it should stay within its target. 7 Run                                            Operations center; the shedding order is in the runbook. 8 Reversal cost                                  Low. 9 Assumptions and Revisit                        Flows are labeled correctly at the bus. when                                             Revisit when: a new flow joins the bus. 10 Change guide                                  1. Status is shed before upload, always in that order.
Monday rule: for every synchronous service, write down its concurrency limit, the order in which it refuses work, what a refused caller is told, and who may turn the shedding switch, then turn it once in a test.
Designed to Fail Well · Every Boundary Holds                                                                                      48 CHAPTER FIVE
Isolation and Degraded Modes admit and shed wait and retry                               the door      promise     contain and recover the caller                                             the state        the estate T H I S C H A P T E R : W H E R E A D O O R FA I L S
Document upload's own work was not the cause of its failure on the May afternoon. Its code was fine, and it did not need the records the long unit of work had locked. Upload failed anyway, for two hours, because every pool it needed was full. It shared capacity with status inquiry at every step: a thread pool in the portal, the bus's connections to CICS and the CICS region itself. Status inquiry had filled all three, and the bus, whose 2007 setting applied to every flow, retried upload too. Policyholders who could not see their claim's status could not send the photos that would have moved it either. This chapter is about the two decisions that follow from that: which work may share capacity with which, and what a service says when the part it depends on is slow or gone.
Bulkheads: capacity that cannot be borrowed A ship's hull is divided by watertight bulkheads so that a breach floods one compartment, not the ship. Michael Nygard describes the software version in Release It! Design and Deploy Production-Ready Software (Pragmatic Bookshelf, first edition 2007); in the second edition (January 2018), Bulkheads sit among the stability patterns beside Timeouts and Circuit Breaker. A bulkhead gives one kind of work its own share of a limited resource, a thread pool, a connection pool, a process or a whole region, so that when that work stalls it can exhaust only its own share.
The May afternoon had three places where a bulkhead was missing, and each one let the overload spread to work that had nothing to do with the trigger:
```
  The portal's thread pool. Status and upload drew threads from one pool. Status
  requests waited 20 seconds each and then retried, so the pool filled with waiting status
  threads and upload requests found none free.
  The bus's connections to CICS. Orphaned status work held the bus's connection pool
  to CICS, with no cap on the share one flow could take, and upload's own attempts, retried
  under the same 2007 setting, waited for the same connections.
```
Designed to Fail Well · Every Boundary Holds                                                                  49       The CICS region. Status inquiry and the document upload transaction ran in one region, and status filled its task limit; upload's transactions queued behind status. Claim entry was not there: it already ran in a region of its own, which is why intake was unaffected.
The June 2026 design (figure 5.1) closes all three. Upload moves to an additional region, leaving the existing region dedicated to status; 'its own region' describes that isolation, not a new status-region adoption year. The portal has a status pool and an upload pool. The bus admits each flow up to its own limit (chapter 4), which caps the share of connections status can take. Status inquiry runs in its own CICS region with its own task limit, apart from upload; claim entry keeps the region it already had. A status overload can now fill only the status pool, the status share of the bus and the status region. That is the outcome the design buys: the overload still happens, but it stays the size of its cause.
```
   F I G U R E 5.1

   Bulkheads after May: status has its own portal pool, its own
   admission limit and its own CICS region
                                       PORTAL                              BUS                         MAINFRAME
                                                                                                                         since 1982
                                                                                                              CICS status region
                                                  Status                                                        own task limit
                                               thread pool
                                                             deadline              since 2007          status limit
          Policyholders                                                            ESB
        and broker callers                                                  admission per flow
                                                              upload         from June 2026        upload limit
                                                                                                                          since 2026
                                                                                                                  CICS upload
                                                 Upload                                                              region
                                               thread pool

                                                                                                                      shared reads

                                                                                                                                       since 1974
                                                                                      since 1982
                                                                          CICS entry region                               IMS open-claim
                                                                        own region before May;                               masters
                                                                          never via the bus


        door with a contract               since   year the layer was added



   Status inquiry no longer shares a thread pool or a region with upload, and claim entry keeps
   the region it already had, off the bus; the status and upload regions still read the same IMS
   open-claim records, the coupling that remains.
   Author's diagram of the insurer's design after May 2026 (illustrative); layer years are the insurer's
   adoption years.
```
Designed to Fail Well · Every Boundary Holds                                                                                                            50 Bulkheads have three costs, and the card below records them. The first is capacity: a pool that cannot borrow from its neighbor is idle when its own work is quiet, so the total must be larger than one shared pool would need. The second is operations: one more region to define, monitor and patch, under the outsourcing contract that runs the mainframe. The third is the coupling that remains. The status and upload regions still read the same IMS open-claim records, and a long unit of work that locks those records slows every reader of them. A bulkhead protects the capacity it divides and nothing beneath it. The card names that shared dependency as its main way to fail, so that nobody reads the figure as a promise it does not make.
Little's law gives a starting estimate: each flow's average occupancy is its admitted arrival rate times its average residence time under stable load. A deadline is not that average and does not necessarily end backend work. Pool sizes and concurrency caps also need headroom, measured tail latency and tests of bursts, lock waits and recovery. A timeout must not release a permit for a task that is still running.
Designed to Fail Well · Every Boundary Holds                                                    51     D E C I S I O N CA R D · D C -2 0 2 6 - 6 4
```
June 2026               Accepted           Owner: Chief architect, claims platform   Supersedes: none
                                                Move upload to an additional CICS region, leaving the existing region
```
1     Decision                                   dedicated to status; give each flow separate portal pools and bus connection allocations. Entry already has its own region. Status cannot consume upload's reserved pools; shared database or 2 Outcome and binding                            machine failures remain possible. constraint                                       Binding constraint: Shared capacity that let one flow starve the others in May. CICS: separate region and task limit for status, apart from upload 3 Boundaries and doors                           Portal: separate thread pools for status and upload Bus: separate connection allocations for status and upload One region with higher limits: the overload still spreads 4 Options rejected Move status off CICS now: that is a later move of the core plan Quality. Each flow keeps its own capacity. Security. No change to identities. 5 Quality · Security · Visibility ·              Visibility. Pool use per flow on the run board; region use monitored live by Cost the outsourcer, reported monthly and on request. Cost. One more region to run under the outsourcing contract. A shared dependency below the pools still couples them. 6 How it fails, and how we                       Evidence: Planned game day: status saturated; upload and entry expected would see it unaffected. 7 Run                                            The outsourcer runs the region; the portal team owns the pools. 8 Reversal cost                                  Medium: region set-up under contract. 9 Assumptions and Revisit                        The data both regions read can bear both. when                                             Revisit when: the core plan moves status off CICS. 10 Change guide                                  1. No flow shares a pool or region with status without a review. Status and upload shared one region until June 2026; this decision splits them.
Circuit breakers: stop calling what is failing A bulkhead limits how much damage a slow callee can do. A circuit breaker limits how long the caller keeps trying. Martin Fowler's description of the pattern (6 March 2014) credits the same book: "Michael Nygard popularized the Circuit Breaker pattern to prevent this kind of catastrophic cascade."
The breaker wraps a call and keeps a count. While it is closed, calls pass through and failures are counted. When failures cross a threshold it opens, and in Fowler's words "all further calls to the circuit breaker return with an error, without the protected call being made at all". After a wait it moves to a third state, "half open", "meaning the circuit is ready to make a real call as trial to see if the problem is fixed." A successful trial closes it; a failed one opens it again (figure 5.2).
Designed to Fail Well · Every Boundary Holds                                                                                       52        F I G U R E 5. 2
```
   A circuit breaker stops calling a callee that is failing, and tests it
   with one call before trusting it again

                           CLOSED                                                                                               OPEN
                     calls pass through;                               failures over threshold                             no call is made;
                    failures are counted                                                                               the caller answers now



                                                   succeeds                                                fails
                                                                                                                               wait ends




                                                                                trial                                        HALF-OPEN
                                                                                                    one call               one call allowed
                                                                                call                                      through as a trial




                                               While open, a caller uses an eligible fallback or reports unavailability.
                                           This is a generic pattern, not an installed breaker on the insurer's status path.




   Closed passes calls through and counts failures; open answers at once without calling; half-
   open lets one trial call decide whether to close again or stay open.
   Author's diagram based on Nygard, Release It! (2007), and Fowler, "CircuitBreaker" (6 March 2014);
   generic pattern; the insurer has not adopted a breaker on this path.
```
A breaker does three things a retry policy cannot. It turns a slow failure into a fast one, so the caller's threads are not held. It gives the callee a pause in which it can drain, which is the "strong corrective push" chapter 4 says a metastable failure needs. And it makes the caller decide, in advance, what to answer when the callee is not called.
Breakers fail in their own ways. A breaker per caller instance sees only its own traffic, so a hundred instances may open at a hundred different moments, or not at all if each sees too few failures. A threshold set on error counts may never trip on a callee that is slow rather than failing, unless timeouts count as failures. A half-open trial that admits many calls at once can knock a recovering callee down again. And breakers at every layer of a path behave like retries at every layer: they interact. The rule from chapter 3 applies here too: decide which layer owns the reaction, and let the others report.
The insurer did not add a breaker to the status path for now. Admission counts every outstanding attempt, including tasks whose callers have timed out, and refuses new work when that bounded share is full. It contains a slow region without assuming that its tasks can be canceled. It cannot force a stuck dependency to recover: the operator switch and the
Designed to Fail Well · Every Boundary Holds                                                                                                        53 outsourcer's recovery procedure remain necessary. A breaker could reduce repeated probes of a persistently failing dependency, but would need its own thresholds and recovery test. The portal uses the cache contract below when a call is refused.
Degraded modes: a smaller answer, stated honestly In 1999 Armando Fox and Eric Brewer separated two things that "availability" usually blurs. In "Harvest, Yield, and Scalable Tolerant Systems", presented at the Seventh Workshop on Hot Topics in Operating Systems (HotOS VII), they named two measures of correct behavior: "yield, which is the probability of completing a request, and harvest, which measures the fraction of the data reflected in the response, i.e. the completeness of the answer to the query." In the presence of faults, they wrote, "there is typically a tradeoff between providing no answer (reducing yield) and providing an imperfect answer (maintaining yield, but reducing harvest)."
That tradeoff is the design space of a degraded mode: a planned, smaller service the system gives when it cannot give the full one. Search can return results from the shards that answered. A product page can drop its recommendations. Klein, Maggio, Årzén and Hernández-Rodriguez gave one version a name in "Brownout: Building More Robust Cloud Applications" (ICSE 2014, Hyderabad): the paradigm, in their abstract, "is based on optional code that can be dynamically deactivated through decisions based on control theory." A brownout turns off the optional parts of the work before the essential parts are refused.
Every degraded mode is a promise with a weaker term, and it is honest only if it says so. The insurer's choice for status (card DC-2026-65) is to show the last known status, always with its as-of time: a live read at most 15 minutes old, or else a completed nightly snapshot at most 24 hours old. If neither qualifies, the portal states that status is temporarily unavailable. On a normal day the portal answers from a live read; the cache answers when status is shed or slow. The status owner fills it, not the page that asked: each live read's answer is written when it returns, whether or not the click that asked is still waiting, using the already admitted attempt without a new query or retry and retaining its permit until completion, and the nightly cycle writes the status of every claim open at that cycle. Live and completed-cycle versions are retained separately. The as-of time is the source observation or snapshot time, not the time the answer finishes returning. Within each tier, publication compares source versions and rejects an older result arriving late; if ordering cannot be established, it does not replace the known version. A claim opened today has no cached entry until its first live read. In May there was no such cache, and the harm was no answer and no as-of time at all. A policyholder who sees "Assessed, as of 14:05" can act on it. A policyholder who sees "Assessed" without a time cannot tell a stale answer from a current one, and may act on it as if it were current.
Designed to Fail Well · Every Boundary Holds                                                     54 A staleness contract on a cache has four parts, and each needs an owner:
```
  The bound. How old an answer may be, chosen from how fast the data changes and
  what a reader does with it. For status the bound has two tiers, at most 15 minutes for a
  live read and at most 24 hours from the completed cycle's snapshot time for the cycle
  copy; neither would be acceptable for a payment.
  The label. Every answer from the cache carries its as-of time, all the way to the screen.
  The refusal. Past the bound, the cache stops answering instead of serving older data
  quietly: if neither tier qualifies, including a new claim with no cache entry or a missing
  cycle, the portal says 'Status temporarily unavailable' with contact guidance. It never
  substitutes an invented status. A late cycle does not reset the snapshot's age.
  The alarm. The age of the oldest answer served is measured, and an alarm sounds
  before the bound is reached. A frequent failure of a cache is not wrong data; it is old data
  served for hours because nobody watched its age.
```
Which state may be served stale, and within what bound, is a question about the data, not about the cache. Chapter 12 sorts the claims system's state into three classes and gives portal status its place among them; a payment instruction never gets a degraded mode of this kind.
The cold cache: when the fallback carries the load A cache added as a fallback has a way of becoming capacity. If the status cache answers most requests on a normal day, the region behind it is soon sized for the requests the cache misses. The day the cache is empty, after a restart or a deployment, every request reaches the region at once.
Bronson and his co-authors describe exactly this as a metastable failure. With a look-aside cache at a 90% hit rate in front of a database, "the web application can now handle 3,000 QPS because only 1 out of 10 user requests result in a database query"; but if the cache is lost while load is above what the database alone can serve, "the low cache hit rate leads to slow database responses, which prevents filling the cache. In effect, losing a cache with a 90% hit- rate causes a 10× query amplification." They also note a structural remedy: with a read- through cache, "although the web application will give up on the request, the cache will still be filled, which steadily increases the hit rate until the system is healthy again."
Two rules follow for any cache of this kind. The callee behind it is sized to survive the cache being empty at a normal busy hour, even if slowly, so the cache stays a fallback and not a load-bearing wall. And the cache is filled by the component that owns it, not by a caller that may give up first. The insurer's status cache meets the second rule for both fills, because the status owner writes each answer when it returns. That does not make the cache full. A claim opened today has no entry until its first live read, and if last night's cycle did not run, the
Designed to Fail Well · Every Boundary Holds                                                         55 cycle's tier is missing and the refusal above applies. Whether a restart keeps the cycle's copy depends on storing it durably and reloading it before the portal takes traffic, which the restart runbook has to check. The first rule is the region's sizing, which the bulkhead now makes a question about status alone. Recovery as a failure mode of its own, including restart herds and cold starts across a whole estate, is the subject of chapter 9.
The mainframe had these first
```
    W H AT H A S N ' T C H A N G E D

    Every pattern in this part of the book has a mainframe ancestor that the insurer has
    run for decades. A CICS region has had the region's maximum task limit, a class of
    transactions with its own task limit that caps one kind of work, separate regions that
    fail apart, and a commit point that commits or backs out a unit of work. The
    mainframe's workload manager groups work in service classes, each with a goal and
    an importance that decides who suffers first when goals cannot all be met. IBM's
    documentation dates its design for mainframes that cooperate as one system to
    1994. These controls were the answer to an era whose binding constraint was one
    expensive machine, later a few tightly coupled ones, shared by everything: isolation
    had to be configured inside it, because for most of that era there was no second
    machine to move work to. The ideas did not change when the machines multiplied.
    What changed is who must set them: a mainframe team once set every limit in one
    place, and a service estate now needs every caller and callee to set its own.
```
Designed to Fail Well · Every Boundary Holds                                                      56     F I G U R E 5.3 The mainframe had these controls first: what each one limits, and the pattern it carries today
```
                                           What it limits or
   Control (IBM name)                                              The pattern today     In this book
                                           promises

   MXT (maximum                            The most user tasks     A concurrency limit   Ch 4: the May region
   tasks)                                  a CICS region runs at   at the callee         sat at it
                                           once; requests
                                           above it are queued,
                                           not attached

   Transaction classes                     The most tasks of       A bulkhead inside     Ch 5: one kind of
   (MAXACTIVE)                             one class that run at   one process           work, one limit
                                           once, so one kind of
                                           work cannot take the
                                           region

   PURGETHRESH                             Caps tasks waiting in   A bounded queue       Ch 4: queue small,
                                           a class;                that sheds            answer fast
                                           PURGEACTION=ABE
                                           ND gives AKCC,
                                           while DISCARD
                                           selects discard
                                           behavior

   DTIMOUT (deadlock                       Applies to eligible     A conditional wait    Ch 2, Ch 11: count
   timeout)                                purgeable waits; not    timeout               outstanding IMS
                                           a task-lifetime                               work; outsourcer
                                           bound.                                        owns database-side
                                           DBCTL/DLSUSPND                                recovery
                                           waits cannot be
                                           purged this way

   Separate CICS                           Work split across       A bulkhead between    Ch 5, Ch 8
   regions                                 regions that are        processes; a cell
                                           sized, tuned and fail
                                           apart
```
Designed to Fail Well · Every Boundary Holds                                                                        57                                                What it limits or Control (IBM name)                                               The pattern today     In this book promises
```
   WLM service classes                     Work grouped in          Resource              Ch 5: allocation is
   and importance                          service classes,         prioritization by     distinct from request
                                           each with a              business importance   rejection
                                           performance goal
                                           and an importance
                                           used when goals
                                           cannot all be met

   SYNCPOINT and                           Commits, or backs        An atomic commit      Ch 6
   SYNCPOINT                               out, the changes to
   ROLLBACK                                recoverable
                                           resources in a unit of
                                           work

   Parallel Sysplex                        z/OS systems             Replication and       Ch 8, Ch 9
   (1994) and GDPS                         cooperating for high     failover
                                           availability; GDPS, a
                                           set of offerings for
                                           resiliency across
                                           sites

Each control is a named, documented limit or promise; the patterns of this part of the book give
the same ideas to callers and callees that never ran on a mainframe.
Source: IBM documentation for CICS Transaction Server (MXT, transaction classes, PURGETHRESH and
AKCC, DTIMOUT, DBCTL/DLSUSPND wait resources and DBCTL transaction purging, SYNCPOINT
ROLLBACK, z/OS Workload Manager service classes, Parallel Sysplex principles) and IBM Redbooks SG24-
8241 (GDPS); the insurer's use is illustrative.
```
The table in figure 5.3 gives each control its IBM name, including the limits of the deadlock timeout discussed in chapter 2. It is also a reminder for a modernization plan. When a flow moves off CICS, the limits it had there do not move with it unless someone writes them down: the class of transactions that capped it, the region that isolated it, the importance that governed resource priority. Moving the core is covered earlier in this series as a plan, not a history; the controls in figure 5.3 belong on its checklist.
Designed to Fail Well · Every Boundary Holds                                                                          58         SECURITY LENS
```
    Who can change it. Pool sizes, task limits and breaker thresholds are configuration,
    and configuration that decides who gets capacity is a control. At the insurer the
    outsourcer changes the regions under the contract's change process; the portal
    team owns the pools; the staleness bound is owned by claims operations, because it
    is a promise to policyholders. How fast it is fixed. A pool size or a breaker threshold
    changes in minutes. A new region takes a change window under the outsourcing
    contract, which is why the split was decided in June and not during the afternoon.
    What AI changes. An agent that someday reads claim status is a caller like any other
    and gets its own pool and limit, so a looping agent fills only its own share. A cache
    that holds personal data is a store of personal data: it holds only what the
    policyholder may see, expires on the same bound, and is covered by the same
    access rules as the record it copies. A degraded answer must never widen what a
    caller may read.
```
Designed to Fail Well · Every Boundary Holds                                                      59     D E C I S I O N CA R D · D C -2 0 2 6 - 6 5
```
June 2026               Accepted           Owner: Head of claims operations    Supersedes: none
                                                When status is slow or shed, show a dated live-read cache entry at most 15
```
1     Decision                                   minutes old, else a completed nightly snapshot at most 24 hours old; otherwise report unavailability. Policyholders get a useful answer instead of an error during a surge. 2 Outcome and binding                            Binding constraint: A stale answer can mislead; an error drives repeat constraint calls. Portal status cache: filled by the status owner from every live read and 3 Boundaries and doors                           from the nightly cycle for claims open at that cycle; as-of time always shown Show nothing: repeat calls and duplicate claims 4 Options rejected Show cached status without a time: hides staleness Quality. Both age bounds enforced before serving; no eligible value means explicit unavailability. 5 Quality · Security · Visibility ·              Security. The cache holds only what the policyholder may see. Cost Visibility. Share of answers served from cache, by hour. Cost. A cache and its refresh. The cache serves old answers because nobody watches their age. 6 How it fails, and how we                       Evidence: Age at serving time, missed cycles, refusals and expired-entry would see it violations. 7 Run                                            Portal team. 8 Reversal cost                                  Low. Claims operations accepts both age tiers; regression to an older snapshot 9 Assumptions and Revisit                        is explicitly warned. when Revisit when: complaints about stale status appear. 10 Change guide                                  1. Never show status without its as-of time or beyond its tier's age bound.
Monday rule: list the pools every critical flow shares with a less critical one, split the one that would hurt most this quarter, and give every cached answer an as-of time and an age alarm.
Designed to Fail Well · Every Boundary Holds                                                                                      60 PA R T I I I · S TAT E CHAPTER SIX
What a Database Can Promise promise wait and retry                            admit and shed   the state   contain and recover the caller                               the door                       the estate T H I S C H A P T E R : W H E R E A D O O R FA I L S
The May afternoon began with a promise kept. A long unit of work in the CICS region that serves status inquiry held locks on IMS open-claim master records, and every inquiry that needed those records waited. Nothing was broken. The database was doing exactly what it promises: no reader would see a claim half changed. The storm that followed came from the callers, but the first wait came from isolation, and isolation is a promise someone chose. This chapter is about those promises: what a single database can guarantee, what one commit across two stores costs, what a rented replicated service can and cannot say, and how to choose the promise per kind of state rather than per product.
What a commit promises, and what isolation costs A transaction is a group of reads and writes that the store treats as one unit. Haerder and Reuter, in "Principles of Transaction-Oriented Database Recovery" (ACM Computing Surveys, December 1983), named its four properties: "atomicity, consistency, isolation, and durability (ACID)". Atomicity means all or nothing. Consistency means the transaction moves the data from one valid state to another, by the application's rules. Durability means a committed result survives a crash. Isolation is the one that decides how long other work waits, and it is the one most often set without anyone deciding.
Isolation says what a transaction may see of other transactions running at the same time. The SQL standard of 1992 defines four levels: "READ UNCOMMITTED, READ COMMITTED, REPEATABLE READ, or SERIALIZABLE", and it separates them by three phenomena they allow or prevent: a dirty read (seeing a change that is later undone), a non- repeatable read (reading the same row twice and getting two answers) and a phantom (a query that returns new rows the second time). Serializable is the strongest of the four SQL levels: the result is the same as some one-at-a-time order. It says nothing about real time; strict serializability, at the top of the ladder later in this chapter, adds that.
Designed to Fail Well · Every Boundary Holds                                                                  61 The definitions were not as tight as they looked. Berenson, Bernstein, Gray, Melton and the O'Neils, in "A Critique of ANSI SQL Isolation Levels" (SIGMOD, San Jose, May 1995; quoted here from the Microsoft Research report MSR-TR-95-51 of June 1995), showed that "these phenomena and the ANSI SQL definitions fail to characterize several popular isolation levels". The same paper defined snapshot isolation, in which each transaction reads from a snapshot taken when it starts, and showed that it permits write skew: two transactions each read the same data, each make a change that is valid on its own, and together they break a rule neither broke alone. Adya's MIT thesis (March 1999) then gave "the first implementation-independent specifications of existing ANSI isolation levels", using graphs of dependencies between transactions rather than the locks a product happens to take.
What each isolation level lets through, as Berenson et al. (1995) characterize it (repeatable read as a locking implementation; products using the same label may differ) Non- Level                         Dirty read    Lost update   repeatable   Phantom         Write skew read
Read                          Possible      Possible      Possible     Possible        Possible uncommitted
Read                          Prevented     Possible      Possible     Possible        Possible committed
Repeatable                    Prevented     Prevented     Prevented    Possible        Prevented for read                                                                                   existing rows; predicate anomalies remain possible
Snapshot                      Prevented     Prevented     Prevented    Sometimes       Possible isolation                                                              possible
Serializable                  Prevented     Prevented     Prevented    Prevented       Prevented
The lost update column is the one that most often reaches money: two transactions read the same amount, each adds to it, and the second write overwrites the first. Read committed allows it.
Write skew is the anomaly that reaches business rules, so it is worth one example. Suppose the insurer kept a rule that a claim may have at most one open advance (an illustration, not one of its rules). Two requests for the same claim arrive together. Under snapshot isolation each reads the claim, sees no open advance, and inserts one. Neither transaction changed a row the other changed, so both commit, and the claim now has two. Because the conflict
Designed to Fail Well · Every Boundary Holds                                                                62 runs through inserts, a locking repeatable read would let it through as well: its "Prevented" in the table covers write skew on rows both transactions already read, and an insert of a new row is a phantom that only serializable isolation, or a lock on the range, stops. Under serializable isolation one of them would wait or be aborted. The cheaper fixes are to make the rule a constraint the store enforces on one row, or to have both requests update the same claim row so that they collide; either turns a rule across rows into a conflict the store can see.
For a decision maker the history reduces to three points.
```
  The name on the setting is not the promise. Two stores that both say "repeatable
  read" may allow different anomalies, and a setting called serializable that is in fact
  snapshot isolation still lets write skew through. Ask which anomalies are allowed, not
  which label is used.
  Isolation is paid for in waiting or in retries. A store that locks makes readers wait
  for writers, as on the May afternoon. A store that keeps versions lets readers go ahead but
  aborts some writers at commit, and those writers must retry, which brings chapter 3 back
  into the database.
  The longest transaction sets the wait. Write locks are held until the commit; at the
  weaker levels, read locks may be released sooner. A unit of work that runs for ten minutes
  holds its locks for ten minutes, whatever the deadlines of the callers waiting behind it.
```
The insurer's trigger in May was the third point. The fix that belongs to this chapter is not a weaker isolation level for status inquiry. It is to stop status reads from waiting without limit behind a long unit of work: after May caller waits are bounded and every outstanding backend attempt retains an admission permit. Eligible cached status can answer without touching those locks; persistent database waits require the outsourcer (chapter 5). Chapter 12's read model is the longer-term plan.
One commit across two stores: two-phase commit in CICS When one unit of work changes two stores, each store can commit on its own, but nothing yet makes them commit together. Two-phase commit does. A coordinator asks every participant to prepare; each participant votes whether it can obey a later commit decision and durably records a yes vote before replying. Visibility is governed by isolation, not by two-phase commit itself; a locking implementation such as this CICS path retains the required locks. If all vote yes, the coordinator tells them to commit; if any votes no, it tells them all to back out. Gray described the protocol in "Notes on Data Base Operating Systems" (Springer Lecture Notes in Computer Science 60, 1978). Lampson and Sturgis worked it out for a distributed store at Xerox PARC in "Crash Recovery in a Distributed Data Storage
Designed to Fail Well · Every Boundary Holds                                                       63 System"; the version quoted here is the report dated 1 June 1979, which, as Lampson's note on his web page for it says, "was circulated in several drafts, but it was never published", and which states the rule: "Any algorithm which works in this way is called a two-phase commit".
```
   F I G U R E 6.1
   Two-phase commit in a CICS unit of work: after a yes vote, a
   participant waits, or guesses
                  Claim update                           CICS commit                          IMS                         Second resource
                      task                               (coordinator)                 open-claim masters                    manager

                                                 update claim (locks held)

                                                                   update record (locks held)

                                   commit unit of work

                                                                         phase 1: prepare

                                                                               yes

                                                                                            phase 1: prepare

                                                                                                  yes


                                                                  Both voted yes. Neither may commit or back out on its own now.
                                                                         phase 2: commit

                                                                                       commit never arrives


                             In doubt: locks held until the coordinator is back, or a forced commit or backout that may not match

            failure



   Between its yes vote and the outcome, a participant holds its locks and cannot decide alone;
   losing the coordinator in that window leaves the work in doubt until it returns or a forced
   decision, which may be wrong, ends the wait. Participant recovery is resource-specific; CICS
   subordinate wait settings do not control an IMS participant.
   Author's diagram based on Gray (1978), Lampson and Sturgis (1979) and IBM's CICS documentation on
   two-phase commit and in-doubt units of work; illustrative.
```
The weakness is in the window between the vote and the outcome. A participant that has voted yes has given up the right to decide alone. If the coordinator disappears at that moment, the participant can neither commit nor back out; it waits, holding its locks. Gray and Lamport put it in one line in "Consensus on Transaction Commit" (ACM Transactions on Database Systems, March 2006): "The classic Two-Phase Commit protocol blocks if the coordinator fails." Readers that require those locks wait with it; snapshot readers may
Designed to Fail Well · Every Boundary Holds                                                                                                    64 behave differently. The same paper gives the published answer, Paxos Commit, which "uses 2F+1 coordinators and makes progress if at least F+1 of them are working properly", at the cost of more messages.
The insurer runs this protocol every working day without calling it by name. A CICS task that changes claim data commits its unit of work when the program asks or, at the latest, when the task ends. When more than one resource manager is involved, IBM's documentation says, "CICS uses the two-phase commit protocol when trying to commit the UOW", and IMS takes part in the same two-phase commit (the table in figure 5.3 names the controls). When the link to a coordinator is lost after the vote, CICS keeps the unit of work in doubt, and in that case, the documentation says, "all locks are retained." For CICS acting as an in-doubt subordinate, its transaction definition can control whether it waits or takes a configured heuristic action. Those settings do not control an IMS participant's recovery merely because CICS coordinates the unit of work; the participant's own recovery and resynchronization rules apply. That forced decision frees the locks, but it is a guess: the other participants may have decided the other way, and someone must find and repair the difference afterward.
```
    W H AT H A S N ' T C H A N G E D
    The commit inside the insurer's CICS regions is the same bargain the newest
    distributed database makes: an atomic outcome across stores, paid for with
    coordination and, in this locking implementation, retained locks. What changed is
    where the participants live. Inside one mainframe, coordinator and participants share
    one machine and one operations team, and in-doubt work is resolved by an
    operator's procedure. Across networks and providers, the coordinator is one more
    remote party that can be slow or gone, which is why services usually keep two-
    phase commit inside one store and use the tools of chapter 7 between stores.
```
Three questions settle whether two-phase commit is acceptable on a given path: how long can a participant hold locks while in doubt before readers miss their deadlines; who resolves in-doubt work, and with what procedure, when the coordinator does not come back; and are all participants inside one failure domain, or does the commit cross a network the team does not control.
What a rented service promises Most teams no longer build replication. They rent a managed database, queue or lock service that keeps several copies of each item and agrees on their order with a consensus protocol: a way for a group of machines to agree on one value, or one sequence of values, even when
Designed to Fail Well · Every Boundary Holds                                                    65 some of them fail. The team's job is not to understand the protocol in detail. It is to read the promise the service makes, find the default, and decide whether the default is the promise the state needs.
A managed store's documentation answers five questions, or it should. Each answer is a design input, and each belongs in the record of the decision.
```
                                           Five questions to ask of any replicated store you rent
                                                                                         What a weak answer looks
```
Question                                               Why it matters like
What does a read return by                             Defaults are often weaker than     "Reads are consistent" with no default, and what is the                               the strongest option, to keep      model named strongest read on offer?                               latency low
Does a read after my own                               Session guarantees decide          Only "eventually" write see that write?                                  whether a user sees what they just saved
What does the strong option                            Agreement needs round trips        No figures, or figures for one cost in latency, and across                            between copies; across             zone only which distance?                                        regions they are long
What happens to writes when                            This is the recovery point for     Silence on acknowledged a zone or a region is lost?                            that store (chapter 9)             writes not yet copied
Who decides a failover, and                            Static stability (chapter 8)       "Automatic", with no does it need a control plane                                                              dependency named that may be failing too?
The questions turn a product comparison into a promise comparison. Two services that both describe themselves as strongly consistent may differ on whether that holds across regions, for every read or only for reads that ask for it, and during failover or only in steady state. The answer goes into the design record with the date it was read, because providers change defaults; chapter 13 maps the current answers for four platforms.
Consensus has one property every buyer should know: no deterministic protocol can be both always safe and always prompt when message delays have no known bound. The box that follows gives the result and the lineage. The working consequence is that every consensus- based service relies on timeouts to suspect failed members, so its own behavior in a slow network looks like the behavior of chapters 2 and 4: elections, pauses and retried writes. A managed service hides the protocol; it does not hide the pause.
Designed to Fail Well · Every Boundary Holds                                                                                  66         THE CONSENSUS LINEAGE, IN ONE PAGE
```
    1982. Lamport, Shostak and Pease, "The Byzantine Generals Problem" (ACM TOPLAS,
    July 1982), named the problem of agreement when some members may lie. That Byzantine
    fault is harder than the crash faults that the protocols below are built to tolerate.

    1985. Fischer, Lynch and Paterson, "Impossibility of Distributed Consensus with One
    Faulty Process" (Journal of the ACM, April 1985; first presented at PODS in March 1983),
    proved that in a fully asynchronous system, for deterministic protocols, "every protocol for
    this problem has the possibility of nontermination, even with only one faulty process."
    Practical protocols live with this by staying safe always and making progress when the
    network is timely enough.

    1988. Dwork, Lynch and Stockmeyer, "Consensus in the Presence of Partial Synchrony"
    (Journal of the ACM, April 1988), gave "fault-tolerant consensus protocols ... for various
    cases of partial synchrony": the formal footing for the timeout-based protocols that
    followed. The same year, Oki and Liskov presented Viewstamped Replication at PODC
    (August 1988), a primary-copy method that uses "a special kind of timestamp called a
    viewstamp to detect lost information."

    1989 to 1998. Lamport wrote "The Part-Time Parliament", the Paxos paper, as a Systems
    Research Center report dated 1 September 1989, submitted it to ACM Transactions on
    Computer Systems in 1990, and saw it appear in May 1998. His own note calls it "first
    submitted in 1990, setting a personal record for publication delay..." "Paxos Made Simple"
    (ACM SIGACT News, December 2001) restated it; its whole abstract reads "The Paxos
    algorithm, when presented in plain English, is very simple."

    2006 and 2007. Burrows's Chubby lock service (OSDI 2006), built to "provide coarse-
    grained locking as well as reliable (though low-volume) storage", elects a master among
    replicas with "a distributed consensus protocol". "Paxos Made Live" (PODC 2007) reported
    that building a fault-tolerant database on Paxos "proved to be non-trivial."

    2012. Spanner (OSDI, October 2012) ran "a single Paxos state machine on top of each
    tablet" and added a time interface that "exposes clock uncertainty", waiting out that
    uncertainty at commit to give externally consistent transactions across regions. Liskov and
    Cowling revisited Viewstamped Replication in an MIT report (July 2012).

    2014. Ongaro and Ousterhout, "In Search of an Understandable Consensus Algorithm"
    (USENIX ATC, June 2014): "Raft is a consensus algorithm for managing a replicated log",
    designed to be "more understandable than Paxos."
```
Designed to Fail Well · Every Boundary Holds                                                           67 CAP and PACELC, read as they were meant In his keynote at the PODC conference on 19 July 2000, Brewer put a conjecture on one slide: "You can have at most two of these properties for any shared-data system", the three being consistency, availability and tolerance of network partitions. Gilbert and Lynch proved a formal version (ACM SIGACT News, June 2002): "we prove this conjecture in the asynchronous network model". The C in CAP is not the C in ACID: Gilbert and Lynch formalize it as atomic (linearizable) reads and writes, a property of the copies, while ACID's consistency is about the application's rules. Read as a slogan, "pick two of three", the conjecture did harm: teams described whole products as "AP" or "CP" and stopped asking what each operation needed.
Brewer corrected the reading himself in "CAP Twelve Years Later: How the 'Rules' Have Changed" (IEEE Computer, February 2012). "The '2 of 3' formulation was always misleading because it tended to oversimplify the tensions among properties." Partitions are the exception: "because partitions are rare, there is little reason to forfeit C or A when the system is not partitioned." And the choice is not made once: "the choice between C and A can occur many times within the same system at very fine granularity." His advice for the partition itself is a procedure: "detect the start of a partition, ... enter an explicit partition mode that may limit some operations, and ... initiate partition recovery when communication is restored."
```
    CAP describes the rare day. The everyday trade is between
    waiting for agreement and answering from the nearest copy.
```
Abadi named that everyday trade. In a blog post of 23 April 2010 and then in "Consistency Tradeoffs in Modern Distributed Database System Design" (IEEE Computer, February 2012), he proposed PACELC: "if there is a partition (P), how does the system trade off availability and consistency (A and C); else (E), when the system is running normally in the absence of partitions, how does the system trade off latency (L) and consistency (C)?" The second half is the one that shows up on every request: strong consistency can impose cross- region coordination even without a partition. Which operation pays depends on topology and implementation: read leases can serve strong reads locally while shifting coordination cost to writes. Chapter 13 gives a current example.
Designed to Fail Well · Every Boundary Holds                                                         68        F I G U R E 6. 2
```
   CAP and PACELC: two different trades, one during a partition
   and one the rest of the time
        DURING A PARTITION ( P)                                                  ELSE, NORMAL RUNNING ( E)

                   Choose C                            Choose A                            Choose C                      Choose L
              refuse or delay the                answer from the side                 pay coordination or             answer from the
              requests that could                you can reach; repair                waiting where this            nearest copy; accept
               see a split answer                  after the partition                 design requires it             some staleness




              Payment instruction                    Portal status                        Claim entry                     Reporting
               refuse rather than               show the cached copy                  wait for the commit           read the copy, which
                   send twice                     with its as-of time                before saying 'saved'            may be hours old




                                        Brewer (2012): the 'two of three' reading is misleading. Partitions are rare,
                                       so a system need not give up C or A when there is none, and the choice can
                                        differ by operation and by data. Decide it per state class, not per product.




   CAP names the trade during a partition only; PACELC adds the trade a system makes every
   day, between latency and consistency.
   Author's diagram based on Brewer (2000, 2012), Gilbert and Lynch (2002) and Abadi (2010, 2012); insurer
   examples illustrative.
```
Applied to the insurer, the two trades come out differently for each kind of state. A payment instruction must not go out twice, so during a partition it waits or is refused, and in normal running it pays for agreement. Portal status may be older than the core if it says how old: a live read at most 15 minutes old, or else a completed nightly snapshot at most 24 hours old, about a day old at most while the nightly cycle completes. The live path remains the normal route; an eligible local cache entry answers only when that path is slow or shed. The next section places each class on the ladder.
The consistency ladder, and how to test a claim Between "every read sees the latest write" and "reads see it eventually" lies a ladder of named models. The ladder is a simplification. The top three rungs are steps, each ruling out more surprises at more cost in coordination, but the middle rungs are alternatives rather than steps: causal order, bounded staleness and session guarantees each rule out a different surprise, a bounded-stale read can break causal order, and causal order sets no time bound. Jepsen's map, below, draws the full picture as a branching hierarchy. These models describe
Designed to Fail Well · Every Boundary Holds                                                                                                   69 single reads and writes, while the isolation levels of the first section describe transactions over many items; strict serializability, at the top, is where the two meet: whole transactions in one order that also respects real time.
```
   F I G U R E 6.3
   The consistency ladder: higher rungs rule out more surprises at
   more cost, and the middle rungs are alternatives
                       Strict serializable      Whole transactions in one real-time order.
                      transactions, real time   A useful primitive; payment safety needs an end-to-end design.

                           Linearizable         Each operation appears to take effect at one instant between
                      Herlihy and Wing 1990     its call and its reply. A read after a write sees the write.

                            Sequential          Everyone sees one order of operations, consistent with each
                           Lamport 1979         caller's own order, but not necessarily with real time.

                               Causal           If one write could have caused another, everyone sees them
                        Ahamad et al. 1995      in that order. Unrelated writes may appear in any order.

                      Bounded staleness         Reads are never older than a stated bound.
                             Terry 2011         Portal status: always shown with its as-of time.

                      Session guarantees        A caller sees its own writes and never goes back in time,
                          Terry et al. 1994     a promise to one session rather than to everyone.

                             Eventual           With no new updates, reads eventually converge.
                            Vogels 2008         No maximum age without a separate freshness gate.



   The middle guarantees are alternatives, not a strict order. State classes are application
   contracts requiring suitable transactions, deduplication and freshness gates.
   Author's diagram based on Herlihy and Wing (1990), Lamport (1979), Ahamad et al. (1995), Terry et al.
   (1994), Terry (2011), Vogels (2008, 2009) and the Jepsen consistency models map; simplified: causal,
   bounded staleness and session guarantees do not form a strict order.



  Strict serializable. Whole transactions take effect in one order that also respects real
  time: serializability with the clock on the wall added.
  Linearizable. Herlihy and Wing (ACM TOPLAS, July 1990): each operation "takes
  effect instantaneously at some point between its invocation and its response." A read
  after a completed write sees it, for every caller.
  Sequential. Lamport (IEEE Transactions on Computers, September 1979): "the result
  of any execution is the same as if the operations of all the processors were executed in
  some sequential order", consistent with each caller's own order but not with the clock on
  the wall.
```
Designed to Fail Well · Every Boundary Holds                                                                         70       Causal. Ahamad and colleagues (Distributed Computing, 1995) defined causal memory: if one write could have caused another, every reader sees them in that order, while unrelated writes may appear in any order. Bounded staleness. Terry's Microsoft Research report "Replicated Data Consistency Explained Through Baseball" (October 2011): "Bounded staleness ensures that read results are not too out-of-date", usually within a stated time. Session guarantees. Terry and colleagues (PDIS 1994) proposed "four per-session guarantees ...: Read Your Writes, Monotonic Reads, Writes Follow Reads, and Monotonic Writes", promises made to one caller's session rather than to everyone; their Bayou system (SOSP, December 1995) was built for weakly connected replicas. Eventual. Vogels, "Eventually Consistent" (ACM Queue, October 2008; revised in Communications of the ACM, January 2009): "the storage system guarantees that if no new updates are made to the object, eventually all accesses will return the last updated value." It promises convergence, with no bound on when.
The insurer's three state classes are application contracts, informed by the models above. A payment instruction is correct now: an application invariant requiring atomic deduplication and durable output, with an isolation level sufficient for its read/write rules. A strong read or an idempotency key alone does not establish that invariant. The claim of record and booked reserves are authoritative as of a defined cycle: the nightly batch creates and recalculates them, so a reader sees a consistent snapshot as of the last run, whatever has happened since. That class has no rung of its own: it is a snapshot read, as of a named cycle. Portal status, triage context from the day-old policy copy and reporting are stale within a stated bound, on the bounded staleness rung, and the bound must be shown or measured: portal status always shows its as-of time, a live read at most 15 minutes old or else a completed nightly snapshot at most 24 hours old. The cache behind it is filled by every live read and by the nightly cycle for the claims open at that cycle, so a claim opened today has no cached entry until its first live read. Chapter 12 works the classes through the claims system; chapter 7 asks how each proves it caught up.
A promise in documentation is a claim; it can be tested. Kingsbury's Jepsen project "aims to improve the safety of distributed databases, queues, consensus systems, etc." Its first post appeared on 18 May 2013, and it has since published analyses that partition, pause and crash real systems while checking their histories against the model they advertise. Its map shows "consistency models arranged in a hierarchy": a branching one, with strict serializable at the top and several weaker models, among them read uncommitted and read your writes, at its lower edges. Two habits follow for a buyer. Read the published analysis of a store
Designed to Fail Well · Every Boundary Holds                                                     71 before relying on its strongest setting, noting the version tested. And test the promise the state class needs, in the team's own rehearsals (chapter 10), with the faults that matter: a partition, a paused process, a failover in the middle of a write.
The output of this chapter is a short record per state class, kept beside the design and read again when a store, a region or a default changes. It has six lines: the state class and an example; the isolation level and the anomalies it still allows; the read model, from the ladder; what happens during a partition, from the CAP half of figure 6.2; what the normal- running trade costs, from the PACELC half, stated as a latency the callers have budgeted for; and the check that proves the promise held, which is chapter 7's subject.
Two failure patterns show why the record is worth the hour it takes. The first is the promise that drifts: a store is created with a strong setting, a later change lowers it for speed, and nobody connects the change to a rule about money. The record makes the setting a decision with an owner. The second is the promise nobody needed: a strongly consistent read across regions on data that changes nightly, paying coordination costs for freshness the state cannot have. The record makes that cost visible too, and it is often the cheaper finding.
```
    O U R V I E W, A S O F N O V E M B E R 2 0 2 6

    Managed stores now offer strong options that once needed a specialist team, and
    the protocols behind them are better tested than ever. The open risk has moved to
    the boundary between stores: a strongly consistent database behind a cache, a
    queue and a second service promises only what the weakest of them promises. We
    expect the useful work of the next few years to be in stating and testing promises
    end to end, per state class, rather than in stronger single stores.


    SECURITY LENS
    Who can change it. Isolation level, read consistency and replication settings are
    often a connection-string parameter or a console toggle. A change made for speed
    can quietly lower the promise on money; put those settings under the same change
    control as the schema. How fast it is fixed. A wrong promise is usually found late, by
    a reconciliation or by a customer who sees the anomaly; the fix to the setting is
    quick, the repair of the data is not. What AI changes. Agents and code assistants
    generate data access code with whatever default the library suggests. State the
    required isolation and read model per state class in the design record, and check
    generated code against it in review.
```
Designed to Fail Well · Every Boundary Holds                                                     72 Monday rule: for each store behind a critical service, write down its default read model, its strongest one and the one the state actually needs, and plan a tested change wherever the first is weaker than the third, or the strongest is paid for where the state does not need it.
Designed to Fail Well · Every Boundary Holds                                                     73 CHAPTER SEVEN
Consistency Across Services promise wait and retry                            admit and shed   the state   contain and recover the caller                               the door                       the estate T H I S C H A P T E R : W H E R E A D O O R FA I L S
On the May afternoon, while the portal spun, a broker got no status answer and no as-of time, and filed the same claim a second time. The filing went to intake, which was never on the status path and kept working all afternoon, and nothing needed to stop it there: intake's duplicate check caught the second claim before it became a second file. That check is a small example of this chapter's subject. Across services there is no single commit to lean on, so a business rule that must hold has to be written down, checked by something, and repaired by someone. The decision this chapter changes is the order of work: name the invariant first, then choose the mechanism that keeps it.
Invariants first, mechanisms second An invariant is a statement about the business that must be true, written so a program can test it. "Each payment sent to the bank matches one approved payment on one claim" is an invariant. "We use distributed transactions" is not; it is a mechanism, and it says nothing about what the business needs to stay true.
Teams often start from the mechanism. They pick a saga framework, an event log or a two- phase commit coordinator, and then discover which rules it protects. Starting from the invariant reverses that. For each rule, four questions settle most of the design:
```
  Scope. Does the rule live inside one record, one claim, or across several services? A rule
  inside one claim can be kept by one local transaction.
  Window. Must it hold at every instant, by the end of a business cycle, or within a stated
  time? "Correct now", "authoritative as of a cycle" and "stale within a bound" are the
  insurer's three answers (chapter 12).
  Check. What tests it, how often, and where does a breach go?
  Repair. Who fixes a breach, by what action, and what does the customer hear?
```
Designed to Fail Well · Every Boundary Holds                                                                  74 Research gives the scope question a precise form. Bailis and colleagues, in "Coordination Avoidance in Database Systems" (PVLDB, 2014), define invariant confluence: a test of whether a set of operations can run on separate copies and still preserve an invariant when the copies merge. Where the test passes, the operations need no coordination. Where it fails, some coordination is needed. Uniqueness shows the line: granting a record one specific identifier needs coordination, while granting it some unique identifier does not, if each copy draws from its own range. Applied to the TPC-C benchmark, the authors found that ten of its twelve invariants pass the test. The practical reading is narrower than the theory: many rules can be kept without a global lock, and the few that cannot deserve a named owner and a named mechanism.
Helland's "Life beyond Distributed Transactions: an Apostate's Opinion" (CIDR 2007) makes the scope question structural. He argues that scalable applications are built from entities, each "a collection of data with a unique key", and that "the programmer must always stick to the data contained inside a single entity for each transaction." Anything that spans entities is coordinated by messages, which may arrive late, twice, or out of order, so, in his words, "the management of uncertainty must be implemented in the business logic." For the insurer, the claim is the natural entity. A rule inside one claim can be kept by the store that holds the claim; a rule that spans a claim and a payment cannot, and needs the tools in the rest of this chapter.
The broker's duplicate claim on the May afternoon shows screening working once, not a universal uniqueness guarantee. The intended rule is "one claim per loss event". A shared canonical loss identifier and atomic uniqueness enforcement could enforce it at entry; a comparison against open claims cannot exclude concurrent submissions, closed claims or ambiguous matches. Intake screens for likely duplicates and sends matches to a person who merges or rejects the second claim and tells the broker. The completion requirement is an owned resolution window, measured from the flag to disposition; the insurer has not yet specified that window. Until it does, this is a screening and repair control, not a proved instantaneous invariant. The step most often missing on paper is the last one: who tells the broker, and in what words. Writing that down is the cheapest part of the work.
Three traps recur when teams write invariants.
```
  The check reads the same source as the writer. A reconciliation that compares a
  service's table with that service's own log proves only that the service agrees with itself.
  The check must read a record the checked code did not write.
  The window is left implicit. "Eventually" is not a window. If the rule may be broken
  for a day, the record says a day, and the checks run at least daily.
  The repair has no owner. A breach queue that nobody owns becomes a report nobody
  reads, and the age of its oldest item grows without alarm.
```
Designed to Fail Well · Every Boundary Holds                                                         75 Sagas: a sequence of local commits with a way back Garcia-Molina and Salem named the pattern in "Sagas" (SIGMOD, May 1987). Their problem was long-lived transactions in one database, which held locks for so long that other work starved. Their answer: "A LLT is a saga if it can be written as a sequence of transactions that can be interleaved with other transactions." Each step Ti has a compensating transaction Ci, and either all the steps complete or "compensating transactions are run to amend a partial execution", in reverse order. The 1987 saga lived inside one database; this book borrows the pattern for steps that run in different services, and keeps to what it means for consistency.
Two points in that summary carry the weight. First, a compensation, as the paper says, "does not necessarily return the database to the state that existed" before the step; it restores the business meaning, not the bytes: withdrawing an approval leaves a record that the approval existed and was withdrawn, and other work may already have seen it. Second, a saga gives up isolation by design: between T1 and C1, anyone can read the approved amount. That is the price of not holding locks across services, and it is why the invariant must say what a reader may see in the middle.
Designed to Fail Well · Every Boundary Holds                                                      76        F I G U R E 7.1
```
   A saga undoes by compensation, and only until its pivot; after
   the pivot it can only go forward
                   Settlement                                 Claim                               Repair                        Payment
                  (coordinator)                              service                             network

                               T1 approve repair amount

                                             done

                                                        T2 book a repairer

                                                         no repairer free

                                  C1 withdraw approval

                               done; the claim says why


                                                                   Second run: T1 and T2 succeed
                                                                     T3 pay the repairer: the pivot

                                                                                 paid


                                           After the pivot no compensation runs: T4 is retried within a limit, then escalated
                                 T4 tell the policyholder


            failure



   Each step commits on its own; a failure before the pivot runs the compensations in reverse, a
   failure after it is retried within a limit and then goes to a person.
   Author's diagram based on Garcia-Molina and Salem (1987); the settlement flow is illustrative.
```
Most real sagas have a step that cannot be compensated, known in modern saga descriptions as the pivot. Once the repairer has been paid, no program can take the money back; recovering it is a conversation, not a rollback. A sound design puts the uncertain, refusable steps before the pivot and only retryable steps after it, so that a failure after the pivot is handled by trying again. Trying again needs a limit: some steps will never succeed (a payee whose account has closed), and after the limit the step goes to a person and, if need be, to the apology path below. That makes every step after the pivot depend on being safe to repeat, which is why an idempotency key on each synchronous call (chapter 3) is part of the saga's design, not an extra.
This book treats the saga as a consistency tool: which invariant it protects, where its pivot is, and what a reader sees in the middle. How the steps travel as messages, and how the receiving inbox removes duplicates, is messaging and is covered earlier in this series.
Designed to Fail Well · Every Boundary Holds                                                                                                  77 Compensation, and the apology as a designed path Some breaches cannot be compensated by a program at all. Helland and Campbell's "Building on Quicksand" (CIDR 2009) argues that "all computing really falls into three categories: memories, guesses, and apologies", and that "asynchronous enforcement of business rules sometimes results in apologies". An apology is a business action that admits the error and makes it good. A duplicate payment is recovered from the payee with a letter; a repair booked for a claim later declined is canceled with a call. The point is not that errors are acceptable. It is that the path for handling them should be designed, staffed and measured like any other path, rather than discovered on the day.
Each apology path names who acts, within what time, what the customer is told, and what record remains. For the insurer, the obvious case is money: a payment that goes out twice must be found and recovered. The quieter case is easier to forget: a status answer that a policyholder took as current when it was as of last night, which the status cache of chapter 5 can still produce if its as-of time goes unread. Writing that path down is cheap; the alternative is a call center improvising.
```
    JUAN'S LENS
    I ask one question of every cross-service design: show me the apology. If the team
    can say who calls the customer, with what words and by when, the invariant is real. If
    the answer is "that cannot happen", I ask for the prevention argument, its residual
    failure cases and the person accountable for them.
```
Reconciliation: the backstop that proves the others worked Sagas, idempotency keys and local transactions prevent most breaches. Reconciliation catches the rest: an independent comparison of two records that should agree, run on a schedule, with every difference sent to a person or a program that owns it. It is the only mechanism in this chapter that does not trust the code it checks.
Designed to Fail Well · Every Boundary Holds                                                     78        F I G U R E 7. 2
```
   Invariant, check, repair: a rule nobody checks protects nothing
        INVARIANT                            CHECK                         REPAIR

                     Correct now                  Daily check against                Stop, recover the
                  each payment sent                the reference the                duplicate, apologize
                 matches one approved            bank returns per credit               to the payee
                 payment on one claim



                       As of a cycle                  Match intake IDs             Rerun the missing
                  every accepted intake               to claim IDs after       records; keep the reported
                   record has a claim of              each nightly run            date, tell the broker
                  record after the night



                    Stale within a bound             Age of the cached          Eligible cycle fallback;
                 live: at most 15 minutes;           copy, measured on          otherwise unavailable;
                 cycle: at most 24 hours;              every answer               alarm on stale feed
                     source as-of time




   Each invariant names its check, how often it runs, and the repair a person or a program owns;
   the examples are the insurer's three state classes.
   Author's diagram; insurer examples illustrative.
```
Each of the insurer's state classes proves it caught up in its own way.
```
  Correct now. The current integration path takes desk payment instructions through the
  bus and MQ to the payment gateway, which invokes the CICS recording transaction and
  submits ACH instructions to the bank. The general-ledger interface is separate. The
  idempotency key is what keeps a payment instruction correct now: the required design
  atomically commits deduplication with durable output at the insurer's boundary. A
  separate bank contract must define duplicate-file and duplicate-instruction handling
  before an uncertain submission can safely be retransmitted. The key alone establishes
  neither that bank contract nor an end-to-end guarantee. Reconciliation is the backstop
  for the day that rule fails. Each payment is checked once a day against what the bank
  sends back, a record the insurer did not write: the payment reference the bank returns
  with each credit. The April 2026 duplicate payment, covered in When Something
  Happens (Book 3), was found exactly this way: paid on Tuesday 14 April, found by the
  bank reconciliation on Thursday 16 April. The window in which a breach can live is the
  check's daily cycle plus the time the bank's record takes to come back.
  Authoritative as of a cycle. The claim of record and booked reserves are created and
  recalculated in the nightly batch. Their check runs after the cycle: match each accepted
  intake identifier to exactly one resulting claim identifier, accounting explicitly for
```
Designed to Fail Well · Every Boundary Holds                                                                    79       pending and rejected records; counts and control totals supplement that match. Booked reserves need their own reconciliation; the March estimate reconciliation covered earlier in the series checked initial estimates, not booked reserves. Stale within a bound. Portal status and triage context promise an age, not a value. The check is the age itself, measured on every answer against the stated bound: for portal status, a live read at most 15 minutes old, else a completed nightly snapshot at most 24 hours old. The triage layer's flow conservation, covered earlier in this series, is the same idea for counts: what came in must equal what went out plus what is still in progress.
Three properties separate a reconciliation that works from a report nobody reads. It compares against a record the checked system did not write. It runs on a fixed schedule whose length is part of the invariant's window: a daily check permits a detection delay of up to one check interval, before adding source-record latency and repair time. And every difference has an owner and an age, so an unexplained difference that grows older is itself an alarm.
When replicas disagree by design: Dynamo and CRDTs Some systems accept disagreement between copies as the normal state and decide how to merge later. Amazon's "Dynamo: Amazon's Highly Available Key-value Store" (SOSP, October 2007) describes a store built for a shopping cart that must accept writes even during failures. It keeps several versions of an item, tracks their history with vector clocks, and hands conflicting versions to the application to merge when it reads. The paper states the trade in its abstract: "Dynamo sacrifices consistency under certain failure scenarios." It is frank about the cost in its cart example: "an 'add to cart' operation is never lost. However, deleted items can resurface." That is an invariant decision, made on purpose: a cart that loses an addition was judged worse than a cart that shows a removed item again.
Conflict-free replicated data types, described by Shapiro, Preguiça, Baquero and Zawirski (INRIA research report, July 2011; SSS 2011), make the merge a property of the data type. Counters, sets and registers are designed so that "correct replicas that have delivered the same updates have equivalent state", provided the data type's merge and delivery requirements hold. State-based designs need the prescribed merge properties; operation- based designs may require causal delivery, with concurrent operations commuting. The guarantee is named strong eventual consistency, and, the authors note, it "does not require to solve consensus."
Neither suits the insurer's money. A payment cannot be merged after the fact, and a reserve cannot be a union of two estimates. Both suit the edges: a list of documents attached to a claim, a set of notes, a count of views. The lesson for the decision is the order of thought
Designed to Fail Well · Every Boundary Holds                                                         80 again: the merge rule is an invariant, and choosing a data type that keeps it is only possible after the rule is written.
```
                                       Mechanism by invariant: what keeps which kind of rule
                                                                                               Insurer example
```
The rule spans                              Window                   Mechanism (illustrative)
One record or one                           Every instant            A local transaction        A claim's status and claim                                                                                           its history change together
Several services, with                      By the end of the flow   A saga: refusable          Approve, book a a way back                                                           steps before the pivot,    repairer, then pay retryable steps after it
Copies that may                             When they meet           A merge rule or a          Notes and documents diverge                                                              mergeable data type        on a claim
Two systems of                              One check cycle          Reconciliation with        Payments against the record                                                               owned differences          bank's record
```
    O U R V I E W, A S O F N O V E M B E R 2 0 2 6

    Many organizations reconcile money and almost nothing else. We expect the next
    useful step to be modest: reconciling the two or three other cross-service rules that
    would embarrass the organization if broken, such as claims without a claim of record
    or status answers older than their bound, with the same discipline of owner, window
    and age.


    SECURITY LENS
    Who can change it. A compensation is a privileged action: it reverses an approval,
    cancels a booking or starts a recovery. Each compensating step needs the same
    authority checks as the step it undoes, and a reconciliation's exception queue needs
    an owner who cannot also clear their own breaks. How fast it is fixed. As fast as the
    check runs: a daily reconciliation can leave nearly a day before a breach is
    compared, plus any source-record delay. Shorten the window for the money, not for
    everything. What AI changes. Agents add callers that act on partial knowledge at
    machine speed. An agent's proposal must enter a saga before its pivot, never after,
    so a person or a rule can still refuse it; and the triage agents never approve
    payments, which keeps them on the safe side of every pivot.
```
Designed to Fail Well · Every Boundary Holds                                                                              81 Monday rule: list the five business rules that would cost the most if broken across services, and for each write its window, its check and the name of whoever repairs a breach.
Designed to Fail Well · Every Boundary Holds                                                82 PA R T I V · C O N TA I N M E N T , R E C O V E R Y, R E H E A R S A L CHAPTER EIGHT
Blast Radius: Cells, Zones and Regions contain and recover wait and retry                            admit and shed   promise          the estate the caller                               the door      the state T H I S C H A P T E R : W H E R E A D O O R FA I L S
On the May afternoon, three things failed and two did not. Status inquiry failed, because its CICS region sat at its task limit. Document upload failed, although its own work was not the cause, because every pool it needed was full: it shared the portal's thread pool, the bus's connection pool to CICS and the status CICS region with status, and the bus's 2007 retry setting applied to every flow, so the bus retried upload too. Brokers' calls to the portal status flow failed with the other calls on that path. Claim entry and triage kept working all afternoon, not because anyone had protected them, but because they had never used that path: entry already ran in its own CICS region and never passed the bus. The line between what broke and what held was drawn by history, not by design. This chapter is about drawing it on purpose: deciding, before the storm, how far one fault is allowed to travel.
Blast radius is a decision, not a measurement The blast radius of a fault is the set of callers and services it harms. Every system has one for every fault, whether or not anyone chose it. The previous chapters drew small boundaries inside one path: one deadline for the whole status path (chapter 2), one retry layer, at the bus, with its retry budget (chapter 3), an admission limit per flow (chapter 4), and bulkheads that keep status and upload apart (chapter 5). This chapter works one scale up. It asks how much of the whole estate one fault can reach: one customer, one cell of customers, one data center, one region.
The idea is old in operations. James Hamilton, then at Microsoft, set out the lessons of running large services in a paper for the LISA conference in November 2007. Its first tenet reads: "Expect failures. A component may crash or be stopped at any time." Its design rules are blunt: "Isolate failures. The architecture of the site must prevent cascading failures," and "One pod or cluster should not affect another pod or cluster." The paper also asks that "The
Designed to Fail Well · Every Boundary Holds                                                                  83 entire service must be capable of surviving failure without human administrative interaction." That last line is the hard one. On the May afternoon the fault stopped only when an operator acted, after about two hours.
A blast radius has two dimensions, and they need different tools.
```
  Infrastructure faults spread through what services share: a host, a power feed, a
  network link, a data center. The tools are zones and regions: copies placed where the
  same fault cannot reach them both.
  Workload faults spread through what callers share: one customer's bad request, one
  partner's retry loop, one poisoned input. Zones do not help here, because the bad request
  is copied to every zone with the good ones. The tools are cells and shuffle sharding: limits
  on how many callers share any one copy.
```
The May afternoon was a workload fault. A long unit of work and the retries on top of it filled one CICS region; nothing physical broke. A second data center running the same flow would have received the same retries and filled the same way.
Cells: many small copies instead of one large one A cell is a complete, independent copy of a service that serves only a slice of its callers. Each cell has its own compute, its own storage and its own limits. A thin router in front decides which cell a caller belongs to and sends it there. If a cell fails, only its slice of callers is harmed; the other cells keep serving.
Amazon's guidance on the pattern, the whitepaper Reducing the Scope of Impact with Cell- Based Architecture (published 20 September 2023), describes its purpose as helping "reduce the effect of failures to a limited number of components." The same thinking reaches control planes: Brooker, Chen and Ping's paper at NSDI in February 2020 describes a store that is "optimized for use in large-scale cloud control planes" and is built from very many small, independent databases rather than one large one.
Cells cost something real, and a design review should name each cost.
Designed to Fail Well · Every Boundary Holds                                                       84    What cells give                                   What cells cost
A fault in one cell harms one slice of callers    The router is shared by all; it must stay simpler than anything behind it
A bad release can go to one cell first and stop   Every release becomes a sequence of cell there                                             deployments, slower end to end
A cell has a known maximum size, so it can be     Spare capacity in every cell, instead of one load tested at full size                          shared pool
Recovery of one cell is a smaller job than        Questions that span callers (reports, searches) recovery of everything                            must cross cells
A caller who outgrows its slice can be moved to   Moving a caller between cells is a data a cell of its own                                 migration with its own risk, and one large caller can still make its cell the hot one
The router deserves its own sentence. It is the one component every caller passes through, so a fault in it has the blast radius the cells were meant to prevent. Designs that work keep the router close to a lookup: a caller identifier mapped to a cell, cached so the router can keep routing even when the place it learns the mapping from is unavailable.
Designed to Fail Well · Every Boundary Holds                                                             85        F I G U R E 8.1
```
   Cells and shuffle sharding: one bad caller reaches only its own
   pair of workers
                                                                                EIGHT WORKERS, 28 PAIRS

                                                                                                 Worker 1
                Caller A
               retry loop
                                                                                                 Worker 2
                                                                                   A
                                       caller id                             A and B             Worker 3

                                     caller id               Thin router       C                 Worker 4
                Caller B                                    caller to pair
                                       caller id                                                 Worker 5
                                                                               B
                                                                                   C
                                                                                                 Worker 6

                Caller C                                                                         Worker 7


                                                                                                 Worker 8


        door with a contract                     failure path



   A thin router gives each caller its own pair of workers drawn from eight; caller A's retry loop
   breaks workers 1 and 2, and caller B, which shares worker 2, still gets through on worker 6.
   Author's diagram based on Amazon Builders' Library, Workload isolation using shuffle-sharding (5
   December 2019).
```
Shuffle sharding: when the bad caller is a customer Plain cells limit the harm to one slice, but everyone in that slice shares the bad caller's fate. Shuffle sharding shrinks that further. Instead of assigning each caller to one fixed group of workers, it assigns each caller a small, nearly unique combination of workers drawn from the whole fleet.
Amazon's Builders' Library article Workload isolation using shuffle-sharding (published 5 December 2019) gives the arithmetic. Start with "a horizontally scalable system or service that is made up of eight workers." Divide them into four fixed shards of two, and a caller whose requests break their workers takes out one shard: "A 25 percent impact is much better than a 100 percent impact." Now give each caller its own pair instead: "With eight workers, there are 28 unique combinations of two workers, which means that there are 28 possible shuffle shards." With hundreds of callers spread over those pairs, "the scope of impact due to a problem is just 1/28th." The article's comparison: "That's 7 times better than regular sharding." A caller that breaks its own pair "won't fully impact any other shuffle shard,"
Designed to Fail Well · Every Boundary Holds                                                                    86 because "at most one of another shuffle shard's workers will be affected," and a caller whose client retries against its other worker still gets through. The sum a reviewer should do is the partial harm: if the bad caller holds workers 1 and 2, the 12 other pairs that contain worker 1 or worker 2 each lose half their capacity, and only the 15 pairs that avoid both are untouched. Figure 8.1 shows the case: caller B shares worker 2 with the bad caller and gets through on worker 6.
Shuffle sharding needs two things to hold. Callers must be identifiable at the door, so the router knows whose request it is. And the client must retry on a different worker, within the retry budget of chapter 3, or the second worker in the pair is never used.
Applied to the insurer, the obvious callers to shard are brokers' systems. On the May afternoon broker callers polled the portal status flow and retried on top of the portal's own retries, and nothing limited one broker's traffic. The redesign applies a per-broker gate to that flow as well as to the separate public API; this does not assert that both interfaces share a backend route. After May the broker API sets a per-broker limit and refuses a broker that retries too often with a 429 and a Retry-After (card DC-2026-62): brokers cannot be stopped from retrying, only refused. That limit also makes each broker identifiable at the door, the first thing shuffle sharding needs. Sharding is not the insurer's first fix; the per-broker limit, the bus's admission limit and shedding order (chapter 4) and the separate status region (chapter 5) came first. It becomes worth its cost when a few large callers can each fill a shared pool on their own.
Zones, regions and the control plane For infrastructure faults the tools are placement. A zone is one or more data centers with their own power, cooling and network, placed so that one zone's failure should not take its neighbors with it. A provider's region is a group of zones in one geographic area, separate from other regions. Copies in two zones of one region are close; copies in two regions are far apart, and the distance shows up as delay on every write that must reach both. Each provider defines its own terms and states its own failure scope per service; chapter 13 maps them as of November 2026.
Spreading copies across zones protects only what the copies can do on their own. That is the point of static stability. The Builders' Library article Static stability using Availability Zones (published 5 December 2019) defines it in one line: "In a statically stable design, the overall system keeps working even when a dependency becomes impaired." The article separates two kinds of machinery. "A control plane is the machinery involved in making changes to a system": launching, configuring, scaling, failing over. "A data plane, in contrast, is the daily business of those resources": serving the requests. A statically stable design
Designed to Fail Well · Every Boundary Holds                                                      87 keeps enough capacity already running in every zone that losing one zone needs no change at all. A design that must launch replacement capacity when a zone fails depends on the control plane at the exact moment the control plane is busiest.
```
    A recovery plan that needs the control plane is a plan that needs
    the thing often busiest when you call it.
```
The test is a single question per recovery step: what must change, and what has to be working for that change to happen? On the May afternoon the step that ended the outage was a control-plane action: an operator disabled the status flow at the bus. It worked because the bus's administration path was not the path that was saturated. The insurer's redesign keeps it that way on purpose. The operator switch is documented and logged, to be practiced at the first game day (card DC-2026-63), and the status cache (card DC-2026-65), filled by every live read and by the nightly cycle for the claims open at that cycle, serves the last known status with its as-of time without calling the bus at all (a claim opened today has no cached entry until its first live read). The fallback is statically stable; the switch is not, and the runbook says so.
The mainframe side has a control plane too. Mainframe operations have belonged to the outsourcer since 2004, and since 2021 the outsourcer's operations path is the one place the insurer kept its VPN. Any recovery step on the CICS regions passes through that path and those people. The blast-radius review lists it as a dependency like any other, with its own hours and its own contact.
Chapter 14 tells, from providers' own accounts, how impairments in shared internal networks and control systems have spread farther than any single zone. Chapter 9 takes up what happens when the answer to a regional fault is to move to another region.
Drawing the insurer's lines A blast-radius review is short. For each fault the team can name, it writes down what is harmed today, what should be harmed, and which boundary makes the difference. The insurer's review of the status path after May reads as follows.
Designed to Fail Well · Every Boundary Holds                                                       88                                                                        Harmed after the         Boundary that makes Fault                                       Harmed in May 2026 redesign                 the difference
Slow status region in                       Status, upload,         Eligible cached status   Status in its own CICS CICS                                        brokers' status calls   or explicit              region with its own unavailability; upload   task limit, apart from keeps its capacity       upload; status cache unless a shared dependency fails
Portal threads busy                         Upload, through the     Nothing outside status   Separate portal thread with status                                 shared pool                                      pools
Retries piling onto the                     Status, upload and      Status requests over     One retry layer with a bus                                         brokers' status calls   the limit, shed first,   budget; admission then upload              and shedding order
One broker's system                         All status callers      That broker, refused     Per-broker gate on retrying hard                                                       with a 429 and a         the portal status flow, Retry-After while over   plus a separate limit at its limit                the broker API; per- caller sharding as a later option
Claim entry or triage                       Not on this path        Not on this path         Entry in its own CICS fault                                                                                        region and off the bus; triage on its own path since 2025
The last row matters as much as the others. Claim entry and triage held in May because they did not share the path. A future change that routes them through the bus, for convenience, would quietly enlarge the blast radius of the next status fault. The review records the separation as a boundary to keep, not an accident to forget.
One limit of the review is worth stating: the May fixes cover the status path only. The August 2026 storm, covered earlier in this series, hit other boundaries: the MQ payment queue, the CICS task limit on the payment side, and the nightly batch window. A blast-radius review is per path, and each path needs its own.
Designed to Fail Well · Every Boundary Holds                                                                               89         O U R V I E W, A S O F N O V E M B E R 2 0 2 6
```
    We expect blast radius to become a standard line in design reviews, stated as a
    number of callers or a share of traffic, beside latency and cost. We also expect most
    enterprises to get more from separating paths and pools, as the insurer did, than
    from full cell architectures, which pay off mainly where one service serves very
    many independent customers.


    SECURITY LENS
    Who can change it. Whoever can edit the cell router's mapping, the zone placement
    or the shard assignment can move every caller at once; treat those settings as
    production changes with a reviewer, and keep the router's configuration apart from
    the services behind it. How fast it is fixed. A fault confined to one cell is fixed by
    draining that cell; a fault in the router or in shared configuration is fixed only as fast
    as a global rollback, so practice that rollback. What AI changes. Agents are callers
    with very regular traffic and tireless retries; give each agent identity its own
    admission and, where callers are many, its own shard, so one agent's loop cannot fill
    a pool that people also use.
```
Monday rule: for each critical path, write down which callers one fault can reach today and which it should reach, and fund the boundary that closes the largest gap first.
Designed to Fail Well · Every Boundary Holds                                                         90 CHAPTER NINE
Recovery Is a Failure Mode contain and recover wait and retry                            admit and shed   promise          the estate the caller                               the door      the state T H I S C H A P T E R : W H E R E A D O O R FA I L S
At 22:52 UTC on 21 October 2018, routine maintenance on GitHub's network cut the link between its East Coast network hub and its primary East Coast data center. "Connectivity between these locations was restored in 43 seconds." During that brief partition the system's automatic failover began moving the writing copies of its databases to the West Coast, and the degraded service that followed lasted, in GitHub's own words, "24 hours and 11 minutes." The network fault was over in under a minute; the recovery was the incident. This chapter treats recovery as what it is, a risky change made under pressure, and asks what to decide about it before the day it is needed.
The herd at the door A service that comes back after an outage does not come back to a quiet world. Every caller that waited, queued or retried arrives together. Its caches are empty. Its connection pools are cold. Its own callees, which were idle, are hit at full speed. A restart herd is that surge: the demand built up during the outage, released at once against a service at its weakest moment. It has three parts: the callers who return together, the caches that come back empty, and restarts that take longer than anyone remembers.
The cold cache is the quiet part of the herd. Amazon's Builders' Library article Caching challenges and strategies (published 5 December 2019) warns that an outage "could lead to a cold or otherwise unavailable cache," and with it a surge of traffic to the services the cache was protecting. It names the pattern: a thundering herd, in which many callers need the same uncached data from the same callee at about the same time, and adds that "This can also occur when a server comes up and joins the fleet with an empty local cache." A cache that absorbed nine reads in ten during normal running absorbs none on the way back, so the store behind it sees about ten times its usual load at the worst moment.
Slow restarts are the third part. Systems that are never fully restarted lose the knowledge of how long a full restart takes: Amazon's summary of its storage disruption in Northern Virginia on 28 February 2017 records that two subsystems had not been "completely
Designed to Fail Well · Every Boundary Holds                                                                  91 restarted ... in our larger regions for many years," and that the restart "took longer than expected." AWS's account of 19 to 20 October 2025, told in chapter 4, shows the same thing at a larger scale: a recovery held back by its own queued retries until engineers throttled incoming work and restarted hosts.
```
   F I G U R E 9.1

   The recovery herd: the way back can fail harder than the fault
        Fault                              Restart              Herd                      Cold cache           Second outage
            Service down;                     Back up with          Every waiting            Misses send         Store or region
             callers wait                   empty caches and        caller arrives           the full load         at its limit
              and retry                        cold pools              at once               to the store            again




                                           Readmit              Reconnect                 Warm                 Steady
                                             Admit in stages       Callers back off            Cache fills        Normal load;
                                               under the              with jitter;             before full         limits stay
                                             admission limit      fallback answers           traffic returns         in place




    Red boxes: the herd causes a second failure. The lower lane is the staged way back.



   When a service returns, waiting callers and empty caches arrive together and can push it into
   a second outage; staged readmission and jittered reconnects let the cache warm first.
   Author's diagram based on Amazon Builders' Library, Caching challenges and strategies (5 December
   2019); the insurer's steps are illustrative.
```
The insurer met the herd in a mild form. On the May afternoon, once the status flow was shed at the bus (the prologue tells it), the region drained and the portal recovered within minutes. Switching the flow back on would have been the riskier step: brokers' systems and policyholders who had been refused would be ready to call again, all at once. After May, a safe runbook turns status back on in stages, under the bus's admission limit (card DC-2026-63), while the status cache (card DC-2026-65), which did not exist in May, keeps answering with its as-of time. Readmission is slow on purpose; the measure of success is the cache warming without a second climb to the task limit.
Failover and the consistency trade Failover moves the work of a failed copy to a healthy one. For stateless work it is close to free. For state it is a decision about which writes survive. If the copies are replicated asynchronously, as copies in different regions usually are, the new primary is missing
Designed to Fail Well · Every Boundary Holds                                                                                           92 whatever the old one accepted and had not yet sent. If the old primary is not truly dead, both copies may accept writes at once. That is split brain: two copies, each sure it is the primary, each recording a different history.
GitHub's post-incident analysis, written by Jason Warner and published on 30 October 2018, is a clear public account of that trade. When the East Coast site lost its link, the failover tooling there "began a process of leadership deselection," while "The US West Coast data center and US East Coast public cloud Orchestrator nodes were able to establish a quorum" and began failing over clusters to direct writes to the West Coast. The quorum that moved the writes west was formed without the East Coast data center that held them. When the link came back, the East Coast databases "contained a brief period of writes that had not been replicated to the US West Coast facility," and by the time engineers had the picture, the West Coast cluster "had ingested writes from our application tier for nearly 40 minutes." Two histories now existed: not two primaries writing at the same moment, but writes the East Coast had accepted and not yet copied, and forty minutes of new writes in the West. The team found it was "unable to fail the primary back over to the US East Coast data center safely."
The team then made the choice this chapter is about. "In other words, our strategy was to prioritize data integrity over site usability and time to recovery." The site stayed degraded while the two histories were brought back together, and when the analysis was published, "manual reconciliation for a few seconds of database writes" was still in progress. The amounts were small and the work was large: "one of our busiest clusters had 954 writes in the affected window." Queued work became its own problem: "There were over five million hook events" queued, and about 200,000 webhook payloads "had outlived an internal TTL and were dropped." Among the changes listed afterward: adjust the failover tooling's configuration to prevent the promotion of database primaries across regional boundaries; work toward serving traffic "from multiple data centers in an active/active/active design"; and "supporting N+1 redundancy at the facility level."
```
    A 43-second fault, an automatic failover, and a day of recovery:
    the trade between fast and correct was made by a setting before
    anyone chose it.
```
Three lessons travel. First, automatic failover across a slow, asynchronous link turns short network faults into data divergence. For state copied asynchronously, the safer default is to fail over automatically inside a provider's region and to make crossing regions a decision a person takes. That is a deliberate exception to Hamilton's aim of surviving failure "without human administrative interaction" (chapter 8), and it is narrower than it sounds: a store
Designed to Fail Well · Every Boundary Holds                                                    93 that agrees on each write by quorum across regions (chapter 6) can fail over across them without divergence, and automatic failover suits it. Second, the choice between "back fast" and "back correct" belongs in the design, per state class, not in the incident channel at midnight. Chapter 12 assigns each of the insurer's state classes its promise; a payment instruction is correct now, so the insurer would choose correct over fast for payments every time. Third, regulators in some jurisdictions already expect that choice. The UK Prudential Regulation Authority's supervisory statement SS1/21 (in its March 2022 version), for example, notes that continuing a service through disruption can be worse than suspending it, giving the example "where the firm cannot sufficiently assure the integrity of data underpinning an important business service."
A backup is not recovery until it is restored Two numbers frame every recovery promise, and NIST's contingency planning guide (SP 800-34 Revision 1, May 2010) defines both. The recovery point objective (RPO) is "The point in time to which data must be recovered after an outage": how much recent data the business accepts losing. The recovery time objective (RTO) is the overall length of time a system's components can stay in the recovery phase before the organization's mission is harmed: how long recovery may take. It must fit inside the longer time the business can bear to be without the service, which the same guide calls the maximum tolerable downtime and the UK rules below call an impact tolerance.
Neither number is real until someone has measured it. A backup copies data; a restore proves the copy can become a running service within the RTO, on the hardware, network and people that would actually do it. Google's SRE book chapter on data integrity, by Raymond Blum and Rhandeev Singh, puts it in a line: "No one really wants to make backups; what people really want are restores." Its advice is to "Continuously test the recovery process as part of your normal operations," because "you only know that you can recover your recent state if you actually do so."
EU law now says the same for financial firms. The Digital Operational Resilience Act, Regulation (EU) 2022/2554 of 14 December 2022, which "shall apply from 17 January 2025," requires that "Testing of the backup procedures and restoration and recovery procedures and methods shall be undertaken periodically" (Article 12(2)), asks firms to set "the recovery time and recovery point objectives for each function" (Article 12(6)), and requires firms to "test the ICT business continuity plans and the ICT response and recovery plans" at least yearly (Article 11(6)).
For the insurer, a restore test has a particular shape. The core's open-claim masters live in IMS, the claim of record is created by the nightly batch, and mainframe operations belong to the outsourcer. A restore test of claim entry is therefore a joint exercise: the outsourcer
Designed to Fail Well · Every Boundary Holds                                                    94 restores, the insurer's teams check that the claims they entered before the cut are present, and the measured time goes beside the target. A target with no measured restore beside it is an untested number.
Important business services and impact tolerances UK regulators turned these ideas into rules in March 2021. On 29 March 2021 the Financial Conduct Authority published policy statement PS21/3, Building operational resilience, and the Prudential Regulation Authority published PS6/21, Operational resilience: Impact tolerances for important business services, with supervisory statement SS1/21. Both took effect on 31 March 2022. The FCA states that "By 31 March 2022, firms must have identified their important business services, set impact tolerances for the maximum tolerable disruption" and mapped and tested them, and that "by no later than 31 March 2025," firms must have done the mapping and testing needed to remain within those tolerances. SS1/21 gives the same final date.
Three ideas from SS1/21 change how a recovery target is written.
```
  Per service, not per system. An impact tolerance is "the maximum tolerable level of
  disruption to an important business service as measured by a length of time in addition
  to any other relevant metrics." The unit is the service a customer or policyholder uses, not
  the server.
  Disruption is assumed. "The PRA expects impact tolerances to be set on the
  assumption that a disruption will occur. Firms should not consider the cause or
  probability of disruption when setting their impact tolerances." The FCA's statement puts
  it more briefly: "operational resilience assumes that disruption is inevitable."
  Tested against hard cases. Firms must be "able to deliver their important business
  services within impact tolerances in severe but plausible scenarios."
```
The insurer is invented, and these rules bind firms in their own jurisdictions; the method is useful anywhere. The insurer names three important business services: claim status, claim entry and claim payment. Each gets an owner, an impact tolerance, an RTO, an RPO where one applies, and a requirement for a measured restore, still pending (card DC-2026-67). The service owners set them after May: claim status, a tolerance of 4 hours and an RTO of 1 hour, with no RPO because it is a read path rebuilt from the core; claim entry, 2 hours and 1 hour, with a required RPO of zero for acknowledged submissions; claim payment, one business day and 4 hours, with a required RPO of zero for acknowledged instructions. These are targets, not demonstrated guarantees. Meeting zero RPO for a named disaster requires a recoverable durable record of every acknowledgment, such as synchronously replicated acceptance and output records, and a tested replay procedure. Local staging, idempotency
Designed to Fail Well · Every Boundary Holds                                                     95 and reconciliation alone do not establish it. The numbers come from the business, not from the platform: how long a policyholder can go without seeing a claim's status before harm, not how long the CICS region takes to restart.
Designed to Fail Well · Every Boundary Holds                                                 96     F I G U R E 9. 2 Recovery targets are requirements; measured recovery proof is still pending
```
                                                                            Impact
   Important
                                      State class        Recovery point     tolerance and
   business                                                                                   Restore proof
                                      (chapter 12)       (RPO)              recovery time
   service
                                                                            (RTO)

   Claim status                       Stale within a     No independent     Tolerance 4       Planned: restore
                                      stated bound       RPO for derived    hours; RTO 1      configuration/c
                                                         status; core       hour. May 2026:   ache snapshot,
                                                         recovery           about 2 hours     rebuild from
                                                         remains a          of disruption:    core and time
                                                         dependency.        inside            recovery;
                                                         Cache age is a     tolerance,        separately
                                                         separate           longer than the   rehearse
                                                         serving limit      later RTO         shedding

   Claim entry                        Authoritative as   Zero required      Tolerance 2       Planned yearly
                                      of a cycle         for                hours; RTO 1      restore with
                                                         acknowledged       hour              outsourcer;
                                                         submissions;                         match
                                                         recoverable                          acknowledged
                                                         acceptance                           intake
                                                         records and                          identifiers after
                                                         replay must                          recovery
                                                         demonstrate it

   Claim payment                      Correct now        Zero required      Tolerance 1       Planned yearly
                                                         for                business day;     restore and
                                                         acknowledged       RTO 4 hours       replay;
                                                         instructions;                        reconcile
                                                         idempotency                          accepted
                                                         and                                  instructions
                                                         reconciliation                       against bank
                                                         do not establish                     references
                                                         zero loss

Each of the insurer's three important business services gets its own tolerance, recovery time,
restore proof and, where one applies, recovery point, set by the service owners after May 2026;
the May afternoon was a measured disruption of claim status, not a measured restore.
Author's table; terms from NIST SP 800-34 Rev. 1 (May 2010) (RPO, RTO) and PRA SS1/21 (March 2022
version) (impact tolerance). The insurer and its targets are illustrative.
```
Designed to Fail Well · Every Boundary Holds                                                                          97 The May afternoon reads differently against this frame. Claim status was unusable for about two hours, inside the four-hour tolerance set later but longer than the later one-hour service RTO. The overall service recovery clock starts when disruption begins and stops when the service meets its agreed recovery condition. Detection, diagnosis, authorization and execution all consume that budget. Recovery after shedding took minutes; the decision delay consumed most of the two hours. Recording the technical drain separately must not hide that delay. That is a measured disruption, not a measured restore; the restore test the card asks for is still to come. Claim entry was not affected. Claim payment was not on the path. The tolerance makes the question "how long is too long" a decision made before the next afternoon, by the people who own the service.
People in the loop, and software built to crash Recovery is done by people, and people under pressure need structure. Google's SRE book chapter Managing Incidents, by Andrew Stribblehill, describes a system "based on the Incident Command System" with distinct roles: incident command, operational work, communication and planning. One rule from it fits the May afternoon closely: "The operations team should be the only group modifying the system during an incident." Two hours is a long time for a switch to stay unflipped; a named incident commander with the authority to shed a flow, and a runbook that says shedding status is allowed, could have shortened it without any new tool.
Software can help by making recovery the ordinary path rather than the rare one. George Candea and Armando Fox's paper Crash-Only Software (HotOS IX, May 2003) opens: "Crash-only programs crash safely and recover quickly." Such software has one way to stop, which is to crash, and one way to start, which is to run its recovery. Their reason is about practice: in most systems recovery code deals with exceptional situations that "occur seldom," which "often leads to unreliable recovery code," while "In crash-only systems, however, recovery code is exercised every time the system starts up." A component that is restarted every day by design is less likely to surprise anyone on the day it must restart under load.
```
    JUAN'S LENS

    The code I trust least in any estate is the code that runs only on the worst day: the
    failover script, the restore job, the "re-enable" step in the runbook. It is the least
    tested and the most consequential. I ask teams one question about each recovery
    step: when did it last run for real, and how long did it take? If nobody knows, that
    step is the next thing to rehearse, and chapter 10 is about how.
```
Designed to Fail Well · Every Boundary Holds                                                     98         SECURITY LENS
```
    Who can change it. Whoever can promote a database primary, re-enable a shed
    flow or delete a backup controls recovery; keep those rights apart, require a second
    person for cross-region promotion, and keep backups out of reach of the credentials
    that run production, so one stolen account cannot delete both. How fast it is fixed.
    As fast as the last measured restore, not the stated RTO; record the measured time
    beside each target. What AI changes. Assistants that read telemetry and propose a
    failover or a restore can shorten diagnosis, but the model proposes and a named
    incident commander decides; and agents that reconnect after an outage join the
    herd, so they must back off with jitter like any other caller.
```
Designed to Fail Well · Every Boundary Holds                                                   99     D E C I S I O N CA R D · D C -2 0 2 6 - 6 7
```
August 2026                Accepted        Owner: Chief information officer   Supersedes: none
                                              Claim status, entry and payment have impact tolerances, recovery targets
```
1     Decision                                 and a requirement for measured recovery tests; the first tests remain pending. Recovery targets the board can read, proven before they are needed. 2 Outcome and binding                          Binding constraint: Recovery that was never tested; regulators' constraint operational-resilience duties. Each service: impact tolerance, RPO, RTO, owner 3 Boundaries and doors Restore test: required yearly per service; first execution pending One target for the whole estate: hides which service matters most 4 Options rejected Targets without tests: a promise nobody checked Quality. Targets require measurement; no completed test is claimed. Security. Restore tests use masked data where possible. 5 Quality · Security · Visibility ·            Visibility. Last measured service recovery time beside each target; Cost pending until tested. Cost. Test time and some duplicate capacity. 6 How it fails, and how we                     A restore works in the test and not under load. would see it                                   Evidence: Planned yearly recovery tests; measured results pending. 7 Run                                          Service owners; the outsourcer for the core. 8 Reversal cost                                Low. 9 Assumptions and Revisit                      The outsourcing contract allows the tests. when                                           Revisit when: a service changes its master system. 1. No service is called recoverable without measured service recovery in 10 Change guide the last year, including restore or reconstruction as applicable.
Monday rule: pick your most important service, restore it from backup this quarter on the hardware and people that would really do it, and write the measured time beside its recovery target.
Designed to Fail Well · Every Boundary Holds                                                                                 100 CHAPTER TEN
Rehearsing Failure contain and recover wait and retry                            admit and shed   promise          the estate the caller                               the door      the state T H I S C H A P T E R : W H E R E A D O O R FA I L S
On 19 July 2011 Netflix's technology blog described a tool it had built for its move to the cloud: Chaos Monkey, "a tool that randomly disables our production instances to make sure we can survive this common type of failure without any customer impact." The post did not say the tool was safe. It said where and when it ran: "in the middle of a business day, in a carefully monitored environment with engineers standing by to address any problems." That second sentence is the one this chapter is about. Every pattern in Parts II to IV is a claim about what the system will do when something breaks, and none of them is known to hold until it has been tested. This chapter decides how the insurer turns its claims into findings: what to rehearse, in what order, and with which guardrails, in an estate where the core is run by an outsourcer and a regulator reads the results.
Four rehearsals, four questions "Rehearsing failure" covers four different activities. They answer different questions, they need different permissions, and a team that runs only one of them learns only one kind of thing.
Designed to Fail Well · Every Boundary Holds                                                                  101                                                Four kinds of rehearsal and what each one proves Example on the Rehearsal                                   Question it answers        Where it runs first status path
Load test                                   Does the admission         A test environment       Replay May's load limit hold, and is         with recorded traffic    shape; upload keeps useful work flat when                               its share offered load is not?
Recovery test                               Does the system drain      A test environment,      Slow the test status and come back by           then production at a     region for ten minutes itself after the trigger   quiet hour               (the outsourcer holds clears?                                             a long unit of work on test records), then release it
Disaster recovery test                      Can a service be           Isolated recovery        Restore status restored on other          capacity with            configuration and capacity, and how          controlled data;         cache snapshots, long does it take?         production failover is   rebuild from the a separate authorized    authoritative core, and exercise                 time service recovery with the outsourcer
Failure experiment                          Does a stated steady       A small slice of         Add delay at the bus's state survive a real-      production, under        call to CICS for a world fault?               stop conditions          small share of status traffic
A load test pushes demand past the point the design was sized for and watches what happens to useful work. Chapter 4 showed that the dangerous result is not slowness but a system that stays slow after the load drops; a load test that stops at the first sign of saturation never sees that. The test has to hold the overload long enough for retries to build up, then remove the trigger and watch whether goodput comes back.
A recovery test rehearses the way back. Chapter 9 argued that recovery is a failure mode of its own: restart herds, cold caches, a region that never drains. These faults appear only when something has already gone wrong, so ordinary testing never meets them. The recovery test makes them happen on purpose.
A disaster recovery test restores a whole service on other capacity and measures the recovery time against the target set for it. Chapter 9 and card DC-2026-67 set those targets and the yearly restore proof for each important business service; this chapter adds only how the test is run.
Designed to Fail Well · Every Boundary Holds                                                                                102 A failure experiment is the newest of the four and the one with a name that frightens boards: chaos engineering. It is also the narrowest. It asks whether one stated behavior survives one real-world fault, in a small slice of production, and it stops when a measured limit is crossed.
There is a reason to start with the plain tests. In 2014 Ding Yuan and colleagues at the University of Toronto studied 198 randomly selected, user-reported failures in five distributed data systems (OSDI 2014). They found that "almost all (92%) of the catastrophic system failures are the result of incorrect handling of non-fatal errors explicitly signaled in software," and that in 58% of the catastrophic failures "the underlying faults could easily have been detected through simple testing of error handling code." They also found that almost all failures needed no more than three nodes to reproduce. The lesson for a rehearsal program is modest and useful: most of what breaks catastrophically is a reaction to an error that the code already saw. Test the reactions first, in small rigs, before anything runs in production.
Where chaos engineering came from The practice has more than one ancestor, and each answered its own era's constraint.
At Amazon, according to ACM Queue's introduction to a 2012 discussion, "In the early 2000s, Amazon created GameDay, a program designed to increase resilience by purposely injecting major failures into critical systems semi-regularly to discover flaws and subtle dependencies." The same piece names Jesse Robbins as its architect, "officially called the Master of Disaster," and says he drew on his training as a firefighter. The constraint was a retail estate growing faster than anyone's knowledge of its dependencies; GameDay tested the people and the runbooks as much as the machines.
At Google, Kripa Krishnan described the company's annual Disaster Recovery Testing event, DiRT, in ACM Queue in September 2012. DiRT "was developed to find vulnerabilities in critical systems and business processes by intentionally causing failures in them, and to fix them before such failures happen in an uncontrolled manner." It tests "our operational resilience by explicitly preventing critical personnel, area experts, and leaders from participating." Krishnan was candid about the cost: "DiRT has caused accidental outages and in some cases revenue loss." She also advised to "start small and let the exercise evolve."
At Netflix, the constraint was the cloud itself. Its 2011 post argued that "no single component can guarantee 100% uptime," so the architecture had to survive the loss of any instance, and then asked how anyone would know that it did. Chaos Monkey answered for single instances. The same post described a "Simian Army" of further tools: Latency Monkey, which "induces artificial delays" in client and server communication, and Chaos Gorilla, which simulates the loss of an entire availability zone. On 30 July 2012 Netflix announced
Designed to Fail Well · Every Boundary Holds                                                      103 that the source code of Chaos Monkey was "available to the community." That post gives the default schedule: "non-holiday weekdays between 9am and 3pm," so that "engineers will be alert and able to respond." It also reports that Chaos Monkey had terminated "over 65,000 instances" over the previous year in production and test environments.
The practice was later written down as principles. The page Principles of Chaos Engineering (last updated March 2019) defines it as "the discipline of experimenting on a system in order to build confidence in the system's capability to withstand turbulent conditions in production." Ali Basiri and six Netflix colleagues set out the method in IEEE Software (vol. 33, no. 3, May to June 2016): build a hypothesis around steady state behavior, vary real- world events, run experiments in production, automate them to run continuously. Their steady state was a business measure, stream starts per second, not a server metric.
```
    A claim about failure that nobody has tested is a hope with a
    diagram.
```
Judged by its constraint, each version fit its estate. Netflix ran thousands of identical, replaceable instances; killing one at random told it something true and cost little. The insurer runs one CICS region for status inquiry, an outsourced mainframe, and a bus that calls CICS under one service identity for every flow. Random termination in that core would test nothing useful, and no change reaches it except through the outsourcer's change process. What carries over is not the monkey but the method.
Designed to Fail Well · Every Boundary Holds                                                   104 The experiment as a method
```
   F I G U R E 1 0.1

   An experiment is a designed change: it states what should hold,
   limits who it can touch, and stops itself

             Steady state                    Hypothesis             Blast radius        Run the fault         Finish
         a business measure                a sentence that       one flow, a share     people present,   steady state held
                                             can be false         of status traffic   tooling watching


                                                                                           STOP


                                                                                            Abort              Learn
                                                                                       fault removed      finding, owner,
                                                                                        in one action     date in register




    The red chip marks a stop condition crossed: the run ends before harm spreads.


   Each step has an owner; a crossed stop condition ends the run at once, and both endings feed
   the register.
   Author's diagram based on Principles of Chaos Engineering (March 2019) and Basiri et al., IEEE Software,
   2016.
```
An experiment has five parts, and each has an owner.
```
  Steady state. A measurable output that shows the service is doing its job: for claim
  status, answered inquiries per minute and the share answered within the portal's
  deadline; for document upload, uploads completed. Claim entry, which never passes the
  bus, is watched only as a guard. The measure is the policyholder's, not the server's.
  Hypothesis. A sentence that can be false: "With the status region slowed, status
  answers fall back to the cache with an as-of time, and document upload keeps its normal
  success rate." Upload is the right witness because in May it shared the portal's thread
  pool, the bus's pool to CICS and the status region with status; entry never shared the
  path, so it could not fail the test.
  Blast radius. Who and what the fault can touch: one flow, a share of status traffic, one
  test environment. The Principles page puts it plainly: "Experimenting in production has
  the potential to cause unnecessary customer pain," and it is the experimenter's
  "responsibility and obligation" to keep the fallout "minimized and contained."
```
Designed to Fail Well · Every Boundary Holds                                                                                     105       Stop conditions. Measured limits that end the experiment at once, set before it starts: upload success below a floor, cached answers older than their bound (a live read at most 15 minutes old, else a completed nightly snapshot at most 24 hours old), any policyholder-facing error above a threshold. Tooling checks them, not a person's memory. Learning. A finding, a fix with an owner, or a confirmed control, written in one register. An experiment that ends with "it was fine" and no record has spent risk for nothing.
The insurer also needs a way to say how much rehearsal risk it accepts: an agreed allowance of degraded minutes that a service owner lets experiments spend in a period, set in advance (the card counts "some degraded minutes in tests" as a cost). When the allowance is spent, experiments on that service wait. It makes the trade visible: a team that wants to learn more spends more of it, and the service owner can see it.
```
    THE TEST THAT WAS NEVER RUN

    Yuan and colleagues found that in 35% of the catastrophic failures they studied, the faults
    in the error handling code fell into three trivial patterns, the first being an error handler
    that "is simply empty or only contains a log printing statement." The handler existed and
    passed review; nobody had made the error happen. The insurer's status path had the same
    shape before May 2026: a retry setting written in 2007 on two assumptions recorded in
    DC-2007-01: slowdowns are short, and callers above the bus do not also retry. Nothing had
    tested those assumptions before the afternoon did.
```
Guardrails and stop conditions The counterargument to this whole chapter is serious: rehearsal causes outages. Krishnan says so of DiRT; Netflix designed its schedule around the chance that an application would not survive. The answer is not to stop rehearsing but to make the rehearsal itself a designed system, with the same four choices as any other part of the estate: wait (how long it may run), retry (whether it may try again), admit (how much it may touch) and promise (what it may do to state).
```
  Small first, then wider. Start in a test environment, then a share of one flow in
  production, then the whole flow. DiRT began with "individual groups testing failure
  scenarios specific to their services," and the overarching disaster "was merely
  theoretical."
  People present. Netflix's default hours exist so that engineers are "alert and able to
  respond." For the insurer that means the service owner, the outsourcer's CICS operator
  and the operations center on the same call.
```
Designed to Fail Well · Every Boundary Holds                                                            106       Stops enforced by tooling. A stop condition that depends on someone noticing a chart is not a stop condition. The tool that injects the fault watches the steady state measure and removes the fault when a limit is crossed. An abort that is quicker than the fault. Removing the fault must be one action, rehearsed before the experiment, and faster than the harm it prevents. No direct data edits by fault tooling. Injection credentials cannot modify claims, reserves, payments or identities. Timing and connectivity faults can still cause indirect state effects, including ambiguous commits. Fence payment-producing paths where needed, check invariants afterward, and plan repair: removing a fault does not undo its effects. Calendar rules. No experiments in the storm months of August and September, as the card says; this chapter would add month end and the nightly batch window.
Game days add the people. A game day is a planned exercise in which a team responds to a staged failure as if it were real, with the runbook, the operator switch and the incident roles. The insurer's switch, which ended the May afternoon, is documented and logged and is to be practiced at the first game day; a switch that has never been rehearsed is a guess about who may pull it, how long it takes and what it breaks.
```
    JUAN'S LENS

    I would rather a board one day hear "we broke the status path on purpose last
    Tuesday and upload stayed up" than "our design should handle it." The first is a
    finding with a date. The second is the sentence every post-incident report quotes
    from before the incident. Rehearsal is how software stops failing silently in the one
    place it matters most: the reaction to failure.
```
Chaos in a regulated estate Testing duties depend on jurisdiction and scope; the following regimes illustrate the requirements rather than establish which laws bind this invented insurer. Operational- resilience regimes show what is asked; the EU's DORA, introduced in chapter 9, is one example. Its Article 24(6) requires financial entities other than microenterprises to "ensure, at least yearly, that appropriate tests are conducted on all ICT systems and applications supporting critical or important functions." Article 25(1) lists the kinds of test, among them "scenario-based tests," "performance testing" and "end-to-end testing." Article 26 adds advanced testing by threat-led penetration testing at least every three years, for the entities the competent authority identifies. Chapter 9 covers the UK rules on impact tolerances. None of these texts names chaos engineering; all of them ask for tests whose results a supervisor can read.
Designed to Fail Well · Every Boundary Holds                                                      107 Two things shape the insurer's program. First, the core is outsourced: since 2004 the outsourcer runs mainframe operations, and the contract comes up for renewal in 2027. An experiment that slows a CICS region is a change under that contract, with the outsourcer's change process and the outsourcer's operator present. The renewal is the moment to write rehearsal into the contract: the right to run recovery and failure tests, the notice period, and who holds the abort. Second, the status path is a recent repair. The May fixes (chapter 11) are untested against a real storm; August 2026 hit other parts of the estate. The first experiments belong there, where a finding changes a design that is still fresh.
So the insurer's first program, still a proposal (the card's status), is narrow and dull on purpose. A load test in a test environment would replay May's load shape against the new status path. A recovery test would slow the test status region for ten minutes and check that it drains when the slowdown ends. A game day, agreed by the service owner and the outsourcer, would pull the operator switch with the outsourcer on the call. Only after those would a production experiment add delay at the bus's call to CICS for a small share of status traffic, with upload success and cache age as stop conditions. Random failure injection in the core is not on the list, and the card says why.
```
    O U R V I E W, A S O F N O V E M B E R 2 0 2 6
    Chapter 13 maps fault injection with stop conditions platform by platform, as of
    November 2026. The harder part will remain the estates with a mainframe and an
    outsourcer, where the experiment is a contract clause before it is a tool. We expect
    regulators' testing duties, rather than enthusiasm, to be what brings rehearsal to
    those estates.


    SECURITY LENS

    Who can change it. An experiment is a privileged change: it degrades a service on
    purpose. Only named owners may start one, the fault tooling has its own identity with
    no rights over data, and every run is logged with its hypothesis and stop conditions.
    How fast it is fixed. The abort is one action and rehearsed; a finding gets an owner
    and a date in the register, and a repeated experiment proves the fix. What AI
    changes. Agents are callers too: an experiment on the status path should include
    agent-style traffic that retries fast. Agents may propose hypotheses from incident
    history, but an agent never starts, widens or extends an experiment; a person does,
    under the card's stop conditions.
```
Designed to Fail Well · Every Boundary Holds                                                    108     D E C I S I O N CA R D · D C -2 0 2 6 - 6 8
```
September 2026                    Proposed   Owner: Head of claims operations     Supersedes: none
                                             Failure experiments run only with a written hypothesis, a stated blast
```
1     Decision                                radius, stop conditions and an owner present, starting outside storm months. 2 Outcome and binding                         Rehearsal finds weak doors without harming policyholders. constraint                                    Binding constraint: A regulated estate and an outsourced core. Each experiment: hypothesis, blast radius, stop condition, owner 3 Boundaries and doors Storm months: no experiments in August and September Random failure injection in production: too much risk for the core today 4 Options rejected No experiments: first test is the next storm Quality. Each experiment ends with a finding or a confirmed control. 5 Quality · Security · Visibility ·           Security. Experiments cannot change identities or data. Cost                                          Visibility. Experiments and findings recorded in one register. Cost. Team time; some degraded minutes in tests. 6 How it fails, and how we                    An experiment runs past its stop condition. would see it                                  Evidence: Stop conditions checked by tooling, not by memory. 7 Run                                         Operations center with the service owner. 8 Reversal cost                               Low. 9 Assumptions and Revisit                     Stop conditions can be measured in real time. when                                          Revisit when: After any experiment that harms a user. 10 Change guide                               1. No experiment without a stop condition that tooling enforces.
Monday rule: pick one door your last incident went through, write a hypothesis and a stop condition for it, and run the test in a test environment before the month ends.
Designed to Fail Well · Every Boundary Holds                                                                                109 PA R T V · T H E I N S U R E R A N D T H E F I E L D CHAPTER ELEVEN
The Status Path, Redesigned wait and retry                            admit and shed the caller                               the door      promise     contain and recover the state        the estate T H I S C H A P T E R : W H E R E A D O O R FA I L S
On a weekday afternoon in May 2026 the insurer's portal stopped answering claim status for about two hours, although the thing that started it, a long unit of work holding locks in one CICS region, cleared in about ten minutes. The prologue told that afternoon; chapters 2 to 5 took it apart one choice at a time. This chapter puts it back together. It redesigns the status path as one system, from the policyholder's click to the IMS records, using the decisions the insurer recorded after May, and then replays the afternoon against the new design to see what would happen and what would still go wrong. The decision this chapter changes is how a path is owned: not hop by hop, each with a sensible local setting, but end to end, with one budget for waiting, one place that tries again, one limit on what gets in, and one stated promise about what the caller sees when the answer is late.
The path as it was The status path has four layers. Policyholders, and brokers' staff, use the portal, which the insurer adopted in 2003. The portal calls the enterprise service bus, adopted in 2007, for claim status inquiry and for document upload. The bus calls a CICS transaction in the region that serves status inquiries; the insurer adopted CICS in 1982, fourteen years after IBM first shipped it, as PU-CICS, in 1968. CICS reads the open-claim master records in IMS. Broker callers retry this portal status flow. The separate public broker API is not evidence of another route through the bus.
In May the status region served two kinds of work: status inquiry and the document upload transaction. Claim entry already ran in a region of its own: intake (services since 2016, the modular monolith since 2024) reaches the core through the CICS entry transaction, adopted in 1982, which stages an intake record that the nightly batch reads; intake never writes the core's files, and it never passes the bus. That is why intake was unaffected that afternoon, and the triage agents, which are not on this path either, kept working.
Designed to Fail Well · Every Boundary Holds                                                                  110        F I G U R E 1 1 .1
```
   The status path in May 2026: every hop had its own setting, and
   no hop had a budget for the path

                                                              since 2003                                                                    since 1982
           Policyholders                                  Portal                                                                    CICS region
                                   refresh          status and upload
            and brokers                               share one pool                                                               at its task limit



                                                                   20 s, 2 retries
                                                                                                                               long unit of work
                                                                                                   since 2007
                                                                 no Retry-After                 ESB
                                                                                          one retry setting      30 s, 3 retries
                                                                                           for every flow

           Broker callers                                                                                                      IMS open-claim
                                    retries         Portal status entry                                                        masters, locked
           poll and retry



        door with a contract                  gap: no contract             failure path     since   year the layer was added



   Mismatched timeouts (the caller's shorter than its callee's), two retry layers plus brokers' own,
   and one region and one portal pool shared with upload: the settings multiplied into twelve
   attempts per click.
   Author's diagram; the insurer and its settings are illustrative.
```
Each hop had a setting that made sense on its own. The bus timed out its call to CICS after 30 seconds and retried three times, four attempts in all; that was the 2007 decision recorded as DC-2007-01, written when slowdowns were assumed to be short and independent and nobody above the bus retried. The portal timed out its call to the bus after 20 seconds and retried twice, three attempts in all. Brokers' systems had their own retry loops, and people pressed refresh.
Put together, the settings did arithmetic nobody had done:
```
  Twelve attempts per click. Three portal attempts, each fanned out into up to four bus
  attempts, before brokers' retries and refreshes were counted.
  A caller that gave up first. The portal waited 20 seconds; the bus's first attempt alone
  could run 30. The deadline rule was broken twice: the portal's wait was shorter than the
  bus's single attempt, and nothing passed the remaining time down. The portal's second
  attempt arrived while the bus was still working on the first, so the bus carried two copies
  of the same request, then three.
```
Designed to Fail Well · Every Boundary Holds                                                                                                                 111       Work for callers who had gone. No cancellation crossed the bus. CICS kept running requests whose callers had already timed out; the bus's connection pool to CICS filled with that orphaned work. One region, three shared pools. The status region sat at its maximum task limit, so every new request queued, timed out and was retried. Document upload shared three things with status: the portal's thread pool, the bus's connection pool to CICS, and the status region itself. The 2007 setting applied to every flow, so the bus retried upload too. Upload's own work was not the cause; it failed because every pool it needed was full.
That is the sustaining loop of chapter 4. Once it started, it no longer needed the trigger. The long unit of work ended after about ten minutes, but the retries alone kept the region at its limit until an operator disabled the status flow at the bus, about two hours in. The region drained and the portal recovered within minutes. The harm was ordinary (the cases are illustrative): with no answer and no as-of time, a policyholder called three times, and a broker filed a duplicate claim, which intake's duplicate check caught.
```
    JUAN'S LENS

    No hop on this path was wrong by itself. The 2007 retry setting was a reasonable
    answer to the question its owner was asked. What failed was that nobody owned the
    path. A setting at one hop is a promise to the hop above it, and nobody had read the
    promises in a row. The redesign below is less about new machinery than about
    giving the path one owner and writing the arithmetic down.
```
The order of the four choices The redesign takes the four choices in a fixed order: how long to wait, how often to try again, how much to admit, and what to promise when the answer is late. The order matters because each choice depends on the one before. A retry policy cannot be set until the deadline says how much time is left for a retry. An admission limit cannot be sized until the retry budget says how much extra traffic retries can add. A fallback cannot be promised until admission says when the fallback will be used.
Designed to Fail Well · Every Boundary Holds                                                     112                                 The status path, May 2026 and after: the four choices and isolation Choice                                      In May 2026               After the redesign        Recorded as
Wait                                        Portal 20 s, bus 30 s,    One deadline set by       DC-2026-61 (chapter set separately;           the portal; each callee   2) nothing passed down;      gets the time that no cancellation           remains minus a margin, so response waits fit the caller's budget; reserve backoff and transit before allocating attempt time; admission permits retained until backend completion or confirmed termination
Retry                                       Portal 2 retries, bus 3   Only the bus retries:     DC-2026-62, retries, brokers their    at most one retry per     superseding own                       request, with jitter,     DC-2007-01 (chapter and retries capped at     3) one per ten original requests; the portal does not retry; a per- broker limit at the caller-facing gate
Admit                                       Everything admitted       A concurrency limit       DC-2026-63 (chapter until the region's task   per flow at the bus;      4) limit                     status shed first, then upload; a documented operator switch
Isolate (part of admit)                     Status and upload in      Status in its own CICS    DC-2026-64 (chapter one region; one portal    region with its own       5) thread pool for both      task limit, apart from upload; separate portal pools
Promise                                     An error, then a retry;   The last known status     DC-2026-65 (chapter no as-of time             with its as-of time: a    5) live read at most 15 minutes old, or else a completed nightly snapshot at most 24 hours old
Designed to Fail Well · Every Boundary Holds                                                                             113 Isolation is not one of the four choices; it is how the admit choice is made physical. A limit at the bus protects the region only if the region serves nothing else that the limit fails to count. Separate regions and pools make each flow's limit mean what it says.
The path redesigned
```
   FIGURE 11.2

   The status path redesigned: one deadline, one retry layer, a limit
   per flow, a region and pool of its own, a stated staleness
                                           PORTAL                                                                               since 1982
                                                                              deadline, no retry
                                                                                                                        CICS status region
                                                      Status pool                                                         own task limit
           Policyholders                           sets the deadline
            and brokers
                                                                                       bounded wait, 1 retry, 10% cap
        Broker status gate                           Status cache
         per-broker limit                          as-of time shown
                                                                                                    since 2007
                                                                                            ESB admission                IMS open-claim
                                                                                             limit per flow,                masters
                                                     Upload pool                           status shed first



      429 or 503 + Retry-After


           Broker callers                                                                                                  CICS upload
           poll and retry                                                                                                     region




        door with a contract               since   year the layer was added



   Each hop now carries a written term: the portal sets the deadline, only the bus retries within a
   budget, status is shed first, and the cache shows its as-of time; claim entry, off the bus, keeps
   its own region.
   Author's diagram; the design follows the insurer's cards DC-2026-61 to DC-2026-65 (illustrative).
```
Wait: one deadline for the path. Under DC-2026-61 the portal sets a response deadline and each hop passes less remaining time to its callee. The bus rejects expired requests and gives each attempt at most half the remaining time; any backoff and retry must also fit. CICS checks the remaining budget before starting a read. A blocked IMS request cannot check that clock, and the CICS deadlock timeout does not terminate the database-control wait described in chapter 2. The caller can stop waiting while the task continues. Every dispatched attempt therefore retains its admission permit until completion or confirmed termination; a timeout or lost connection does not free it. On restart or an unknown outcome, the bus keeps admission closed until outstanding work is reconciled with the
Designed to Fail Well · Every Boundary Holds                                                                                                     114 outsourcer. All bus instances share the flow's cap, or receive allocations whose sum cannot exceed it. The design bounds concurrent residual work, not its lifetime. The outsourcer diagnoses persistent waits through the actual database access path. Checks count late starts, outstanding attempts and permits, including timed-out callers.
Retry: one layer, with a budget. Under DC-2026-62 only the bus retries on the status path, and at most once per request, so a click produces at most two attempts. The retry is a second chance at a brief slowdown; against a lock still held it fails in its turn, inside the deadline, and the caller gets its answer from the fallback. It waits a randomized interval before trying again (backoff with jitter, chapter 3), and retries are capped at one per ten original requests; when that retry budget is spent, failures go back to the caller instead of round again. The portal does not retry at all. Brokers cannot be stopped from retrying, only refused, so the caller-facing status gate holds a per-broker limit: a broker that calls too often gets status 429, which RFC 6585 (April 2012) defines as "the user has sent too many requests in a given amount of time," together with a Retry-After header, the field RFC 9110 (June 2022, section 10.2.3) describes as indicating "how long the user agent ought to wait before making a follow-up request." When the bus sheds status because the region is full, the status endpoint answers 503, the code RFC 9110 gives for a server that is temporarily overloaded, with its own Retry-After; the wait it names varies a little from answer to answer, so that brokers do not return as one wave. The insurer measures two things from its logs: attempts per click, at most two against twelve in May, and retries as a share of original requests, at most one in ten. This card supersedes the 2007 setting rather than editing it, so the record keeps what was known then and why it changed.
Admit: a limit per flow, and an order for shedding. Under DC-2026-63 the bus admits status requests up to a set concurrency and sheds status first, then upload. Claim entry never passes the bus, so the bus can neither starve nor shed it. Stable-load averages from Little's law provide an initial estimate. The insurer validates the cap against bursts, tail latency and lock waits, leaving headroom below the region's task limit. Every dispatched attempt, including a retry and work whose caller left, consumes a permit until it actually ends. When a lock stretches the time per request, the same limit lets proportionally fewer requests complete, which is the point: the excess is refused, not queued. When status is shed, the portal falls back to the cache and brokers get 503 with Retry-After. The operator switch that ended the May afternoon is now documented and logged, to be practiced at the first game day: it is part of the design, not an improvisation. Shed counts by flow are on the run board, with an alarm when status has been shed for ten minutes.
Isolate: a region and a pool of its own. Under DC-2026-64 status inquiry runs in its own CICS region with its own task limit, apart from document upload, and the portal gives status and upload separate thread pools. Claim entry already had its own region. Upload is now separate from status in all three places it shared in May: its own portal pool, its own
Designed to Fail Well · Every Boundary Holds                                                     115 region, and a separately allocated bus connection pool. A status overload now uses up only the status share of capacity. The cost is real: one more region for the outsourcer to run under the contract, and a set-up that takes longer to reverse than a setting.
Promise: a stated staleness. Under DC-2026-65, when status is shed or slow, the portal shows the last known status with its as-of time. The status owner retains live and completed- cycle versions separately, publishing only in source-version order within each tier (chapter 5). The nightly cycle covers claims open at that cycle. A policyholder who has not checked in weeks can receive the latest eligible cycle value, labeled as such. One who checked a few minutes ago gets the cached result of that read, at most 15 minutes old. A claim opened today has no cached entry until its first live read. Once a live read is more than 15 minutes old, the portal uses the cycle fallback only if it exists and is at most 24 hours old. It can be older than what the policyholder saw an hour before, which requires an explicit older- snapshot warning. This is the "stale within a stated bound" class of chapter 12. The as-of time matters as much as the value: an answer without its time hides how old it is, and a policyholder who sees "as of" can decide whether to call. The serving gate checks actual age: at most 15 minutes for a live-read entry, otherwise at most 24 hours from a completed cycle's snapshot. If neither qualifies, it returns 'Status temporarily unavailable' with contact guidance. A timestamp is a label, not an expiry rule. Alarms cover missed cycles, nearing expiry and any response that bypasses the age gate. Regressing to an older cycle value is allowed only with an explicit older-snapshot warning; monotonic reads are not promised.
```
    Useful work tracks the trigger instead of outliving it.
```
The afternoon replayed The test of a redesign is the incident that caused it. Figure 11.3 runs the May afternoon again, same trigger, same demand, against the new path. It is a design argument, step by step; it becomes a finding only when a game day runs it with stop conditions, as chapter 10 describes, and that game day is still a plan.
Designed to Fail Well · Every Boundary Holds                                                       116        F I G U R E 1 1 .3
```
   The replay tests whether bounded outstanding work drains after
   the lock clears
              Policyholder                   Broker system                    Portal                           ESB                     CICS status
                                                                                                                                         region


                                                                                                A long unit of work holds IMS locks; status inquiries slow
                                               view status

                                                                                       status, deadline set
                                                                                                 deadline
                                                                                                                      attempt timeout
                                                                                                                                budget
                                                                                                                                    waits on locks

                                                                                                                  wait expires; permit held
                                                                                       gave up before portal


                                                                                           no retry: read cache
                                           cache or unavailable

                                                                            poll status

                                                                      shed: 503, Retry-After


                                                 Status capped below its task limit; upload runs in its own region

                                               Locks release: bounded work should complete and release permits
                                               view status

                                                                                       status, deadline set

                                                                                                                      attempt timeout

                                                                                                                         live status

                                                                                            live status

                                                live status


        door with a contract



   Design hypothesis, not a test result: expired caller waits retain backend permits; status is shed
   at the cap, eligible cache entries are served, and persistent waits need the outsourcer.
   Author's diagram; a design replay of the insurer's illustrative May 2026 incident, not a measured test.
```
The trigger. A long unit of work holds locks on IMS open-claim master records; status inquiries in the status region slow. Nothing in the redesign prevents that. The design contains its effect rather than preventing every possible trigger.
Designed to Fail Well · Every Boundary Holds                                                                                                                     117 The first clicks. A policyholder asks for status. The portal sets the deadline and calls the bus once. The bus passes the remaining time, less its margin, to CICS. The call does not finish in time. The bus ends its wait before the portal deadline but retains the outstanding task's permit. It spends its one retry only if the remaining time, retry budget and a separate admission permit allow it. The portal does not retry. It serves an eligible cache entry with its as-of time, or explicit temporary unavailability when neither tier qualifies. Where May produced up to twelve attempts, the new path produces at most two.
The surge. Brokers' systems keep polling, and people still press refresh. The bus counts status work in progress; when it reaches the status limit, further status requests are shed at once. The slots fill with requests waiting on locked records, so inquiries about claims nobody has locked are shed too: the limit cannot tell a slow claim from a fast one. Brokers receive 503 with Retry-After, and a broker that ignores it meets its per-broker limit; policyholders see an eligible cached answer with its time, or explicit temporary unavailability. The region's task limit is never reached by status work, because the status limit sits below it.
The rest of the portal. Document upload runs in its own portal pool and its own CICS region, so status work no longer starves it; an upload that touches one of the locked records still waits, inside its own deadline. Claim entry runs where it ran in May, in its own region, off the bus.
The trigger clears. After about ten minutes the long unit of work ends and the locks are released. In May this was the moment nothing happened: the queue of retries and orphaned work kept the region full. In the replay there is no such queue. The bus had admitted only what the region could hold, retries were capped, and outstanding tasks still consumed permits rather than opening room for an unbounded replacement queue. If those reads now complete normally, they release permits, status calls succeed and the cache refreshes. Automatic recovery is the hypothesis to test; a persistently stuck wait still needs the outsourcer.
What the people do. The operations center sees shed counts for status rise and fall, and the cache-age alarm stay quiet. The operator switch stays unused; it remains the backstop if the trigger does not clear.
The difference is not that the new path is faster. During the ten minutes it answers fewer status requests live than a perfect system would. The difference is that residual work cannot grow beyond the status allocation. Recovery after the trigger clears is expected, not yet measured; shared IMS faults can still affect other flows.
Designed to Fail Well · Every Boundary Holds                                                     118 What still fails, and what this did not cover The redesign moves failure; it does not remove it. The cards name their own failure modes, and the replay above depends on each of them not happening.
```
  A hop that ignores the deadline, or a task the region does not end, keeps
  working for callers who have gone (DC-2026-61). The per-hop count of work started late,
  and the count and age of outstanding tasks against their retained permits, are the checks.
  A new caller with its own retries rebuilds the multiplication above the bus
  (DC-2026-62). Any future agent that reads claim status would be such a caller; the rule is
  that no new retry layer joins the path without the approval of the path's owner, the chief
  architect for the claims platform.
  Limits set too high to protect anything (DC-2026-63). Only a load test that holds the
  overload shows whether they bite.
  A shared dependency below the pools still couples the flows (DC-2026-64). The
  status and upload regions read the same IMS data, and the trigger in May was a lock on
  exactly that data. Isolation above IMS does not isolate IMS.
  A cache whose bound is not enforced serves old answers under a fresh label
  (DC-2026-65). The age alarm is the guard, and it has to page someone.
```
May's fixes also covered only the status path. In August 2026 a storm hit two other doors: the payment side (the MQ payment queue and the CICS task limit it meets) and the nightly batch window, both covered earlier in this series. A path redesigned well is still only one path; the method of this chapter has to be repeated for each one that matters, and chapter 15 turns it into a review the insurer can run on every important business service.
```
    W H AT H A S N ' T C H A N G E D
    Every control in this redesign has an ancestor on the mainframe: the region's
    maximum task limit, a class of transactions with its own task limit, and separate
    regions for different work are in chapter 5's table of mainframe controls, with their
    sources. What changed is the shape of the callers. A clerk at a terminal was one
    caller with one request on the screen; a portal, a bus and a broker's system each try
    again on their own. The insurer did not need new limits in the region so much as one
    budget across the callers above it.
```
Designed to Fail Well · Every Boundary Holds                                                       119         SECURITY LENS
```
    Who can change it. The deadline, the retry budget, the admission limits and the
    operator switch are now risk settings, not tuning: the path's owner, the chief
    architect for the claims platform, answers for them, and only the integration team and
    operations may change them, through review, and each change is logged. A per-
    broker limit at the caller-facing gate refuses brokers that retry above the published
    rate. The bus knows which caller sent a request, but it still calls CICS under one
    shared service account, so CICS cannot tell which caller a task serves; per-caller
    identity at that hop is covered later in this series. How fast it is fixed. Deadlines,
    budgets and limits are configuration and can be changed in minutes; the separate
    region and database-side recovery procedure are changes the outsourcer applies
    under the contract and take longer, so their settings are tested before a storm, not
    during one. What AI changes. The triage agents do not use this path today. An agent
    that someday reads claim status is a caller that can loop and retry faster than any
    person; it gets the same deadline, honors Retry-After, and adds no retry layer of its
    own.
```
Monday rule: take your busiest synchronous path, write each hop's timeout and attempt count (one plus retries), multiply only the nested attempt counts and review timeout ordering separately, and give the path one owner before you change any single setting.
Designed to Fail Well · Every Boundary Holds                                                     120 C H A P T E R T W E LV E
Consistency in the Claims System promise wait and retry                            admit and shed   the state   contain and recover the caller                               the door                       the estate T H I S C H A P T E R : W H E R E A D O O R FA I L S
On the May afternoon a policyholder who asked for a claim's status got no answer or as-of time and called three times. In May there was no cache: status was a live read of IMS, current when it came and simply absent when it did not. Nothing in the claims system was inconsistent in the database sense. What was missing was a statement of what each value promised, and of what a reader could have instead when the current value could not be had. This chapter changes one decision: every kind of claims state is put in a named class, and every reader is told which class it is reading.
Three promises, not one The ladder of consistency models in chapter 6 runs from strict serializability at the top to eventual at the bottom. A real system does not sit at one rung. Doug Terry made the point with a baseball game, first in a Microsoft Research technical report (October 2011) and then in Communications of the ACM (December 2013): the participants, among them the scorekeeper, the umpire, the radio reporter and the statistician, each need a different read guarantee, and most of them need something between strong and eventual. Terry's article names six guarantees for reads, among them bounded staleness, and argues that eventual consistency is not enough for most participants while strong consistency is not needed by all of them.
The insurer's claims system has the same shape, and it has had it since the nightly batch began in 1974. Three classes cover what it holds:
```
  Correct now. The value must be right at the moment it is acted on, and acting on it
  twice must not do it twice. In the claims system this is a payment instruction.
  Authoritative as of a defined cycle. The value is the record, but only as of the last
  completed cycle. The claim of record, created by the nightly batch, and the booked
  reserves, recalculated there, are in this class.
```
Designed to Fail Well · Every Boundary Holds                                                                  121       Stale within a stated bound. The value may lag the record, and the reader is told by how much. Portal status, the triage agents' policy context from the day-old DB2 copy, and reporting are in this class.
These are business contracts, not database consistency levels. Correct now combines invariant enforcement and safe repeated effects; reconciliation separately detects discrepancies. The classes are not a ranking. A stale value with a stated bound is a sound design; a value whose lag nobody knows is not. The classes help address two failures: a reader treating a cycle-old or cached value as current, and a reader left with nothing because no value with a stated age was offered when the current one could not be had. May was the second.
```
F I G U R E 1 2 .1
Three state classes: each value says what it promises and how it proves it
caught up

                                           Values in the claims    What a reader may
   Class                                                                                   Proof it caught up
                                           system                  assume

   Correct now                             Payment instruction     Right at the moment     Bank reconciliation
                                           (idempotency key)       of use; a repeat has    on the payment
                                                                   no second effect        reference field

   Authoritative as of a                   Claim of record;        The record as of the    Each intake record
   cycle                                   booked reserves         last completed cycle,   becomes one claim
                                           (nightly batch)         with its date           of record; month-
                                                                                           end reserve
                                                                                           reconciliation

   Stale within a stated                   Portal status (a live   A value no older than   As-of time checked
   bound                                   read at most 15         its stated bound,       against the bound on
                                           minutes old, else a     shown with its as-of    each read; flow
                                           completed nightly       time                    conservation in
                                           snapshot at most 24                             triage
                                           hours old); triage
                                           policy context (a
                                           day); reporting


Every value in the claims system belongs to one class; readers are told which, and each class has
its own catch-up check.
Author's table; the insurer is illustrative.
```
Designed to Fail Well · Every Boundary Holds                                                                          122 The money path: correct now A payment instruction is the one value in the claims system that must be correct at the moment of use. The payment gateway and MQ path date from 1997; the gateway invokes a CICS transaction to record each payment against the claim and submits the ACH instruction to the bank. An auto-approved advance can be paid before the nightly batch creates the claim of record; the gateway then stages the payment against the intake reference, and its accounting entries wait in suspense until reconciliation. The bus, adopted in 2007, is an upstream integration layer: desk instructions now pass through the bus and MQ to that gateway. The general-ledger interface is separate. A message on that path can be delivered again after a failure. The promise that matters is therefore about the end-to-end effect: whatever a queue guarantees about delivery, a repeated instruction must have no second effect.
The required design atomically coordinates the idempotency record, CICS payment recording and durable outbound delivery intent at the insurer's boundary, or uses a recoverable protocol that preserves the same invariant. A repeated CICS request must not record a second payment. It must handle concurrent duplicates and crashes during file construction. Retransmitting a file with an uncertain outcome also requires the bank's documented duplicate-submission contract; without it, operators resolve the uncertain submission before replay. The key alone does not make the entire bank path idempotent. The messaging inbox and April's duplicate payment are covered in When Something Happens (Book 3). Separately, the bank returns a payment reference with each credit. Matching these references to instructions detects unmatched and duplicate effects after processing; it does not prove that every instruction was correct at the moment of use.
Correct now costs the most. This insurer's recording transaction may wait on locks while reading and updating claim data; a strong read in general need not acquire or wait on a lock. That cost is worth paying for money and for little else in the system, which is why the class is kept small on purpose.
The record: authoritative as of a cycle The claim of record does not exist until the nightly batch creates it. Intake (services since 2016, the modular monolith since 2024) reaches the core through the CICS entry transaction (adopted 1982), which stages an intake record that the nightly batch reads; intake never writes the core's files. The batch creates the claim of record from that record. Booked reserves (the case reserves and the incurred but not reported recalculation) are also recalculated in that cycle by core COBOL. Between two runs of the batch, the claim of record and the booked reserves are exactly what the last completed run made them, although other
Designed to Fail Well · Every Boundary Holds                                                    123 fields on the open-claim masters, the status among them, change during the day through CICS. That is a consistency model, even if nobody in 1974 would have called it one: a snapshot of the record, taken once a night, that every later reader can name.
The class needs two things to be honest. The first is the as-of label: a reader of the claim of record or of booked reserves sees the date of the cycle that produced them, not only the values. The second is a rule for the gap. A claim entered at noon has an intake record but no claim of record until the night's run; any reader that needs it before then reads the intake record and knows it is reading a claim in waiting. The broker's duplicate claim on the May afternoon was caught at this point by intake's duplicate check. The check worked because intake did not pretend that a claim in waiting was already a claim of record.
The class carries an assumption worth writing down: the nightly cycle completes each night. When it does not, every value in the class is a day older than its readers expect. The August 2026 storm, covered earlier in this series, overran the batch window; the class and its labels are what would let a reader see that the as-of date had not moved.
```
    W H AT H A S N ' T C H A N G E D

    The nightly batch has defined the insurer's claim of record since 1974. CICS, adopted
    in 1982, added online inquiry and entry over the same files, but it did not move the
    moment at which a claim becomes the record. More than fifty years on, the cycle is
    still the line between "entered" and "booked", and every newer layer, the portal of
    2003, the bus of 2007 and the agents of 2025, reads on one side of it or the other.
```
The reads: stale within a stated bound Most reads in the claims system do not need the record as it stands this second. They need a value whose age they know.
```
  Portal status. After May, status has a cache that its owner fills from every live read and
  from the nightly cycle for the claims open at that cycle (chapter 11); a claim opened today
  has no cached entry until its first live read. When the live path is slow or shed, the portal
  shows the last known status with its as-of time: a live read at most 15 minutes old, or else
  a completed nightly snapshot at most 24 hours old. If neither qualifies, the portal states
  that status is temporarily unavailable. An eligible value is shown with its age; missing or
  expired values receive explicit unavailability. The cold-cache risk that comes with any
  such fallback is in chapter 5.
  Triage context. The triage agents read policy changes from the 2018 DB2 change log.
  The DB2 policy tables are a nightly copy of policy administration, so those changes arrive
  a day late; the one CICS policy-lookup transaction gives same-day in-force status, not
```
Designed to Fail Well · Every Boundary Holds                                                        124       current policy terms or limits. Those terms still come from the day-late DB2 copy. The evidence trail kept for each triage decision should name which of the two a proposal used, so an adjuster can see the age of the policy facts behind a route. Reporting. Reports state the cycle they were built from. An eventually replicated reporting store serves bounded-age reports only while a separate freshness gate passes; historical reports remain labeled historical. A reader must not use them for a decision requiring current data.
A stated bound is only a promise if something checks it. Each read in this class carries its as- of time, and the read path compares that time with the bound before it serves the value. A value older than its bound is not served as a bounded-age answer. If a separate historical view is allowed, it is explicitly labeled and barred from decisions requiring the bounded contract.
The classes also test a plan. The modernization plan in Changing a Running System (Book 5) is a plan, not a history, and its second move is a claim status read model fed by change data capture. The plan is explicit about a limit: the 2018 capture reads DB2 only, and the open-claim masters are in IMS, so the read model is incomplete until IMS is replicated. A read model fed by capture is a stale read whose bound is the capture lag. For a status value that lives in an IMS open-claim master there is no capture, so until IMS is replicated the only feed the read model could use is an extract taken after the nightly cycle: a stale read requiring an enforced one-day age bound, no better than the cache's nightly fill, and worse than its live reads of at most 15 minutes. The plan's own sequencing, IMS replication before the read model is relied on for status, is what the classes would require.
How each class proves it caught up A class says what a value promises. Reconciliation says whether the promise held. The claims system already runs most of the checks it needs; the change is to name which class each one guards.
Designed to Fail Well · Every Boundary Holds                                                    125                                                Each class has its own catch-up check Class                                          Check                              What a failure looks like
Correct now                                    Bank reconciliation on the         A credit with no instruction, an payment reference field            instruction with no credit, or two credits for one instruction
Authoritative as of a cycle                    Every intake record becomes        An intake record older than one claim of record by the         one cycle; a missing claim next completed cycle; the          identifier or a booked-reserve actuary's month-end                total that fails its own actuarial reconciliation of reserves         control
Stale within a bound                           The as-of time against the         A value served past its bound; bound, per read; flow              accepted work identifiers with conservation in the triage layer   no pending or terminal outcome
Flow conservation in the triage layer matches stable work identifiers to pending and terminal outcomes; aggregate counts are supplementary, because one missing item and one duplicate can cancel numerically. Freshness is a separate check. The March 2026 reconciliation compared initial reserve estimates with reported loss minus deductible; it did not check or change booked reserves or payments. Booked reserves require their own actuarial reconciliation.
```
    JUAN'S LENS
    I have seen more harm from a value with no stated age than from a value that was
    simply old. An old value with its date on it lets a person decide; an unlabeled one
    decides for them. If a team can do one thing this quarter, it should put an as-of time
    on every read that is not correct now.
```
Designed to Fail Well · Every Boundary Holds                                                                              126         SECURITY LENS
```
    Who can change it. The class of a value is an architecture decision, and the bound
    of a stale read is a term the value's owner sets; neither should change with a cache
    setting edited by whoever runs the cache. Classes do not change who may read a
    value. How fast it is fixed. Reconciliation detects the specific discrepancies it
    checks. A perfectly reconciled stale value can still be the wrong class for a decision;
    contract review and use-case tests must catch that mismatch. Detection schedules
    for data discrepancies differ: for correct now, the bank reconciliation, which found
    April's duplicate payment two days after it was made; for the cycle class, each night
    for intake records and each month for reserves; for the bounded class, every read.
    What AI changes. Agents read at machine speed and do not ask how old a value is;
    the class and the as-of time must travel with the data the agent reads, and a
    proposal must record which it used.
```
Designed to Fail Well · Every Boundary Holds                                                      127     D E C I S I O N CA R D · D C -2 0 2 6 - 6 6
```
July 2026              Accepted            Owner: Chief architect, claims platform    Supersedes: none
                                                 Each kind of claims state is classed as correct now, authoritative as of a
```
1     Decision cycle, or stale within a stated bound, and its readers are told which. No reader treats a cycle-old or cached value as current. 2 Outcome and binding                             Binding constraint: Consistency costs latency and availability; not every constraint value needs it. Payment instruction: correct now; atomic deduplication and durable output; bank replay contract required 3 Boundaries and doors Claim of record, booked reserves: authoritative as of the nightly cycle Portal status, policy copy, reporting: stale within a stated bound Strong consistency everywhere: the core's batch design cannot give it 4 Options rejected Leave it implicit: readers assume current Quality. Each value carries its class and its as-of time. 5 Quality · Security · Visibility ·               Security. Classes do not change who may read. Cost                                              Visibility. Reconciliation results per class. Cost. Labeling and reconciliation work. 6 How it fails, and how we                        A new reader uses a stale class for a decision that needs current data. would see it                                      Evidence: Each door's contract names the class it serves. 7 Run                                             Architecture owns the classes; data owners own each value. 8 Reversal cost                                   Low. 9 Assumptions and Revisit                         The nightly cycle completes each night. when                                              Revisit when: the core plan changes where a value is mastered. 10 Change guide                                   1. A new door names the state class it serves before it goes live.
Monday rule: list the values your system serves, put each in one of three classes (correct now, authoritative as of a cycle, stale within a stated bound), and make every read that is not correct now show its as-of time.
Designed to Fail Well · Every Boundary Holds                                                                                      128 CHAPTER THIRTEEN
Mapping It: Azure, AWS, Google Cloud, Kubernetes wait and retry                admit and shed   promise     contain and recover the caller                   the door      the state        the estate
```
W H E R E A D O O R FA I L S
```
AWS's documentation for App Mesh carried the notice: "On September 30, 2026, AWS will discontinue support for AWS App Mesh. After September 30, 2026, you will no longer be able to access the AWS App Mesh console or AWS App Mesh resources." It pointed its users to a migration guide for Amazon ECS Service Connect. That date has now passed. A team that had written "App Mesh holds our timeouts and retries" into its design has, since then, a design that names a product whose console and resources it can no longer reach. A team that had written "the mesh layer holds a per-route timeout shorter than the caller's deadline, and retries at most once" had a requirement it could carry to the next product. This chapter changes one decision: a platform is chosen by asking it questions about failure, and the answers are recorded with the date they were read.
Questions before products The first twelve chapters described four choices made at every call (wait, retry, admit, promise) and recovery as a failure mode of its own. None of them depends on a provider. What does depend on a provider is the behavior a team gets when it configures nothing, the knobs it is offered, and what each knob leaves unprotected. Those are the cells of the map.
Each row of the map is a question. The semantics cell carries three things: the usual default, the knob that changes it, and what the knob does not protect against. The four platform cells then name what each owner's documentation said on 20 November 2026. The Kubernetes column is the portable one: it names Kubernetes and the open interfaces and projects that run on any of the three clouds or on the insurer's own machines. Where a platform documents nothing for a question, the cell says so. A blank is information: it tells the team that the capability must be built or bought, not assumed.
The full map, twelve rows, is in Appendix D. Figure 13.1 shows the six rows that most often decide how an estate fails. This map concentrates cloud settings and defaults in one dated reference; product names also appear where a historical case requires them.
Designed to Fail Well · Every Boundary Holds                                                      129     F I G U R E 1 3.1 Six questions that decide how a cloud estate fails, as of November 2026 As of November 2026. Product names change: check each vendor's documentation. No prices.
```
  Capability              Semantics to compare           Azure              AWS                Google Cloud        Kubernetes
                                                                                                                   (portable)
  What do                 Default: a few retries with    Azure SDK          AWS SDKs: a        Cloud Storage       gRPC: no
  SDKs do if              exponential backoff, long or   (.NET              2026 retry         client libraries:   deadline by
  you configure           no timeouts. Knob: per-        Azure.Core): 3     behavior, opt-     retryable           default; retry
  nothing?                client retry and timeout       retries,           in by an           requests            enabled but no
                          settings. Does not protect     exponential,       environment        retried with        default retry
                          against: retries stacked at    0.8 s base         setting:           backoff from 1      policy
                          every layer.                   delay, 100 s       standard mode,     s, doubling;
                                                         network            3 attempts (4      total time
                                                         timeout;           for                differs by
                                                         Python azure-      DynamoDB);         language
                                                         core: 10 retries   without it, pre-   (Python 120 s,
                                                         in total           2026 behavior      Go no limit)
  What do load            Default: shallow checks;       Front Door: all    Application        Internal            Readiness
  balancers do            many fail open when every      origins            Load Balancer:     passthrough         probe removes
  when health             target is unhealthy. Knob:     unhealthy,         fails open,        Network Load        a Pod from
  checks fail?            check depth, thresholds,       round robin        routing to all     Balancer: all       Service
                          retries. Does not protect      across all; Load   targets when       unhealthy, all      endpoints;
                          against: a deep check that     Balancer           all are            backends            liveness
                          fails every target at once.    (Standard): no     unhealthy          eligible; global    restarts it;
                                                         new flows,                            external            Envoy panic
                                                         established                           Application         threshold 50%
                                                         TCP flows                             Load Balancer:
                                                         continue;                             503 when all
                                                         Application                           unhealthy;
                                                         Gateway v2: all                       bodyless
                                                         backends                              requests
                                                         unhealthy                             retried once on
                                                         returns HTTP                          502, 503, 504
                                                         502
  How does a              Default: 429 when a quota      Azure              Amazon API         API quotas:         API Priority and
  service                 or rate is exceeded. Knob:     Resource           Gateway: token     429                 Fairness:
  refuse work?            rates, quotas, concurrency     Manager and        bucket             (ResourceExha       Kubernetes API
       
```
```
                   limits. Does not protect       API                throttling, 429;   usted over          server only,
                          against: callers that ignore   Management         default account    gRPC); Cloud        429 for excess
                          Retry-After.                   rate limits: 429   quota per          Run: per-           requests;
                                                         with Retry-        Region             instance            application
                                                         After                                 concurrency         admission is
                                                                                               limit, default by   separate
                                                                                               deploy method
  How far does Default: the provider's class             Zonal, zone-       Zonal, regional    Zonal, regional,    topology.kuber
  a service's    for each service. Knob:                 redundant, and     and global         multi-regional      netes.io/zone
  failure reach? where you deploy. Does not              nonregional        services (AWS      and global          label; Pod
                 protect against: a global               (global or         Fault Isolation    resources           topology
                 service whose control plane             geographic)        Boundaries)                            spread
                 sits in one region.                     services                                                  constraints
```
Designed to Fail Well · Every Boundary Holds                                                                                              130       Capability              Semantics to compare            Azure              AWS                Google Cloud      Kubernetes (portable) What does               Defaults vary by database       Cosmos DB:         DynamoDB:          Spanner:          etcd: the database            and operation. Knob:            Session by         eventually         strong reads      linearizable by promise by              permitted account/request       default, of five   consistent         and external      default; default, and            settings. Does not establish:   levels; Strong     reads by           consistency;      serializable at what cost?           atomic payment effects or a     write latency      default;           stale reads       reads optional freshness bound without         equal to two       ConsistentRea      optional application controls.           round trips        d option; global between the        tables with farthest           multi-Region regions plus 10    strong ms (p99)           consistency, at higher latency Can you                 Default: no automatic stop.     Chaos Studio:      AWS Fault          Fault Injection   LitmusChaos inject faults           Knob: a metric that ends the    a run ends at      Injection          Testing           probes can with stop               experiment. Does not            its duration or    Service: stop      (Preview):        stop a fault on conditions?             protect against: harm done      on cancel; stop    condition on a     manual stop       failure; Chaos before the stop fires.          conditions are     CloudWatch         and revert, no    Mesh pause agreed by          alarm              alarm-driven      recovers the people                                stop found;       fault (both Cloud Service     CNCF Mesh delays       incubating) and aborts
```
The core rows of the full map in Appendix D: the default first, then what each platform
documented on the date checked.
Source: provider documentation (Microsoft Learn, AWS documentation, Google Cloud documentation,
kubernetes.io, chaos-mesh.org, litmuschaos.io, istio.io, envoyproxy.io, grpc.io, etcd.io, cncf.io), checked 20
November 2026; listed in Appendix E.
```
What you get if you configure nothing On the May afternoon the insurer's twelve attempts per click came from settings at two hops, set by two teams that never compared them. In a cloud estate, the same stacking happens without anyone choosing: most cloud software development kits (SDKs) ship a default retry policy, and a request that crosses three SDK clients can be tried many times before any person decides anything.
```
  Azure. The Azure SDK for .NET, in its core library's source, sets three retries,
  exponential backoff from a 0.8 second delay up to one minute, and a 100 second network
  timeout. Microsoft's documentation adds that a service's Retry-After header overrides the
  computed delay. The Python core library's README gives a default of 10 retries in total.
  AWS. The AWS SDKs and Tools Reference Guide now describes a 2026 retry behavior
  that a client gets only by setting AWS_NEW_RETRIES_2026=true in its environment;
  without it, the guide says, the SDK uses its pre-2026 behavior, with different backoff
  timing, quota costs and service defaults. Under the new behavior, standard mode is the
  default and gives three attempts, one initial request and up to two retries, and four for
  DynamoDB clients.
```
Designed to Fail Well · Every Boundary Holds                                                                                            131       Google Cloud. The Cloud Storage retry strategy page gives defaults per language: backoff starting at one second and doubling, and a total retry time of 120 seconds in Python, 50 seconds in Java and no limit in Go. Which operations are retried by default also differs by language. Kubernetes column (portable). gRPC's own guide says: "By default, gRPC does not set a deadline which means it is possible for a client to end up waiting for a response effectively forever." Retry is enabled, but there is no default retry policy.
The lesson for the insurer is the one from chapter 3, now with names on it. Pick one layer to retry, set its count and its budget on purpose, and set the others to zero. Three mechanisms in the map come close to a retry budget. The AWS SDKs' retry quota, in the guide's words, "depletes" when failures are widespread, and the SDK then "returns errors directly". Envoy's retry budget is an optional setting; when it is set, it defaults to 20 percent of active requests with a minimum of three concurrent retries. gRPC's retry throttling keeps a token count per server and pauses retries when the count falls below half its maximum. All three are scoped narrowly: the AWS guide notes the quota is typically per client instance and "not shared across processes or hosts", and none of them sees the retries of the layers above it.
Health checks, fail open, and who refuses work A load balancer's health check decides which callees receive traffic. When every target fails its check, the products answer differently, and the difference matters on an afternoon like May's.
The AWS Elastic Load Balancing guide says that if a target group contains only unhealthy targets, "the load balancer fails open" and routes to all of them. Azure Front Door documents the same choice: when every origin in a group fails its probe, it routes "in a round robin distribution across all of them". Google Cloud's internal passthrough Network Load Balancer makes all backends eligible when all are unhealthy, unless a failover policy drops that traffic; its global external Application Load Balancer instead returns HTTP 503 when every backend is unhealthy. Envoy enters panic mode below a 50 percent healthy threshold and balances across all hosts. Azure Load Balancer (Standard) takes the other side: when all probes fail, no new flows are sent, although established TCP flows continue. Fail open is the right default when the health check is the thing that broke; it is the wrong one when every callee really is full, because it sends the whole load to callees that cannot take it. A deep health check, one that calls a dependency, makes the second case more likely: a slow shared dependency fails every target at once.
Refusing work is the other half. The common signal is HTTP 429 with a Retry-After header. Azure Resource Manager and API Management's rate-limit policies send both. Kubernetes API Priority and Fairness rejects excess Kubernetes API-server requests with 429; it does
Designed to Fail Well · Every Boundary Holds                                                        132 not control application traffic into Pods. Google Cloud returns 429 when a quota is exceeded over HTTP, although Compute Engine typically returns 403, and a ResourceExhausted error over gRPC. Amazon API Gateway throttles with a token bucket and returns 429; its documentation sets default account quotas per Region and does not describe a Retry-After header. Admission inside a service is a separate knob: Cloud Run, for example, sets a maximum number of concurrent requests per instance, 80 by default when deployed from the console, and 80 times the number of vCPUs for a new service deployed with the command-line tool. Chapter 4's rule stands on every platform: the admission limit is set from what the callee can finish inside the caller's deadline, not from what the platform will accept.
Blast radius, state and the honest blanks Scope. Each provider classifies its services by how far a failure reaches. AWS's Fault Isolation Boundaries whitepaper sorts them into zonal, regional and global services, and describes a global service as one whose "control plane is hosted in a single AWS Region, while their data plane is globally distributed". Microsoft classifies resources as zonal, zone- redundant, or nonregional (global or geographic). Google Cloud describes zonal, regional, multi-regional and global resources. On Kubernetes, the zone is a node label (topology.kubernetes.io/zone) that topology spread constraints use. The question for the insurer is not which class is best but which class each of its important business services sits in, and whether its failover needs a control plane that may be down. Google Cloud's disaster recovery guide advises that business-critical operations "only have dependencies on data plane components"; AWS's Application Recovery Controller keeps its routing control data plane in five Regions and advises using that data plane, not the console, to fail over.
State. Every database in the map offers a default weaker than its strongest promise, or a strongest promise with a stated cost. Azure Cosmos DB offers five levels and applies Session by default; Microsoft states that under Strong the write latency is equal to two round trips between the two farthest regions plus 10 milliseconds at the 99th percentile, and that accounts with multiple write regions cannot use it. DynamoDB reads are eventually consistent by default, with strongly consistent reads on request; its global tables have offered multi-Region strong consistency since June 2025, with higher write and strong-read latency. Spanner's reads are strong by default, and it describes its transactions as externally consistent; stale reads are an option. etcd is linearizable by default, with serializable reads as an option. The three state classes are application contracts, not switches on this map. Correct-now payment effects need suitable transactions or conditional writes and atomic deduplication. Bounded reads need an enforced age check; eventual consistency and a label supply no maximum lag. Provider configuration constrains per-request choices: a Cosmos
Designed to Fail Well · Every Boundary Holds                                                      133 DB Session account cannot request Strong consistency for one read. Spanner read leases can serve strong reads locally in designated non-leader regions, trading higher write latency for lower read latency.
Recovery figures. Where a provider states replication lag, RPO or RTO, the map quotes it with its qualifier. Microsoft gives Azure SQL Database failover groups with a customer- managed failover policy an RTO "typically less than 60 seconds" and an RPO of zero or more depending on unreplicated changes; under the Microsoft-managed policy, failover waits out a grace period that cannot be set below one hour. AWS gives Aurora Global Database a lag "typically under a second", an RPO "typically measured in seconds" and an RTO "in the order of minutes". The word "typically" is part of the figure; the insurer's impact tolerance (chapter 9) must be met by the measured restore, not by the provider's typical case.
The blanks. Three questions have uneven answers: restore proof, automatic experiment stops, and who owns recovery targets. Restore proof: AWS Backup has offered restore testing since November 2023, which runs periodic restores and measures their duration; Microsoft's Azure Backup guidance tells customers to run recovery drills themselves; no built-in restore test was found in Google Cloud's Backup and DR documentation, which offers cloning to support recovery drills. Fault injection with an automatic stop: AWS Fault Injection Service stops an experiment when a CloudWatch alarm fires; Azure Chaos Studio ends a run at its duration or on cancel, and treats stop conditions as signals people agree on in advance; Google Cloud's Fault Injection Testing is in Preview, and no alarm-driven stop was found in its documentation; Cloud Service Mesh injects delays and aborts at the traffic layer. On Kubernetes, LitmusChaos probes can stop a fault when a probe fails, and pausing a Chaos Mesh experiment recovers the injected fault; both are CNCF incubating projects. Kubernetes itself states no RPO, which belongs to whichever database operator runs on it.
Exit cost lives in the semantics, not the product The cost of leaving a platform is rarely the product name. It is the semantics a design came to depend on without writing them down: a fail-open default that hid a deep health check, a per-client retry quota that happened to cap a storm, a database default that happened to be strong enough. When the product changes, those behaviors change with it, and nothing in the design says they were load-bearing.
The defense is the same table read the other way. For each row the insurer depends on, its design records the semantics it relies on in words a second platform can be tested against: "retries at one layer only, budget 10 percent", "fail closed when every status callee is full", "payment deduplication and durable output committed atomically". App Mesh's end of
Designed to Fail Well · Every Boundary Holds                                                      134 support is the example in this chapter's lead; Azure Front Door (classic), which Microsoft retires on 31 March 2027, is the next one on the calendar. Neither breaks a design whose requirements were written as questions.
```
    O U R V I E W, A S O F N O V E M B E R 2 0 2 6
    The map will keep moving. Retry defaults are already being revised, as the opt-in
    2026 behavior in the AWS SDKs shows, and mesh products are consolidating. We
    expect the questions in Appendix D to outlast most of the answers in it, and we
    would re-read every row before relying on it, as a matter of routine, at least once a
    year.


    SECURITY LENS

    Who can change it. Most rows of the map are configuration, and configuration is
    changed by whoever holds the deployment rights: an SDK retry count in application
    code, a fail-open setting in a load balancer, a consistency level per request. The
    design names an owner per row, and changes to a row go through the same review
    as code. How fast it is fixed. A wrong default is found by rehearsal (chapter 10), not
    by reading; a row that has never been tested is a guess with a date on it. Once found,
    it is fixed as fast as the row's named owner can ship a configuration change, which
    is why the design names one. What AI changes. Agents call cloud APIs through the
    same SDKs, so they inherit the same default retries and the same 429 signals; an
    agent's tool should honor Retry-After, set its own library retries to zero, and let its
    calls pass through the one layer that retries.
```
Monday rule: for each important business service, write down which of the twelve questions its design depends on, read the answer on the provider's own page, and record the date beside it.
Designed to Fail Well · Every Boundary Holds                                                      135 CHAPTER FOURTEEN
Where the Principle Failed or Cost Too Much wait and retry                admit and shed   promise     contain and recover the caller                   the door      the state        the estate
```
W H E R E A D O O R FA I L S
```
At 7:30 in the morning, Pacific time, on 7 December 2021, an automated activity to scale one of the services Amazon Web Services hosts in its main network in Northern Virginia set off what AWS's own summary calls "an unexpected behavior from a large number of clients inside the internal network". The clients retried, the retries became the load, and the devices between AWS's internal network and its main network stayed congested until 2:22 PM, about seven hours later. This book has argued for retries with budgets, fallbacks, safety checks and fast recovery. This chapter shows the sourced cases where those same mechanisms made an outage longer, wider or total, and asks of each one the question this book asks of every pattern: what does it do when everything fails at once?
When the retries were the outage: AWS, 7 December 2021 AWS published its summary on 10 December 2021. An automated scaling activity in the main AWS network triggered a surge of connection activity from clients inside the internal network, a separate network that hosts internal services such as monitoring and internal DNS. That surge overwhelmed the networking devices between the two networks. Latency and errors rose on those devices, "resulting in even more connection attempts and retries", which, in AWS's words, "led to persistent congestion and performance issues on the devices connecting the two networks".
Two details matter for a designer. First, the clients had backoff, but AWS reports that "a latent issue prevented these clients from adequately backing off during this event." The retry policy that looked right on paper did not hold under the conditions that needed it. Second, the congestion took away the operators' view: "Importantly, monitoring data was still not visible to our operations team", so they worked from logs. AWS reports that congestion improved markedly by 1:34 PM and that all network devices had fully recovered by 2:22 PM Pacific time; some services recovered later in the afternoon.
Designed to Fail Well · Every Boundary Holds                                                      136 AWS's stated changes were the ones this book recommends, applied after the fact: the scaling activities were disabled until all remediations were deployed, a fix for the backoff issue was scheduled for the following two weeks, and network configuration was added to protect the devices "even in the face of a similar congestion event". The lesson is not that backoff fails. It is that backoff is code, and code that runs only in a storm is code that has not been tested by the storm. The insurer's May afternoon had the same shape at a smaller scale: twelve attempts per click, no cancellation, a region held at its task limit by its own callers.
The same Region's disruption of 19 to 20 October 2025, told in chapter 4, belongs to the same family: once the first fault was repaired, recovery itself became the overload.
When a missing safety check met a fast path: Google Cloud, 12 June 2025 Google Cloud's preliminary report gives 10:49 PDT on 12 June 2025; the status-page incident header gives 10:51. The detailed report published on 13 June describes the mechanism below. On 29 May 2025, a new feature had been added to the service that checks API requests against quota and policy across Google Cloud. On 12 June, a policy change was written to the regional tables that service reads. In the report's words, "This policy data contained unintended blank fields," and "Given the global nature of quota management, this metadata was replicated globally within seconds." The new code path read a blank field, hit a null pointer, and the binaries went into a crash loop in every region.
The report is precise about why the guard did not hold: the change "did not have appropriate error handling nor was it feature flag protected". A feature flag would have let the new path ship turned off and be turned on gradually; the report states that with flag protection "the issue would have been caught in staging". Google's engineers had the cause within 10 minutes and a switch to disable the serving path ready about 25 minutes from the start; the rollout of that switch completed within 40 minutes, and recovery began with the smaller regions.
Recovery then became its own failure mode, as chapter 9 describes. In the larger regions, restarting tasks created what the report calls "a herd effect on the underlying infrastructure", overloading the very store they depended on, because the service "did not have the appropriate randomized exponential backoff implemented to avoid this". The report says full resolution in one of the largest regions took up to about 2 hours 40 minutes because task creation had to be throttled. Among Google's commitments: changes to critical binaries feature flag protected and disabled by default, an audit of all systems that consume globally replicated data, and an audit that systems "employ randomized exponential backoff".
Read precisely, this is two lessons, not one. Replication that is fast and global is a consistency promise kept perfectly: every region saw the bad data within seconds. And a restart without jittered backoff is a retry storm aimed at your own dependency. Neither is a
Designed to Fail Well · Every Boundary Holds                                                      137 reason to slow the replication of user data or to restart late. Both are reasons to stage policy and configuration data the way you stage code, and to give the restart path the same budget as the request path.
When one shared dependency held everything: Roblox, October 2021 Roblox's own account, published on 20 January 2022, describes an outage that started on 28 October 2021 and fully resolved on 31 October: "The outage lasted 73 hours." Every backend service depended on one service-discovery and key-value cluster. A newly enabled streaming feature in that cluster and a pathological performance issue in its embedded storage, under Roblox's particular load, made the cluster unhealthy, and with it everything that discovered services through it. Roblox writes that running all backend services on one such cluster "left us exposed to an outage of this nature".
Two failures of the principle are visible. The monitoring was not independent: Roblox reports a circular dependency between its telemetry systems and the cluster, so the data needed to diagnose the outage was missing for the same reason as the service. And the recovery had to be paced by hand. Roblox tells it in steps. A reset of the cluster from a snapshot "went smoothly" at first, but performance degraded again until the team was "back to where we started". The breakthrough came from disabling the newly enabled streaming feature, and then from keeping the slow leaders from staying elected; the storage cause was found by HashiCorp's engineers only in the days after. Then the team faced a cold start: "With cold caches and a system we were still uncertain about, we did not want a flood of traffic." They let randomly selected players back in roughly 10% increments, checking database load, cache performance and stability at each step. That is admission control applied to recovery, done manually because the system had no built-in way to admit a fraction of its users.
Roblox's stated changes include telemetry that no longer depends on the systems it monitors, an additional, geographically distinct data center, splitting critical services onto dedicated clusters, and a redesign of how its caches are deployed, so the cache system can be brought up quickly from a standing start. The insurer's equivalent is smaller but real: even after the redesign, the status and upload regions read the same IMS data, and the May trigger was a lock on exactly that data (chapter 11).
When protection made the outage total: Facebook, 4 October 2021 Facebook's engineering team posted an update on 4 October 2021 and more detail on 5 October. During routine maintenance, "a command was issued with the intention to assess the availability of global backbone capacity, which unintentionally took down all the
Designed to Fail Well · Every Boundary Holds                                                       138 connections in our backbone network". The system meant to stop such a command did not: "a bug in that audit tool prevented it from properly stopping the command."
Then a rule designed for safety finished the job. Facebook's DNS servers withdraw their routing announcements when they cannot reach the data centers, because losing that reach "is an indication of an unhealthy network connection". With the backbone down, every DNS server did exactly that at once. "The end result was that our DNS servers became unreachable even though they were still operational." The correlated withdrawal made DNS unreachable as well as the backbone. Keeping advertisements would not itself restore the failed backbone. Test correlated withdrawal and preserve independent recovery access; retain advertisements only where useful service can still be provided.
Recovery was slowed by protection too. Engineers went on site, but the facilities "are designed with high levels of physical and system security in mind", so getting access took time. Turning everything back on at once risked "a new round of crashes", with power swings of "tens of megawatts". The post credits "storm" drills, practiced for a long time, for an orderly return, and also notes that Facebook had "never previously run a storm that simulated our global backbone being taken offline". On the security cost, the post weighs "greatly increased day-to-day security vs. a slower recovery from a hopefully rare event like this", and judges the trade worth it. That is a recorded trade-off, not a mistake, and it is the right form for one.
```
    JUAN'S LENS

    Every case in this chapter had resilience machinery, and in every case the machinery
    was tested only in the weather it was designed for. The question I now ask in every
    design review is the last one in this chapter's lead: what does this pattern do when
    everything fails at once? A retry, a health check, a safety withdrawal or a restart that
    is right for one failing node can be wrong for all of them together. If nobody in the
    room can answer, the pattern is not finished.
```
What each pattern costs, and the cases told elsewhere The counterargument from the start of this book deserves its due: resilience machinery causes outages. The cases above support it. They do not support removing the machinery; each provider's own fix added more of it, with limits. The table records those costs.
Designed to Fail Well · Every Boundary Holds                                                       139                                         The pattern, how it hurt, and the limit that would have held Pattern                                           How it made things worse            The limit that holds it
Retries with backoff                              Backoff did not engage under        One retry layer, a retry budget, load (AWS 2021); retries at two     backoff tested under layers multiplied (the insurer,     congestion May 2026)
Fast global replication                           Bad policy data reached every       Stage data like code; readers region in seconds (Google           that reject blank fields Cloud 2025)
Restart and recovery                              Restarting tasks herded onto        Jittered restart, admitted one store (Google Cloud             recovery in steps 2025); cold caches (Roblox 2021)
Shared dependency                                 One cluster and its own             Independent monitoring; fewer monitoring went down                things on one cluster together (Roblox 2021)
Protective withdrawal                             Every DNS server withdrew at        Test correlated withdrawal; once (Facebook 2021)                preserve independent recovery access
Failover                                          After a 43-second partition,        No automatic promotion automated failover sent writes      across regions; a recorded to the other coast, and each        choice of integrity over side then held writes the other     availability lacked (GitHub 2018)
GitHub's incident of 21 October 2018, 24 hours and 11 minutes of degraded service in which the company chose data integrity over a faster recovery, is told in chapter 9. CrowdStrike's channel file update of 19 July 2024, Knight Capital's trading loss of 1 August 2012, GitLab's database outage of 31 January 2017, Cloudflare's global firewall rule outage of 2 July 2019 and TSB's 2018 migration are all covered earlier in this series. Alert storms, where the monitoring itself becomes the noise, are covered later in this series.
The insurer's own case of the principle costing too much is card DC-2007-01 (chapter 3): a bus retry setting that was reasonable in 2007, when nothing above the bus retried, and that contributed a factor of four to the May amplification: four bus attempts for each of the portal's three. The setting did not change; the assumption under it did, and no one was asked to revisit it.
Designed to Fail Well · Every Boundary Holds                                                                                140         O U R V I E W, A S O F N O V E M B E R 2 0 2 6
```
    The next large outages will look like these: a fast, well-meant automation meets a
    condition its authors did not rehearse, and a resilience mechanism amplifies it.
    Agents as callers, which retry and fan out at machine speed, will make the
    amplification larger, not different. The defense will stay unglamorous: budgets on
    every reaction, staged rollout of data as well as code, and rehearsal of the
    everything-at-once case.


    SECURITY LENS
    Who can change it. In each of these cases the trigger was a routine, authorized
    change: a scaling activity, a policy update, a newly enabled feature, a maintenance
    command. Whoever can push data that every region reads holds the same power as
    whoever can deploy code, and needs the same review and staging. How fast it is
    fixed. Facebook's post states the trade plainly: physical and system security slowed
    recovery, and was judged worth it. Write that trade down for your own break-glass
    path before you need it, including who can reach the console when the network that
    grants access is down. What AI changes. An agent that can issue maintenance
    commands or push configuration needs an audit gate that actually blocks, and that
    gate must be tested with commands it should refuse; Facebook's audit tool existed
    and had a bug.
```
Monday rule: for each resilience mechanism on your most important path (retry, failover, health check, restart), write one line on what it does when every instance triggers it at once, and fix the first one with no answer.
Designed to Fail Well · Every Boundary Holds                                                      141 CHAPTER FIFTEEN
The Field Method for Failing Well wait and retry                admit and shed   promise     contain and recover the caller                   the door      the state        the estate
```
W H E R E A D O O R FA I L S
```
After the May afternoon the insurer recorded five decisions about the status path, DC-2026-61 to DC-2026-65, and no one had ever set the values that failed as a pair: the bus's 30-second timeout and three retries dated from 2007, and the portal's 20 seconds and two retries were set separately, for the portal's own reasons. The useful question was not who was wrong. It was what four questions, asked of every crossing, would have caught the arithmetic, and how to prove the answers before the next storm. This chapter writes that review as a method you can run on your own estate: four choices per door class, a first recovery test and a first game day, both still plans at the insurer.
The door review: four questions, asked per door class A door, in this book, is any place where one team's code calls another's: a portal calling the bus, the bus calling a CICS region, a broker's system calling the broker API, an agent calling a tool. The review asks the same four questions at each one, in the same order, because each answer limits the next.
Designed to Fail Well · Every Boundary Holds                                                      142                                                     The four questions of the door review A good answer Choice                                      The question                                       Chapters names
Wait                                        How long will the        One deadline set at       2 caller wait, and does    the edge; each callee the callee know?         gets the time that remains minus a margin, so it gives up before its caller; supported cancellation points; admission permits held until backend completion or confirmed termination
Retry                                       Who tries again, how     One retry layer; at       3 often, and when do       most one retry per they stop?               request, attempt budgets reserve backoff and transport margins, with no retry unless useful execution time remains; backoff with jitter; a retry budget; an idempotency key where the call changes state
Admit                                       How much work will       A concurrency limit; a    4, 5 the callee accept, and   shedding order; a what is refused first?   refusal the caller can read (429 per caller, 503 when a flow is shed, each with Retry-After); an operator switch
Promise                                     When the answer is       The state class; a        5 to 7, 12 late or missing, what    degraded mode with does the caller get?     its staleness bound shown to the user; how the state catches up
Designed to Fail Well · Every Boundary Holds                                                                   143 The order matters. A retry policy cannot be set before the deadline, because the retries must fit inside it. Admission cannot be set before retries, because the limit has to hold the retried load as well as the first attempts. The promise comes last because it is what the user sees once the first three have said no.
Recovery is the fifth question, asked of the whole path rather than of one call: when the trigger clears, does the path drain by itself, or does something hold it at its limit? On the May afternoon the trigger cleared in about ten minutes and the region stayed at its task limit for close to two hours. That answer is the reason the review exists.
```
   F I G U R E 1 5.1
   The door review: four choices per door class, then prove
   recovery and rehearse

               List doors                    Wait                        Retry                         Admit                   Promise
                by class                   deadline                one layer, budget            limit, shed order         state class, bound




                                                                      Cards and                  Recovery test                Game day
                                                                      exceptions                 restore, time it          stop conditions




    Top row: the four choices, set once per door class. Bottom row: record the exceptions, then prove the choices hold.



   The review sets a default for each door class, records each exception on a card, and only then
   tests recovery and runs a game day against the defaults.
   Author's diagram.
```
Defaults per door class, exceptions on a card An estate of any age has more crossings than a review can treat one by one. The insurer's status path alone has four; the whole claims system has dozens, from the 1991 RPC gateway for branch PCs to the triage agents' tools. The method is to group them into classes that share a user and a cost of being wrong, set the four answers once per class, and record each exception on a Decision Card with its reason and its revisit date.
Designed to Fail Well · Every Boundary Holds                                                                                                       144                                           Classes the insurer uses after May (illustrative defaults) Class                                              Example                             Default posture
Interactive inquiry                                Claim status from the portal        Short deadline; one retry layer; shed first; cached answer with its as-of time
Interactive entry                                  Document upload; claim entry        Longer deadline; retry only (in its own region, off the bus)    with an idempotency key; upload shed after inquiry at the bus; never a silent loss
Money                                              Payment instruction                 Correct now; idempotent; no degraded answer; reconciled
Machine caller                                     Brokers' systems, agents'           Told to back off (Retry-After); tools                               a per-caller limit; no retry multiplied inside the estate
The status path's cards are the worked example: DC-2026-61 sets the deadline, DC-2026-62 the retry layer and budget, DC-2026-63 admission and the shedding order, DC-2026-64 the bulkhead and DC-2026-65 the cached fallback with its as-of time (a live read at most 15 minutes old, else a completed nightly snapshot at most 24 hours old). Together they are the interactive inquiry class's defaults, worked out on its first member; other inquiry paths take them as given and need a card only where they differ. DC-2007-01, the 2007 bus setting, stays in the book as Superseded, so the next reviewer can see what was assumed and why it stopped being true.
Two rules keep the defaults honest. First, a default has an owner, a job title, who answers for it when it is wrong. Second, every exception has a revisit trigger written as an event, not a date alone: "when a caller above the bus adds its own retries" is the trigger DC-2007-01 recorded but nobody acted on.
The first recovery test A recovery plan that has not been run is a hypothesis. The first test should be small and real: one important business service recovered in isolated production-like capacity, with a stopwatch. For status, restore configuration and any durable cache snapshot, then rebuild eligible reads from the authoritative core; this is distinct from proving recovery of the core data itself. For the insurer the natural first candidate is claim status, because it has already failed once and its cached fallback promises something specific.
Designed to Fail Well · Every Boundary Holds                                                                                145       Pick the service, not the server. Claim status means the portal page, the bus flow, the status region and the data it reads. Restoring one of them proves little about the others. State the target before the test. The recovery point and recovery time for the service, and the impact tolerance the insurer has stated for it (card DC-2026-67, chapter 9): for claim status, an impact tolerance of 4 hours and a recovery time of 1 hour. Start cold. Empty caches and closed pools are the conditions of a real recovery. Measure the first ten minutes after restart as closely as the outage itself; that is where herds form. Admit in steps. Bring callers back by share, not all at once, and write down the share at which the path held. Record the measured times beside the targets, with the date, and repeat on a calendar the owner signs.
The point of a first test is not a pass. It is a measured number where there was an assumed one, and a list of the steps that needed a person who was not in the room.
The first game day A game day replays a failure on purpose, against the new design, with people watching and the means to stop. The insurer's planned first game day would replay the May afternoon: slow the status region for ten minutes, by injecting delay into status tasks or by holding locks only on synthetic claims created for the test, drive synthetic status inquiries at the May afternoon's rate until the status limit is reached, and watch whether the redesigned path sheds, serves cached status and drains when the slowdown ends. Without that load, a delay on synthetic claims slows only the inquiries about them, the limit never fills, and the test proves only the easy case. The guardrails are in chapter 10, and card DC-2026-68, still Proposed, writes them down: a hypothesis, a blast radius, stop conditions, a named person who can stop it, and a debrief.
Designed to Fail Well · Every Boundary Holds                                                       146                                        The replay's hypothesis and its stop conditions (illustrative) We expect                                                           We stop if
At most two attempts per click, and retries at                      Either measure rises above its limit for a set most one per ten original requests                                  period
The bus sheds status before upload; upload                          Claim entry or document upload starts to fail and claim entry keep working
The portal shows eligible cached status with its                    Any page serves a status past its bound, or as-of time, or explicit unavailability                              omits explicit unavailability when no entry qualifies
The region drains within minutes of the                             The region stays at its task limit after the trigger slowdown ending                                                     ends
Run it first in a test environment that shares the real settings; filling the status limit is that run's job. Then, once the business owner and the outsourcer have agreed it, run it in production with the delay limited to a small share of status requests and verify the actual lock scope before any lock-based test. Synthetic identifiers alone do not isolate IMS locks, which can cover shared structures. If isolation cannot be demonstrated, use delay injection on the selected traffic and exclude production lock injection. A game day that finds nothing has still produced something: a measured afternoon in place of a hoped-for one.
```
    W H AT H A S N ' T C H A N G E D
    The insurer's CICS regions already carry this discipline in their settings, which the
    outsourcer runs and reports on monthly: a maximum task limit per region, and
    classes of transactions with their own task limits that keep one kind of work from
    starving another (chapter 5). The insurer states the limits it needs in the contract; it
    does not see them live. Each is a wait, admit or shed decision made once, by an
    owner, for a whole class of work. The field method carries that discipline across the
    bus, the portal and the cloud, where no single operator sees the whole path.
```
Running it as a habit The insurer's plan is to run it on three triggers: a new crossing, a new caller of an existing one (including an agent), and any incident where a reaction made things worse. Each run updates the class defaults, adds or retires cards, and books the next recovery test. How the signals that tell you when to run it are designed is covered later in this series; this book's part is the four questions and the proof.
Designed to Fail Well · Every Boundary Holds                                                                                  147         SECURITY LENS
```
    Who can change it. Timeouts, retry counts and admission limits are security-relevant
    settings: whoever can raise them can turn a slowdown into an outage. Keep them in
    reviewed configuration with an owner; configuration-as-code is acceptable, but
    ungoverned team-local constants are not. How fast it is fixed. The operator switch
    that sheds a flow must be reachable in minutes by a named role, logged when used,
    and practiced at the first game day once it runs. What AI changes. Agents are
    callers that retry and fan out quickly; review their calls as the machine-caller class,
    with a per-caller limit and a refusal they are built to respect, and count both the
    retries in an agent's client library and the re-plans of its own loop, since either can
    send the same call again.
```
Monday rule: pick your most important interactive call, write its four answers (wait, retry, admit, promise) on one page with an owner, and book a recovery test for the service behind it before the month ends.
Designed to Fail Well · Every Boundary Holds                                                      148 CLOSING EPILOGUE
Epilogue: The Next Binding Constraint Every era in this series did its best against the thing that ran out first. For the insurer's mainframe it was machine time, so work was batched and capped. For the bus in 2007 it was integration effort, so one retry setting served every flow. On the May afternoon, what ran out was the capacity of one CICS region, and it ran out because the system's own reactions kept spending it after the cause had gone.
What this book asked for The argument fits on a page. A distributed system is always partly failing. The outages that hurt most are made worse by the system itself: retries that multiply, work that runs for callers who have left, failovers that split the truth, restarts that arrive as a herd. Failing well means four choices made on purpose at every door, as defaults per class with the exceptions written down: how long to wait, how often to try again, how much to admit, and what to promise about state when the answer is late or missing. Recovery is a failure mode of its own and gets the same care. Rehearsal shows whether the promises hold before a storm does.
None of that is new. The first chapter traced failure as the normal case back through decades of fault-tolerant design; the mainframe's task limits and classes of transactions are admission control in an older vocabulary; the randomized retransmission intervals of Ethernet, described by Metcalfe and Boggs in 1976, are the same caution written into a protocol. What this book adds is the insistence that the four choices be made per door, by an owner, and proven.
What runs out next The constraint is moving again. Machine time is cheap and elastic, and capacity can be rented by the minute. What does not scale on demand is the shared thing underneath: the one IMS database the status flow reads, the one policy store every region trusts, the one cluster every service discovers through, the one network the operators need to reach the console. Most of the cases in chapter 14 ended at a shared dependency that was asked to absorb every reaction at once.
The second thing that does not scale is attention. When everything fails together, the scarce resource is the small number of people who understand the path, the time it takes them to see it, and the minutes before a policyholder calls for the third time. A design that needs a
Designed to Fail Well · Every Boundary Holds                                                          149 person to notice, decide and act within seconds has moved its binding constraint onto that person.
```
    O U R V I E W, A S O F N O V E M B E R 2 0 2 6

    The next binding constraint for failing well is coordination: of callers that react faster
    than people can, and of the few shared dependencies they all lean on. Agents as
    callers make this sharper. An agent that retries a tool call, fans out to five sources or
    re-plans after a refusal is a caller with more energy than any portal, and an estate full
    of them will find missing retry budgets quickly. The designs that hold will be the ones
    whose callers are told, in a form a machine respects, to wait, to back off or to accept
    a stated staleness, and whose shared dependencies admit work by class and refuse
    the rest early and clearly.
```
The insurer, six months on The status path now has a deadline set at the portal, one retry layer with a budget at the bus, a shedding order that drops status before upload, its own CICS region and portal pool, and a cached answer that says how old it is. The insurer has named claim status, claim entry and claim payment as important business services with recovery targets, and its game day plan replays the May afternoon against the new design; the card for it is still Proposed. In August a storm found other doors, on the payment queue and in the nightly batch; those stories are covered earlier in this series, and each door will need its own review.
That is the design now awaiting proof: contain the residual work, state the degraded result, and test whether the path drains when the cause has gone. A persistent backend wait still requires the recovery procedure. The rest of this series takes the next steps: how to see it happen, where it runs, and who is allowed through each door.
Designed to Fail Well · Every Boundary Holds                                                         150 APPENDICES APPENDIX A
The Decision Card and the Worked Cards The Decision Card is the one form behind every chapter of this series: ten fields on one page that record what a design decides, what it protects, how it fails and when to look at it again. The same card is in the free download as a spreadsheet and a printable page.
How to read and fill the card The header says which decision this is, when it was made, its status (Proposed, Accepted, Rejected, Superseded, Reversed or Retired), who owns it by job title, and which earlier card it replaces. A card is never edited into a new decision; a new card supersedes it, and the old one stays, so the reasoning of each era can be read later.
```
  Fields 1 and 2 state the decision in one sentence and the outcome it serves, with the
  binding constraint: the thing that ran out first when it was made.
  Field 3 lists the doors the decision touches and the terms on each. In this book those
  terms are the four choices: the deadline, the retry policy and budget, the admission limit,
  and the promise about state.
  Field 4 records the options rejected and why, so the next reviewer does not reopen them
  without new facts.
  Field 5 covers quality, security, visibility and cost in a line each.
  Field 6 is the heart of this book: how the decision fails, and the evidence that would
  show it. Ask it twice, once for one failing instance and once for every instance failing at
  once.
  Fields 7 and 8 say who runs it and what it costs to reverse.
  Field 9 names the assumptions and the event that should trigger a revisit. Card
  DC-2007-01 shows why: its assumption that no caller above the bus retried stopped
  being true, and nothing asked.
  Field 10 is the change guide: the invariants any later change, by a person or an agent,
  must keep.
```
Fill one or more cards per door class default and one per recorded exception (chapter 15). Keep each field to about two lines; a card that needs more is usually two decisions.
The blank card Designed to Fail Well · Every Boundary Holds                                                        151     D E C I S I O N CA R D · B L A N K
```
Decision id           Date        Status: Proposed | Accepted | Rejected | Superseded | Reversed | Retired
Owner (a job title)              Supersedes
```
1 Decision One sentence. 2 Outcome and binding constraint What it serves; what is running out. 3 Boundaries and doors What crosses where, and the contract on each door. 4 Options rejected And why. 5 Quality · Security · Visibility · Cost One line each. 6 How it fails, and how we would see it The silent failure named; the evidence that shows it. 7 Run Who operates it, how it recovers, the shape of its run cost. 8 Reversal cost What undoing it takes. 9 Assumptions and Revisit when What must stay true, and the trigger to reopen it. 10 Change guide What any changer, person or agent, must not break.
```
The six questions
1. What outcome does it serve?
2. Where are its boundaries?
3. Who can change it?
4. How does it fail, and what would show us?
5. What does it cost to run and to change?
6. What assumption, if it changed, would make it wrong?
```
The worked cards in this book The nine cards below are placed in the chapters that make their decisions; this index lists them in order, with their status as of the end of the book.
Designed to Fail Well · Every Boundary Holds                                                                     152                                                   The worked Decision Cards in this book Id                                          Date                   Status               Decision
DC-2007-01                                  2007                   Superseded           The bus retries a failed call to CICS three times after a 30- second timeout, so a slow region does not fail a portal request.
DC-2026-61                                  May 2026               Accepted             The portal sets a response deadline; each hop passes less remaining time. Outstanding backend work retains its admission permit until completion or confirmed termination.
DC-2026-62                                  May 2026               Accepted             Only the bus retries on the status path: at most one retry per request, with jitter, and retries capped at one per ten original requests; the portal does not retry.
DC-2026-63                                  June 2026              Accepted             The bus admits status requests up to a set concurrency and sheds them first, before document upload; claim entry does not pass the bus.
Designed to Fail Well · Every Boundary Holds                                                                        153    Id                                          Date          Status     Decision
DC-2026-64                                  June 2026     Accepted   Move upload to an additional CICS region, leaving the existing region dedicated to status; give each flow separate portal pools and bus connection allocations. Entry already has its own region.
DC-2026-65                                  June 2026     Accepted   When status is slow or shed, show a dated live-read cache entry at most 15 minutes old, else a completed nightly snapshot at most 24 hours old; otherwise report unavailability.
DC-2026-66                                  July 2026     Accepted   Each kind of claims state is classed as correct now, authoritative as of a cycle, or stale within a stated bound, and its readers are told which.
DC-2026-67                                  August 2026   Accepted   Claim status, entry and payment have impact tolerances, recovery targets and a requirement for measured recovery tests; the first tests remain pending.
Designed to Fail Well · Every Boundary Holds                                                       154    Id                                          Date             Status     Decision
DC-2026-68                                  September 2026   Proposed   Failure experiments run only with a written hypothesis, a stated blast radius, stop conditions and an owner present, starting outside storm months.
Designed to Fail Well · Every Boundary Holds                                                         155 APPENDIX B
Failure-Mode Library The failure modes this book names, with the signal that shows each one, the choice that limits it, and the chapter that treats it. Use it as a checklist in the door review (chapter 15): for each door class, ask which of these it could suffer and whether its card answers it.
Designed to Fail Well · Every Boundary Holds                                           156                                                   The request path: waiting and trying again Failure                                     Signal                     Control                    Ch.
Callee outlives caller                      Work completed after       Wait: one deadline set     2 (work below runs                            the caller has gone        at the edge; each longer than the caller                                                 callee gets the time waits)                                                                 left minus a margin
Orphaned work (no                           Callee busy while          Wait: deadline passed      2 cancellation)                               callers show timeouts;     on; supported pools full of work for     cancellation; permits callers who have gone      retained until backend completion or confirmed termination
Slow tail                                   High percentile            Wait: per-door             2 latency far above the      deadline; hedged median                     request within a budget
Retry amplification                         More than two              Retry: one layer only;     3 across layers                               attempts per user          the others fail fast action, or retries above the budget's share of requests
Synchronized retries                        Load arriving in           Retry: backoff with        3 waves at fixed             jitter intervals
Retries that never                          Retry share rising         Retry: a retry budget      3 stop                                        while success falls        per caller
Duplicate effect from                       Two records or             Retry: idempotency         3 a retried write                             payments for one           key on calls that request                    change state
Hidden default retries                      More attempts at the       Retry: set library         3 in a client library                         callee than the caller's   retries explicitly code makes
Agent retry loop                            One agent task             Retry: per-caller limit;   3 producing many             refusals the agent identical tool calls       respects
Designed to Fail Well · Every Boundary Holds                                                               157                                                Overload and isolation: admitting and degrading Failure                                     Signal                      Control                   Ch.
Queueing collapse                           Wait time rising while      Admit: concurrency        4 throughput stays flat       limit at the door
Metastable failure (the                     Callee at its limit after   Admit: shed by class;     4 load stays after the                        the cause has cleared       an operator switch; trigger ends)                                                           Retry: a budget
Wrong work shed                             Upload failing while        Admit: shedding order     4 inquiries are served        written down
Throttle ignored                            Callers returning           Admit: 429 per caller     4 before the stated wait      and 503 when a flow is shed, each with Retry-After; per-caller limit
Shared pool                                 An unrelated flow fails     Admit: bulkheads per      5 exhaustion                                  when one callee             flow (pools, regions, slows                       classes)
Calls to a dead callee                      Error rate high and         Admit: circuit breaker    5 steady at one door          with a probe
Silent stale answer                         Users acting on data        Promise: staleness        5 older than they think       bound shown with the answer
Cold cache after a                          Callee load spikes as       Admit: warm in steps;     5, 9 fallback or restart                         the cache refills           limit misses
Designed to Fail Well · Every Boundary Holds                                                                158                                                  State: what a store and a flow can promise Failure                                     Signal                  Control                  Ch.
Lost update or write                        Totals that do not      Promise: isolation       6 skew under weak                             reconcile               level chosen per state isolation                                                           class
Blocked commit                              Locks held by in-       Promise: a written       6 (coordinator lost mid-                      doubt participants      procedure to resolve commit)                                                             in-doubt work; a timeout does not release a prepared participant
Stale read from a                           A user does not see     Promise: read-your-      6 replica                                     their own change        writes where the user needs it
Half-done business                          Steps done with no      Promise: saga with       7 action across services                      matching later step     compensation; a pivot step
Broken invariant                            Found at month end,     Promise: invariant,      7, 12 nobody checks                               by a person             check, repair
Copy treated as                             Decisions on a day-     Promise: state class     12 master                                      old copy without        named on every read saying so
Designed to Fail Well · Every Boundary Holds                                                            159                                                     Containment, recovery and rehearsal Failure                                     Signal                  Control                   Ch.
Blast radius too large                      One bad change          Contain: cells, shuffle   8 reaches every           sharding, staged customer                rollout of code and data
Failover that needs                         Recovery waits on a     Contain: static           8 the control plane                           service that is also    stability down
Restart herd                                Load on a               Recover: jittered         9 dependency peaks        restart; admit in steps after the fix
Split brain                                 Two primaries accept    Recover: safe             9 writes                  promotion and fencing of the old primary; asynchronous cross- region promotion needs explicit data- loss controls
Backup never                                No measured restore     Recover: restore test     9 restored                                    time                    against RPO and RTO
Monitoring down with                        Operators working       Recover: telemetry        9, 14 the system                                  from logs               independent of what it watches
Deep health check                           All targets unhealthy   Admit: shallow health     13 fails every target at                       together; the load      checks; fail closed once                                        balancer fails open     when every callee is onto full callees       full
Bad data replicated                         The same fault in       Contain: stage policy     14 everywhere                                  every region within     and configuration seconds                 data like code
Safety mechanism                            Every instance          Contain: test             14 fires everywhere at                         withdraws or stops      correlated withdrawal; once                                        together                preserve independent recovery access; advertise only useful service
Designed to Fail Well · Every Boundary Holds                                                             160    Failure                                     Signal                Control                 Ch.
Rehearsal that harms                        Experiment outlasts   Rehearse: hypothesis,   10 customers                                   its stop condition    blast radius, stop conditions
Designed to Fail Well · Every Boundary Holds                                                       161 APPENDIX C
Glossary Term                                        Meaning in this book
Admission                                   The callee's choice to accept or refuse a request before doing any work, against a limit.
As-of time                                  The time at which a value shown was true, shown with it so the reader knows its age.
Backoff                                     Waiting longer after each failed attempt; with jitter, a random share of that wait.
Blast radius                                The share of users or work a single failure or change can reach.
Brownout                                    Turning off optional features under load so the essential ones keep working.
Bulkhead                                    A partition of resources (a thread pool, a region, a class of transactions) so one flow cannot use up what another needs.
Callee                                      The program that receives a call and does the work.
Caller                                      The program that makes a call and waits for, or gives up on, the answer.
Cancellation                                Telling a callee that the caller no longer wants the answer, so it can stop at supported cancellation points; termination and resource release must be confirmed.
Cell                                        An independent copy of a service for a share of users, so a failure stays inside it.
Chaos budget                                The disruption an owner allows experiments to cause in a period.
Circuit breaker                             A switch in the caller that stops calls to a failing callee, then lets a probe test it.
Compensation                                A later action that undoes the business effect of an earlier step.
Designed to Fail Well · Every Boundary Holds                                                          162    Term                                        Meaning in this book
Control plane, data plane                   The control plane creates and changes resources; the data plane serves requests.
Deadline                                    The time by which the original caller needs an answer. It travels with the request; each callee gets the time that remains minus a margin, so a timeout is one hop's share of it.
Degraded mode                               A planned, smaller service when the full one is unavailable.
Door                                        Any place where one team's code calls another's; its terms are the four choices.
Door class                                  Doors that share a user and a cost of being wrong, given one set of defaults (chapter 15).
Fail closed                                 Sending no new traffic when every target fails its health check.
Fail open                                   Sending traffic to every target when all fail their health checks, as many load balancers do.
Failover                                    Moving work from a failed component to a standby.
Game day                                    A planned exercise that causes a failure, with stop conditions, to test the design and the people.
Gray failure                                A failure some observers see and others do not (Huang and others, HotOS 2017).
Hedged request                              A second copy of a slow request sent to another replica, taking the first answer; it adds load, so it needs a budget.
Idempotency key                             A value sent with a state-changing request so the callee can recognize a repeat.
Impact tolerance                            The most disruption to an important business service a firm can tolerate, set as a time (FCA and PRA, March 2021; chapter 9).
Designed to Fail Well · Every Boundary Holds                                                         163    Term                                        Meaning in this book
Important business service                  The UK regulators' term, used here as an example of an operational-resilience regime, for a service whose disruption could cause intolerable harm to its users or, for an insurer, risk its soundness or policyholder protection; here, claim status, entry and payment.
Invariant                                   A statement about the data that must always hold.
Little's law                                Average work in progress equals average throughput times average time in the system (chapter 4).
Maximum task limit                          The cap on concurrent tasks in a CICS region; work above it waits. IBM's name for it is in chapter 5's table.
Metastable failure                          A failure that the system's own reactions, such as retries, keep going after its trigger ends (Bronson and others, HotOS 2021).
Reconciliation                              Comparing two records of the same facts and repairing the differences.
Region                                      A CICS region is one running instance of CICS with its own task limit; a cloud Region is a provider's geographic area of data centers.
Region-side timeout                         A configured timeout for eligible waits, not a bound on task lifetime. The CICS deadlock timeout cannot purge the IMS database-control wait in this example (chapter 5).
Retry amplification                         Attempts multiplied when several layers retry: four at the bus times three at the portal made twelve per click.
Retry budget                                A cap on retries as a share of original requests in this book (for example, one per ten), so retries cannot become the load.
RPO                                         Recovery point objective: how much recent data a service may lose, stated as a time.
Designed to Fail Well · Every Boundary Holds                                                      164    Term                                        Meaning in this book
RTO                                         Recovery time objective: how long a service may be unavailable before it is restored.
Saga                                        A business action split into local commits. Compensable steps have compensations; a noncompensable pivot requires forward recovery afterward.
Shedding (load shedding)                    Refusing some work on purpose, in a stated order, so the rest can be served.
Split brain                                 Two parts of a system each believing it is the primary and accepting writes.
State class                                 This book's three promises about data: correct now; authoritative as of a defined cycle; stale within a stated bound.
Static stability                            A design that keeps working through a failure without depending on the control plane, or on new changes, while the failure lasts.
Sustaining loop                             The feedback (retries, queued work, restarts) that keeps a metastable failure going.
Tail latency                                The slowest responses, measured at a high percentile.
Timeout                                     How long one caller waits for one callee before giving up.
Two-phase commit                            A coordinator asks every participant to prepare, then tells all to commit or abort; it blocks if the coordinator is lost.
Designed to Fail Well · Every Boundary Holds                                                         165 APPENDIX D
Platform Mapping, as of November 2026 This table maps the book's questions about failure onto three clouds and a Kubernetes column for what is portable. Each row is a question, not a product. The semantics cell gives the usual default, the knob that changes it, and what the knob does not protect against. The platform cells name what each owner's documentation said when it was read on 20 November 2026. Where nothing was documented for a question on that date, the cell says so. In that case the capability has to be built, bought or rehearsed, and cannot be assumed. How to read the table, and where exit cost hides, is in chapter 13.
Product names, defaults and support dates change. AWS ended support for App Mesh on 30 September 2026, and since then its console and resources can no longer be reached. Microsoft retires Azure Front Door (classic) on 31 March 2027. Google Cloud's Fault Injection Testing was in Preview on the date checked. Read each row again on the provider's own page before you rely on it, and record the date you read it. The table gives no prices and does not compare service level agreements.
Designed to Fail Well · Every Boundary Holds                                                 166     F I G U R E D.1 Twelve questions to ask of any platform, answered as of November 2026 As of November 2026. Product names change: check each vendor's documentation. No prices.
```
  Capability              Semantics to compare           Azure              AWS                Google Cloud        Kubernetes
                                                                                                                   (portable)
  What do                 Default: a few retries with    Azure SDK          AWS SDKs: a        Cloud Storage       gRPC: no
  SDKs do if              exponential backoff, long or   (.NET              2026 retry         client libraries:   deadline by
  you configure           no timeouts. Knob: per-        Azure.Core): 3     behavior, opt-     retryable           default; retry
  nothing?                client retry and timeout       retries,           in by an           requests            enabled but no
                          settings. Does not protect     exponential,       environment        retried with        default retry
                          against: retries stacked at    0.8 s base         setting:           backoff from 1      policy
                          every layer.                   delay, 100 s       standard mode,     s, doubling;
                                                         network            3 attempts (4      total time
                                                         timeout;           for                differs by
                                                         Python azure-      DynamoDB);         language
                                                         core: 10 retries   without it, pre-   (Python 120 s,
                                                         in total           2026 behavior      Go no limit)
  What do load            Default: shallow checks;       Front Door: all    Application        Internal            Readiness
  balancers do            many fail open when every      origins            Load Balancer:     passthrough         probe removes
  when health             target is unhealthy. Knob:     unhealthy,         fails open,        Network Load        a Pod from
  checks fail?            check depth, thresholds,       round robin        routing to all     Balancer: all       Service
                          retries. Does not protect      across all; Load   targets when       unhealthy, all      endpoints;
                          against: a deep check that     Balancer           all are            backends            liveness
                          fails every target at once.    (Standard): no     unhealthy          eligible; global    restarts it;
                                                         new flows,                            external            Envoy panic
                                                         established                           Application         threshold 50%
                                                         TCP flows                             Load Balancer:
                                                         continue;                             503 when all
                                                         Application                           unhealthy;
                                                         Gateway v2: all                       bodyless
                                                         backends                              requests
                                                         unhealthy                             retried once on
                                                         returns HTTP                          502, 503, 504
                                                         502
  Who carries             Propagation requires           Istio-based        Amazon ECS         Cloud Service       gRPC deadline
  the deadline            application/protocol support   service mesh       Service            Mesh: request       propagation in
  across calls?           for remaining time and         add-on for AKS     Connect: per-      timeouts per        some
               
```
```
           cancellation. Mesh/proxy       (Istio timeouts)   request timeout    route               languages;
                          route timeouts enforce local                      15 s by default;                       Istio: HTTP
                          waits only; they do not                           AWS App Mesh                           timeout
                          automatically propagate                           support ended                          disabled by
                          budgets into new outbound                         30 September                           default
                          calls.                                            2026
  Where does a Default: per-call retry                   No budget          AWS SDKs,          No managed          Envoy retry
  retry budget counts, rarely a budget.                  found; API         2026 behavior      budget found;       budget
  live?        Knob: a cap on retries as a               Management         (opt-in): per-     per-route           (optional): 20%
               share of traffic. Does not                retry policy and   client retry       retries in Cloud    of active
               protect against: retries in               SDK                quota (token       Service Mesh        requests, at
               another layer or process.                 MaxRetries are     budget) that                           least 3
                                                         per request        runs out when                          concurrent
                                                                            failures are                           retries; gRPC
                                                                            widespread                             retry throttling;
                                                                                                                   Istio retries
                                                                                                                   HTTP twice by
                                                                                                                   default
```
Designed to Fail Well · Every Boundary Holds                                                                                               167       Capability              Semantics to compare            Azure              AWS                Google Cloud        Kubernetes (portable) How does a              Default: 429 when a quota       Azure              Amazon API         API quotas:         API Priority and service                 or rate is exceeded. Knob:      Resource           Gateway: token     429                 Fairness: refuse work?            rates, quotas, concurrency      Manager and        bucket             (ResourceExha       Kubernetes API limits. Does not protect        API                throttling, 429;   usted over          server only, against: callers that ignore    Management         default account    gRPC); Cloud        429 for excess Retry-After.                    rate limits: 429   quota per          Run: per-           requests; with Retry-        Region             instance            application After                                 concurrency         admission is limit, default by   separate deploy method How far does Default: the provider's class              Zonal, zone-       Zonal, regional    Zonal, regional,    topology.kuber a service's    for each service. Knob:                  redundant, and     and global         multi-regional      netes.io/zone failure reach? where you deploy. Does not               nonregional        services (AWS      and global          label; Pod protect against: a global                (global or         Fault Isolation    resources           topology service whose control plane              geographic)        Boundaries)                            spread sits in one region.                      services                                                  constraints Can you fail            Default: failover often needs   Cosmos DB          Amazon             Disaster            (blank: no over without            a control plane call. Knob:     guidance: no       Application        recovery guide:     documented the control             capacity bought in advance,     control plane      Recovery           critical            guarantee plane?                  data plane switches. Does       operations on      Controller:        operations          found) not protect against: capacity   the affected       routing control    depend only on you did not buy in advance.     region during      data plane in      data plane an outage          five Regions       components; Multi Cluster Ingress data plane fail-static What does               Defaults vary by database       Cosmos DB:         DynamoDB:          Spanner:            etcd: the database            and operation. Knob:            Session by         eventually         strong reads        linearizable by promise by              permitted account/request       default, of five   consistent         and external        default; default, and            settings. Does not establish:   levels; Strong     reads by           consistency;        serializable at what cost?           atomic payment effects or a     write latency      default;           stale reads         reads optional freshness bound without         equal to two       ConsistentRea      optional application controls.           round trips        d option; global between the        tables with farthest           multi-Region regions plus 10    strong ms (p99)           consistency, at higher latency What lag,               Default: stated per feature,    Azure SQL          Aurora Global      Spanner dual-       (blank: set by RPO and RTO             often as 'typically'. Knob:     Database           Database: lag      region: zero        your database does the                the replication feature you     failover groups,   typically under    RPO; Cloud          operator, not 
provider                choose. Does not protect        customer-          a second, RPO      SQL cross-          by Kubernetes) state?                  against: your own restore       managed            in seconds,        region replica: steps.                          policy: RTO        RTO in minutes     RPO likely non- typically under                       zero, 60 s, RPO 0 or                        switchover more                                  without data loss Is restore              Default: backup jobs, not       Azure Backup:      AWS Backup         Backup and          Velero: backup measured, or            restore proof. Knob:            no built-in        restore testing:   DR: no built-in     and restore of only backup?            scheduled restore tests.        restore test;      periodic           restore test        cluster Does not protect against: a     Microsoft          restore tests,     found; cloning      resources and backup that cannot be           advises regular    restore            supports            volumes restored in time.               recovery drills    duration           recovery drills measured
Designed to Fail Well · Every Boundary Holds                                                                                               168       Capability              Semantics to compare           Azure             AWS                Google Cloud       Kubernetes (portable) Can you                 Default: no automatic stop.    Chaos Studio:     AWS Fault          Fault Injection    LitmusChaos inject faults           Knob: a metric that ends the   a run ends at     Injection          Testing            probes can with stop               experiment. Does not           its duration or   Service: stop      (Preview):         stop a fault on conditions?             protect against: harm done     on cancel; stop   condition on a     manual stop        failure; Chaos before the stop fires.         conditions are    CloudWatch         and revert, no     Mesh pause agreed by         alarm              alarm-driven       recovers the people                               stop found;        fault (both Cloud Service      CNCF Mesh delays        incubating) and aborts How is traffic          Default: DNS or anycast        Azure Front       Amazon Route       Global external    Multi-Cluster moved                   steering on health. Knob:      Door (global);    53 failover and    Application        Services API between                 routing policy and health      Traffic           latency routing;   Load Balancer      defines regions?                checks. Does not protect       Manager (DNS-     AWS Global         (anycast);         ServiceExport/ against: a health check that   based)            Accelerator        Cloud DNS          ServiceImport; cannot see the fault.                                               failover routing   networking implementation and health- based regional steering are separate choices
```
Each row is a question; the semantics cell gives the usual default, the knob and what it does not
protect against, and the platform cells name what each owner documented on the date checked.
Source: provider documentation (Microsoft Learn, AWS documentation, Google Cloud documentation,
kubernetes.io, chaos-mesh.org, litmuschaos.io, istio.io, envoyproxy.io, grpc.io, etcd.io, cncf.io), checked 20
November 2026; listed in Appendix E.
```
Designed to Fail Well · Every Boundary Holds                                                                                           169 APPENDIX E
Sources Every dated fact in this book was checked against the source listed for its chapter in November 2026. The references include original papers, standards, statutes, official reports, vendor documentation and credited historical accounts. This list holds 212 chapter source entries; works may recur across chapters. The claim-by-claim record behind it is kept with the book and is available on request.
Reader's Brief Bartlett, A NonStop Kernel, https://www.doi.org/10.1145/1067627.806587; copy at https://cs.ucf.edu/courses/cop6614/fall 2005/bartlett-non-stop-os.pdf Gray, Tandem TR 85.7, https://jimgray.azurewebsites.net/papers/TandemTR85.7_WhyDoComputersStop.pdf Jacobson and Karels, LBL, https://ee.lbl.gov/papers/congavoid.pdf Cook, How Complex Systems Fail, https://how.complexsystems.fail/ O'Reilly, https://www.oreilly.com/library/view/site-reliability-engineering/9781491929117/ Google, Site Reliability Engineering, ch. 3 "Embracing Risk", https://sre.google/sre-book/embracing-risk/
The Afternoon the Portal Retried Itself IBM Support, History of CICS Transaction Server, https://www.ibm.com/support/pages/node/658565 IBM Documentation, CICS TS, "Setting the maximum task specification (MXT)", https://www.ibm.com/docs/SSGMCP_5.6. 0/tuning/dfht34u.html; MXT system initialization parameter, https://www.ibm.com/docs/SSJL4D_6.x/reference-system- management/sit/dfha2_mxt.html IBM Redbooks, CICS Transaction Server from Start to Finish, section 1.9.1, https://www.redbooks.ibm.com/redbooks/pdfs/ sg247952.pdf
Chapter 1. Failure Is the Normal Case Gray, Tandem TR 85.7, pp. 2 to 7, https://jimgray.azurewebsites.net/papers/TandemTR85.7_WhyDoComputersStop.pdf Gunawi et al., SoCC 2016, sections 1 and 4, https://www.ece.iastate.edu/~mai/docs/papers/2016_SoCC_COS.pdf; dblp SoCC 2016, https://dblp.uni-trier.de/db/conf/cloud/socc2016.html Cook, https://how.complexsystems.fail/ Sun, java.sun.com/people/jag/Fallacies.html, archived copy https://web.archive.org/web/19991008110904/http://java.su n.com/people/jag/Fallacies.html SE Radio 470, https://se-radio.net/2021/07/episode-470-l-peter-deutsch-on-the-fallacies-of-distributed-computing/ Lamport, publications list, https://lamport.azurewebsites.net/pubs/pubs.html; paper, https://lamport.azurewebsites.net/p ubs/byz.pdf Microsoft Research, https://www.microsoft.com/en-us/research/publication/gray-failure-achilles-heel-cloud-scale-system s/; paper, https://www.microsoft.com/en-us/research/wp-content/uploads/2017/06/paper-1.pdf
Chapter 2. Timeouts and Deadlines RFC 9110, HTTP Semantics, section 15.6.5, https://www.rfc-editor.org/rfc/rfc9110 Marc Brooker, "Timeouts, retries, and backoff with jitter", Amazon Builders' Library, https://aws.amazon.com/builders-libr ary/timeouts-retries-and-backoff-with-jitter/ Google, Site Reliability Engineering (O'Reilly, 2016), chapter 22, "Addressing Cascading Failures", https://sre.google/sre-bo ok/addressing-cascading-failures/ Google Research publication page, https://research.google/pubs/pub40801/
Designed to Fail Well · Every Boundary Holds                                                                                     170       Dean and Barroso, "The Tail at Scale", https://www.barroso.org/publications/TheTailAtScale.pdf OpenAI Python SDK README, section "Timeouts", https://github.com/openai/openai-python IBM, Purging a transaction that is using DBCTL, https://www.ibm.com/docs/en/cics-ts/5.5.0?topic=dbctl-purging-transact ion-that-is-using gRPC, Deadlines, https://grpc.io/docs/guides/deadlines/
Chapter 3. Retries, Backoff and Budgets Metcalfe and Boggs, "Ethernet: Distributed Packet Switching for Local Computer Networks" (reprint), https://www.cs.corne ll.edu/courses/cs414/2004fa/papers/ethernet/ethernet.htm Lawrence Berkeley Laboratory copy, https://ee.lbl.gov/papers/congavoid.pdf Google, Site Reliability Engineering (O'Reilly, 2016), chapter 22, https://sre.google/sre-book/addressing-cascading-failure s/ Marc Brooker, "Timeouts, retries, and backoff with jitter", Amazon Builders' Library (2019), https://aws.amazon.com/build ers-library/timeouts-retries-and-backoff-with-jitter/ AWS Architecture Blog, https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/ Marc Brooker's blog, https://www.brooker.co.za/blog/2015/03/21/backoff.html Google, Site Reliability Engineering, chapter 21, "Handling Overload", https://sre.google/sre-book/handling-overload/ RFC 9110, HTTP Semantics, https://www.rfc-editor.org/rfc/rfc9110 AWS SDKs and Tools Reference Guide, "Retry behavior", https://docs.aws.amazon.com/sdkref/latest/guide/feature-retry-b ehavior.html Anthropic API documentation, Errors and Rate limits, https://platform.claude.com/docs/en/api/errors and https://platfor m.claude.com/docs/en/api/rate-limits OpenAI Python SDK README, section "Retries", https://github.com/openai/openai-python Malcolm Featonby, "Making retries safe with idempotent APIs", Amazon Builders' Library, https://aws.amazon.com/builder s-library/making-retries-safe-with-idempotent-APIs/ IETF Datatracker, draft-ietf-httpapi-idempotency-key-header, https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempoten cy-key-header/ Anthropic Engineering, https://www.anthropic.com/engineering/building-effective-agents
Chapter 4. Overload, Admission and Metastability INFORMS record, doi 10.1287/opre.9.3.383, https://doi.org/10.1287/opre.9.3.383 ; RePEc record https://econpapers.repe c.org/RePEc:inm:oropre:v:9:y:1961:i:3:p:383-387 IBM, CICS Transaction Server for z/OS 6.x, "MXT system initialization parameter", https://www.ibm.com/docs/SSJL4D_6. x/reference-system-management/sit/dfha2_mxt.html Google, Site Reliability Engineering, "Addressing Cascading Failures", https://sre.google/sre-book/addressing-cascading-fai lures/ IETF, RFC 6585, "Additional HTTP Status Codes", section 4, https://www.rfc-editor.org/rfc/rfc6585 IETF, RFC 9110, "HTTP Semantics", section 10.2.3, https://www.rfc-editor.org/rfc/rfc9110 Google, Site Reliability Engineering, chapter 21, "Handling Overload", https://sre.google/sre-book/handling-overload/ ACM, doi 10.1145/3458336.3465286; paper PDF, https://sigops.org/s/conferences/hotos/2021/papers/hotos21-s11-bronso n.pdf USENIX, https://www.usenix.org/conference/osdi22/presentation/huang-lexiang ; paper PDF https://www.usenix.org/sys tem/files/osdi22-huang-lexiang.pdf AWS, "Summary of the Amazon DynamoDB Service Disruption and Related Impacts in the US-East Region", https://aws.a mazon.com/message/5467D2/ ; date from AWS Post-Event Summaries, https://aws.amazon.com/premiumsupport/techno logy/pes/ AWS, "Summary of the Amazon DynamoDB Service Disruption in the Northern Virginia (US-EAST-1) Region", https://aws. amazon.com/message/101925/ ACM SIGOPS, HotOS XVIII official program, https://sigops.org/s/conferences/hotos/2021/
Designed to Fail Well · Every Boundary Holds                                                                                    171 Chapter 5. Isolation and Degraded Modes Pragmatic Bookshelf press release, "Release It! - New from the Pragmatic Programmers", LWN, 3 April 2007, https://lwn.ne t/Articles/229064/ Pragmatic Bookshelf, Release It! Second Edition, https://pragprog.com/titles/mnee2/release-it-second-edition/ Martin Fowler, "CircuitBreaker", https://martinfowler.com/bliki/CircuitBreaker.html IEEE, doi 10.1109/HOTOS.1999.798396; paper, https://radlab.cs.berkeley.edu/people/fox/static/pubs/pdf/c18.pdf Lund University Research Portal record, https://lup.lub.lu.se/record/4249333 ; ACM, doi 10.1145/2568225.2568227 Bronson, Aghayev, Charapko, Zhu, "Metastable Failures in Distributed Systems", HotOS '21, sections 2.2 and 3, https://sigo ps.org/s/conferences/hotos/2021/papers/hotos21-s11-bronson.pdf IBM, CICS TS 6.x, "MXT system initialization parameter", https://www.ibm.com/docs/SSJL4D_6.x/reference-system-man agement/sit/dfha2_mxt.html IBM, CICS TS 5.6, "Using transaction classes (MAXACTIVE) to control transactions", https://www.ibm.com/docs/SSGMCP 5.6.0/tuning/dfht34v.html IBM, CICS TS 5.5, "Specifying a transaction class purge threshold (PURGETHRESH)", https://www.ibm.com/docs/SSGMC P_5.5.0/tuning/dfht35z.html ; IBM, "AKCC", https://www.ibm.com/docs/SSGMCP_6.1.0/reference-abend-codes/abend-c odes/AKxx_abend_codes/AKCC.html IBM, CICS TS 5.4, "z/OS Workload Manager: Service classes and report classes", https://www.ibm.com/docs/SSGMCP_5.4. 0/fundamentals/workload/workload_lp_classes.html IBM, CICS TS 5.4, "The SYNCPOINT ROLLBACK command", https://www.ibm.com/docs/en/SSGMCP_5.4.0/application s/developing/connections/dfhp62o.html IBM, CICS TS 6.1, "Parallel Sysplex principles", https://www.ibm.com/docs/SSGMCP_6.1.0/configuring/parallel-sysplex/p arasplex_whatis.html IBM Redbooks, SG24-8241, IBM GDPS Active/Active Overview and Planning, https://redbooks.ibm.com/abstracts/sg248 241.html IBM, CICS TS 5.5, "AKCS" abend code, https://www.ibm.com/docs/SSGMCP_5.5.0/reference/abend-codes/AKxx_abend codes/AKCS.html ; IBM APAR PK92827 (SPURGE and DTIMOUT), https://www.ibm.com/support/pages/apar/PK92827 IBM, Resources that CICS tasks can wait for, https://www.ibm.com/docs/en/cics-ts/6.x?topic=waits-resources-that-cics-tas ks-can-wait
Chapter 6. What a Database Can Promise Haerder and Reuter, "Principles of Transaction-Oriented Database Recovery", https://doi.org/10.1145/289.291 (scan of the original: https://www.cs.utexas.edu/~dsb/cs386d/Readings/Recovery/Principles-of-Recovery.pdf) Database Language SQL, ISO/IEC 9075:1992 review draft, 30 July 1992, section 4.28, https://www.contrib.andrew.cmu.ed u/~shadow/sql/sql1992.txt "A Critique of ANSI SQL Isolation Levels", https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/tr-95 -51.pdf Adya, "Weak Consistency: A Generalized Theory and Optimistic Implementations for Distributed Transactions", https://hdl. handle.net/1721.1/149899 Springer record https://doi.org/10.1007/3-540-08755-9_9; cited as the source of two-phase commit in Gray and Lamport, https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/tr-2003-96.pdf Lampson and Sturgis, "Crash Recovery in a Distributed Data Storage System", https://bwlampson.site/21-CrashRecovery/ WebPage.html "Consensus on Transaction Commit", https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/tr-2003-9 6.pdf IBM CICS Transaction Server documentation, https://www.ibm.com/support/knowledgecenter/SSGMCP_5.5.0/applicatio ns/developing/database/dfhtk84.html ; https://www.ibm.com/docs/SSGMCP_5.6.0/administering/database/dfhtk0k.htm l ; https://www.ibm.com/support/knowledgecenter/SSGMCP_5.4.0/troubleshooting/dfht229.html IBM CICS Transaction Server documentation, https://www.ibm.com/docs/en/SSGMCP_5.4.0/administering/database/dfh t42n.html "The Byzantine Generals Problem", https://lamport.azurewebsites.net/pubs/pubs.html "Impossibility of Distributed Consensus with One Faulty Process", https://groups.csail.mit.edu/tds/papers/Lynch/jacm85.p df "Consensus in the Presence of Partial Synchrony", https://groups.csail.mit.edu/tds/papers/Lynch/jacm88.pdf
Designed to Fail Well · Every Boundary Holds                                                                                  172       "Viewstamped Replication: A New Primary Copy Method to Support Highly-Available Distributed Systems", https://doi.or g/10.1145/62546.62549 Liskov and Cowling, Viewstamped Replication Revisited (2012), https://dspace.mit.edu/handle/1721.1/71763 Lamport, Paxos Made Simple (2001), https://lamport.azurewebsites.net/pubs/paxos-simple.pdf "The Chubby lock service for loosely-coupled distributed systems", https://www.usenix.org/legacy/event/osdi06/tech/full_ papers/burrows/burrows.pdf "Paxos Made Live: An Engineering Perspective", https://static.googleusercontent.com/media/research.google.com/en//arc hive/paxos_made_live.pdf "Spanner: Google's Globally-Distributed Database", https://www.usenix.org/system/files/conference/osdi12/osdi12-final-1 6.pdf "In Search of an Understandable Consensus Algorithm", https://www.usenix.org/conference/atc14/technical-sessions/pres entation/ongaro "Towards Robust Distributed Systems", https://people.eecs.berkeley.edu/~brewer/cs262b-2004/PODC-keynote.pdf "Brewer's Conjecture and the Feasibility of Consistent, Available, Partition-Tolerant Web Services", http://www.comp.nus.e du.sg/~gilbert/pubs/BrewersConjecture-SigAct.pdf "CAP Twelve Years Later: How the 'Rules' Have Changed", https://www.infoq.com/articles/cap-twelve-years-later-how-the- rules-have-changed/ (DOI 10.1109/MC.2012.37) "Problems with CAP, and Yahoo's little known NoSQL system", https://dbmsmusings.blogspot.com/2010/04/problems-wit h-cap-and-yahoos-little.html "Consistency Tradeoffs in Modern Distributed Database System Design", https://cs.umd.edu/~abadi/papers/abadi-pacelc.p df "Linearizability: A Correctness Condition for Concurrent Objects", https://cs.brown.edu/~mph/HerlihyW90/p463-herlihy. pdf "How to Make a Multiprocessor Computer That Correctly Executes Multiprocess Programs", https://lamport.azurewebsites. net/pubs/multi.pdf "Session Guarantees for Weakly Consistent Replicated Data", https://computer.org/csdl/proceedings-article/pdis/1994/00 331722/12OmNzYeAMe "Managing Update Conflicts in Bayou, a Weakly Connected Replicated Storage System", https://doi.org/10.1145/224056.22 4070 "Eventually Consistent", https://queue.acm.org/detail.cfm?id=1466448 ; CACM copy https://cs.brown.edu/courses/csci295 0-u/f09/papers/p40-vogels.pdf Jepsen project, https://jepsen.io/ ; https://aphyr.com/posts/281-call-me-maybe ; https://jepsen.io/consistency/models DOI 10.1007/BF01784241, https://link.springer.com/article/10.1007/BF01784241 (record: https://dblp.org/rec/journals/d c/AhamadNBKH95) https://www.microsoft.com/en-us/research/publication/replicated-data-consistency-explained-through-baseball/ IBM CICS Transaction Server documentation, TRANSACTION attributes, https://www.ibm.com/docs/SSGMCP_5.5.0/refe rence/resources/transaction/dfha4_attributes.html ; Unit of work recovery, https://www.ibm.com/support/knowledgecent er/SSGMCP_5.4.0/troubleshooting/dfht229.html Google Cloud, Spanner read lease, https://docs.cloud.google.com/spanner/docs/read-lease
Chapter 7. Consistency Across Services Bailis et al., "Coordination Avoidance in Database Systems", https://www.vldb.org/pvldb/vol8/p185-bailis.pdf Helland, "Life beyond Distributed Transactions: an Apostate's Opinion", https://www.cidrdb.org/cidr2007/papers/cidr07p 15.pdf Garcia-Molina and Salem, "Sagas", proceedings pages, https://www.cs.cornell.edu/andru/cs711/2002fa/reading/sagas.pdf (DOI 10.1145/38713.38742) Helland and Campbell, "Building on Quicksand", authors' copy https://arxiv.org/pdf/0909.1788; CIDR 2009 program http s://www.cidrdb.org/cidr2009/program.pdf DeCandia et al., "Dynamo: Amazon's Highly Available Key-value Store", https://www.allthingsdistributed.com/files/amazo n-dynamo-sosp2007.pdf Shapiro et al., "Conflict-free Replicated Data Types", https://inria.hal.science/inria-00609399/document Shapiro, Preguiça, Baquero and Zawirski, "Conflict-free Replicated Data Types", SSS 2011, https://www.cs.tufts.edu/~nr/cs 257/archive/marc-shapiro/CRDTs_SSS-2011.pdf Malcolm Featonby, Making retries safe with idempotent APIs, https://aws.amazon.com/builders-library/making-retries-saf e-with-idempotent-APIs/
Designed to Fail Well · Every Boundary Holds                                                                                  173       Microsoft, Saga distributed transactions pattern, https://learn.microsoft.com/en-us/azure/architecture/patterns/saga
Chapter 8. Blast Radius: Cells, Zones and Regions James Hamilton, USENIX LISA '07, https://www.usenix.org/legacy/event/lisa07/tech/full_papers/hamilton/hamilton_ht ml/index.html AWS Well-Architected, Reducing the Scope of Impact with Cell-Based Architecture, https://docs.aws.amazon.com/wellarchi tected/latest/reducing-scope-of-impact-with-cell-based-architecture/reducing-scope-of-impact-with-cell-based-architectur e.html USENIX NSDI 2020, https://www.usenix.org/conference/nsdi20/presentation/brooker Amazon Builders' Library, Workload isolation using shuffle-sharding, https://aws.amazon.com/builders-library/workload-i solation-using-shuffle-sharding/ Amazon Builders' Library, Static stability using Availability Zones, https://aws.amazon.com/builders-library/static-stability -using-availability-zones/ (now redirects to https://builder.aws.com/content/3K9SiqiJ369TGkkGzqPM95BuYWI/static-sta bility-using-availability-zones); authorship also in https://lumigo.io/blog/amazon-builders-library-in-focus-5-static-stabilit y-using-availability-zones/
Chapter 9. Recovery Is a Failure Mode GitHub, October 21 post-incident analysis, https://github.blog/news-insights/company-news/oct21-post-incident-analysis/ Summary of the Amazon S3 Service Disruption in the Northern Virginia (US-EAST-1) Region, https://aws.amazon.com/mes sage/41926/ Amazon Builders' Library, Caching challenges and strategies, https://aws.amazon.com/builders-library/caching-challenges- and-strategies/ NIST CSRC Glossary, https://csrc.nist.gov/glossary/term/recovery_point_objective , https://csrc.nist.gov/glossary/term/r ecovery_time_objective and https://csrc.nist.gov/glossary/term/maximum_tolerable_downtime Google, Site Reliability Engineering, Data Integrity, https://sre.google/sre-book/data-integrity/ EUR-Lex, Regulation (EU) 2022/2554, https://eur-lex.europa.eu/eli/reg/2022/2554/oj FCA, PS21/3, https://www.fca.org.uk/publications/policy-statements/ps21-3-building-operational-resilience FCA, PS21/3 Building operational resilience (PDF), https://www.fca.org.uk/publication/policy/ps21-3-operational-resilienc e.pdf Bank of England, PS6/21, https://www.bankofengland.co.uk/-/media/boe/files/prudential-regulation/policy-statement/20 21/march/ps621.pdf Bank of England, SS1/21, https://www.bankofengland.co.uk/-/media/boe/files/prudential-regulation/supervisory-stateme nt/2021/ss121-march-22 Google, Site Reliability Engineering, Managing Incidents, https://sre.google/sre-book/managing-incidents/ USENIX HotOS IX, https://www.usenix.org/conference/hotos-ix/crash-only-software Crash-Only Software (HTML), http://www.usenix.org/events/hotos03/tech/full_papers/candea/candea_html/index.html AWS, "Summary of the Amazon DynamoDB Service Disruption in the Northern Virginia (US-EAST-1) Region", https://aws. amazon.com/message/101925/ Bank of England, SS1/21, https://www.bankofengland.co.uk/prudential-regulation/publication/2021/march/operational-re silience-impact-tolerances-for-important-business-services-ss
Chapter 10. Rehearsing Failure Yury Izrailevsky and Ariel Tseitlin, "The Netflix Simian Army", Netflix Tech Blog, 19 July 2011, https://netflixtechblog.com/t he-netflix-simian-army-16e57fbab116 (original address https://techblog.netflix.com/2011/07/netflix-simian-army.html) Cory Bennett and Ariel Tseitlin, "Chaos Monkey released into the wild", Netflix Tech Blog, 30 July 2012, http://techblog.netf lix.com/2012/07/chaos-monkey-released-into-wild.html (archived copy of 2 August 2012: http://web.archive.org/web/201 20802011848/http://techblog.netflix.com:80/2012/07/chaos-monkey-released-into-wild.html) "Resilience Engineering: Learning to Embrace Failure" (discussion with Jesse Robbins, Kripa Krishnan, John Allspaw and Tom Limoncelli), ACM Queue, 12 September 2012, https://queue.acm.org/detail.cfm?id=2371297 Kripa Krishnan, "Weathering the Unexpected", ACM Queue, 16 September 2012, https://queue.acm.org/detail.cfm?id=2371 516 Principles of Chaos Engineering, https://principlesofchaos.org/
Designed to Fail Well · Every Boundary Holds                                                                                      174       IEEE Software, DOI 10.1109/MS.2016.60, https://doi.org/10.1109/MS.2016.60 (author copy https://arxiv.org/abs/1702.05 843) Ding Yuan et al., "Simple Testing Can Prevent Most Critical Failures", OSDI 2014 (6 to 8 October 2014, Broomfield, CO), pp. 249 to 265, https://www.usenix.org/conference/osdi14/technical-sessions/presentation/yuan Regulation (EU) 2022/2554, EUR-Lex, https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32022R2554
Chapter 11. The Status Path, Redesigned RFC 6585, "Additional HTTP Status Codes", https://www.rfc-editor.org/rfc/rfc6585 RFC 9110, "HTTP Semantics", https://www.rfc-editor.org/rfc/rfc9110 RFC 9110, "HTTP Semantics", https://www.rfc-editor.org/rfc/rfc9110#section-15.6.4
Chapter 12. Consistency in the Claims System Microsoft Research accepted copy, https://www.microsoft.com/en-us/research/wp-content/uploads/2013/12/Consistency AndBaseballCACMAccepted.pdf ; Microsoft Research publication page, https://www.microsoft.com/en-us/research/publica tion/replicated-data-consistency-explained-through-baseball/ ; CACM, https://cacm.acm.org/magazines/2013/12/169945- replicated-data-consistency-explained-through-baseball/fulltext Microsoft Research publication page, https://www.microsoft.com/en-us/research/publication/replicated-data-consistency- explained-through-baseball/ ; report, https://www.microsoft.com/en-us/research/wp-content/uploads/2011/10/Consisten cyAndBaseballReport.pdf
Chapter 13. Mapping It: Azure, AWS, Google Cloud, Kubernetes AWS docs, What is AWS App Mesh?, https://docs.aws.amazon.com/app-mesh/latest/userguide/what-is-app-mesh.html Azure SDK for .NET source, RetryOptions.cs, https://github.com/Azure/azure-sdk-for-net/blob/main/sdk/core/Azure.Cor e/src/RetryOptions.cs ; Microsoft Learn, https://learn.microsoft.com/en-us/dotnet/api/azure.core.retryoptions Azure SDK for Python, azure-core README, https://github.com/Azure/azure-sdk-for-python/blob/main/sdk/core/azure-c ore/README.md AWS SDKs and Tools Reference Guide, Retry behavior, https://docs.aws.amazon.com/sdkref/latest/guide/feature-retry-be havior.html Google Cloud docs, Retry strategy, https://docs.cloud.google.com/storage/docs/retry-strategy gRPC, Retry, https://grpc.io/docs/guides/retry/ gRPC, Deadlines, https://grpc.io/docs/guides/deadlines/ ; Retry, https://grpc.io/docs/guides/retry/ Envoy docs, circuit_breaker.proto, https://www.envoyproxy.io/docs/envoy/latest/api-v3/config/cluster/v3/circuit_breake r.proto ; Panic threshold, https://www.envoyproxy.io/docs/envoy/latest/intro/arch_overview/upstream/load_balancing/p anic_threshold AWS docs, Health checks for Application Load Balancer target groups, https://docs.aws.amazon.com/elasticloadbalancing/l atest/application/target-group-health-checks.html Microsoft Learn, Front Door health probes, https://learn.microsoft.com/en-us/azure/frontdoor/health-probes Microsoft Learn, Health probe overview, https://learn.microsoft.com/en-us/azure/load-balancer/load-balancer-custom-pro be-overview Microsoft Learn, Troubleshoot 502 errors in Application Gateway, https://learn.microsoft.com/en-us/troubleshoot/azure/a pplication-gateway/application-gateway-troubleshooting-502 Google Cloud docs, https://docs.cloud.google.com/load-balancing/docs/internal/int-netlb-traffic-distribution ; https://doc s.cloud.google.com/load-balancing/docs/health-check-concepts ; https://docs.cloud.google.com/load-balancing/docs/http s/request-distribution Kubernetes docs, Liveness, readiness and startup probes, https://kubernetes.io/docs/concepts/configuration/liveness-readi ness-startup-probes/ Microsoft Learn, https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/request-limits-and-throt tling ; https://learn.microsoft.com/en-us/azure/api-management/rate-limit-by-key-policy Kubernetes docs, API Priority and Fairness, https://kubernetes.io/docs/concepts/cluster-administration/flow-control/ Google Cloud docs, Troubleshoot quota errors, https://docs.cloud.google.com/docs/quotas/troubleshoot AWS docs, Throttle requests, https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-request-throttli ng.html
Designed to Fail Well · Every Boundary Holds                                                                                   175       Google Cloud docs, About concurrency, https://docs.cloud.google.com/run/docs/about-concurrency AWS whitepaper, AWS Fault Isolation Boundaries, https://docs.aws.amazon.com/whitepapers/latest/aws-fault-isolation-b oundaries/global-services.html Microsoft Learn, https://learn.microsoft.com/en-us/azure/reliability/availability-zones-overview ; https://learn.microsoft.c om/en-us/azure/reliability/regions-nonregional-services Google Cloud docs, Geography and regions, https://docs.cloud.google.com/docs/geography-and-regions Kubernetes docs, https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/ ; https://kuberne tes.io/docs/reference/labels-annotations-taints/ Google Cloud, Disaster recovery planning guide, https://docs.cloud.google.com/architecture/disaster-recovery AWS docs, https://docs.aws.amazon.com/r53recovery/latest/dg/routing-control.html ; https://docs.aws.amazon.com/r53r ecovery/latest/dg/route53-arc-best-practices.regional.html Microsoft Learn, Consistency levels, https://learn.microsoft.com/en-us/azure/cosmos-db/consistency-levels AWS docs, Read consistency, https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.ReadC onsistency.html ; What's New, https://aws.amazon.com/about-aws/whats-new/2025/06/amazon-dynamo-db-global-tables -multi-region-strong-consistency-generally-available/ Google Cloud docs, Reads, https://docs.cloud.google.com/spanner/docs/reads ; TrueTime and external consistency, http s://docs.cloud.google.com/spanner/docs/true-time-external-consistency etcd, API guarantees, https://etcd.io/docs/v3.6/learning/api_guarantees/ Microsoft Learn, Business continuity overview, https://learn.microsoft.com/en-us/azure/azure-sql/database/business-cont inuity-high-availability-disaster-recover-hadr-overview ; Failover groups overview, https://learn.microsoft.com/en-us/azur e/azure-sql/database/failover-group-sql-db AWS docs, https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-global-database.html ; https://doc s.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-global-database-disaster-recovery.html AWS What's New, https://aws.amazon.com/about-aws/whats-new/2023/11/aws-backup-restore-testing/ Microsoft Learn, https://learn.microsoft.com/en-us/azure/backup/azure-backup-3-2-1-1-0-strategy Google Cloud docs, https://docs.cloud.google.com/backup-disaster-recovery/docs/concepts/backup-dr AWS docs, Stop conditions, https://docs.aws.amazon.com/fis/latest/userguide/stop-conditions.html Microsoft Learn, https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-overview ; https://learn.microsoft.co m/en-us/azure/chaos-studio/chaos-studio-fault-support-matrix Google Cloud docs, https://docs.cloud.google.com/fault-injection-testing/overview ; https://docs.cloud.google.com/service- mesh/docs/service-routing/advanced-traffic-management LitmusChaos, Probes, https://docs.litmuschaos.io/docs/concepts/probes ; https://chaos-mesh.org/docs/run-a-chaos-exper iment/ ; https://www.cncf.io/projects/litmus/ ; https://www.cncf.io/projects/chaosmesh/ Microsoft Learn, Azure Front Door, https://learn.microsoft.com/en-us/azure/frontdoor/front-door-overview Google Cloud, Spanner read lease, https://docs.cloud.google.com/spanner/docs/read-lease
Chapter 14. Where the Principle Failed or Cost Too Much AWS, "Summary of the AWS Service Event in the Northern Virginia (US-EAST-1) Region", https://aws.amazon.com/messag e/12721/ AWS, "Summary of the Amazon DynamoDB Service Disruption in the Northern Virginia (US-EAST-1) Region", https://aws. amazon.com/message/101925/ Google Cloud Service Health, incident report ow5i3PPK96RduMcb1SsW, https://status.cloud.google.com/incidents/ow5i3P PK96RduMcb1SsW Roblox, "Roblox Return to Service 10/28-10/31 2021", https://about.roblox.com/newsroom/2022/01/roblox-return-to-serv ice-10-28-10-31-2021/ Facebook Engineering, "More details about the October 4 outage", https://engineering.fb.com/2021/10/05/networking-traf fic/outage-details/ ; "Update about the October 4th outage", https://engineering.fb.com/2021/10/04/networking-traffic/ou tage/ GitHub, "October 21 post-incident analysis" (30 October 2018), https://github.blog/news-insights/company-news/oct21-po st-incident-analysis/ CrowdStrike, Falcon content update remediation and guidance hub, https://www.crowdstrike.com/falcon-content-update-r emediation-and-guidance-hub/ ; CrowdStrike, "Channel File 291 Incident Root Cause Analysis", https://www.crowdstrike.c om/wp-content/uploads/2024/08/Channel-File-291-Incident-Root-Cause-Analysis-08.06.2024.pdf SEC press release 2013-222, https://www.sec.gov/news/press-release/2013-222
Designed to Fail Well · Every Boundary Holds                                                                                   176       GitLab, "Postmortem of database outage of January 31", https://about.gitlab.com/blog/postmortem-of-database-outage-of-j anuary-31/ Cloudflare, "Details of the Cloudflare outage on July 2, 2019", https://blog.cloudflare.com/details-of-the-cloudflare-outage- on-july-2-2019 FCA, "TSB fined £48.65m for operational resilience failings", https://www.fca.org.uk/news/press-releases/tsb-fined-48m-o perational-resilience-failings
Chapter 15. The Field Method for Failing Well IBM, Processing Fast Path databases (CI-level and segment-level locking), https://www.ibm.com/docs/en/ims/15.4.0?topic =db-processing-fast-path-databases
Epilogue: The Next Binding Constraint Cornell copy of the paper, https://www.cs.cornell.edu/courses/cs414/2004fa/papers/ethernet/ethernet.htm ; ACM DOI htt ps://doi.org/10.1145/360248.360253
Appendix C. Glossary Bronson, Aghayev, Charapko, Zhu, "Metastable Failures in Distributed Systems", Proceedings of HotOS 2021, https://dl.ac m.org/doi/10.1145/3458336.3465286 FCA, "PS21/3 Building operational resilience", https://www.fca.org.uk/publications/policy-statements/ps21-3-building-ope rational-resilience PRA Rulebook, Insurance, Operational Resilience, Application and definitions, https://www.prarulebook.co.uk/pra-rules/in surance---operational-resilience/1-application-and-definitions/25-04-2024 ; FCA PS21/3, https://www.fca.org.uk/publicati ons/policy-statements/ps21-3-building-operational-resilience Microsoft Research, https://www.microsoft.com/en-us/research/publication/gray-failure-achilles-heel-cloud-scale-system s/
Appendix D. Platform Mapping, as of November 2026 Microsoft Learn, Istio-based service mesh add-on for AKS, https://learn.microsoft.com/en-us/azure/aks/istio-about AWS docs, Service Connect concepts, https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-connect-co ncepts-deploy.html ; What is AWS App Mesh, https://docs.aws.amazon.com/app-mesh/latest/userguide/what-is-app-mes h.html Google Cloud docs, Advanced traffic management, https://docs.cloud.google.com/service-mesh/docs/service-routing/adva nced-traffic-management gRPC, Deadlines, https://grpc.io/docs/guides/deadlines/ ; Istio, Traffic management, https://istio.io/latest/docs/concepts/ traffic-management/ Microsoft Learn, retry policy, https://learn.microsoft.com/en-us/azure/api-management/retry-policy Envoy, circuit_breaker.proto, https://www.envoyproxy.io/docs/envoy/latest/api-v3/config/cluster/v3/circuit_breaker.prot o Microsoft Learn, Reliability in Azure Cosmos DB, https://learn.microsoft.com/en-us/azure/reliability/reliability-cosmos-db AWS docs, Routing control, https://docs.aws.amazon.com/r53recovery/latest/dg/routing-control.html Google Cloud, Disaster recovery planning guide, https://docs.cloud.google.com/architecture/disaster-recovery Google Cloud docs, Instance configurations, https://docs.cloud.google.com/spanner/docs/instance-configurations ; Cloud SQL disaster recovery, https://docs.cloud.google.com/sql/docs/postgres/intro-to-cloud-sql-disaster-recovery Velero, https://velero.io/ Microsoft Learn, https://learn.microsoft.com/en-us/azure/frontdoor/front-door-overview ; https://learn.microsoft.com/en -us/azure/traffic-manager/traffic-manager-overview AWS docs, https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy.html ; https://docs.aws.amazon.c om/global-accelerator/latest/dg/what-is-global-accelerator.html Google Cloud docs, https://docs.cloud.google.com/load-balancing/docs/https ; https://docs.cloud.google.com/dns/docs/ro uting-policies-overview
Designed to Fail Well · Every Boundary Holds                                                                                     177       Kubernetes SIG Multicluster, https://multicluster.sigs.k8s.io/concepts/multicluster-services-api/
Designed to Fail Well · Every Boundary Holds                                                              178 THE SERIES
Every Boundary Holds Every Boundary Holds is a series about software architecture: where each era drew its lines, the contract on every boundary, and how a design runs and proves itself when agents build. This book is about failing well. Each book stands on its own. Also by the author: E V E RY B O U N DA RY H O L D S From Terminal to Agent: Software Architecture, Decade by Decade. Every Boundary Holds, Book 1.
OT H E R S E R I E S From Bit to Pixel                                    From Code to Glass Every Pixel Matters                                  Every Pixel Matters From Silicon to Screen                               From Tally to Token Every Pixel Matters                                  Every Record Counts The Model as Reader                                  From Warehouse to Lakehouse Every Record Counts                                  Every Record Counts What a Value Means                                   Data on Every Desk Every Record Counts                                  Every Record Counts The Contract Decides                                 Governing Rust by Contract GDCD Field Guides                                    GDCD in Code Governing Azure by Contract                          AI Foundry by Contract GDCD on Azure                                        GDCD on Azure From Bronze to Gold The Medallion Series
FIELD GUIDES Ten Engineers, the Output of Thirty                  The Agent Loop Field guide                                          Field guide The Fifth Mind                                       The Mesh Field guide                                          Field guide Every Pixel Matters                                  The Crystal and The Ocean Field guide                                          Field guide The Forge and The Universe                           The Story of Azure Field guide                                          Field guide Who Is the Agent?                                    The Security You Can Watch Field guide                                          Field guide Juan Cardena Enterprise AI & Agentic Systems Architect · blog.jcardena.com
Download the latest edition and the blank Decision Card, the door review and the platform mapping at blog.jcardena.com/en/ebooks/designed-to-fail-well. Every Boundary Holds · Book 6 · Designed to Fail Well.