Source: Queueing Theory - Natarajan Gautam, Texas A&M University
URL: https://gautam.engr.tamu.edu/papers/queues_NG.pdf
OPERATIONS RESEARCH AND MANAGEMENT SCIENCE
```
             HANDBOOK



          Editor : A. Ravi Ravindran



             September 29, 2006
```
Chapter 9
Queueing Theory
N. Gautam
Dept. of Industrial & Systems Engineering
Texas A&M University, College Station
gautam@tamu.edu
9.1    Introduction
What is common between a fast food restaurant, an amusement park, a bank, an airport
security check point, and a post office? Answer: you are certainly bound to wait in a line before getting served at all these places. Such types of queues or waiting lines are found everywhere: computer-communication networks, production systems, transportation
services, etc. In order to efficiently utilize manufacturing and service enterprises, it is critical to effectively manage queues. To do that, in this chapter we present a set of analytical techniques collectively called queueing theory. The main objective of queueing theory is to
```
                                             1
```
2                                                     CHAPTER 9. QUEUEING THEORY
develop formulae, expressions or algorithms for performance metrics such as: average number
of entities in a queue, mean time spent in the system, resource availability, probability of rejection, etc. The results from queueing theory can directly be used to solve design and capacity planning problems such as: determining the number of servers, an optimum
queueing discipline, schedule for service, number of queues, system architecture, etc. Besides making such strategic design decisions, queueing theory can also be used for tactical as well as operational decisions and controls.
```
The objective of this chapter is to introduce fundamental concepts in queues, clarify
```
assumptions used to derive results, motivate models using examples, and point to software
available for analysis. The presentation in this chapter is classified into four categories
depending on types of customers (one or many) and number of stations (one or many).
Examples of the four types are summarized in the table below.
```
                                single-class   multi-class

               single-station   post office    multi-lingual call center

               multi-station    theme park multi-ward hospital

        Table 9.1: Examples to illustrate various types of queueing systems




The results presented in this chapter are a compilation of several excellent books and
```
papers on various aspects of queueing theory. In particular, bulk of the single-station and
single-class analysis (which forms over half the chapter) is from Gross and Harris [3] which arguably is one of the most popular texts in queueing theory. The book by Bolch et al [1] does a fantastic job presenting algorithms, approximations and bounds especially for multi-stage
queues (i.e. queueing networks). For multi-class queues, the foundations are borrowed from the well-articulated chapters of Wolff [10] as well as Buzacott and Shanthikumar [2]. The set of papers by Whitt [9] explaining the queueing network analyzer is used for the multi-stage 9.2. QUEUEING THEORY BASICS                                                                 3
and multi-class queues. Most of the notation used in this chapter and the fundamental results
are from Kulkarni [7]. If one is interested in a single site with information about various aspects of queues (including Humor!), the place to visit is the page maintained by Hlynka [4]. In fact the page among other things illustrates various books on queueing, course notes, and,
a list of software. A few software tools would be pointed out in this chapter, but it would be an excellent idea to visit Hlynka’s site [5] for an up-to-date list of queueing software. In there, software that run on various other applications (such as MATLAB, Mathematica,
Excel, etc.) are explained and the most suitable one for the reader can be adopted.
This chapter is organized as follows. First some basic results that are used throughout the
chapter are explained in Section 9.2 on queueing theory basics. The bulk of this chapter is
Section 9.3 which lays the foundation for the other types of systems by initially considering
the single-station and single-class queue. Then in Section 9.4, the results for single-station
and multiple classes are presented. Following that, the chapter moves from analyzing a
single station to a network of queues in Section 9.5 where only one class is considered. This
is extended to the most general form (of which all the previous models are special cases)
of multi-station and multi-class queue in Section 9.6. Finally some concluding remarks are
made in Section 9.7.
9.2    Queueing Theory Basics
Consider a single station queueing system as shown in Figure 9.1. This is also called a single stage queue. There is a single waiting line and one or more servers. A typical example can
be found at a bank or post office. Arriving customers enter the queueing system and wait in the waiting area if a server is not free (otherwise they go straight to a server). When a server becomes free, one customer is selected and service begins. Upon service completion, 4                                                     CHAPTER 9. QUEUEING THEORY
the customer departs the system. Few key assumptions are needed to analyze the basic
queueing system.
```
                    Figure 9.1: A single station queueing system
```
Assumption 1 The customer inter-arrival times, i.e. the time between arrivals, are inde-
pendent and identically distributed (usually written as “iid”). Thereby the arrival process is
what is called a renewal process. All arriving customers enter the system if there is room to
wait. Also all customers wait till their service is completed in order to depart.
Assumption 2 The service times are independent and identically distributed random vari-
ables. Also, the servers are stochastically identical, i.e. the service times are sampled from a
single distribution. In addition, the servers adopt a work-conservation policy, i.e. the server is never idle when there are customers in the system.
```
The above assumptions can certainly be relaxed. There are a few models that do not
```
require the above assumptions. However, for the rest of this chapter, unless explicitly stated otherwise, we will assume that Assumptions 1 and 2 hold.
```
In order to standardize description for queues, Kendall developed a notation with five
```
fields: AP/ST/NS/Cap/SD. In the Kendall notation, AP denotes arrival process charac-
terized by the inter-arrival distribution, ST denotes the service time distribution, NS is the 9.2. QUEUEING THEORY BASICS                                                                5
number of servers in the system, Cap is the maximum number of customers in the whole sys-
tem (with a default value of infinite), and SD denotes service discipline which describes the service order such as First Come First Served (FCFS) which is the default, Last Come First Served (LCFS), Random Order of Service (ROS), Shortest Processing Time First (SPTF),
etc. The fields AP and ST can be specific distributions such as exponential (denoted by M which stands for memoryless or Markovian), Erlang (denoted by Ek ), phase-type (P H), hyper-exponential (H), deterministic (D), etc. Sometimes instead of a specific distribution,
AP and ST fields could be G or GI which denote general distribution (although GI ex-
plicitly says “general independent”, G also assumes independence). Table 9.2 depicts values
that can be found in the 5 fields of Kendall notation.
```
                     AP    M , G, Ek , H, P H, D, GI, etc.

                     ST    M , G, Ek , H, P H, D, GI, etc.

                     NS    denoted by s, typically 1, 2, . . ., ∞

                     Cap   denoted by k, typically 1, 2, . . ., ∞
                           default : ∞

                     SD    FCFS, LCFS, ROS, SPTF, etc.

                           default: FCFS


                     Table 9.2: Fields in the Kendall Notation
```
For example GI/H/4/6/LCF S implies that the arrivals are according to a renewal process
with general distribution, service times are according to a hyperexponential distribution, there are 4 servers, a maximum of 6 customers are permitted in the system at a time (including 4 at the server), and the service discipline is LCFS. Also, M/G/4/9 implies
that the inter-arrival times are exponential (thereby the arrivals are according to a Poisson process), service times are according to some general distribution, there are 4 servers, the system capacity is 9 customers in total, and the customers are served according to FCFS. 6                                                     CHAPTER 9. QUEUEING THEORY
Finally, in an M/M/1 queue, the arrivals are according to a Poisson process, service times
exponentially distributed, there is 1 server, the waiting space is infinite and the customers are served according to FCFS.
9.2.1    Fundamental Queueing Relations
Consider a single station queueing system such as the one shown in Figure 9.1. Assume
that this system can be described using Kendall notation. That means the inter-arrival
time distribution, service time distribution, number of servers, system capacity and service
discipline are given. For such a system we now describe some parameters and measures
of performance. Assume that customers (or entities) that enter the queueing system are
assigned numbers with the nth arriving customer called customer-n. Most of the results
presented in this section are available in Kulkarni [7] with possibly different notation.
```
In that light, let An denote the time when nth customer arrives, and thereby An − An−1 ,
```
an inter-arrival time. Let Sn be the service time for the nth customer. Let Dn be the time
when the nth customer departs. We denote X(t) as the number of customers in the system
at time t, Xn as the number of customers in the system just after nth customer departs, and Xn∗ as the number of customers in the system just before nth customer arrives. Although in this chapter we would not go into details, but it is worthwhile mentioning that X(t), Xn and
Xn∗ are usually modeled as stochastic processes. We also define two other variables, which are usually not explicitly modeled but can be characterized in steady state. These are Wn , the waiting time of the nth customer and W (t), the total remaining workload at time t (this
is the total time it would take to serve all the customers in the system at time t). The above variables are described in Table 9.3 for easy reference, where customer n denotes the nth arriving customer. 9.2. QUEUEING THEORY BASICS                                                                   7
```
    Variable   Mathematical Meaning

                 expression

    An                          Arrival time of customer n

    Sn                          Service time of customer n
    Dn                          Departure time of customer n

    X(t)                        Number of customers in the system at time t

    Xn            X(Dn +)       No. in system just after customer n’s departure
    Xn∗           X(An −)       No. in system just before customer n’s arrival
    Wn            Dn − An       Waiting time of customer n

    W (t)                       Total remainging workload at time t


      Table 9.3: Variables and their mathematical as well as english meanings
```
It is usually very difficult to obtain distributions of the random variables X(t), Xn , Xn∗ ,
W (t) and Wn . However the corresponding steady state values can be obtained, i.e. the
limiting distributions as n and t go to infinite. In that light, let pj be the probability that
there are j customers in the system in steady state, and, let πj and πj∗ be the respective
probabilities that in steady state a departing and an arriving customer would see j other customers in the system. In addition, let G(x) and F (x) be the cummulative distribution functions of the workload and waiting time respectively in steady state. Finally, define L as
the time-averaged number of customers in the system, and define W as the average waiting time (averaged across all customers). One of the primary objective of queueing models is to obtain closed form expressions for the performance metrics pj , πj , πj∗ , G(x), F (x), L and
W . These performance metrics can be mathematically be represented as follows:
```
                                pj = lim P {X(t) = j}
                                        t→∞

                               πj =     lim P {Xn = j}
                                        n→∞
```
8                                                      CHAPTER 9. QUEUEING THEORY
```
                                πj∗ =    lim P {Xn∗ = j}
                                        n→∞

                             G(x) = lim P {W (t) ≤ x}
                                        t→∞

                             F (x) =     lim P {Wn ≤ x}
                                        n→∞

                                L = lim E[X(t)]
                                        t→∞

                               W =       lim E[Wn ]
                                        n→∞




Let λ be the average number of customers that enter the queueing system per unit time,
```
refered to as the mean entering rate. Note that if the system capacity is finite, all arriving
customers do not enter and therefore λ is specifically refered to as average rate of “entering”
and not “arrival”. The relation between L and W is given by Little’s law (a result by Prof.
John D.C. Little of MIT):
```
                                        L = λW.                                         (9.1)
```
It is important to note two things. Firstly, for the finite capacity case W must be interpreted
as the mean time in the system for customers that actually “enter” the system (and does not
include customers that were turned away). Secondly, note that the average rate of departure from the system (if the system is stable) is also λ. This is called conservation of customers
whereby customers are neither created not destroyed, therefore average customer entering
rate equals averate customer departure rate (if the system is stable).
```
We now forcus our attention to infinite capacity queues in the next section. However while
```
we present results, if applicable, finite capacity queues’ extensions will be explained. In addi- tion, in future sections too we will mainly concentrate on infinite capcity queues (with some
exceptions) due to issues of practicailty and ease of analysis. From a practical standpoint, if a queue actually has finite capacity but the capacity is seldom reached, approximating the queue as an inifite capacity queue is reasonable. 9.2. QUEUEING THEORY BASICS                                                                    9
9.2.2   Preliminary Results for the GI/G/s queue
Define the following for a single stage GI/G/s queue (inter-arrival times independent and identically distributed, service time any general distribution, s servers, infinite waiting room, FCFS service discipline):
• λ : Average arrival rate into the system (inverse of the average time between 2 arrivals);
```
 notice that since the capacity is finite, all customers that arrive, also enter the system.
```
• µ : Average service rate of a server (inverse of the average time to serve a customer);
```
 it is important that the units for λ and µ be the same, i.e. both should be per second

 or both should be per minute, etc.
```
• Lq : Average number of customers in the queue, not including ones in service (L defined
```
 earlier, includes the customers at the servers).
```
• Wq : Average time spent in the queue, not including in service (W defined earlier,
```
 includes customer service times). Note that, in units of 1/µ,

                                                    1
                                       W = Wq +       .                                 (9.2)
                                                    µ
      λ
```
• ρ=      : the traffic intensity, which is a dimensionless quantity. sµ
It is important to note that while extending the results to finite capacity queues, all the above definitions pertain only to customers that enter the system (and do not include those that were turned away when the system was full). However the first result below is applicable
only for infinite capacity queues as finite capacity queues are always stable.
Result 1 A necessary condition for stability of a queueing system is
```
                                         ρ≤1
```
10                                                      CHAPTER 9. QUEUEING THEORY
For most cases the above condition is also sufficient (the sufficient condition actually is
ρ < 1). However in the case of queues with multi-class traffic that traverse through multi- station queues, this condition may not be sufficient.
Little’s law and other results using Little’s law
As described in the previous section, we once again present Little’s law, here λ = λ.
Result 2 For a GI/G/s queue,
```
                                       L = λW                                         (9.3)
```
and
```
                                      Lq = λWq .                                      (9.4)
```
Notice that if we can compute one of L, Lq , W or Wq , the other three can be obtained using
the above relations. Little’s law holds under very general conditions. In fact even the service
discipline does not have to be FCFS and the servers do not need to be work conserving.
The result holds for any system with inputs and outputs. As an example, Equation (9.4) is
nothing but using Little’s law for the waiting space and not including the server. Note that if the system is stable, the output rate on an average is also λ. Using Little’s law some more interesting results can be obtained.
Result 3 The probability that a particular server is busy pb is given by
```
                                        pb = ρ
```
which can be derived from W = Wq + 1/µ and Little’s law via the relation L = Lq + λ/µ.
Also, for the special single server case of s = 1, i.e. GI/G/1 queues, the probability that the system is empty, p0 is
```
                                     p0 = 1 − ρ.
```
9.2. QUEUEING THEORY BASICS                                                                   11
Based on the definition of L, it can be written as ∞ X L=         jpj . j=0
In a similar manner, let L(k) be the k th factorial moment of the number of customers in the
system in steady state, i.e. ∞ ! X      j L(k) =     k!   pj . j=k    k Also, let W (k) be the k th moment of the waiting time in steady state, i.e.,
```
                                W (k) = lim E[{Wn }k ].
                                        n→∞
```
Little’s law can be extended for the M/G/s queue in the following manner.
Result 4 For an M/G/s queue,
```
                                    L(k) = λk W (k) .                                   (9.5)
```
Of course the special case of k = 1 is Little’s law itself. However, the interesting result
is that all moments of the queue lengths are related to corresponding moments of waiting
times. Notice that from factorial moments it is easy to obtain actual moments.
Limiting distributions of X(t), Xn and Xn∗
In some situations it may not be possible to obtain pj easily. But it may be possible to
get πj or πj∗ . In that light, two results based on the limiting distributions (πj , πj∗ and pj ) will be presented. The first result relates the Xn and Xn∗ processes in the limit (i.e. the relation between πj and πj∗ ). The second result illustrates the relation between the limiting
distributions of X(t) and Xn∗ (i.e. pj and πj∗ ). They hold under very general cases beyond the cases presented here. However one must be very careful while using the results in the more general situations. 12                                                     CHAPTER 9. QUEUEING THEORY
Result 5 Let πj and πj∗ be as defined earlier as the limiting distributions of Xn and Xn∗
respectively. When either one of those limits exist, so does the other and
```
                               πj = πj∗    for all j ≥ 0.
```
It can easily be shown that the limits described in the above result exists for queue length processes of M/M/1, M/M/s, M/G/1 and G/M/s queueing systems. However the limit for the more general G/G/s case is harder to show but the result does hold. The result also
holds for the G/G/s/k case, whether we look at “entering” or “arriving” customers (in the
“arriving” case, departing customers denote both the ones rejected as well as the ones that
leave after service).
Result 6 If the arrival process is Poisson (i.e. an M/G/s queue), then the probability that
an arriving customer in steady state will see the queueing system in state j is the probability
that the system is in state j in the long run, i.e.,
```
                             pj = lim P {X(t) = j} = πj∗ .
                                  t→∞
```
The above result is called PASTA (Poisson Arrivals See Time Averages). PASTA is a powerful result that can be used in situations beyond queueing. For example if one is
interested in computing an average over time, instead of observing the system continuously,
it can be observed from time to time such that the inter-arrival times are exponentially distributed. In fact one common mistake made by a lot of people is to compute averages by
sampling at equally spaced intervals. In fact sampling must be done in such a manner that
the time between samples are exponentially distributed. Only then the averages obtained across such a sample will be equal to the average across time.
```
 Therefore when one out of L, W , Lq or Wq is known, the other three can be computed.
```
Also under certain conditions when one out of pj , πj or πj∗ is known, the others could be 9.3. SINGLE-STATION AND SINGLE-CLASS QUEUES                                                  13
computed. In the next few sections we will see how to compute “one” of those terms.
9.3     Single-station and single-class queues
In this section we consider a single queue at a single station handling a single class of
customers. We start with the simplest case of M/M/1 queue and work our way through
more complex cases. Note that all the results can be found in standard texts such as Gross
and Harris [3] especially until Section 9.3.11.
9.3.1   The classic M/M/1 queue: main results
Consider a single stage queueing system where the arrivals are according to a Poisson process
with average arrival rate λ per unit time (which is written as P P (λ)), i.e. the time between
arrivals is according to an exponential distribution with mean 1/λ. For this system the service times are exponentially distributed with mean 1/µ and there is a single server.
The number in the system at time t in the M/M/1 queue, i.e. X(t) can be modeled
as a Continuous Time Markoc Chain (CTMC), specifically a birth and death process. The condition for stability for the CTMC and subsequently the M/M/1 queue is that the traffic
intensity ρ should be less than 1, i.e. ρ = λ/µ < 1. This means that the average arrival rate
should be smaller than the average service rate. This is intuitive because the server would be able to handle all the arrivals only if the arrival rate is slower than the rate at which the
server can process on an average.
The long run probability that the number of customers in the system is j (when ρ < 1) 14                                                           CHAPTER 9. QUEUEING THEORY
is given by
```
                    pj = lim P {X(t) = j} = (1 − ρ)ρj         for all j ≥ 0.
                        t→∞
```
Therefore the long run probability that there are more than n customers in the system is
ρn . In addition, the key performance measures can also be obtained. Using pj we have ∞ X              λ L=         jpj =       , j=0           µ−λ
and ∞ X                  λ2 Lq = 0p0 +         jpj+1 =            . j=0             µ(µ − λ) Recall that Wn is the waiting time of the nth arriving customer and F (x) = lim P {Wn ≤ x}. n→∞
Then
```
                            F (x) = 1 − e−(µ−λ)x         for x ≥ 0
```
and therefore the waiting time for a customer arriving in steady-state is exponentially dis-
tributed with mean 1/(µ − λ). Therefore
```
                                                 1
                                       W =          ,
                                                µ−λ
```
which can also be derived using Little’s law and the expression for L. In addition, using
Little’s law for Lq , λ Wq =                . µ(µ − λ)
M/M/1 type queues with balking
When an arriving customer sees j other customers in the system, this customer joins the queue with probability αj . In other words, this customer balks from the queueing system
with probability (1 − αj ). This can be modeled as a CTMC which is a birth and death process with birth parameters (i.e. rate for going from state n to n + 1) λn+1 = αn λ for n ≥ 0 and death parameters (i.e. rate for going from state n to n − 1) µn = µ for n ≥ 1. It 9.3. SINGLE-STATION AND SINGLE-CLASS QUEUES                                               15
is not possible to obtain pj in closed form (and thereby L) except for some special cases. In
general, Qj k=0 (λk /µk ) pj =       ∞ Y n      , X       λi 1+ n=1 i=1 µi with λ0 = µ0 = 1 and when the denominator exists. Also, ∞ X L=            jpj j=0 P∞ and using λ =    n=0 λn+1 pn , W can be obtained as L/λ.
M/M/1 type queues with reneging
Every customer that joins a queue waits for an exp(θ) amount of time before which if the
service does not begin, the customer leaves the queueing system (which is called reneging
from the queueing system). This can be modeled as a birth and death CTMC with birth
parameters (see above for M/M/1 with balking for definition) λn+1 = λ for n ≥ 0 and death
parameters µn = µ + (n − 1)θ for n ≥ 1. It is not possible to obtain pj in closed form (and
thereby L) except for some special cases. In general, Qj k=0 (λk /µk ) pj =       ∞ Y n      , X       λi 1+ n=1 i=1 µi
with λ0 = µ0 = 1 and when the denominator exists. Also, ∞ X L=            jpj j=0
and using λ = λ, it is possible to obtain W as L/λ. It is crucial to note that W is the time in the system for all customers, so it includes those customers that reneged as well as those
that were served. A seperate analysis must be performed to obtain the departure rate of customers after service. Using this departure rate as λ, if W is obtained then it would be the average waiting time for customers that were served. 16                                                            CHAPTER 9. QUEUEING THEORY
```
 In case there is a queueing system with balking and reneging, then the analysis can be
```
combined. However it must be noted that if the reneging times are not exponential, then the analysis is a lot harder.
M/M/1 queue with state dependent service
Consider an M/M/1 type queue where the mean service rate depends on the state of the
system. Many times when the number of customers waiting increases, the server starts
working faster. This is typical when the servers are humans. Therefore, if there are n
customers in the system, the mean service rate is µn . Note that in the middle of service if
the number in service increases to n+1, the mean service rate also changes to µn+1 (further if
it increases to n + 2 then service rate becomes µn+2 and so on). This can also be modeled as
a birth and death CTMC with birth parameters (defined in M/M/1 with balking) λn+1 = λ
for n ≥ 0 and death parameters are µn for n ≥ 1. It is not possible to obtain pj in closed
form (and thereby L) except for some special cases. In general,
```
                                         Qj
                                          k=0 (λk /µk )
                                  pj =       ∞ Y n      ,
                                            X       λi
                                         1+
                                              n=1 i=1 µi
```
with λ0 = µ0 = 1 and when the denominator exists. Also,
```
                                              ∞
                                              X
                                      L=            jpj
                                              j=0
```
and using λ = λ, W can be obtained as L/λ.
```
 Note that if the mean service rate has to picked and retained throughout the service of a
```
customer, that system cannot be modeled as a birth and death process. 9.3. SINGLE-STATION AND SINGLE-CLASS QUEUES                                                 17
M/M/1 queue with processor sharing
For pj , L and W it does not matter what the service discipline is (FCFS, LCFS, ROS, etc.)
The results are the same as long as the customers are served one at a time. Now what if the customers are served using a processor sharing discipline? Customers arrive according to a Poisson process with mean arrival rate λ customers per unit time. The amount of work
each customer brings is according to exp(µ), i.e. if each customer were served individually it
would take exp(µ) time for service. However, the processor is shared among all customers.
So if the system has i customers, each customer gets only an ith of the processing power.
Therefore each of the i customers get a service rate of µ/i. However, the time for the first of
the i to complete service is according to exp(i × µ/i). Therefore the CTMC for the number
of customers in the system is identical to that of an FCFS M/M/1 queue. And so even the
processor sharing discipline will have identical pj , L and W as that of the FCFS M/M/1
queue.
9.3.2    The multi-server system – M/M/s
The description of an M/M/s queue is similar to that of the classic M/M/1 queue with the exception that there are s servers. Note that by letting s = 1, all the results for the M/M/1
queue can be obtained. The number in the system at time t, X(t), in the M/M/s queue
can be modeled as a CTMC, which again is a birth and death process. The condition for stability is ρ = λ/(sµ) < 1 where ρ is called the traffic intensity. The long run probability
that the number of customers in the system is j (when ρ < 1) is given by   j 1     λ p0        if 0 ≤ j ≤ s − 1    j!    µ pj =                  j 1       λ p0   if j ≥ s   s! sj−s  µ 18                                                            CHAPTER 9. QUEUEING THEORY " s−1                                        #−1 X 1                       (λ/µ)s    1  n where p0 =                (λ/µ)        +                         . Thereby, using pj , we can derive n=0   n!                     s! 1 − λ/(sµ)
```
                                                  p0 (λ/µ)s λ
                                       Lq =
                                              s!sµ[1 − λ/(sµ)]2
```
Also, Wq = Lq /λ, W = Wq + 1/µ, and L = Lq + λ/µ. The steady state waiting time for a customer has a Cummulative Distribution Function (CDF) given by
```
                        s(1 − ρ) − w0                  1 − w0
            F (x) =                   (1 − e−µx ) −              (1 − e−(sµ−λ)x ),
                         s(1 − ρ) − 1               s(1 − ρ) − 1
                  s
```
where w0 = 1 − s!µλs (1−ρ) p0 .
9.3.3    Finite Capacity M/M/s/K System
In fact this is one of the more general forms of the Poisson arrivals (with mean rate λ per
unit time) and exponential service time (with mean 1/µ) queue. Using the results presented
here, results for all the M/M/ · /· type queues can be obtained. For example letting s = 1
and K = ∞, the M/M/1 results can be obtained; K = ∞ would yield the M/M/s results,
K = s would yield the M/M/s/s results, K = s = ∞ would tield the M/M/∞ results, etc.
The special cases are popular because (a) the results are available in closed form, and (b)
insights can be obtained especially while extending to the more general cases.
```
 The number in the system at time t, X(t), in the M/M/s/K queue can be modeled as
```
specifically a birth and death chain CTMC. Using the pj values, one can derive
```
                               p0 (λ/µ)s ρ
                      Lq =               2
                                           [1 − ρK−s − (K − s)ρK−s (1 − ρ)],
                               s!(1 − ρ)
                                                                        −1
                                   s                  K
                                       1      (λ/µ)s X
                                                  
                                    (λ/µ)n +               ρn−s  . Caution: Since this
                                   X
```
where ρ = λ/(sµ) and p0 =  n=0  n!              s!  n=s+1 is a finite capacity queue, ρ can be greater than 1. The probability that an arriving customer K is rejected is pK as is given by pK = (λ/µ) p . Therefore the average entering rate λ is given s!sK−s 0 9.3. SINGLE-STATION AND SINGLE-CLASS QUEUES                                               19
by λ = (1 − pK )λ. Hence Wq can be derived as Lq /λ. Also, W and L can be obtained using W = Wq + 1/µ, and L = Lq + λ/µ.
9.3.4   The M/M/1/K queue
The M/M/1/K is another special case of the M/M/s/K system with s = 1. However it is
the most fundamental finite capacity queue example with Poisson arrivals (with mean rate
λ) and exponential service times (with mean 1/µ). No more than K customers can be in
the system at any time. The traffic intensity ρ (where ρ = λ/µ) does not have to be less
than one. Since the capacity is finite, the system cannot be unstable. However we assume
for now that ρ 6= 1. For the case ρ = 1, limits results from calculus can be used (such
as L’Hospital’s rule) to obtain the corresponding value. The number of customers in the
system, not including any at the server, is
```
                                    ρ    ρ(KρK + 1)
                            Lq =       −            .
                                   1−ρ    1 − ρK+1
```
To obtain Wq , we use
```
                                     Wq = L/λ,
```
where λ is the average entering rate into the system and can be expressed as λ(1 − pK ) where
```
                                     (λ/µ)K [1 − λ/µ]
                              pK =                    .
                                      1 − (λ/µ)K+1
```
Also, W and L can be obtained using W = Wq + 1/µ, and L = Lq + λ/µ.
9.3.5   The M/M/s/s queue
Although the M/M/s/s queue is a special case of the M/M/s/K system with K = s, there are several interesting aspects and unique applications for it. Customers arrive according 20                                                        CHAPTER 9. QUEUEING THEORY
to a Poisson process with mean rate λ per unit time. Essentially there are no queues. But
there are s servers which can be thought of as s resources that customers hold on to for an exponential amount of time (with mean 1/µ). In fact queueing theory started with such a system by a Danish Mathematician A.K. Erlang who studied telephone switches with s
lines. There is no waiting and if all s lines are being used, the customer gets a “busy” tone on their telephone. This system is also known as the Erlang Loss System. However there are many other applications for the M/M/s/s queue such as: a rental agency with s items,
gas stations where customers do not wait if a spot is not available among s possible spots,
self-service area with maximum capacity s, etc. Many of these systems there are no explicit
servers.
```
 The probability that there are j (for j = 0, . . . , s) customers in the system in the long
```
run is (λ/µ)j j! pj =   s          . X (λ/µ)i i=0   i!
Therefore the “famous” Erlang loss formula is the probability that an arriving customer is
rejected (loss probability) and is given by (λ/µ)s s! ps =   s          . X (λ/µ)i i=0   i!
A remarkable fact is that the above formula holds good even for the M/G/s/s system with mean service time 1/µ. We will see that in the M/G/s/s system explanation. We can derive
```
                                           λ
                                     L=      (1 − ps ).
                                           µ
```
Since the effective arrival rate is λ(1 − ps ), W = 1/µ, which is obvious since there is no waiting, the average time in the system W is indeed the average service time. Clearly Lq = 0 and Wq = 0 for that same reason. 9.3. SINGLE-STATION AND SINGLE-CLASS QUEUES                                                    21
9.3.6   The infinite server M/M/∞ queue
This is identical to the M/M/s/s system with s = ∞. Although in reality there are never infinite resources or servers. But when s is very large and a neglibible number of customers are rejected, the system can be assumed as s = ∞ as the results are expressed in closed-form.
Systems such as the beach, grocery store (not counting the check out line), car rentals, etc. can be modeled as M/M/∞ queues.
The probability that there are j customers in the system in the long run is pj = (λ/µ)j j!1 e−λ/µ .
Also, L = λ/µ and W = 1/µ. Of course Lq = 0 and Wq = 0.
9.3.7   Finite population queues
Until this point we assumed that there are an infinite number of potential customers and the
arrival rates did not depend on the number of customers in the system. Now we look at the
case where the arrivals are state-dependent. Consider a finite population of N customers.
Each customer after completion of service returns to the queue after spending exp(λ) time
outside the queueing system. There is a single server who serves customers in exp(µ) amount of time. Clearly the arrival rate would depend on the number of customers in the system.
If X(t) denotes the number of customers in the system, then its limiting distribution is   N j!(λ/µ)j j pj = lim P {X(t) = j} = PN N           . t→∞                        i!(λ/µ)i i=0 i P∞ Clearly L =    j=0 jpj , however Lq , W   and Wq are tricky and need the effective arrival rate
λ. Using the fact that λ = λ(N − L) we can get
```
                                               L                       Lq
          Lq = L − λ(N − L)/µ,        W =                and Wq =            .
                                            λ(N − L)                λ(N − L)
```
Notice that the arrivals are not according to a Poisson process (which requires that 22                                                      CHAPTER 9. QUEUEING THEORY
inter-arrival times be independent and identically distributed exponential random variables).
Therefore PASTA cannot be applied. However it is possible to show that the probability that an arriving customer in steady state will see j in the system is (N − j)pj πj∗ =             . N −L
9.3.8      Bulk Arrivals and/or Service
So far we have only considered the case of single arrivals and single service. In fact in
practice it is not uncommon to see bulk arrivals and/or bulk service. For example, arrivals
into theme parks is usually in groups, arrivals and service in restaurants is in groups, shuttle
busses perform service in batches, etc. We only present the cases where the inter-arrival
times and service times are both exponentially distributed. However, unlike the cases seen
thus far, here the CTMC models are not birth and death processes for the number in the
system.
Bulk arrivals case: M [X] /M/1 queue
Arrivals occur according to P P (λ) and each arrival brings a random number X customers
into the system. A single server processes the customers one by one spending exp(µ) time
with each customer. There is infinite waiting room and customers are processed according to FCFS. Such a system is denoted by M [X] /M/1 queue. Let ai be the probability that an
arrival batch size is i, i.e. P {X = i} for i > 0 (we do not allow batch size of zero). Let
E[X] and E[X 2 ] be the first and second moments of X (where E[X 2 ] = V ar[X] + {E[X]}2 ). Define ρ = λE[X]/µ. The condition for stability is ρ < 1. We can derive the following
results:
```
                              p0 = 1 − ρ
```
9.3. SINGLE-STATION AND SINGLE-CLASS QUEUES                                                   23
```
                                       λ{E[X] + E[X 2 ]}
                               L =
                                          2µ(1 − ρ)
```
Other pj values can be computed in terms of λ, µ and ai . Note that the average entering
rate λ = λE[X]. Therefore using Little’s law, W = L/(λE[X]). Also, Wq = W − 1/µ and thereby Lq = λE[X]Wq .
Bulk service case: M/M [Y ] /1 queue
Single arrivals occur according to P P (λ). The server processes a maximum of K customers
at a time and any arrivals that take place during a service can join service (provided the
number is less than K). There is a single server, infinite waiting room and FCFS discipline.
The service time for the entire batch is exp(µ) whether the batch is of size K or not. In fact
this is also sometimes known as the M/M [K] /1 queue (besides the M/M [Y ] /1 queue). Notice
that this system is identical to a shuttle bus type system where customers arrive according to
P P (λ) and busses arrive with exp(µ) as the inter bus-arrival-distribution. As soon as a bus
arrives, the first K customers (if there are less than K, then all customers) instantaneously
enter the bus and the bus leaves. Then the queue denotes the number of customers waiting
for a shuttle bus.
To obtain the distribution of the number of customers waiting, let (r1 , . . . , rK+1 ) be the K + 1 roots of the characteristic equation (with D as the variable)
```
                             µDK+1 − (λ + µ)D + λ = 0.
```
Let r0 be the only root among the K + 1 to be within 0 and 1. We can derive the following results:
```
                          pn = (1 − r0 )r0n for n ≥ 0
                                    r0
                          L =            , Lq = L − λ/µ
                                  1 − r0
```
24                                                         CHAPTER 9. QUEUEING THEORY r0 W =                , Wq = W − 1/µ λ(1 − r0 )
9.3.9     The M/G/1 queue
Consider a queueing system with P P (λ) arrivals and general service times. The service times are iid with CDF G(·), mean 1/µ and variance σ 2 . Notice that in terms of Sn , the service
time for any arbitrary customer n,
```
                                 G(t) = P {Sn ≤ t},

                                 1/µ = E[Sn ],

                                   σ 2 = V ar[Sn ].
```
There is a single server, infinite waiting room and customers are served according to FCFS
service discipline. It is important to note for some of the results such as L and W , the CDF
G(·) is not required. However for pj and the waiting time distribution, the Laplace Steiltjes
Transform (LST) of the CDF denoted by G̃(s) and defined as Z ∞ G̃(s) = E[esSn ] =         e−st dG(t) t=0
is required.
```
 Note that since the service time is not necessarily exponential, the number in the system
```
for the M/G/1 queue cannot be modeled as a CTMC. However notice that if the system was observed at the time of departure, a Markovian structure is obtained. Let Xn be the number of customers in the system immediately after the nth departure. Then it is possible to show
that {Xn , n ≥ 0} is a discrete time Markov Chain (DTMC) whose transition probability matrix can be obtained. The stability condition is ρ < 1 where ρ = λ/µ. Let πj be the limiting probability (under stability) that in the long run a departing customer sees j 9.3. SINGLE-STATION AND SINGLE-CLASS QUEUES                                                 25
customers in the system, i.e.
```
                                        lim P {Xn = j}.
                                  πj = n→∞
```
Then, using PASTA, we have pj = πj for all j. In order to obtain the πj , consider the generating function φ(z) such that ∞ πj z j . X φ(z) = j=0
If the system is stable,
```
                             π0 = 1 − ρ,
                                     (1 − ρ)(1 − z)G̃(λ − λz)
                         φ(z) =                               .
                                          G̃(λ − λz) − z
```
Although πj values cannot be obtained in closed form for the general case, they can be
derived from φ(z) by repeatedly taking derivatives with respect to z and letting z go to zero.
However, L and W can be obtained in closed-form. The average number of customers in
the system is λ2 (σ 2 + 1/µ2 ) L=ρ+                         . 2      1−ρ The average waiting time in the system is
```
                                              λ (σ 2 + 1/µ2 )
                               W = 1/µ +                      .
                                              2     1−ρ
```
Also, Lq = L − ρ and Wq = W − 1/µ.
Recall that Wn is the waiting time of the nth arriving customer and F (x) = n→∞ lim P {Wn ≤ x}. Although it is not easy to obtain F (x) in closed form except for some special cases, it is
possible to write it in terms of the Laplace Steiltjes Transform (LST) F̃ (s) defined as Z ∞ F̃ (s) = E[esWn ] =            e−sx dF (x) x=0
in the following manner: (1 − ρ)sG̃(s) F̃ (s) =                    . s − λ(1 − G̃(s)) 26                                                     CHAPTER 9. QUEUEING THEORY
It is important to realize that although inverting the LST in closed-form may not be easy,
there are several software packages that can be used to invert it numerically. In addition, it is worthwhile to check that all the above results are true by trying exponential service times, as after all M/M/1 is a special case of the M/G/1 queue.
The M/G/1 queue with processor sharing
Similar to the M/M/1 system, for the M/G/1 system as well, the expressions for the number
in system, L and waiting time, W , it does not matter what the service discipline is (FCFS,
LCFS, ROS, etc). The results would be the same as long as the customers were served
one at a time. Now what if the customers are served using a processor sharing discipline?
Customers arrive according to a Poisson process with mean arrival rate λ customers per unit
time. The amount of work each customer brings is according to some general distribution
with CDF G(·) as described in the M/G/1 setting earlier. Also, if each customer were served
individually it would take 1/µ time for service on an average (and a variance of σ 2 for service
time). However for this case, the processor is shared among all customers. So if the system has i customers, each customer gets only an ith of the processing power. Therefore each of
the i customers get a service rate of 1/i of the server speed. For this system, it can be shown
that
```
                                            1
                                     W =       .
                                           µ−λ
```
The result indicates that the waiting time does not depend on the distribution of the service time but on the mean alone. Also L = λW , Wq = 0 and Lq = 0. 9.3. SINGLE-STATION AND SINGLE-CLASS QUEUES                                                27
The M/G/∞ queue
Although this is an extension to the M/M/∞ for the general service time case, the results are
identical indicating they are independent of the distribution of service time. The probability that there are j customers in the system in the long run is
```
                                        (λ/µ)j
                           pj = e−λ/µ            f or j ≥ 0.
                                          j!
```
The departure process from the queue is P P (λ). Also, L = λ/µ and W = 1/µ. Of course
Lq = 0 and Wq = 0.
The M/G/s/s queue
This is a queueing system where the arrivals are according to a Poisson process with mean
arrival rate λ. The service times (also called holding times) are generally distributed with
mean 1/µ. There are s servers but no waiting space. The results are identical to that of the
M/M/s/s queue. In fact the Erlang loss formula was derived for this general case initially.
For 0 ≤ j ≤ s, the steady state probability that there are j customers in the system is (λ/µ)j pj = Ps j!(λ/µ)k . k=0    k!
The departure process from the queue is P P ((1−ps )λ). In addition, L = µλ (1−ps ), W = 1/µ,
Lq = 0 and Wq = 0.
9.3.10   The G/M/1 queue
Consider a queueing system where the inter-arrival times are according to some given general distribution and service times are according to an exponential distribution with mean 1/µ. 28                                                          CHAPTER 9. QUEUEING THEORY
The inter-arrival times are iid with CDF G(·) and mean 1/λ. This means that
```
                         G(t) = P {An+1 − An ≤ t},
                                                          Z ∞
                          1/λ = E[An+1 − An ] =                   tdG(t)
                                                              0
```
Assume that G(0) = 0. Also, there is a single server, infinite waiting room and customers are served according to FCFS service discipline. It is important to note for most of the results the LST of the inter-arrival time CDF denoted by G̃(s) and defined as Z ∞ s(An+1 −An ) G̃(s) = E[e               ]=         e−st dG(t) t=0
is required.
```
 Similar to the M/G/1 queue, since all the random events are not necessarily exponentially
```
distributed, the number in the system for the G/M/1 queue cannot be modeled as a CTMC.
However notice that if the system was observed at the time of arrivals, a Markovian structure
is obtained. Let Xn∗ be the number of customers in the system just before the nth arrival.
Then it is possible to model the stochastic process {Xn∗ , n ≥ 0} as a DTMC. The DTMC is
ergodic if
```
                                        ρ = λ/µ < 1
```
which is the stability condition. Let πj∗ be the limiting probability that in the long run an
arriving customer sees j other customers in the system, i.e.
```
                                πj∗ = n→∞
                                       lim P {Xn∗ = j}.
```
If ρ < 1, we can show that
```
                                       πj∗ = (1 − α)αj
```
where α is a unique solution in (0, 1) to
```
                                       α = G̃(µ − µα).
```
9.3. SINGLE-STATION AND SINGLE-CLASS QUEUES                                                   29
Using the notation Wn as the waiting time of the nth arriving customer under FCFS and
```
     lim P {Wn ≤ x}, we have
```
F (x) = n→∞
```
                                F (x) = 1 − e−µ(1−α)x .
```
Therefore under FCFS, the waiting time in the system in the long run is exponenetially distributed with parameter µ(1 − α). Using that result, the average waiting time in the
system is 1 W =            . µ(1 − α) Using Little’s law, the average number of customers in the system is
```
                                            λ
                                    L=            .
                                         µ(1 − α)
```
Note that we cannot use PASTA (as the arrivals are not Poisson, unlike the M/G/1 case).
However, it is possible to obtain pj using the following relation:
```
                             p0 = 1 − ρ,
                                    ∗
                             pj = ρπj−1      when j > 0.
```
9.3.11      The G/G/1 queue
Consider a single server queue with infinite waiting room where the inter-arrival times and
service times are according to general distributions. The service discipline is FCFS. Since the model is so general without a Markovian structure, it is difficult to model the number in the system as an analyzable stochastic process. Therefore it is not possible to get exact
expressions for the various performance measures. However, bounds and approximations can be derived. There are several of them and none are considered absolutely better than others. In this subsection, almost all the results are from Bolch et al [1] unless otherwise noted. 30                                                      CHAPTER 9. QUEUEING THEORY
```
 Recall that Wn is the time in the system for the nth customer, Sn is the service time
```
for the nth customer and An is the time of nth arrival. In order to derive bounds and
approximations for the G/G/1 queue, a few variables need to be defined. Define In+1 = max(An+1 − An − Wn , 0) and Tn+1 = An+1 − An . All the bounds and approximations are in terms of four parameters:
```
              1/λ = E[Tn ] average inter-arrival time

               Ca2 = V ar[Tn ]/{E[Tn ]}2 SCOV of inter-arrival times

              1/µ = E[Sn ] average service time

               Cs2 = V ar[Sn ]/{E[Sn ]}2 SCOV of service times
```
where SCOV is the “squared coefficient of variation” i.e. the ratio of the variance to the
square of the mean (only for positive-valued random variables). Another parameter that is
often used is ρ = λ/µ which is the traffic intensity.
```
 Let random variables T , S and I be the limiting values as n → ∞ of Tn , Sn and In
```
respectively. Although the mean and variance of T and S are known, E[I] can be computed
as E(I) = E(T ) − E(S) which requires E(T ) > E(S), i.e. ρ < 1. It is possible to show that E(S 2 ) − 2{E(S)}2 − E(I 2 ) + E[T 2 ] W =                                          . 2{E(T ) − E(S)} Notice that the only unknown quantity above is E(I 2 ). Therefore approximations and
bounds for W can be obtained through those of E[I 2 ]. Since L = λW (using Little’s law), bounds and approximations for L can also be obtained.
```
 Since on many occasions, the departure process from a queue is the arrival process to
```
another queue in a queueing network setting, it is important to study the mean and SCOV
of the departure process of a G/G/1 queue. Let Dn be the time of departure of the nth customer. Define ∆n+1 = Dn+1 − Dn as the inter-departure time with ∆ being the inter- departure time in steady state. Then it is possible to show that under stability, E(∆) = 9.3. SINGLE-STATION AND SINGLE-CLASS QUEUES                                                31
E(I) + E(S) = E(T ) = 1/λ. Therefore the departure rate equals arrival rate (conservation
of flow of customers). In addition, let Cd2 = V ar(∆)/{E[∆]}2 , then
```
                   Cd2 = Ca2 + 2ρ2 Cs2 + 2ρ(1 − ρ) − 2λW (1 − ρ).
```
Note that Cd2 is in terms of W and hence approximations and bounds for W would yield the same for Cd2 .
Bounds for L, W and Cd2 for G/G/1 queue
First some bounds on W : Ca2 + ρ2 Cs2 W ≤              + E(S) 2λ(1 − ρ) ρ(2 − ρ)Ca2 + ρ2 Cs2 W ≤                      + E(S) 2λ(1 − ρ) ρ(Ca2 − 1 + ρ) + ρ2 Cs2 W ≥                         + E(S) if T is DFR 2λ(1 − ρ) ρ(Ca2 − 1 + ρ) + ρ2 Cs2 W ≤                         + E(S) if T is IFR 2λ(1 − ρ) where IFR and DFR are described subsequently. Note that ρ(2 − ρ) < 1, therefore the first
bound is always inferior to the second. Also IFR and DFR respectively denote increasing failure rate and decreasing failure rate random variables. Mathematically, the failure rate of
a positive valued random variable X is defined as h(x) = fX (x)/[1−FX (x)], where fX (x) and FX (x) are the probability density function and CDF of the random variable X. The reason they are called failure rate is because if X denotes the lifetime of a particular component,
then h(x) is the rate at which that component fails when it is x time units old. IFR and DFR imply that h(x) is respectively increasing and decreasing functions of x. Note that all random variables need not be IFR or DFR, they could be neither. Also the exponential
random variable has a constant failure rate.
We can also obtain bounds via the M/G/1 (disregarding Ca2 and using Poisson arrival 32                                                    CHAPTER 9. QUEUEING THEORY
process with mean rate λ arrival process) and G/M/1 (disregarding Cs2 and using exponen-
tially distributed service times with mean 1/µ) results. It is important to note that in order to use the G/M/1 results, the distribution of the inter-arrival times are needed, not just the mean and SCOV. See the table below with LB and UB referring to lower and upper bounds:
```
                                Ca2   Cs2   M/G/1 G/M/1

                                >1 >1        LB     LB
                                >1 <1        LB     UB
                                <1 >1        UB     LB

                                <1 <1        UB     UB
```
That means (see second result above) if Ca2 > 1 and Cs2 < 1 for the actual G/G/1 system,
then W using M/G/1 analysis would be a lower bound and correspondingly G/M/1 would
yield an upper bound.
```
 Next let us see what we have for L when T is DFR (although all bounds above for W
```
can be used by multiplying by λ)
```
               ρ(Ca2 − 1 + ρ) + ρ2 Cs2       ρ(2 − ρ)Ca2 + ρ2 Cs2
                                       +ρ≤L≤                      + ρ.
                      2(1 − ρ)                    2(1 − ρ)


 Finally some bounds on Cd2 :


                  Cd2 ≥ (1 − ρ)2 Ca2 + ρ2 Cs2 ,

                  Cd2 ≤ (1 − ρ)Ca2 + ρ2 Cs2 + ρ(1 − ρ) if T is DFR,

                  Cd2 ≥ (1 − ρ)Ca2 + ρ2 Cs2 + ρ(1 − ρ) if T is IFR.
```
9.3. SINGLE-STATION AND SINGLE-CLASS QUEUES                                                                                     33
Approximations for L, W and Cd2 for G/G/1 queue
The following are some approximations for L and Cd2 taken from Buzacott and Shanthikumar [2]. Approximations for W can be obtained by dividing L by λ. There are several other approximations available in the literature, many of which are empirical. Only a few are
presented here as follows:
Approx.                          L                                                        Cd2  2 ρ (1+Cs2 )        Ca2 +ρ2 Cs2                                           Ca2 +ρ2 Cs2                                                                       1            1+ρ2 Cs2          2(1−ρ) +ρ                  (1 − ρ2 )        1+ρ2 Cs2
ρ2 Cs2  2 ρ (1+Cs2 )        ρ(2−ρ)Ca2 +ρ2 Cs2                                                     (1−ρ2 )(2−ρ)+ρCs2 (1−ρ)2                                                                                                    2       2−ρ+ρCs2              2(1−ρ)
ρ 1 − ρ2 + ρ2 Cs2 + (Ca2 − 1)                     2−ρ+ρCs2 ρ2 (Ca2 +Cs2 )        2   2 3           2(1−ρ)
(1−C2a )Ca ρ + ρ                         (1 − ρ)(1 + ρCa2 )Ca2 + ρ2 Cs2
9.3.12   The G/G/m queue
Everything is similar to the G/G/1 queue explained before except that the number of servers
is m. Getting closed-form expressions was impossible for G/G/1, so naturally for G/G/m
there is no question. However, several researchers have obtained bounds and approximations for the G/G/m queue. In fact letting m = 1 for the G/G/m results would produce great
results for G/G/1. Notice that the traffic intensity ρ = λ/(mµ). The random variables S and T , as well as parameters Ca2 and Cs2 used in the following bounds and approximations have been defined in the G/G/1 system above.
• The Kingman upper bound: V ar(T ) + V ar(S)/m + (m − 1)/(m2 µ2 ) Wq ≤                                              . 2(1 − ρ)
• The Brumelle and Marchal lower bound: ρ2 Cs2 − ρ(2 − ρ) m − 1 (Cs2 + 1) Wq ≥                        −                . 2λ(1 − ρ)      m       2µ 34                                                      CHAPTER 9. QUEUEING THEORY
```
 • Under heavy traffic conditions, for the G/M/m systems,

                                      V ar(T ) + V ar(S)/m2
                               Wq ≈                         λ
                                             2(1 − ρ)

   and waiting time in the queue is distributed approximately according to an exponential
   distribution with mean 1/Wq . Note that “heavy traffic” implies that ρ is close to 1.

 • And finally,
                                        WM/M/m
                            WG/G/m ≈           WG/G/1 + E[S].
                                        WM/M/1
   In the above approximation, the subscript for W denotes the type of queue. For exaple

   WM/M/m implies the mean waiting time for the M/M/m queue using the same λ and

   µ as the G/G/m case.

 • There are several approximations available in the literature, many of which are empiri-

   cal. The most popular one is the following. Choose αm such that
                                       
                                          m
                                        ρ +ρ    if ρ > 0.7,
                                       
                                       
                                           2
                                 αm =    m+1
                                        ρ 2
                                                if ρ < 0.7.

   The waiting time in the queue is given by the approximation

                                                    Ca2 + Cs2
                                                !              !
                                   αm      1
                              Wq ≈                            .
                                    µ     1−ρ          2m
```
9.4      Single-Station and Multi-Class Queues
In the models considered so far there was only a single class of customers in the system. However there are several applications where customers can be differentiated into classes
and each class has its own characteristics. For example, consider a hospital emergency room. The patients can be classified into emergency, urgent and normal cases with varying arrival rates and service time requirements. Another example is a toll booth where the vehicles can 9.4. SINGLE-STATION AND MULTI-CLASS QUEUES                                                    35
be classified based on type (cars, buses, trucks, etc) and each type has its own arrival rate
and service time characteristics. There are several examples in production systems (routine maintenance versus break downs in repair shops) and communication systems (voice calls versus dial-up connection for Internet at a telephone switch) where entities must be classified
due to the wide variability of arrival rates and service times.
Having made a case for splitting traffic in queues into multiple classes, it is also important
to warn that unless absolutely necessary, due to the diffculty in analyzing such systems,
one should not classify. There are two situations where it does make sense to classify.
Firstly when the system has a natural classification where the various classes require their
own performance measures (for example in a flexible manufacturing system, if a machine
produces 3 types of parts and it is important to measure the in-process-inventory of each of
them individually, then it makes sense to model them as 3 classes). Secondly when the service
times are significantly different for the various classes that the distribution models would fit
better, then it makes sense (for example if the service times have a bi-modal distribution,
then classifying into two classes with uni-modal distribution for each class would possibly be
better).
The next question to ask is how are the different classes of customers organized at the single station. There are two waiting line structures:
(a) All classes of customers wait in the same waiting room. Examples: buffer in flexible manufacturing system, packets on a router interface, vehicles at a 1-lane road traffic
```
 light, etc. Service scheduling policies are: FCFS, priority, ROS, LCFS, etc.
```
(b) Each class has a waiting room of its own and all classes of customers of a particular class
```
 wait in the same waiting room. Examples: robots handling several machine buffers,
 class-based queueing in routers, vehicles at a toll plaza (electronic payments, exact
```
36                                                       CHAPTER 9. QUEUEING THEORY
```
   change and full service), etc. Service scheduling policies (especially when there is only

   a single server) across the classes typically are: priority, polling, weighted round-robin,
   etc.
```
Within a class, the two waiting line structures use FCFS usually (LCFS and others are also possible). If the waiting room is of infinite capacity and there is no switch-over time from
one queue to another, both (a) and (b) can be treated identically. However in the finite
waiting room case, they are different and in fact one of the design decisions is to figure out
the buffer sizes, admission/rejection rules, etc.
```
 For the multi-class queues, several design decisions need to be made. These include:


 • Assigning classes: how should the customers be classified? As alluded to before, it is

   critical especially when there is no clear cut classification, how customers should be

   classified and how many categories to consider.

 • Buffer sizing: what should the size of the buffers be or how should a big buffer be

   partitioned for the various classes? These decisions can be made either one time (static)

   or changed as the system evolves (dynamic).

 • Scheduling rule: how should the customers or entities by scheduled on the servers? For

   example FCFS, shortest expected processing time first (FCFS within a class), round-
   robin across the K classes, priority-based scheduling, etc. Sometimes these are “given”
   for the system and cannot be changed; other times these could be decisions that can be

   made.

 • Priority allocation: if priority-based scheduling rule is used, then how should priorities
   be assigned? In systems like the hospital emergency room, the priorities are clear. How-
   ever in many instances one has to trade off cost and resources to determine priorities.
```
9.4. SINGLE-STATION AND MULTI-CLASS QUEUES                                                      37
• Service capacity: how to partition resources such as servers (wholly or partially) among
```
 classes? For example in a call center handling customers that speak different languages
 and some servers being multi-lingual, it is important to allocate servers to appropriate
 queues. Some times these capacity allocations are made in a static manner and other

 times dynamically based on system state.
```
There are several articles in the literature that discuss various versions of the above
design problems. In this chapter we assume that the following are known or given: there
are R classes already determined, infinite buffer size, scheduling rule already determined
and a single server that serves customers one at a time. For such a system we first describe
some general results for the G/G/1 case next and describe specific results for the M/G/1
case subsequently. Most of the results are adapted from Wolff [10] with possibly different
notation.
9.4.1   Multi-class G/G/1 queue: general results
Consider a single station queue with a single server that caters to R classes of customers.
Customers belonging to class i (i ∈ {1, 2, . . . , R}) arrive into the system at a mean rate λi and the arrival process is independent of other classes, but is also independent and identically distributed within a class. Customers belonging to class i (i ∈ {1, 2, . . . , R}) require an
average service time of 1/µi . Upon completion of service, the customers depart the system. We assume that the distribution of inter-arrival times and service times are known for each class. However notice that the scheduling policy (i.e. service discipline) has not yet been
specified. We describe some results that are invariant across scheduling policies (or at least a subset of policies).
For these systems, except for some special cases, it is difficult to obtain performance 38                                                         CHAPTER 9. QUEUEING THEORY
measures such as “distribution” of waiting time and queue length like in the single class
cases. Therefore we concentrate on obtaining average waiting time and queue length. Let Li and Wi be the mean queue length and mean waiting time for class i customers. Irrespective of the scheduling policy, Little’s law holds for each class, so for all i ∈ [1, R],
```
                                       Li = λi W i .
```
That means that one can think of each class as a mini system in itself. Also, similar results
can be derived for Liq and Wiq which respectively denote the average number waiting in
queue (not including customers at servers) and average time spent waiting before service. In
particular, for all i ∈ [1, R],
```
                                    Liq = λi Wiq
                                                       1
                                    Wi = Wiq +
                                                       µi
                                    Li = Liq + ρi
```
where
```
                                       ρi = λi /µi .
```
In addition, L and W are the overall mean number of customers and mean waiting time
averaged over all classes. Note that L = L1 + L2 + . . . + LR and if λ = λ1 + λ2 + . . . + λR , the net arrival rate, then W = L/λ. For the G/G/1 case with multiple classes, more results can be derived for a special class of scheduling policies called work-conserving disciplines which
we describe next.
Work Conserving Disciplines under G/G/1
We now concentrate on a subset of service scheduling policies (i.e. service disciplines) called work conserving disciplines where more results for the G/G/1 queue can be obtained. In 9.4. SINGLE-STATION AND MULTI-CLASS QUEUES                                                   39
fact many of these results have not been explained in the single class in the previous sections
case but by letting R = 1, they can easily be accomplished.
The essence of work conserving disciplines is that the system workload at every instant of time remains unchanged over all work conserving service scheduling disciplines. Intuitively
this means that the server never idles and does not do any wasteful work. The server continuously serves customers if there are any in the system. For example, FCFS, LCFS
and ROS are work conserving. Certain priority policies that we will see later such as non-
preemptive and pre-emptive resume policies are also work conserving. There are policies
that are non-work-conserving such as the preemptive repeat (unless the service times are
exponential). Usually when the server takes a vacation from service or if there is a switch over
time (or set up time) during moving from classes, unless those can be explicitly accounted
for in the service times, are non-work conserving.
To describe the results for the work conserving disciplines, consider the notation used in
Section 9.4.1 above. Define ρ, the overall traffic intensity, as R X ρ=           ρi . i=1
An R-class G/G/1 queue with a work conserving scheduling discipline is stable if
```
                                            ρ < 1.
```
In addition, when a G/G/1 system is work conserving, the probability that the system is emplty is 1 − ρ.
Let Si be the random variable denoting the service time of a class i customer. Then we have the second moment of the overall service time as R 1X E[S 2 ] =         λi E[Si2 ]. λ i=1
We now present two results that are central to work conserving disciplines. These results 40                                                         CHAPTER 9. QUEUEING THEORY
were not presented for the single-class case (easily doable by letting R = 1).
Result 7 If the G/G/1 queue is stable, then when the system is in steady state, the expected remaining service time at an arbitrary time in steady state is λE[S 2 ]/2.
```
 Since the total amount of work remains a constant across all work-conserving disciplines,
```
and the above result represents the average work remaining for the customer at the server,
the average work remaining due to all the customers waiting would also remain a constant
across work conserving discipline. That result is described below.
Result 8 Let Wiq be the average waiting time in the queue (not including service) for a class
i customer, then the expression R X ρi Wiq i=1
is a constant over all work conserving disciplines,
However, quantities such as L, W , Li and Wi (and the respective quantities with the q sub-
script) will depend on the service scheduling policies. It is possible to derive these expressions
in closed form for M/G/1 queues which we describe next. The HOM software [8] can be used for numerical analysis of various scheduling policies for relatively general multiclass traffic.
9.4.2     M/G/1 Queue with Multiple Classes
Consider a special case of the G/G/1 queue with R classes where the arrival process is P P (λi ) for class i (i = 1, 2, . . . , R). The service times are iid with mean E[Si ] = 1/µi ,
second moment E[Si2 ] and CDF Gi (·) for class i (i = 1, 2, . . . , R) and ρi = λi /µi . We present results for three work-conserving disciplnes: FCFS, non-preemptive priority and preemptive resume priority. 9.4. SINGLE-STATION AND MULTI-CLASS QUEUES                                                 41
Multi-class M/G/1 with FCFS
In this service scheduling scheme, the customers are served according to FCFS. None of the classes receive any preferential treatment. The analysis assumes that all the R classes in some sense can be aggregated into one class since there is no differentiation. Hence the net
arrival process is P P (λ) with λ = λ1 + λ2 + . . . + λR . Let S be a random variable denoting the “effective” service time for an arbitrary customer. Then R 1X G(t) = P (S ≤ t) =               λi Gi (t), λ i=1 R 1   1X E[S] =       =       λi E[Si ], µ   λ i=1 R 2        2    1X  2 E[S ] = σ + 1/µ =       λi E[Si2 ], λ i=1 ρ = λE[S].
Assume that the system is stable. Then using standard M/G/1 results with X(t) being
the total number of customers in the system at time t, we get when ρ < 1,
```
                                             1 λ2 E[S 2 ]
                                L = ρ+                    ,
                                             2 1−ρ
                               W = L/λ,

                               Wq = W − 1/µ,
                                        1 λ2 E[S 2 ]
                                Lq =                 .
                                        2 1−ρ
```
The expected number of class i customers in the system (Li ) as well as in the queue (Liq )
and the expected waiting time in the system for class i (Wi ) as well as in the queue (Liq ) are given by:
```
                                                 1 λE[S 2 ]
                               Wiq = Wq =                   ,
                                                 2 1−ρ
                               Liq = λi Wiq ,
```
42                                                             CHAPTER 9. QUEUEING THEORY
```
                                 Li = ρi + Liq ,

                                Wi = Wiq + 1/µi .
```
M/G/1 with Non-preemptive priority
Here we consider priorities among the various classes. For the following analysis assume
that class 1 has highest priority and class R has the lowest. Service discipline within a
class is FCFS. The server always starts serving a customer of the highest class among those
waiting for service, and the first customer that arrived within that class. However the
server completes serving a customer before considering who to serve next. The meaning of
non-preemptive priority means that a customer in service does not get preempted while in
service by another customer of high priority (however pre-emption does occur while waiting).
Assume that the system is stable.
```
 Let αi = ρ1 + ρ2 + . . . + ρi with α0 = 0. Then we get the following results:
                                        R
                                              λj E[Sj2 ]
                                        X
                                    1
                                    2
                                        j=1
                    E[Wiq ] =                               for 1 ≤ i ≤ R,
                                 (1 − αi )(1 − αi−1 )
                     E[Lqi ] = λi E[Wiq ],

                        Wi = E[Wiq ] + E[Si ],

                         Li = E[Lqi ] + ρi .
```
Sometimes performance measures for individual classes are required and other times aggre-
gate performance measures across all classes. The results for the individual classes can also be used to obtain the overall or aggregate performance measures as follows:
```
                                L = L 1 + L2 + . . . + LR ,

                              W = L/λ,
```
9.4. SINGLE-STATION AND MULTI-CLASS QUEUES                                                      43
```
                             Wq = W − 1/µ,

                              Lq = λWq .
```
Note: In the above analysis we assume that we are given which class should get the highest priority, second highest, etc. However, if we need to determine an optimal way of assigning priorities, one method is now provided. If you have R classes of customers and it
costs the server Cj per unit time a customer of class j spends in the system (holding cost
for class j customer), then in order to minimize the total expected cost per unit time in
the long run, the optimal priority assignment is to give class i higher priority than class j
if Ci µi > Cj µj . In other words, sort the classes in the decreasing order of the product Ci µi
and assign first priority to the largest Ci µi and the last priority to the smallest Ci µi over all
i. This is known as the Cµ rule. Also note that if all the Ci values were equal, then this
policy reduces to “serve the customer with the smallest expected processing time first”.
M/G/1 with Preemptive resume priority
A slight modification to the M/G/1 non-preemptive priority considered above, is to allow
preemption during service. During the service of a customer if another customer of higher
priority arrives, then the customer in service is preempted and service begins for this new high priority customer. When the pre-empted customer returns to service, service resumes
from where it was preempted. This is a work-conserving discipline (however if the service has
to start from the beginning which is called preemptive repeat, then it is not work conserving because the server wasted some time serving). Here we consider the case where upon arrival,
customer of class i can preempt a customer of class j in service if j > i. Also the total
service time is unaffected by the interruptions, if any. Assume that the system is stable.
The waiting time of customers of class i is unaffected by customers of class j if j > i. 44                                                           CHAPTER 9. QUEUEING THEORY
Thus class 1 customers face a standard single-class M/G/1 system with arrival rate λ1
and service time distribution G1 (·). In addition, if only the first i classes of customers are considered, then the processing of these customers as a group is unaffected by the lower priority customers. The crux of the analysis is in realizing that the work content of this
system (with only the top i classes) at all times is the same as an M/G/1 queue with FCFS and top i classes due to the work conserving nature. Therefore using the results for work-conserving systems, the performance analysis of this system is done.
```
 Now consider an M/G/1 queue with only the first i classes and FCFS service. The net
```
arrival rate is
```
                                  λ(i) = λ1 + λ2 + . . . + λi ,
```
the average service times is i 1    X λj E[Sj ] =             , µ(i) j=1 λ(i) and the second moment of service times is i λj E[Sj2 ] S 2 (i) = X . j=1   λ(i) prp Also let ρ(i) = λ(i)/µ(i). Let Wjq  be the waiting time in the queue for class j customers
under pre-emptive resume policy. Using the principle of work conservation (see Result 8), i X         prp              λ(i)S 2 (i) ρj Wjq  = ρ(i)                    . j=1                    2(1 − λ(i)/µ(i))
Notice that the left hand side of the above expression is the first i classes under pre-emptive resume and the right hand side being FCFS with only the first i classes of customers. Now, we can recursively compute W1q , then W2q , and so on till WRq via the above equations for
i = 1, 2, . . . R.
```
 Other average measures for the pre-emptive resume policy can be obtained as follows:

                                  Wiprp = Wiqprp + E[Si ],
```
9.5. MULTI-STATION AND SINGLE-CLASS QUEUES                                                  45
```
                               Lprp
                                i   = λi Wiprp ,

                               Lprp
                                iq  = Lprp
                                       i   − ρi .
```
Sometimes performance measures for individual classes are required and other times ag- gregate performance measures across all classes. The results for the individual classes can
also be used to obtain the overall performance measures as follows:
```
                          Lprp = Lprp  prp          prp
                                  1 + L2 + . . . + LR ,


                         W prp = Lprp /λ,

                         Wqprp = W prp − 1/µ,

                          Lprp
                           q   = λWqprp .
```
9.5    Multi-Station and Single-Class Queues
So far we have only considered single stage queues. However in practice there are several
systems where customers go from one station (or stage) to other stations. For example, in a theme park the various rides are the different stations and customers wait in lines at
each station and randomly move to other stations. Several engineering systems such as production, computer-communication and transportation systems can also be modeled as queueing networks.
In this section we only consider single class queueing networks. The network is analyzed by considering each of the individual stations one by one. Therefore the main technique
would be to decompose the queueing network into individual queues or stations and develop
characteristics of arrival processes for each individual station. Similar to the single station case, here too we start with networks with Poisson arrivals and exponential service times, 46                                                       CHAPTER 9. QUEUEING THEORY
and then eventually move to more general cases. There are two types of networks: open
queueing networks (customers enter and leave the networks) and closed queueing networks (the number of customers in the networks stay a constant).
9.5.1   Open Queueing Networks: Jackson Network
A Jackson Network is a special type of open queueing network where arrivals are Poisson and
service times are exponential. In addition, a queueing network is called a Jackson network
if it satisfies the following assumptions:
It consists of N service stations (nodes).
There are si servers at node i (1 ≤ si ≤ ∞), 1 ≤ i ≤ N .
Service times of customers at node i are iid exp(µi ) random variables. They are inde-
pendent of service times at other nodes.
There is infinite waiting room at each node.
Externally, customers arrive at node i in a Poisson fashion with rate λi . All arrival
processes are independent of each other and the service times. At least one λi must be non-zero.
When a customer completes service at node i, he or she or it departs the system with
probability ri or joins the queue at node j with probability pij . Here pii > 0 is allowed. N X It is required that ri +         pij = 1 as all customers after completing service at node j=1 i either depart the system or join another node. The routing of a customer does not
depend on the state of the network.
Let P = [Pij ] be the routing matrix. Assume that I − P is invertible, where I is an 9.5. MULTI-STATION AND SINGLE-CLASS QUEUES                                                       47
N × N identity matrix. The I − P matrix is invertible if there is at least one node from
where customers can leave the system.
To analyze the Jackson network, as mentioned earlier, we decompose the queueing network
into the N individual nodes (or stations). The results are adapted from Kulkarni [7]. In steady state, the total arrival rate into node j (external and internal) is denoted by aj and is given by N X aj = λ j +               ai pij      j = 1, 2, . . . , N. i=1
Let a = (a1 , a2 , . . . , aN ). Then a can be solved as
```
                                                 a = λ(I − P )−1 .
```
The following results are used to decompose the system: (a) the departure process from an
M/M/s queue is a Poisson process; (b) the superposition of Poisson process forms a Poisson
process; and (c) Bernoulli (i.e. probabilistic) splitting of Poisson processes forms Poisson
processes. Therefore the resultant arrival into any node or station is Poisson. Then we can
model node j as an M/M/sj queue with P P (aj ) arrivals, exp(µj ) service and sj servers (if the stability condition at each node j is satisfied, i.e. aj < sj µj ). Hence it is possible to
obtain the steady state probability of having n customers in node j as                 n 1        aj      n!       µj φj (0)             if 0 ≤ n ≤ sj − 1 φj (n) =                    aj n 1           n−s         µj φj (0)   if n ≥ sj sj ! s j j 
```
                                                                               −1
              sj −1 
                        1
                                   
                                        (aj /µj )sj    1
                           (aj /µj )n +
                X
```
where φj (0) =                                                       . n=0     n!                 sj ! 1 − aj /(sj µj )
Now looking back into the network as a whole, let Xi be the steady state number of customers in node i. Then it is possible to show that
```
            P {X1 = x1 , X2 = x2 , . . . , XN = xN } = φ1 (x1 )φ2 (x2 ) . . . φN (xN ).
```
48                                                               CHAPTER 9. QUEUEING THEORY
The above form of the joint distribution is known as product form. In steady state, the queue
lengths at various nodes are independent random variables. Therefore what this implies is that each node (or station) in the network behaves as if it is an independent M/M/s queue. Hence each node j can be analyzed as an independent system and performance measures
can be obtained.
```
 Specifically, it is possible to obtain performance measures at station j such as the average
```
number of customers (Lj ), average waiting time (Wj ), time in queue not including service
(Wjq ), number in queue not including service (Ljq ), distribution of waiting time (Fj (x)), and
all other measures using the single station M/M/s queue analysis in Section 9.3.2.
```
 Besides the Jackson network, there are other Product-form Open Queueing Networks.
```
The state dependent service rate and the state dependent arrival rate problems are two
cases when product-form solution exists.
State dependent service
Assume that the service rate at node i when there are n customers at that node is given by
µi (n) with µi (0) = 0. Also assume that the service rate does not depend on the states of the remaining nodes. Then define the following: φi (0) = 1 and
```
                                          n
                                                         !
                                          Y      ai
                               φi (n) =                      n≥1
                                          j=1   µi (j)
```
where aj is as before, the effective arrival rate into node j.
```
 The steady state probabilities are given by

                                                                   N
                                                                   Y
                   P {X1 = x1 , X2 = x2 , . . . , XN = xN } = c          φi (xi ),
                                                                   i=1
```
9.5. MULTI-STATION AND SINGLE-CLASS QUEUES                                                                  49
where the normalizing constant c is (N (∞                    ))−1 Y X c=                  φi (n)            . i=1   n=0
Using the above joint distribution it is possible to obtain certain performance measures. However one of the difficulties is to obtain the normalizing constant. Once that is done, the
marginal distribution at each node (or station) can be obtained. That can be used to get the distribution of the number of customers in the system as well as the mean (and even
higher moments). Then using Little’s law, the mean waiting time can also be obtained.
State dependent arrivals and service
In a fashion similar to the case of state dependent service, the analysis of state dependent
arrivals and service can be extended. Let λ(n) be the total arrival rate to the network as a
whole when there are n customers in the entire network. Assume that ui is the probability
that an incoming customer joins node i, independently of other customers. Therefore external
arrivals to node i are at rate ui λ(n). The service rate at node i when there are ni customers
at that node is given by µi (ni ) with µi (0) = 0.
Let bi be the unique solution to N X bj = uj +             bi pij . i=1
Define the following: φi (0) = 1 and n ! Y      bi φi (n) =                         for n ≥ 1. j=1   µi (j) N X Define x̂ =         xi . The steady state probabilities are given by i=1
```
                                                                         N
                                                                         Y                x̂
                                                                                          Y
                  P {X1 = x1 , X2 = x2 , . . . , XN = xN } = c                 φi (xi )         λ(j),
                                                                         i=1              j=1
```
50                                                               CHAPTER 9. QUEUEING THEORY
where the normalizing constant c is                                −1 N X Y                  x̂ Y          c=            φi (xi )         λ(j)     . x i=1              j=1
9.5.2      Closed Queueing Networks (exponential service times)
Closed queueing networks are networks where there are no external arrivals to the system and
no departures from the system. They are popular in population studies, multiprogrammed
computer systems, window flow control, Kanban, etc. It is important to note that the
number of customers being a constant is essentially what is required. This can happen if a
new customer enters the network as soon as an existing customer leaves (a popular scheme
in just-in-time manufacturing). Most of the results are adapted from Kulkarni [7]. We need
a few assumptions to analyse these networks:
The network has N service stations and a total of C customers.
The service rate at node i, when there are n customers in that node is µi (n) with
µi (0) = 0 and µi (n) > 0 for 1 ≤ n ≤ C.
When a customer completes service at node i, he/she/it joins node j with probability
pij .
Let the routing matrix P = [pij ] be such that it is irreducible. That means, it is possible to reach every node from every other node in one or more steps or hops. Define π =
(π1 π2 . . . πN ) such that N X π = πP      and              πi = 1. i=1
Indeed the P matrix is a stochastic matrix, which is a lot similar to the transition probability
matrix of DTMCs. However it is important to note that nothing is modeled as a DTMC. 9.5. MULTI-STATION AND SINGLE-CLASS QUEUES                                                    51
Define the following: φi (0) = 1 and n ! Y      πi φi (n) =                      n≥1 j=1   µi (j) The steady state probabilities are given by N Y P {X1 = x1 , X2 = x2 , . . . , XN = xN } = G(C)                φi (xi ), i=1
where the normalizing constant G(C) is chosen such that X P (X1 = x1 , X2 = x2 , . . . , XN = xN ) = 1. x1 ,x2 ,...,xN
Note that for this problem, similar to the two previous product-form cases, the difficulty
arises is computing the normalizing constant. In general it is not computationally trivial.
Some additional results can be obtained such as the Arrival Theorem explained below.
Result 9 In a closed product form queueing network, for any x, the probability that x jobs
are seen at the time of arrival to node i when there are C jobs in the network is equal to the
probability that there are x jobs at this node with one less job in the network (i.e. C − 1).
This gives us the relationship between the arrival time probabilities and steady-state proba-
bilities. If πij (C) denotes the probability that in a closed-queueing network of C customers,
an arriving customer into node i sees j customers ahead of him/her/it in steady state. Also, if pij (C − 1) denotes the probability that in a “hypothetical” closed-queueing network of
C − 1 customers, there are j customers in node i in steady state. Result 9 states that
```
                                        πij (C) = pij (C − 1).
```
Single Server Closed Queueing Networks
Assume that for all i, there is a single server at node i with service rate µi . Then the mean performance measures can be computed without going through the computation of 52                                                     CHAPTER 9. QUEUEING THEORY
the normalizing constant. Define the following:
```
 • Wi (k): Average waiting time in node i when there are k customers in the network;


 • Li (k): Average number in node i when there are k customers in the network;


 • λ(k): Overall throughput of the network when there are k customers in the network.



 Initialize Li (0) = 0 for 1 ≤ i ≤ N . Then for k = 1 to C, iteratively compute for each i

                                      1
                             Wi (k) =    [1 + Li (k − 1)],
                                      µi
                                            k
                               λ(k) = N             ,
                                      X
                                          ai Wi (k)
                                          i=1
                              Li (k) = λ(k)Wi (k)ai .
```
The first of the above 3 equations comes from the Arrival Theorem (Result 9). The second
and third come from Little’s law applied to the network and a single node respectively.
9.5.3     Algorithms for Non-product-form Networks
The product form for the joint distribution enables one to analyze each node independently.
When the inter-arrival times or service times are not exponential, then a non-product form emerges. We will now see how to develop approximations for these non-product-form net- works. We present only one algorithm here, namely the diffusion approximation. However
the literature is rich with several others such as the maximum entropy method, QNA for single class, etc. We now illustrate the diffusion approximation algorithm as described in Bolch et al [1]. 9.5. MULTI-STATION AND SINGLE-CLASS QUEUES                                                53
Diffusion Approximation: Open Queueing Networks
Key Idea: Substitute the discrete process {Xi (t), t ≥ 0} that counts the number in the node i, by a continuous diffusion process. Thus a product-form approximation can be obtained that works well under heavy traffic (i.e. traffic intensity in each node is
above 0.95 at least).
Assumptions: Single server at each node. Service time at server i has mean 1/µi and
SCOV CS2i . There is a single stream of arrivals into the network with inter-arrival times
having a mean of 1/λi and SCOV CA2 . There is a slight change of notations for the
routing probabilities (consider the outside world as node 0):
```
(a) if i > 0 then pij is the probability of going from node i to node j upon service

    completion in node i;

(b) if i = 0 then p0j is the probability that an external arrival joins node j;

(c) if j = 0 then pi0 is the probability of exiting the queueing network upon service

    completion in node i.
```
The Algorithm:
(a) Obtain visit ratios aj for all 1 ≤ j ≤ N by solving N X aj =          pij ai + p0j , i=1
```
with a0 = 1. Then for 1 ≤ i, j ≤ N , if P = [pij ] an N × N matrix, then a =

[a1 a2 . . . aN ] = [p01 p02 . . . p0N ][I − P ]−1 .
```
(b) For all 1 ≤ i ≤ N , compute the following (assume CS20 = CA2 ): N CA2 i = 1 +             (CS2j − 1)p2ji aj /ai , X
```
                                               j=0
                                          λai
                                ρi =          ,
                                          µi
```
54                                                                  CHAPTER 9. QUEUEING THEORY "                          # −2(1 − ρi ) θi   = exp                 , CA2 i ρi + CS2i   1−ρ                              if xi = 0,   i φi (xi ) =  ρi (1 − θi )θixi −1              if xi > 0.  
```
 (c) The steady state joint probability is
                                                          N
                                                          Y
                                             p(x) =             φi (xi ).
                                                          i=1

 (d) The mean number of customers in node i is
                                                            ρi
                                                Li =             .
                                                          1 − θi
```
Diffusion Approximation: Closed Queueing Networks
All the parameters are identical to the open queueing network case. There are C customers
in the closed queueing network. There are two algorithms, one for large C and other for
small C.
Algorithm Bottleneck (for large C)
(a) Obtain visit ratios aj for all 1 ≤ j ≤ N by solving N X aj =             pij ai . i=1
```
  As there will not be a unique solution, one can normalize by a1 + a2 + . . . + aN = 1.
```
(b) Identify the bottleneck node b as the node with the largest ai /µi value among all i ∈ [1, N ].
(c) Set ρb = 1. Using the relation ρb = λab /µb , obtain λ = µb /ab . Then for all i 6= b, obtain ρi = λai /µi .
(d) Follow the open queueing network algorithm now to obtain for all i 6= b, CA2 i , θi
```
  and φi (xi ).
```
9.6. MULTI-STATION AND MULTI-CLASS QUEUES                                                   55
```
  (e) Then the average number of customers in node i (i 6= b) is

                                                      ρi
                                             Li =
                                                    1 − θi
                      X
      and Lb = C −           Li .
                      i6=b
```
Algorithm MVA (for small C):
Consider MVA for product-form closed queueing networks (see Section 9.5.2). Use that analysis and iteratively compute for all 1 ≤ k ≤ C, the quantities Wi (k), λi (k) and
Li (k). Assume overall throughput λ = λ(C). Then follow the open queueing network
algorithm (in Section 9.5.3).
9.6     Multi-Station and Multi-Class Queues
Consider an open queueing network with multiple classes where the customers are served
according to FCFS. To obtain performance measures we use a decomposition technique. For
that, we first describe the problem setting, develop some notation and illustrate an algorithm.
9.6.1    Scenario
We first describe the setting, some of which are underlying assumptions needed to carry out the analysis.
There are N service stations (nodes) in the open queueing network. The outside world is denoted by node 0 and the others 1, 2, . . . , N .
There are mi servers at node i (1 ≤ mi ≤ ∞), for 1 ≤ i ≤ N .
The network has R classes of traffic and class switching is not allowed. 56                                                                 CHAPTER 9. QUEUEING THEORY
Service times of class r customers at node i are iid with mean 1/µi,r and SCOV CS2i,r .
The service discipline is FCFS.
There is infinite waiting room at each node.
Externally, customers of class r arrive at node i according to a general interarrival time with mean 1/λ0i,r and SCOV CA2 i,r .
When a customer of class r completes service at node i, he or she or it joins the queue
at node j (j ∈ [0, N ]) with probability pij,r .
After verifying that the above scenario (and assumptions) are applicable, the next task is to
obtain all the input parameters for the model described above, i.e. for each i ∈ [1, N ] and
r ∈ [1, R], mi , 1/µi,r , CS2i,r , 1/λ0i,r , CA2 i,r , pij,r (for j ∈ [0, N ]).
9.6.2     Notation
Before describing the algorithm, some of the notations are in Table 9.4 for easy reference. A few of the notations are inputs to the algorithm (as described above) and others are derived
in the algorithm. The algorithm is adapted from Bolch et al [1] albeit with different set of notations. The reader is also encouraged to refer to Bolch et al [1] for further insights into the algorithm.
9.6.3     Algorithm
The decomposition algorithm essentially breaks down the network into individual nodes and analyzes each node as an independent GI/G/s queue with multiple classes (note that this is only FCFS and hence handling multiple classes is straightforward). For the GI/G/s analysis, 9.6. MULTI-STATION AND MULTI-CLASS QUEUES                                                 57
N         Total number of nodes
Node 0 Outside world R         Total number of classes
λij,r     Mean arrival rate from node i to node j of class r
λi,r      Mean arrival rate to node i of class r (or mean departure rate from node i of class r) pij,r     Fraction of traffic of class r that exit node i and join node j
λi        Mean arrival rate to node i
ρi,r      Utilization of node i due to customers of class r ρi        Utilization of node i µi        Mean service rate of node i
CS2i      SCOV of service time of node i 2 Cij,r     SCOV of time between two customers going from node i to node j
CA2 i,r   SCOV of class r inter arrival times into node i
CA2 i     SCOV of inter arrival times into node i 2 CD i SCOV of inter departure times from node i
```
                       Table 9.4: Notation used in algorithm
```
we require for each node and each class the mean arrival and service rates as well as the SCOV of the inter arrival times and service times. The bulk of the algorithm in fact is to obtain them. There are three situations where this becomes hard: when multiple streams are
merged (superposition), when traffic flows through a node (flow), and, when a single stream is forked into multiple streams (splitting). For convenience, we assume that just before entering a queue, the superposition takes place which results in one stream. Likewise we
assume that upon service completion, there is only one stream which gets split into multiple streams. There are 3 basic steps in the algorithm (a software developed by Kamath [6] uses the algorithm and refinements; it can be downloaded for free and used for analysis). 58                                                                        CHAPTER 9. QUEUEING THEORY
Step 1: Calculate the mean arrival rates, utilizations and aggregate service rate parameters
using the following:
```
               λij,r = λi,r pij,r ,
                                          N
                                          X
                λi,r = λ0i,r +                  λj,r pji,r ,
                                          j=1
                             R
                             X
                   λi =            λi,r ,
                             r=1
                              λi,r
                   ρi,r =            ,
                             mi µi,r
                             R
                             X
                    ρi =           ρi,r       (condition for stability ρ1 < 1 ∀i) ,
                             r=1
                                          1               λi
                   µi =      R
                                                      =      ,
                             X  λi,r 1                    ρi
                             r=1 λi mi µi,r
                                      R
                                                                 !2
                                        λi,r            µi
                CS2i                                                  (CS2i,r + 1).
                                      X
                       = −1 +
                                      r=1 λi           mi µi,r
```
Step 2: Iteratively calculate the coefficient of variation of inter-arrival times at each node.
Initialize all Cij,r = 1 for the iteration. Then until convergence perform (i), (ii) and (iii)
cyclically.
(i) Superposition (aggregating customers from all nodes j and all classes r the SCOV of
```
 inter-arrival time into node i):
                                                            N
                                                       1 X
                                       CA2 i,r =              C 2 λj,r pji,r ,
                                                      λi,r j=0 ji,r
                                                            R
                                                        1 X
                                              CA2 i =         C 2 λi,r .
                                                        λi r=1 Ai,r
```
(ii) Flow (departing customers from node i have inter-departure time SCOV as a function
```
 of the arrival times, service times and traffic intensity into node i):

                             2                ρ2i (CS2i − 1)
                            CD   =1+               √         + (1 − ρ2i )(CA2 i − 1).
                               i
                                                      mi
```
9.7. CONCLUDING REMARKS                                                                      59
(iii) Splitting (computing the class-based SCOV for class r customers departing from node
```
   i and arriving at node j):
                                     2                  2
                                    Cij,r = 1 + pij,r (CD i
                                                            − 1).
```
Note that the splitting formula is exact if the departure process is a renewal process. How- ever, the superposition and flow formulae are approximations. Several researchers has pro- vided expressions for the flow and superposition. The above is from Ward Whitt’s QNA
[9].
Step 3: Obtain performance measures such as mean queue length and mean waiting times
using standard GI/G/m queues. Treat each queue as independent. Choose αmi such that  mi  ρi +ρi        if ρi > 0.7,   2 αmi =      mi +1  ρi2 if ρi < 0.7.  
Then the mean waiting time for class r customers in the queue (not including service) of
node i is approximately
```
                                                          CA2 i + CS2i
                                                    !                    !
                                αmi          1
                          Wiq ≈                                              .
                                 µi        1 − ρi             2mi
```
Notice that for all classes r at node i, Wiq is the waiting time in the queue. Other performance
measures at node i and across the network can be obtained using standard relationships.
9.7      Concluding Remarks
In this chapter we presented some of the fundamental scenarios and results for single as well
as multi-class queueing systems and networks. However, this by no means does justice to the vast amount of literature available in the field as the chapter has barely scratched the surface of queueing theory. But with this background it should be possible to read through relevant 60                                                      CHAPTER 9. QUEUEING THEORY
articles and books that model several other queueing systems. In a nutshell, queueing theory
can be described as an analytical approach for system performance analysis. There are other approaches for system performance analysis such as simulations. It is critical to understand and appreciate situations when it is more appropriate to use queueing theory as well as
situations where one is better off using simulations.
```
 Queueing theory is more appropriate when: (a) several what-if situations need to be
```
analyzed expeditiously, viz. what happens if the arrival rate doubles, triples, etc.; (b) insights
into relationship between variables are required, viz. how is the service time related to waiting
time; (c) to determine best course of action for any set of parameters, viz. is it always better
to have one queue with multiple servers than one queue for each server; (d) formulae are
needed to plug into optimization routines, viz. to insert into a non-linear program the queue
length must be written as a function to optimize service speed. Simulations on the other
hand are more appropriate when: (a) system performance measures are required for a single
set of numerical values; (b) performance of a set of given policies need to be evaluated
numerically; (c) assumptions needed for queueing models are unrealistic (which is the most
popular reason for using simulations). Having said that, in practice it is not uncommon to
use a simulation model to verify analytical results from queueing models or use analytical
models for special cases to verify simulations.
```
 Another important aspect, especially for practitioners, is the trade off between using
```
physics versus phychology. Queueing theory in general and this chapter in particular deals with the physics of waiting lines or queues. One should realize that the best solution is not
necessarily one that uses physics of queues but maybe some phychological considerations. A classic example is a consultant who was approached by a hotel where customers were complaining about how long they waited to get to their rooms using the elevators. Instead
of designing a new system with more elevators (and a huge cost thereby), the consultant 9.7. CONCLUDING REMARKS                                                                   61
simply advised placing mirrors near the elevator and inside the elevator. By doing that,
although the actual time in the system does not improve, but the perceived time surely does as the customers sometimes do not realize they are waiting while they busily stare at the mirrors!
From a research standpoint, there are several unsolved problems today and a few of them are described below. For the single-class and single-station systems issues such as: long-
range dependent arrivals and service, time-dependent arrival and service rates, non-identical
servers, and time varying capacity and number of servers have received limited attention. For
the multi-class and single-station queues policies for scheduling customers especially when
some classes have heavy-tailed service times (and there are more than one servers) are being
actively pursued from a research standpoint. For the single-class and multi-station queues,
the situation where arrival and service rates at a node depend on states of some of the other
nodes has not been explored. For the multi-class and multi-station case, especially with
re-entrant lines, performance analysis is being pursued for policies other than FCFS (such
as pre-emptive and non-preemptive priority).
Acknowledgements
The author would like to thank the anonymous reviewers for their comments and suggestions that significantly improved the content and presentation of this book chapter. The author
is also grateful to Prof. Ravindran for considering him to write this chapter. 62                                                     CHAPTER 9. QUEUEING THEORY
References
[1] G. Bolch, S. Greiner, H. de Meer and K.S. Trivedi. Queueing Networks and Markov Chains. 1st Edition, John Wiley and Sons Inc., NY, 1998. [2] J. A. Buzacott and J.G. Shanthikumar. Stochastic Models of Manufacturing Systems.
```
 Prentice-Hall, New York 1992.
```
[3] D. Gross and C. M. Harris. Fundamentals of Queueing Theory. 3rd Ed., John Wiley
```
 and Sons Inc., NY, 1998
```
[4] M. Hlynka. Queueing Theory Page. http://www2.uwindsor.ca/˜hlynka/queue.html.
[5] M.       Hlynka.                     List    of        Queueing     Theory    Software.
```
 http://www2.uwindsor.ca/˜hlynka/qsoft.html
```
[6] M.     Kamath.              Rapid      Analysis   of     Queueing   Systems   Software.
```
 http://www.okstate.edu/cocim/raqs/
```
[7] V. G. Kulkarni. Modeling and Analysis of Stochastic Systems. Texts in Statistical
```
 Science Series. Chapman and Hall, Ltd., London, 1995.
```
[8] M.    Moses,         S.   Seshadri     and   M.    Yakirevich.         HOM    Software
```
 http://www.stern.nyu.edu/HOM
```
[9] W. Whitt. The Queueing Network Analyzer. The Bell System Technical Journal, 62, 9, pp. 2779-2815, 1983. [10] R. W. Wolff. Stochastic Modeling and the Theory of Queues. Prentice Hall, Englewood
```
 Cliffs, N.J., 1989
```