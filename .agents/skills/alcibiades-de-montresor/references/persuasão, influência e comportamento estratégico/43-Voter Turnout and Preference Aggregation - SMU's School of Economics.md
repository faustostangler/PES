> Source: https://economics.smu.edu.sg/sites/economics.smu.edu.sg/files/economics/pdf/Seminar/2016/20160921_Watanabe.PDF

Voter Turnout and Preference Aggregation∗ 
Kei Kawai† 
University of California at Berkeley 
Yuta Toyama‡ 
Northwestern University 
Yasutora Watanabe§ 
Hong Kong University of Science and Technology 
August 2016 
Abstract 
This paper studies how voter turnout affects aggregation of voter preferences 
in elections. Given that voting is costly, election outcomes disproportionately 
aggregate the preferences of voters with low voting cost or high preference in-
tensity. We show that the correlation structure among preferences, costs, and 
perception of voting effi cacy can be identified, and explore how the correlation 
affects preference aggregation. Using 2004 U.S. presidential election data, we 
find that minority, low-income, and less-educated voters are underrepresented. 
All of these groups tend to prefer Democrats except for the less-educated. De-
mocrats would have won 8 more states if all eligible voters turned out. 
keyword: voter turnout, preference aggregation, election 
∗We thank Heski Bar-Isaac, Karam Kang, Santiago Oliveros and Raul Sanchez de la Sierra for helpful comments. †Department of Economics, University of California at Berkeley 530 Evans Hall #3880 Berkeley, 
CA, 94720-3880. Email: kei@berkeley.edu ‡Department of Economics, Northwestern University, 2001 Sheridan Road, Evanston, IL 60208. 
Email: yutatoyama2012@u.northwestern.edu §Department of Economics, HKUST Business School, Hong Kong University of Science and 
Technology, Clear Water Bay, Kowloon, Hong Kong. Email: yasutorawatanabe@gmail.com 
1
1 Introduction 
Democracies rely on elections to aggregate the preferences of its citizens. Elections, 
however, aggregate the preferences of only those that participate. Studies of suffrage 
expansion document the importance of participation in various contexts such as the 
abolition of Apartheid in South Africa (Kroth et al., 2013), the passage of Voting 
Rights Act of 1965 (Husted and Kenny, 1997; Cascio and Washington, 2013), and the 
passage of womens’suffrage laws (Miller, 2008). Less dramatic measures that reduced 
the voting costs of certain groups of voters is found to affect policy in important ways 
(Fujiwara, 2015). 
While most democracies now enjoy universal suffrage, participation in elections is 
far from perfect given the voluntary nature of voting. To the extent that preferences 
of those that turn out are systematically different from those that do not, election 
outcomes disproportionately aggregate the preferences of citizens with low voting 
cost or high preference intensity. Thus, how well elections aggregate the preferences 
of citizens, and whose preferences are underrepresented are open questions even in 
mature democracies. 
The issue of preference aggregation and underrepresentation are also relevant from 
a policy perspective. The concern that the preferences of particular groups of voters 
are underrepresented has led some to argue for compulsory voting (See, e.g., Lijphart, 
1997). More moderate policy proposals, such as introducing internet voting, relaxing 
registration requirements, and making an election day a holiday, are also motivated 
by similar concerns. Understanding how voter turnout affects preference aggregation 
can provide a basis for more informed discussions on these policy proposals. 
In this paper, we explore the extent to which preferences are aggregated, which 
hinges on how preferences and determinants of turnout are correlated. We show that 
the joint distribution of preferences, voting cost, and perception of voting effi cacy is 
identified, and estimate it using county-level voting data from the 2004 U.S. Presiden-
tial election. We then simulate the counterfactual election outcome under compulsory 
voting. The difference between the simulated and the actual outcomes allows us to 
quantify the degree to which preferences are aggregated. 
We find that minority and low income citizens, who tend to prefer Democrats, 
are underrepresented. For example, a 1 percentage point increase in the fraction of 
Hispanics results in a 0.2 percentage point decrease in turnout and a 0.22 percentage 
2
point increase in the Democratic vote share relative to the Republican vote share. 
Less-educated and religious citizens, who tend to prefer Republicans, are also under-
represented. In particular, a 1 year decrease in the years of schooling of all eligible 
voters results in a 6.21 percentage point decrease in turnout and a 4.68 percentage 
point increase in the Republican vote share relative to the Democratic vote share. 
In the counterfactual experiment in which we let all voters turn out, we find that 
the Democrats would have won the presidential election by gaining 82 more electors, 
overturning the results in 8 states. 
The key challenge for studying the effect of turnout on preference aggregation is 
to identify the correlation between preferences and voting costs in the population. In 
particular, we need to identify how voter charactersitics, such as race and income, si-
multaneously determine preferences and costs. However, this is not a straightforward 
task because a high level of turnout among a particular set of voters may be due to 
low voting cost or high intensity of preference. 
To illustrate, consider a plurality rule election in which voters choose either to 
vote for candidate A, B, or not turn out. Applying a discrete choice framework to 
the voter’s decision, let uA(x) and uB(x) denote the utility of voting for candidates A 
and B, respectively, and c(x) denote the cost of voting (relative to not voting), where 
x is a vector of voter characteristics. Then, the voter’s mean utilities are as follows 
VA(x) = uA(x)− c(x), 
VB(x) = uB(x)− c(x), and 
V0(x) = 0, 
where V0 represents the mean utility of not voting. While one can identify VA(x) = 
uA(x) − c(x) and VB(x) = uB(x) − c(x) using vote share and turnout data (See 
Berry (1994) and Hotz and Miller (1993)), uA(·), uB(·), and c(·) are not separately identified without further restrictions. This is because making a voter care more about 
the election outcome (say, by adding g(x) to uA(x) and uB(x)) is observationally 
equivalent to lowering the cost of voting (by subtracting g(x) from c(x)). Even if 
there are exogenous cost shifters, z (e.g., rainfall), they do not help separately identify 
uA(·), uB(·), and c(·).1 Thus, most of the existing studies impose ad-hoc exclusion 1Suppose that the cost function is separated into two parts as c = cx(x) + cz(z), where z is a 
vector of cost shifters that is exluded from uA(·) and uB(·). Then, uA(·) − cx(·), uB(·) − cx(·) and 
3
restrictions on the way x enters uA(·), uB(·), and c(·), assuming that x is excluded 
from either uk(·) (k = A,B) or c(·). Imposing such exclusion restrictions assumes away the correlation structure among these terms and precludes the possibility that 
the preferences of those who vote are different from those who do not. Note that this 
identification challenge exists regardless of whether the data is at the individual level 
or at the aggregate level. 
In this paper we uncover the correlation structure by identifying the joint distri-
bution of preferences and costs in a setting in which x is allowed to enter both uk(·) and c(·). Our identification is based on the simple observation that, unlike consumer choice problems where choosing not to buy results in the outcome of not obtaining the 
good, choosing not to turn out still results in either A or B winning the election. In 
the context of the canonical voting model of Downs (1957) and Riker and Ordeshook 
(1968), this observation implies that the voter’s preference depends only on the utility 
difference between the two outcomes rather than the levels of utility associated with 
each outcome.2 Barkume (1976) first used this observation to separately identify uk(·) and c(·) in the context of property tax referenda for school districts. To see how this observation leads to the identification of uk(·) and c(·), consider 
the calculus of voting model of Downs (1957) and Riker and Ordeshook (1968). In 
these models, the utility of voting for candidate k can be expressed as uk = pbk 
for k = A,B, where p is the voter’s beliefs that she is pivotal.3 Here, bA is the 
utility difference between having candidate A in offi ce and candidate B in offi ce, and 
similarly for bB. Hence, we have bA = −bB. The mean utilities can now be expressed as 
VA(x) = pbA(x)− c(x), 
VB(x) = −pbA(x)− c(x), and 
V0(x) = 0. 
The property that bA = −bB allows us to separately identify preference and cost. 
cz(·) are all seperately identified. However, uA(·), uB(·) and cx(·) are not separately identified. See the subsection titled Exogenous Cost Shifters towards the end of Section 4 for more details. 
2This implication holds as long as the voters care about the ultimate outcome of the election. It may not hold for models in which voters gain utility from the act of voting for a candidate, e.g., models of expressive voting. 
3More precisely, the utility of voting for candidate k relative to not turning out can be express as uk = pbk, by normalizing the utility of not turning out to be zero. See footnote 13 for details. 
4
Adding the first two expressions above, we have VA(x)+ VB(x) = −2c(x) because 
pbA(x) cancels out. Given that VA(x) and VB(x) are both identified from the vote 
share and turnout data, c(·) is identified. Similarly, we can identify pbA(·) because VA(x)− VB(x) = 2pbA(x), and the left hand side is identified. Though this may appear 
mechnical, there is a straightforward intuition behind this result. VA(x)+ VB(x) is 
primarily identified by voter turnout and VA(x)− VB(x) is primarily identified by the 
vote share margin. Hence, voter turnout pins down c(·), while the difference in the two-party vote share pins down pbA(·). In this paper, we retain the basic structure of the calculus of voting model, but 
do not place additional restrictions on p such as rational expectations, in which p 
equals the actual pivot probability. In our model, we interpret p more broadly as 
the voter’s perception of voting effi cacy, which is allowed to differ across individuals 
and is allowed to be correlated with the true pivot probability in a general manner. 
In particular, we let p be a function of individual characteristics, x, and the state 
in which the voter lives as p = ps × p̃(x), where ps is a state fixed effect that we 
estimate. By letting p depend on each state, we can take into account the nature of 
the electoral college system.4 We show that the ratio of state-specific component of 
effi cacy, ps/ps′ (∀s, s′), are identified in this model in addition to p̃(·), bA(·) and c(·) (up to a scalar normalization).5 The ratio ps/ps′ is directly identified from the data 
without using equilibrium restrictions on p, such as rational expectations. Therefore, 
our identification and estimation results are agnostic about how voters formulate p. 
Given the debate over how to model voter turnout, we briefly review the literature 
in order to relate our model to various models of voter turnout.6 The model that 
we estimate in this paper is based on the decision theoretic model of voter turnout 
introduced by Downs (1957) and Riker and Ordeshook (1968). In their model, a voter 
turns out and votes for the preferred candidate if pb−c+d > 0, where p is the voter’s 
beliefs over the pivot probability, b is the utility difference from having one candidate 
4For example, electoral outcomes in battleground states such as Ohio were predicted to be much closer than outcomes in party strongholds such as Texas. Hence, we need to allow for the possibility that p is higher for voters in Ohio than for voters in Texas. 
5More precisely, we can identify p(·)bA(·) state by state given that we have many counties within each state. Assuming that p̃(·) and bA(·) are common across states, we can identify ps/ps′ . We also show that p̃(·) and bA(·) are separately identified up to a scalar multiple in our full specification with county level shocks to preferences and costs. 
6For a survey of the literature, see, e.g., Dhillon and Peralta (2002), Feddersen (2004), and Merlo (2006). 
5
in offi ce relative to the other, c is the physical and psychological costs of voting, and 
d is the benefit from fullfilling civic duty of voting. While none of the terms in the 
calculus of voting are endogenized in the original papers, the decision theoretic model 
has provided a basic conceptual framework for much of the subsequent work on voting 
and turnout. 
Subsequent papers to Riker and Ordeshook (1968) have endogenized or micro-
founded each of the terms in the calculus of voting model in various ways. Ledyard 
(1984) and Palfrey and Rosenthal (1983, 1985) introduced the pivotal voter model 
in which pivot probabilities p are endogenized in a rational expectations equilibrium. 
They show that there exists an equilibrium with positive turnout in which voters have 
consistent beliefs about the pivot probabilities. Coate et al. (2008), however, points 
out that rational expectations pivotal voter model has diffi culties matching the data 
on either the level of turnout or the winning margin.7 Moreover, using laboratory 
experiments, Duffy and Tavits (2008) finds that voter’s subjective pivot probabilities 
are much higher than actual pivot probabilities, which is at odds with the rational 
expectations assumption. 
More recently, there are attempts at endogenizing p in ways other than rational 
expectations. For example, Minozzi (2013) proposes a model based on cognitive 
dissonance in the spirit of Akerlof and Dickens (1982) and Brunnermeier and Parker 
(2005). In his model, voters jointly choose p and whether or not to turn out in 
order to maximize subjective expected utility. Kanazawa (1998) introduces a model 
of reinforcement learning in which boundedly rational voters, who cannot compute 
the equilibrium pivot probabilities, form expectations about p from the correlation 
between their own past voting behavior and past election outcomes (See also Bendor et 
al. (2003) for a similar approach). While these models are based on the basic calculus 
of voting model, the p term in these models no longer carries the interpretation of 
the actual pivot probability. 
Another strand of the literature endogenizes c and d terms. Harsanyi (1980) and 
Feddersen and Sandroni (2006) endogenize the d term by proposing a rule-utilitalian 
model in which voters receive a warm glow payofffrom voting ethically. Based on their 
7Note, however, that with aggregate uncertainty Myatt (2012) shows that the level of turnout can still be high with rational expectations. Levine and Palfrey (2007) also shows that combining the quantal response equilibrium with the pivotal voter model can generate high turnout, and finds that the results of laboratory experiments are consistent with the model prediction. 
6
approach, Coate and Conlin (2004) estimates a group-utilitalian model of turnout. 
Shachar and Nalebuff (1999) also endogenizes the d term by considering the follow-
the-leader model in which elites persuade voters to turn out. In a paper studying 
split-ticket voting and selective abstension in multiple elections, Degan and Merlo 
(2011) considers a model that endogenizes c to reflect the voter’s mental cost of 
making mistakes. 
In our paper we bring the calculus of voting model to the data without taking a 
particular stance on how p, c, or d terms are endogenized. Specifically, our identifi-
cation and estimation do not use the restriction that p is equal to the actual pivot 
probability as in the rational expectations model. Instead, the p term that we recover 
can be broadly interpreted as the voter’s perception of voting effi cacy, and can be 
consistent with a wide class of models including Palfrey and Rosenthal (1983, 1985), 
Minozzi (2013), and Kanazawa (1998). We purposely aim to be agnostic about the 
different ways of modeling voter turnout so that the estimated terms can be inter-
preted as a reduced form of a diverse set of models that endogenize p, c, or d terms 
in specific ways. Instead of imposing equilibrium restrictions of a particular model a 
priori, we let the data directly identify p, b, and c− d terms. Relatedly, our paper does not impose a priori restrictions on how covariates should 
enter p, b, or c−d terms, allowing, instead, the same set of covariates to affect all three terms. This is important because the way in which covariates enter p, b, and c−d terms determines the correlation structure among them, which in turn, determines how well 
preferences are aggregated. In most of the existing studies, the set of covariates that 
enters p, b and c−d terms are disjoint, precluding the possibility that preferences and costs are correlated. For example, Coate and Conlin (2004) and Coate et al. (2008) 
include demographic characteristics only in the b term,8 while Shachar and Nalebuff 
(1999) include them in the c − d term. In contrast, we can let each demographic 
characteristic enter all three terms p, b and c− d, allowing us to study the effects of turnout on preference aggregation.9 
We use county-level data on voting outcomes from the 2004 U.S. Presidential Elec-
tion to estimate the model.10 Our data on turnout and vote share are constructed 8To be more precise, Coate and Conlin (2004) and Coate et al. (2008) use demographic charac-
teristics as covariates for the fraction of population supporting one side. 9Degan and Merlo (2011) is a possible exception. They consider a model based on theories of 
regret in which the cost term is endogenized in a way that captures voters preferences over candidates. They include the same covariates in c and d terms. 10Although we use aggregate data, we account for the issue of ecological fallacy by computing the 
7
taking into account the difference between the voting eligible population and the vot-
ing age population (McDonald and Popkin, 2001) using data on citizenship and the 
number of fellons. We also construct the joint distribution of demographic character-
istics within each county from the 5% Public Use Microdata Sample of the Census. 
A benefit of using actual voting data over survey data is that we can avoid serious 
misreporting issues often associated with survey data such as overreporting of turnout 
and reporting bias in vote choice (see, e.g., Atkeson, 1999; DellaVigna et al., 2015). 
We find that African Americans, Hispanics, and other minorities have high voting 
costs as do young, less-educated, low income, and religious voters. Moreover, young 
and less-educated voters have low perception of voting effi cacy which further depresses 
turnout among these groups. Overall, Hispanic, young and less-educated voters are 
particularly underrepresented. We find that a one percentage point increase in the 
fraction of Hispanic voters decreases turnout by about 0.2 percentage points and a 1 
year decrease in the years of schooling of all eligible voters results in a 6.2 percentage 
point decrease in turnout. In terms of preferences, minority, highly educated, low-
income and non-religious voters are more likely to prefer Democrats. 
Our results show that, overall, there is a positive correlation between voting cost 
and preference for Democrats that can be accounted for through observable charac-
teristics. Except for two voter characteristics, namely years of schooling and being 
religious, we find that demographic characteristics that are associated with higher 
cost of voting are also associated with preferring Democrats. We also find that unob-
servable cost shocks are positively correlated with preference shocks for Democrats. 
Both of these correlations result in fewer Democratic votes relative to the preferences 
of the underlying population. We estimate that turnout is significantly lower among 
the electorate who prefer Democrats over Republicans, at 50.3%, than turnout among 
those who prefer Republicans over Democrats, at 63.5%. 
Our findings using actual voting data are broadly consistent with findings based 
on survey data that document the differences in preferences between voters and non-
voters (See, e.g., Citrin et al. (2003), Brunell and DiNardo (2004), Martinez and 
Gill (2005), and Leighley and Nagler (2013)).11 Moreover, our paper provides an 
understanding of the mechanism that generates these differences between voters and 
behavior of individual voters and aggregating them up to the county level. 11See also DeNardo (1980) and Tucker and DeNardo (1986) for early works that study the corre-
lation between turnout and the Democratic vote share using aggregate data. For more recent work, see Hansford and Gomez (2010) that uses rainfall as an instrument for turnout. 
8
non-voters through the correlation between preference, perception of effi cacy, and 
voting costs. Our results also shed light on how preference intensity affects preference 
aggregation (See, e.g., Campbell (1999), Casella (2005) and Lalley and Weyl (2015)). 
Regarding our results on the perception of voting effi cacy, we find substantial 
across-state variation in our estimates of ps, the state fixed effect in the voting effi cacy. 
The estimates of ps for some states are about twice as high as that of other states. 
Furthermore, the estimates are correlated with the ex-post closeness of the election: 
Battleground states such as Ohio and Wisconsin tend to have high estimates of ps, 
while party strongholds such as New Jersey and California have low estimates, which 
is consistent with the comparative statics of the pivotal voter model. However, the 
magnitude of the estimated ratio of ps is at most two for any pair of states. This is 
in contrast to a much larger variation in the ratio implied by the pivotal voter model 
with rational expectations.12 Our results are more consistent with models of turnout 
in which voters’perception of effi cacy are only weakly correlated with the actual pivot 
probabilities. 
In our counterfactual we simulate the voting outcome under compulsory voting. 
We find that the vote share of Democrats increases in all states under compulsory 
voting. Overall, the increase in the Democrats’two-party vote share is about 5.8%. 
We also find that the increase in the Democratic vote share would overturn the 
election results in 8 states including key states such as Florida and Ohio resulting in 
the Democrats to win a plurality of the electors. 
2 Model 
2.1 Model Setup 
Anticipating the empirical application of the paper, we tailor our model to the U.S. 
Presidential Election. Let s ∈ {1, ..., S} denote a U.S. state, and m ∈ {1, ...,Ms} denote a county in state s. 
12The pivotal voter model with rational expectations predicts high variation in the ratio of pivot probabilities across states given the winner-take-all nature of the electoral college system. The distri-bution of voter preferences is such that voters in only a handful of swing states can have a reasonable probability of being pivotal (See, e.g., Shachar and Nalebuff, 1999). 
9
Preference of Voters We consider a model of voting with two candidates, D 
and R. Each voter chooses to vote for one of the two candidates or not to vote. We 
let bnk denote voter n’s utility from having candidate k ∈ {D,R} in offi ce, pn denote her perception of voting effi cacy, and cn denote her cost of voting. Given that there 
are only two possible outcomes (either D wins or R wins the election), the utility 
of voting for candidate k, Unk, only depends on bnD − bnR rather than bnD and bnR individually; 
UnD = pn(bnD − bnR)− cn, (1) 
UnR = pn(bnR − bnD)− cn, (2) 
Un0 = 0, 
where Un0 is the utility from not turning out, which we normalize to zero.13 When 
pn is the actual pivot probability, our model is the same as the pivotal voter model of 
Palfrey and Rosenthal (1983, 1985). However, we interpret pn broadly as the voter’s 
subjective perception of the voting effi cacy as we discuss below. The cost of voting, 
cn, includes both physical and psychological costs as well as possible benefits from 
fullfilling civic duty. Hence, cn can be either positive or negative. When cn is negative, 
the voter turns out regardless of the value of pn and bnD − bnR. We let the preferences of voter n in countym of state s depend on her demographic 
characteristics, xn, as 
bnk = bk(xn) + λsk + ξmk + εnk, for k ∈ {D,R}, 
where λsk is a state specific preference intercept that captures state level heterogeneity 
in voter preferences. ξmk and εnk are unobserved random preference shocks at the 
county level and at the individual level, respectively. ξmk captures unobserved factors 
that affect preferences at the county level, such as the benefits that the voters in 
county m receive due to particular policies supported by candidate k. Then, the 
expression for the utility difference is as follows; 
bnD − bnR = b(xn) + λs + ξm + εn, 
13Note that expressions (1) and (2) take the familiar form pb − c. This results from normalizing the utility of not turning out to be zero. See pages 29 and 30 of Riker and Ordeshook (1968) for derivation. 
10
where b(xn) = bD(xn)−bR(xn), λs = λsD−λsR, ξm = ξmD−ξmR, and εn = εnD−εnR. We assume that εn follows the standard normal distribution. 
We also let the voting cost cn be a function of voter n’s characteristics as 
cn = c(xn) + ηm, 
where ηm is a county-level shock on the cost of voting. 14 We assume that ξm and ηm 
are both independent of xn, but allow ξm and ηm to be correlated with each other. 
We let the voting effi cacy term, pn, depend on both the demographic characteris-
tics of voter n as well as the state in which she votes as, 
pn = ps(xn) = ps × p̃(xn), 
where ps is a state specific coeffi cient that we estimate. It is important to let pn depend on the state in which the voter votes because of the winner-take-all nature 
of the electoral votes in each state.15 For example, in the 2004 Presidential Election, 
a vote in key states such as Ohio was predicted to matter a lot more than a vote 
elsewhere. Hence, our specification nests the rational expectations model as a special 
case in which ps is equal to the actual pivot probability in state s and p̃(xn) = 1. 
However, rather than imposing the pivotal voter model (and hence placing equilibrium 
restrictions on pn), we estimate ps and p̃(·) directly from the data. This allows us 
to interpret pn consistently with models of turnout that endogenize pn in various 
ways. We also allow for the possibility that pn depends on xn, the voter’s social and 
economic status, which have been found to affect the voter’s general sense of political 
effi cacy (See e.g., Karp and Banducci, 2008). 
Substituting the expressions for bnD − bnR, cn, and pn into equations (1) and (2), 14While we do not model the presence of other election such as gubernatorial and senetorial 
elections, previous studies (e.g., Smith, 2001) find that neither the presence nor the closeness of those elections affect turnout in presidential elections. 15In U.S. Presidential elections, the winner is determined by the Electoral College. Each U.S. 
State is allocated a number of electoral votes, roughly in proportion to the state’s population. The electors of each state are awarded on a winner-take-all basis in all states except for Maine and Nebraska. The Presidential candidate who wins the plurality of electors’votes becomes the winner of the election. 
11
the utility from choosing each of the alternatives can be expressed as follows; 
UnD(xn) = ps(xn) [bs(xn) + ξm + εn]− c(xn)− ηm, UnR(xn) = ps(xn) [−bs(xn)− ξm − εn]− c(xn)− ηm, Un0(xn) = 0, 
where bs(xn) denotes b(xn) + λs. 
Voter’s Decision Voter n’s problem is to choose alternative k ∈ {D,R, 0} that gives her the highest utility, 
k = arg max κ∈{D,R,0} 
Unκ(xn). (3) 
We can write the probability that voter n votes for candidate D as 
Pr ( D = arg maxκ∈{D,R,0} Unκ 
) = Pr (UnD > UnR and UnD > 0) 
= Pr 
( εn > −bs(xn)− ξm and εn > −bs(xn)− ξm + 
c(xn) + ηm ps(xn) 
) = 1− Φ 
( max 
{ −bs(xn)− ξm,−bs(xn)− ξm + 
c(xn) + ηm ps(xn) 
}) , 
where Φ is the CDF of the standard normal. We can derive a similar expression for 
candidate R. 
Figure 1 depicts the behavior of a voter as a function of εn. There are two cases 
to consider; one in which the cost of voting is positive (Case 1) and the other in 
which the cost of voting is negative (Case 2). In Case 1, a voter with a strong 
preference for one of the candidates (which corresponds to a large positive realization 
or a large nagative realization of εn) votes for her preferred candidate, while a voter 
who is relatively indifferent between the two candidates does not turn out. That is, 
a voter with high preference intensity relative to cost turns out, and a voter with 
low preference intensity does not. In Case 2, a voter always votes regardess of her 
preference intensity, as the cost of voting is negative. 
12
Figure 1: Voter’s Decision as a Function of εn: The top panel correponds to the case in which a voter has positive costs of voting. The bottom panel corresponds to the case in which a voter has negative costs of voting. 
Advertising and Campaign Visits An important feature of Presidential Elec-
tions that we have not explicitly modeled up to now is the campaign activities of the 
candidates. Candidates target key states with advertisements and campaign visits 
during the election. These campaign activities are endogenous and they depend on 
the expected closeness of the race in each state (See, e.g., Strömberg, 2008; Gordon 
and Hartmann, 2013). 
While we do not have a specific model of political campaigns, the model accounts 
for their effect on voters through the state fixed effect in the voter’s utility, λs. Because 
we treat λs as parameters to be estimated, λs can be arbitrarily correlated with the 
closeness of the race in the state. Hence, our estimates of voter preferences are 
consistent even when campaign activities are endogenous. We note, however, that 
our couterfactual results take the level of campaigning as given. 
13
Vote Share and Voter Turnout We can express the vote share for candidate 
k in county m, vk,m, and the fraction of voters who do not turn out, v0,m, as follows; 
vD,m ≡ ∫ 
1− Φ 
( max 
{ —bs(xn)− ξm, —bs(xn)− ξm+ 
c(xn)+ηm ps(xn) 
}) dFx,m(xn), (4) 
vR,m ≡ ∫ 
Φ 
( min 
{ —bs(xn)− ξm,—bs(xn)− ξm − 
c(xn) + ηm ps(xn) 
}) dFx,m(xn), (5) 
v0,m ≡1− vD,m − vR,m, (6) 
where Fx,m denotes the distribution of x in county m. Denoting the number of 
eligible voters in county m by Nm and the number of counties in state s as Ms, the 
vote share for candidate k in state s can be expressed as ∑Ms 
m=1Nmvk,m 
/∑Ms 
m=1Nm . 
The candidate with the highest vote share in state s is allocated all of the electors of 
that state.16 The candidate who wins the plurality of the electors becomes the overall 
winner of the presidential election. 
Discussion on p The modeling in our paper is purposely agnostic about how p 
is endogenized. Similarly, our estimation approach avoids using restrictions that are 
specific to a particular way of modeling voter beliefs, such as rational expectations 
(Palfrey and Rosenthal (1983, 1985)), overconfidence (Duffy and Tavits, 2008), cog-
nitive dissonance (Minozzi (2013)), etc. Regardless of the way p is endogenized, there 
exists an equilibrium p that corresponds to the data generating process. Our approach 
is to identify and estimate both the model primitives and equilibrium p directly from 
the data with as little structure as possible. This empirical strategy is similar in 
spirit to that in the estimation of incomplete models in which some primitives are 
estimated from the data without fully specifying the model. For example, Haile and 
Tamer (2003) recovers bidder values without fully specifying a model of an English 
auction, using only the restriction that the winning bid lies between the valuation 
of the losers and the valuation of the winner. Given that their estimation procedure 
avoids using restrictions that are specific to a particular model, the estimates are 
consistent under a variety of models. 
In section 4, we show that the key primitives of the model are identified without 
fully specifying how voters form p. We also show that p is identified directly from the 
16Maine and Nebraska use a different allocation method. Hence, we drop these two states from our sample. See also footnote 15. 
14
data.17 The strength of our approach is that we impose little restrictions on beliefs and 
hence our estimates are consistent under a variety of behavioral assumptions regarding 
how p is formed. On the other hand, this approach limits types of counterfactual 
experiments that we can conduct since we do not specify a particular model regarding 
p. 
3 Data 
In this section, we describe our data and provide summary statistics. We use county-
level voting data obtained from David Leip’s Atlas of U.S. Presidential Elections. This 
dataset is a compilation of election data from offi cial sources such as state boards of 
elections. We merge this dataset with county-level demographics data from the 2000 
U.S. Census and population data from the 2004 Annual Estimates of the Resident 
Population from the Census Bureau. We construct the data on eligible voters for each 
county by combining the population estimates from the 2004 Annual Estimates and 
age and citizenship information from the 2000 Census. We then adjust for the number 
of fellons at the state level. Hence, our data accounts for the difference between the 
voting age population and voting eligible population (see McDonald and Popkin, 
2001). 
We construct the joint distribution of voter demographic characteristics and cit-
izenship at the county level by combining the county-level marginal distribution of 
each demographic variable with the 5% Public Use Microdata Sample (See Appendix 
A for details). We augment the Census data with county-level information on religion 
using Religious Congregations and Membership Study 2000. In particular, we define 
the variable “religious” using adherence to either “Evangelical Denominations” or 
“Church of Jesus Christ of Latter-day Saints.” 
Our data consist of a total of 2,909 counties from 40 states. Because we need a 
large number of counties within each state to identify state specific parameters such 
as ps and λs, we drop states that have fewer than 15 counties. These states are 
Alaska, Connecticut, District of Columbia, Delaware, Hawaii, Massachusettes, New 
Hampshire, Rhode Island and Vermont. In addition, we drop Maine and Nebraska 
because these two states do not adopt the winner-take-all rule to allocate electors. 
17More precisely, ps/ps′ is identified for any s and s′, and p̃(·) is identified up to a scaler normal-ization. See Section 4 for details. 
15
We also drop counties with a population less than 1,000 because the vote shares 
and turnout rate are very variable for these counties.18 Table 1 presents summary 
statistics of the county-level vote share, turnout, and demographic characteristics. 
Note that a Hispanic person may be of any race according to the definition used in 
the Census. 
Obs Mean Std. Dev. Min Max Vote Share: Democrat 2,900 0.22 0.08 0.04 0.52 Vote Share: Republican 2,900 0.35 0.09 0.06 0.66 Turnout Rate 2,900 0.57 0.09 0.17 0.94 
Obs Mean Std. Dev. Min Max % Hispanic 2,900 0.06 0.12 0.00 0.98 % Black/African American 2,900 0.09 0.15 0.00 0.87 % Neither Black nor White 2,900 0.05 0.08 0.00 0.95 Mean Age 2,900 49.16 2.80 34.20 59.66 Mean Income (USD 1,000) 2,900 44.39 9.19 23.14 93.12 Mean Years of Schooling 2,900 12.43 0.62 10.23 15.34 % Agriculture 2,900 0.07 0.07 0.00 0.43 % Manufacturing 2,900 0.24 0.09 0.04 0.54 % Religious 2,900 0.26 0.17 0.00 1.00 
Voting Data 
County Demographics 
Table 1: Summary Statistics —Voting Outcome and Demographic Characteristics of Eligible Voters. For Age, Income, and Years of Schooling, the table reports mean, standard deviation, minimum, and maximum of the county mean. "% Religious" is the share of population with adherence to either "Evangelical Denomination" or "Church of Jesus Christ of Latter-day Saints." 
In order to provide a sense of how turnout and expected closeness are related, Fig-
ure 2 plots the relationship between the (ex-post) winning margin and voter turnout 
at the state level. The two variables are negatively correlated, although the fitted line 
is relatively flat. The slope of the fitted line implies that a decrease in the (ex-post) 
winning margin of 10 percentage points is associated with an increase in turnout of 
only about 1.3 percentage points. While the negative correlation may be capturing 
some of the forces of the rational-expectations pivotal voter model, the flatness of the 
18In addition, we drop one county, Chattahoochee, GA, as the turnout rate is extremely low (18.8%) relative to all other counties. The turnout rate for the next lowest county is 33%. 
16
slope suggests that turnout is unlikely to be fully accounted for by the pivotal voter 
model. 
AL 
AR CA 
CO 
FL 
GA 
IA 
ID 
IL 
IN 
KS KY 
LAMD 
MI 
MN 
MO 
MS 
MT 
NC 
ND 
NJ 
NM 
NV 
NY 
OH 
OK 
OR 
PA 
SC 
SD 
TN 
TX 
UT 
VA 
WA 
WI 
WV 
WY 
.4 .5 
.6 .7 
Tu rn 
ou t R 
at e 
0 .05 .1 .15 .2 .25 Margin 
Figure 2: Relationship between Ex-Post Winning Margin and Voter Turnout. The slope coeffi cient is −0.13 and not statistically siginificant. 
4 Identification 
In this section, we discuss identification of our model as the number of counties within 
each state becomes large (Ms →∞, ∀s). Given that we have state specific parameters for ps(·) and bs(·), we require the number of observations per state to be large. The identification of the model is based on the idea initially proposed by Barkume 
(1976). Recall that the observed vote shares are expressed as: 
vD,m ≡ ∫ 
1− Φ 
( max 
{ −bs(xn)− ξm,−bs(xn)− ξm + 
c(xn) + ηm ps(xn) 
}) dFx,m(xn), 
vR,m ≡ ∫ 
Φ 
( min 
{ −bs(xn)− ξm,−bs(xn)− ξm − 
c(xn) + ηm ps(xn) 
}) dFx,m(xn), 
v0,m ≡ 1− vD,m − vR,m. 
17
For exposition, consider the simple case in which there is no heterogeneity in voters’ 
observable characteristics, so that xn = xm for all n in county m.19 In this case, the 
above expressions simplify as follows: 
vD,m ≡ 1− Φ 
( max 
{ −bs(xm)− ξm,−bs(xm)− ξm + 
c(xm) + ηm ps(xm) 
}) , (7) 
vR,m ≡ Φ 
( min 
{ −bs(xm)− ξm,−bs(xm)− ξm − 
c(xm) + ηm ps(xm) 
}) , (8) 
v0,m ≡ 1− vD,m − vR,m. (9) 
We now show that the primitives of the model are identified from expressions (7), 
(8), and (9). 
Using the fact that Φ is a strictly increasing function, we can rewrite expressions 
(7) and (8) as follows: 
Φ−1 (1− vD,m) = max 
{ −bs(xm)− ξm, − bs(xm)− ξm + 
c(xm) + ηm ps(xm) 
} , 
Φ−1 (vR,m) = min 
{ −bs(xm)− ξm, − bs(xm)− ξm − 
c(xm) + ηm ps(xm) 
} . 
Rearranging these two equations, we obtain the following expressions: 
Φ−1 (1− vD,m) + Φ−1 (vR,m) 
−2 = bs(xm) + ξm, and (10) 
Φ−1 (1− vD,m)− Φ−1 (vR,m) 
2 = max 
{ 0, c(xm) 
ps(xm) + 
ηm ps(xm) 
} . (11) 
Note that the left hand side of (10) reflects the difference in the vote share, and the 
left hand side of (11) reflects the voter turnout rate. This is because, if we ignore the 
nonlinerlity of Φ−1(·) and the denominator, the former reduces to 1−vD,m+vR,m and 
the latter to 1− vD,m− vR,m . The left hand side of expressions (10) and (11) can be directly computed using data on vote shares, vD,m and vR,m. 
We first consider identification of bs(·) and Fξ(·), the distribution of ξ. Taking the 19Note that we are well aware of the issues of ecological fallacy. In what follows, we consider the 
simplified setup with xn = xm, ∀n in county m, just for expositional purposes. In our empirical excercise, we fully deal with the fact that each county has a distribution of x by integrating the vote share for each x with respect to Fx,m(x). 
18
expectation of (10) conditional on xm, we have 
E 
[ Φ−1 (1− vD,m) + Φ−1 (vR,m) 
−2 
∣∣∣∣xm] = bs(xm), (12) 
because E [ξm|xm] = 0. As the left-hand side of the above expression is identified, 
bs(·) is (nonparametrically) identified for each s (Note that the asymptotics is with respect to the number of counties within each state). The fact that bs(·) is identified by the left hand side of (12) is very intuitive. Because bs(·) is the utility difference between Democrats and Republicans, bs(·) should be identified by variation in the two-party vote share. The left hand side of (12) is simply the mean of the left hand 
side of (10), which reflects the two party vote share as we discussed above. 
Now consider identification of Fξ(·). Given that bs(·) is identified and the left-hand side of (10) is observable, each realization of ξm can be recovered from (10). Hence, 
Fξ(·) is also identified. Note that if bs(·) is linear in xm (i.e., bs(xm) = βxm), one 
can simply regress the left hand side of expression (10) on xm by OLS to obtain β as 
coeffi cients and ξm as residuals. 
We now discuss identification of ps(·) and c(·). For simplicity, consider the case in which the second term inside the max operator of expression (11) is positive with 
probability 1, i.e., 
Φ−1 (1− vD,m)− Φ−1 (vR,m) 
2 = 
c(xm) 
ps(xm) + 
ηm ps(xm) 
. (13) 
This corresponds to the case in which turnout rate is always less than 100%. In this 
case, we have 
E 
[ Φ−1 (1− vD,m)− Φ−1 (vR,m) 
2 
∣∣∣∣xm] = c(xm) 
ps(xm) , and (14) 
Var 
[ Φ−1 (1− vD,m)− Φ−1 (vR,m) 
2 
∣∣∣∣xm] = Var(ηm) 
(ps(xm))2 . (15) 
First, the ratio of c(·)/ps(·) is identified using (14) because the left hand side of (14) is identified. Given that the ratio c(·)/ps(·) is identified for all s and that ps(·) = 
ps × p̃(·), we can identify ps/ps′ from the ratio of c(xm)/ps′(xm) and c(xm)/ps(xm). 
Intuitively, the ratio c(·)/ps(·) is identified in each state by the mean turnout because the left hand side of (14) is simply the average of the left hand side of (11), which 
19
reflects the voter tunrout rate as discussed above. Moreover, ps/ps′ is identified by 
the ratio of mean turnout between two counties across states s and s′ with the same 
demographics. 
Second, ps(·), c(·), and Fη(·) are identified up to a scale normalization (up to Var(ηm)). Because the left hand side of (15) is identified, ps(·) is identified up to Var(ηm). Then, c(·) is identified (also up toVar(ηm)) from (14). Given that ps(·) and c(·) are identified, we can recover the distribution of ηm, Fη(·), from (13). Intuitively, variance of turnout identifies ps(·) as the left hand side of (15) reflects the variance of turnout. Then, c(·) is identified by the mean divided by the standard deviation of turnout. 
Note that when the second term in (11) is not always positive, expression (11) 
can be seen as a censored regression of the form ym = max{0, g(xm) + εm} with het-eroskedasticity. We show in Appendix B that ps(·), c(·), and Fη(·) are also identified up to Var(ηm) in this general case. 
The discussion up to now is based on the simplified case in which the vote shares 
for each demographic characteristics are observed, or equivalently, all voters in county 
m have the same demographic characteristics, i.e., xn = xm for all n. As long as there 
is enough variation in Fx,m(x), we can recover the vote shares conditional on each x 
and apply the identification discussion above. 
Correlation between Unobserved Cost and Preference Shocks Our iden-
tification makes no assumptions regarding the correlation between the unobservables 
ξm and ηm. As ξm and ηm enter separately in (10) and (11), ξm⊥xm and ηm⊥xm are 
suffi cient to identify the unknown primitives on the right hand side in each equation. 
Hence, we do not require any restrictions on the joint distribution of ξm and ηm. In 
fact, we can nonparametrically identify the joint distribution of ξm and ηm from the 
joint distribution of the residuals in each equation. In our estimation we specify the 
distribution of (ξm, ηm) as a bivariate Normal with correlation coeffi cient ρ. We find 
that ρ is positive, implying that the cost of voting tends to be higher for counties in 
which voters are more Democratic. 
Exogenous Cost Shifters Lastly, we discuss identification when there exist 
instruments (e.g., rainfall) that shift the cost of voting but not the preference of the 
voters. The point we wish to make is that the existence of exogenous cost shifters are 
20
neither necessary nor suffi cient for identification. 
To illustrate this point, consider the following discrete choice setup with instru-
ments zn, 
VA = uA(xn)− cx(xn)− cz(zn) 
VB = uB(xn)− cx(xn)− cz(zn) 
V0 = 0. 
where Vk denotes mean utility of choosing k ∈ {A,B, 0}. Here, uA(xn) is not necessar-
ily equal to −uB(xn) and the cost function is separated into two components, cx(xn) 
and cz(zn), where zn is a vector of cost shifters that is excluded from uk(xn). For any 
arbitrary function g(xn), consider an alternative model with ũk(xn) = uk(xn) + g(xn) 
(k ∈ {A,B}) and c̃x(xn) = cx(xn) + g(xn) as follows: 
VA = ũA(xn)− c̃x(xn)− cz(zn) 
VB = ũB(xn)− c̃x(xn)− cz(zn) 
V0 = 0. 
Because ũk(xn)− c̃x(xn) = uk(xn)−cx(xn), the two models are observationally equiv-
alent, and thus, uk(xn) and cx(xn) are not separately identified. In particular, cor-
relation between preference and cost cannot be identified because this model cannot 
rule out cx(xn) = 0, ∀xn. This is true even if zn has a rich support. Hence, it is not 
the the availability of instruments, but rather the obseravation that we can express 
uA(xn) = −uB(xn) that idetifies the primitives of the model. 
5 Specification and Estimation 
5.1 Specification 
We now specify bs(·), c(·), ps(·) and the distribution of (ξ, η) for our estimation. The 
function bs(·), which is the utility difference from having candidates D and R in 
offi ce, is specified as a function of a state-level preference shock, λs, and demographic 
characteristics, xn, consisting of age, race, income, religion, occupation, and years of 
21
schooling, i.e., 
bs(xn) = λs + β′bxn. 
The intercept, λs, is a parameter that we estimate for each state and it captures the 
state-level preference shock for the Democrats that is unaccounted for by demographic 
chracteristics. Voting cost is also specified as a linear function of xn as 
c(xn) = βc[1,x ′ n]′. 
We do not specifically model the presence of other elections such as gubernatorial and 
senetorial elections because previous studies (e.g., Smith, 2001) find that neither the 
presence nor the closeness of other elections affect turnout in presidential elections. 
We specify the voter’s perception of effi cacy as ps× p̃(xn), where p̃(·) is a function of the voter’s age, income, years of schooling as follows,20 
p̃(xn) = exp(β′pxn). 
We normalize ps = 1 for Alabama and normalize p̃(·) such that p̃(x̄) = 1 where x̄ is 
the national average of xn.21 
We specify the joint distribution of county-level preference shock ξ and cost shock 
η as a bivariate normal, N(0,Σ), where Σ is the variance covariance matrix with 
diagonal elements equal to σ2ξ , σ 2 η and off-diagonal elements ρσξση. 
Finally, we considered specifications that include weather related variables in c(·) in addition to the demographic characteristics. However, there is not enough variation 
in precipitation or temperature on the day of the 2004 Presidential election to affect 
turnout in a significant way.22 Thus, we do not include any weather related variables. 
20The set of variables we include in ps(xn) is a subset of xn that takes continuous values. We do not include dummy variables such as race, occupation and religion. Variation in c(·) changes the utility level additively, while variation in ps(·) changes it multiplicatively. As dummy variables takes only 0 and 1, it is diffi cult in practice to distinguish whether the effect of those variables are additive or multiplicative. Thus, estimating the model with dummy variables in both cost and effi cacy is diffi cult, and we include only continuous variables in ps(·). 21Note that we need two normalizations. Because we express ps(xn) as ps × p̃(xn), we need a 
scalar normalization on either ps or p̃(xn). We need an additional normalization because ps(·), c(·) and Fη(·) are identified only up to the variance of η. Assuming that p̃(x̄) = 1 eliminates this degree of freedom. 22We included weather variables in the simple model that assumes xn = xm (i.e., the demographic 
characteristics of voters in each county are assumed to be the same within county) and found the coeffi cients on the weather variables small and insignificant. 
22
5.2 Estimation 
We use method of moments to estimate the model parameters. Recall that the 
vote shares in county m are given by expressions (4), (5) and (6), where Fx,m is the distribution of xn in county m. For a fixed vector of model parameters, 
θ =(βb,{λs},βc,{ps},βp, σξ,ση,ρ), we can compute moments of expressions (4), (5) and (6) by integrating over ξ and η. Our estimation is based on matching the moments 
generated by the model with the corresponding sample moments. 
To be more precise, we define the first and second order moments implied by the 
model as follows, 
v̂k,m(θ) = Eξ,η[vk,m(ξ, η;θ)], ∀k ∈ {D,R}, v̂squaredk,m (θ) = Eξ,η[vk,m(ξ, η;θ)2], ∀k ∈ {D,R}, v̂crossm (θ) = Eξ,η[vD,m(ξ, η;θ)vR,m(ξ, η;θ)], 
where vk,m(ξ, η;θ) is the vote share of candidate k given a realization of (ξ, η) and 
parameter θ.23 Denoting the observed vote share of candidate k in county m as vk,m, 
our objective function, J(θ), is given by, 
J(θ) = ∑ 
k={D,R} 
( J1,k(θ) 
V̂ar(vk,m) + 
J2,k(θ) 
V̂ar(v2k,m) 
) + 
J3(θ) 
V̂ar(vD,mvR,m) , 
where 
J1,k(θ) = 1 
M 
M∑ m=1 
(v̂k,m(θ)− vk,m)2, ∀k ∈ {D,R}, 
J2,k(θ) = 1 
M 
M∑ m=1 
(v̂squaredk,m (θ)− v2k,m)2, ∀k ∈ {D,R}, 
J3(θ) = 1 
M 
M∑ m=1 
(v̂crossm (θ)− vD,mvR,m)2 . 
J1,k is the sum of squared differences between the expectation of the predicted vote 
23Computing v̂k,m(θ), v̂ squared k,m (θ), and v̂crossm (θ) requires integration over (ξ,η). For integration, 
we use a quadrature with [5× 5] nodes with pruning (See Jäckel, 2005) with a total of 21 nodes. 
23
share (v̂k,m(θ)) and the actual vote share (vk,m).24 J2,k is the sum of squared differ-
ences between v̂squaredk,m (θ) and the squared vote share, v2k,m. J3 is the sum of squared 
differences between the predicted and the actual cross terms. M is the total number 
of counties, ∑S 
s=1Ms, and V̂ar(z) denotes the sample variance of z. Note that, at the 
true parameter, each of the moments (J1,k, J2,k, J3) should be zero in expectation. 
The construction of our objective function closely follows our identification argu-
ment. The first moment, J1,k, matches the conditional expectation of the vote shares 
from the model with that from the data. Intuitively, J1,k corresponds to (12) and 
(14), and pins down βb, {λs}, βc/ps, βc/βp and ps/ps′ , following our identification discussion. The second and third moments, J2,k and J3, correspond to (15). These 
moments pin down βp, σξ,ση and ρ. 
6 Results 
The set of parameters that we estimate include those that are specific to each state, 
({λs},{ps}) and those that are common across all states (βb,σξ,βc,ση,βp,ρ). Table 2 reports the estimates of the latter set, while Tables 4 and 5 collect parameter estimates 
of the former set. 
Estimates of βb, σξ, βc, ση, βp, and ρ The first column of Table 2 reports 
the preference parameters. The estimate of the constant term in the first column cor-
responds to the preference of the voter who has xn equal to the national average and 
has λs equal to Alabama. We find that age and income enter the utility difference, 
bD − bR, negatively, implying that young and lower income voters are more likely to prefer Democrats. Years of schooling enters the utility difference positively, thus more 
educated voters are more likely to prefer Democrats. Hispanics, African American, 
and other non-Whites also prefer Democrats relative to non-Hispanics and Whites 
(excluded categories). In terms of occupation, voters in manufacturing and agricul-
ture are more likely to prefer Republicans compared to voters in the service sector 
(excluded category). The Religion variable carries a negative coeffi cient implying that 
Religious voters prefer Republicans more than non-Religious voters. 
In the second column of Table 2, we report the cost parameter estimates. The 
24We only use moments based on (4) and (5). The moment based on (6) is redundant because (4), (5) and (6) sum up to one. 
24
Estimate SE Estimate SE Estimate SE Age ­0.0038 (0.0033) ­0.0325 (0.0165) 0.0226 (0.0100) Years of Schooling 0.0829 (0.0211) ­0.2802 (0.1109) 0.0170 (0.0613) log(income) ­0.4685 (0.0537) ­1.7382 (0.5317) ­1.0221 (0.2295) Hispanic 0.8652 (0.1479) 1.5157 (0.4080) African American 1.4706 (0.0771) 0.7715 (0.2023) Other Races 1.2665 (0.1469) 1.5375 (0.4321) Agriculture ­1.7834 (0.2142) ­5.7448 (3.1592) Manufacturing ­0.0228 (0.0788) ­0.3592 (0.1372) Religious ­0.5913 (0.0585) 0.2112 (0.0794) Constant ­0.0623 (0.0437) 1.0129 (0.1334) Sigma 0.1895 (0.0086) 0.1293 (0.1167) 
Rho 
Preference Cost Efficacy 
0.7291 (0.5427) 
Table 2: Parameter Estimates: The table reports the parameter estimates of the voters’ preferences, costs, and perception of voting effi cacy. The estimate of the constant term in the first column corresponds to the preference of the voter who has xn equal to the national average and has λs equal to Alabama. The estimate of the constant term in the second column corresponds to the cost of a voter whose characteristics are set to the national mean. The variable log(income) is log of income divided by 1000. Standard errors are reported in parentheses. 
estimate of the constant term in the second column corresponds to the cost of a voter 
whose characteristics are set to the national mean.We find that age, years of schooling, 
and income enter voting cost negatively. This implies that older, more educated, and 
higher income voters have lower cost of voting. Hispanic, African American, and 
Other Races have higher cost of voting relative to non-Hispanics and Whites. Voters 
in the service sector and Religious voters also have relatively high cost of voting. 
The third column of Table 2 reports the effi cacy parameters. We find that Age 
and Years of Schooling enter the perception of effi cacy positively, while Income enters 
negatively. This implies that older, more-educated and lower-income citizens tend to 
have higher perception of effi cacy. Given that older and more-educated voters have 
lower voting cost as well, they are more likely to be over-represented compared with 
young and less-educated voters. Regarding income, the overall effect on participation 
depends on the relative magnitudes of the cost and effi cacy coeffi cients. 
Finally, the last row of the table reports the estimate of ρ, which is the correlation 
25
between unobservable shocks ξ and η. The estimate is positive (0.729), implying that 
the correlation in the unobservable shocks tends to result in the election outcome to 
underweight the preference for Democrats. 
To sum, estimates reported in Table 2 show that preference, voting costs, and 
perception of effi cacy are correlated through both the observable characteristics and 
the unobservable shocks. Unobservable shocks in preference and cost have positive 
correlation. Regarding observable characteristics, younger voters, for example, tend 
to prefer Democrats, have higher cost of voting, and have lower perception of ef-
ficacy, making the election outcome underweight the support for Democrats from 
these voters. We find a similar correlation between preference and cost of voting for 
lower-income voters, minority voters, and voters in the service sector. In contrast, 
less-educated voters and Religious voters have higher cost of voting, while preferring 
Republicans. 
Representation and Preference Aggregation We now examine i) which 
demographic groups are under/overrepresented, and ii) how preference aggregation 
is affected by the overall correlation among preference, voting cost, and perception 
of effi cacy induced through demographics. Table 3 reports how marginal changes 
in the demographic variables affect the election outcome. In particular, the table 
reports the effect of a one-year increase in Age and Years of Schooling among the 
electorate, a one-percentage increase in Income among the electorate, and a one-
percentage point increase in the population share of each demographic characteristic 
(Hispanic, African American, etc.).25 The first two columns report the effect on vote 
shares. The third and fourth columns report the effect on the vote share margin and 
on turnout. The extent to which a particular demographic group is underrepresented 
or overrepresented is reflected in the marginal effect on turnout. 
Table 3 shows that younger, less-educated, and lower-income citizens are likely to 
25For computing the effect of a one-percentage point increase in the fraction of Hispanics (and similarly for other dummy variables such as Agriculture and Religious), we inject Hispanic voters to each county equaling 1% of the county’s voter population. The demographic characteristics of the injected Hispanic voters such as age and income are chosen to reflect the demographics of the existing Hispanic voters in each county. We then simulate the vote share and turnout with the new demographic composition. An alternative way to simulate the outcome is to use the unconditional distribution of the demographics of each county (as opposed to the conditional distribution of His-panic voters in each county). We find the results using the unconditional distribution to be very similar to the ones using the conditional distribution. 
26
Mean SE Mean SE Mean SE Mean SE Baseline 26.92% 30.07% ­3.15% 56.99% 
Age 0.57% (0.17%) 0.53% (0.14%) 0.05% (0.11%) 1.10% (0.28%) Years of Schooling 5.44% (1.25%) 0.77% (1.24%) 4.68% (0.97%) 6.21% (2.30%) Income ­0.08% (0.04%) 0.17% (0.05%) ­0.25% (0.03%) 0.10% (0.08%) 
Hispanic 0.01% (0.07%) ­0.21% (0.03%) 0.22% (0.07%) ­0.20% (0.09%) Non­Hispanic 0.00% (0.01%) 0.02% (0.00%) ­0.02% (0.01%) 0.03% (0.01%) 
African American 0.24% (0.03%) ­0.23% (0.02%) 0.47% (0.05%) 0.01% (0.02%) Other Races 0.06% (0.07%) ­0.24% (0.03%) 0.30% (0.07%) ­0.17% (0.08%) White ­0.05% (0.01%) 0.06% (0.01%) ­0.11% (0.02%) 0.02% (0.01%) 
Agriculture ­0.16% (0.08%) 0.58% (0.22%) ­0.74% (0.17%) 0.42% (0.28%) Manufacturing 0.03% (0.02%) 0.02% (0.02%) 0.01% (0.03%) 0.05% (0.03%) Service 0.00% (0.01%) ­0.02% (0.01%) 0.02% (0.01%) ­0.02% (0.01%) 
Religious ­0.12% (0.02%) 0.08% (0.02%) ­0.20% (0.03%) ­0.04% (0.02%) Non­Religious 0.02% (0.00%) ­0.02% (0.00%) 0.04% (0.01%) 0.01% (0.00%) 
Democrats Republicans Margin (D ­ R) Turnout 
Table 3: Marginal Effects of Demographic Characteristics on Election Outcomes. The table reports changes in vote share, vote share difference, and turnout from marginal changes in demographic characteristics. The reported changes correspond to a one-year increase in Age and Years of Schooling among the electorate, a one-percent increase in income among the electorate, and a one-percentage point increase in the population share of each demographic characteristic listed in rows 5 to 14. Standard errors are reported in parentheses. 
be underrepresented. In particular, a one-year increase in years of schooling increases 
voter turnout by 6.2 percentage points, indicating that less-educated citizens are 
heavily underrepresented. Also, Hispanic, Other Races, People in Service Industry, 
and Religious voters tend to be underrepresented. Among the dummy characteristics, 
people in agriculture sector is the most overrepresented group with 0.42 percentage 
point increase in turnout resulting from a one-percentage point increase in population. 
Table 3 also reports the relationship between representation and preference aggre-
gation. In the table, Age, Years of Schooling, African-American, Manufacturing, and 
Religious have the same sign in both turnout and the vote share difference between De-
mocrat and Republican. This implies that older, more-educated, African-American, 
Manufacturing, and non-Religious individual tend to be overrepresented and prefer 
Democrats. In contrast, Income, Hispanic, White, Other Races, and Agriculture and 
Service Industry have opposite sign in turnout and vote share difference. This implies 
27
that lower-income, Hispanic, Other Races, and Service Industry individuals tend to 
be underrepresented and prefer Democrats, while White and Agirculture industry 
individuals tend to be overrepresented and prefer Republicans. These results shows 
that there is a systematic selection in preferences of those who turn out. 
Estimate SE Estimate SE Alabama New Jersey 0.335 (0.050) Arkansas 0.453 (0.046) New Mexico 0.004 (0.088) California 0.307 (0.070) New York 0.318 (0.042) Colorado 0.245 (0.058) North Carolina 0.136 (0.036) Florida 0.082 (0.041) North Dakota 0.240 (0.048) Georgia ­0.024 (0.030) Ohio 0.239 (0.037) Idaho 0.026 (0.047) Oklahoma 0.123 (0.038) Illinois 0.333 (0.035) Oregon 0.249 (0.053) Indiana 0.195 (0.038) Pennsylvania 0.255 (0.041) Iowa 0.434 (0.039) South Carolina 0.011 (0.032) Kansas 0.002 (0.038) South Dakota 0.223 (0.043) Kentucky 0.328 (0.036) Tennessee 0.376 (0.039) Louisiana ­0.062 (0.034) Texas ­0.038 (0.035) Maryland 0.210 (0.055) Utah 0.044 (0.061) Michigan 0.313 (0.036) Virginia 0.166 (0.038) Minnesota 0.427 (0.038) Washington 0.386 (0.061) Mississippi ­0.068 (0.033) West Virginia 0.292 (0.045) Missouri 0.295 (0.034) Wisconsin 0.457 (0.039) Montana 0.162 (0.047) Wyoming ­0.042 (0.055) Nevada 0.194 (0.066) 
0 (Normalized) 
Table 4: Estimates of State Preference Fixed Effects Relateve to λAlabama. Stan-dard errors are reported in parentheses. Higher values imply stronger preference for Democrats. 
Estimates of State Specific Effects, λs and ps Table 4 presents the esti-
mates of the state fixed effects in the voter’s utility relative to λAlabama. Larger values 
imply that the voters in the corresponding state prefer Democrats. These state fixed 
effects capture the state-specific preferences for candidates after controlling for de-
mographics, which may include inherent preferences of the voters and/or the effect 
of campaign activities by the candidates. The estimates show that states such as 
Lousiana, Mississippi, and Wyoming have strong preferences for Republicans, while 
states such as Arkansas and Wisconsin have strong preference for Democrats. Note 
also that Democratic strongholds such as New York and California tend to have high 
estimated values of λs, while “red” states such as Georgia and Texas tend to have 
low estimated values of λs. 
28
Estimate SE Estimate SE Alabama New Jersey 0.693 (0.063) Arkansas 0.733 (0.039) New Mexico 1.191 (0.092) California 0.827 (0.061) New York 0.823 (0.048) Colorado 0.954 (0.063) North Carolina 0.826 (0.036) Florida 1.044 (0.053) North Dakota 0.983 (0.051) Georgia 0.832 (0.034) Ohio 1.204 (0.051) Idaho 1.012 (0.062) Oklahoma 0.980 (0.040) Illinois 0.995 (0.043) Oregon 1.197 (0.063) Indiana 0.751 (0.043) Pennsylvania 0.875 (0.051) Iowa 1.097 (0.051) South Carolina 0.832 (0.037) Kansas 0.819 (0.040) South Dakota 1.375 (0.076) Kentucky 1.046 (0.041) Tennessee 0.887 (0.039) Louisiana 1.185 (0.054) Texas 0.887 (0.038) Maryland 0.758 (0.049) Utah 1.086 (0.060) Michigan 1.061 (0.048) Virginia 0.826 (0.036) Minnesota 1.416 (0.072) Washington 0.901 (0.051) Mississippi 1.114 (0.048) West Virginia 0.879 (0.042) Missouri 1.090 (0.042) Wisconsin 1.379 (0.071) Montana 0.938 (0.052) Wyoming 1.000 (0.058) Nevada 0.737 (0.109) 
1 (Normalized) 
Table 5: Estimates of Statel Voting Effi cacy Fixed Effects. Standard errors are reported in parentheses. Alabama is set at 1 for normalization. 
Table 5 reports the state specific component of the perception of voting effi cacy, 
ps, with normalization pAlabama = 1. High values of ps correspond to high perception 
of voting effi cacy after controlling for demographics. Because electors are determined 
at the state level, the perception of voting effi cacy may vary across states, partly 
reflecting the pivot probability of the election in each state. We find that Minnesota, 
South Dakota, Wisconsin, and Ohio have the highest estimated values of voting ef-
ficacy, while New Jersey, Arkansas and Nevada have the lowest estimated values. 
Except for South Dakota, states with the highest effi cacy correspond to those that 
were considered as battleground states. We also find that states considered as party 
strongholds such as California and New York have low estimated values. These results 
suggest a weak positive relationship between pivot probability and perception of vot-
ing effi cacy. To illustrate this relationship, Figure 3 plots the estimates of ps and the 
winning margin, which proxies for the pivot probability. The estimated perception of 
voting effi cacy and the margin have a negative relationship with a slope of −0.16. 
While some of the forces of the rational-expectations pivotal voter model seem 
to be at play, the estimated values of ps suggest that the pivotal voter model is 
29
AL 
AR 
CA 
CO 
FL 
GA 
IDIL 
IN 
IA 
KS 
KY 
LA 
MD 
MI 
MN 
MS MO 
MT 
NV NJ 
NM 
NYNC 
ND 
OH 
OK 
OR 
PA SC 
SD 
TN TX 
UT 
VA 
WA WV 
WI 
WY 
.6 .8 
1 1. 
2 1. 
4 St 
at e­ 
sp ec 
ifi c  
ef fic 
ac y 
0 .1 .2 .3 .4 .5 Margin 
Figure 3: Margin and State-specific Effi cacy. The horizontal axis is the winning margin and the vertical axis is the estiamte of the state-specific component in voting effi cacy. The fitted line has a slope of —0.16. 
unlikely to explain voting behavior very well. Models of voting based on rational 
expectations would require ps in battleground states to be of orders of magnitude 
greater than those in party strongholds. However, our estimates of ps fall within a 
narrow range; the ratio of the estimated state-level effi cacy parameters, ps/ps′ , is at 
most two. This is unlikely under the rational-expectations pivotal voter model. Our 
results highlight the importance of relaxing the assumption of rational expectations 
on pivot probabiliy. 
Fit In order to assess the fit of our model, Figure 4 plots the county-level vote 
shares, voter turnout, and vote share margin predicted from the model against the 
data. The predicted vote shares, turnout, and vote share margin are computed by 
integrating out the draws of ξ and η. The plots line up around the 45 degree line, 
which suggests that the model fits the data well. 
In previous work, Coate et al. (2008) discusses the diffi culty of fitting the winning 
margin using the rational expectation pivotal voter model. In our paper, the model 
can fit the winning margin in the data well because we do not impose the rational 
expectations assumption. 
30
0 .2 
.4 .6 
.8 Pr 
ed ic 
tio n 
0 .2 .4 .6 .8 Data 
Democrat share 
0 .2 
.4 .6 
.8 Pr 
ed ic 
tio n 
0 .2 .4 .6 .8 Data 
Republican share 
0 .2 
.4 .6 
.8 1 
Pr ed 
ic tio 
n 
0 .2 .4 .6 .8 1 Data 
Turnout rate 
­.5 0 
.5 1 
Pr ed 
ic tio 
n ­.5 0 .5 1 
Data 
Margin (D ­ R) 
Figure 4: Fit. The figure plots county level predicted vote share, turnout, and vote share margin against data. 
Turnout and Intensity of Preferences We now discuss how intensity of pref-
erences is distributed and how it affects preference aggregation. Our discussion is 
related to the recent literature that studies how preference intensity afffects prefer-
ence aggregation (See, e.g., Campbell (1999), Casella (2005) and Lalley and Weyl 
(2015)), In our discussion, we interpret the absolute value of the utility difference, 
|b(xn)| = |bs(xn) + εn|, as intensity of preference. Note that our discussion on the intensity in this subsection may depend on the distributional assumption of idiosyn-
cratic preference error εn. 
First, Figure 5 plots b(xn) and c(xn) for each vector of demographic characteristics, 
xn, when the state specific preference parameter is set to the mean of all states, i.e., 
Σλs/S. Each circle represents a pair (b(xn), c(xn)) with the diameter of the circle 
proportional to the mass of voters with characteristics xn and εn in the population. 
Circles located to the right of the figure correspond to voters with high preference 
intensity for Democrats, circles to the left of the figure are those with high preference 
intensity for Republicans, and circles in the middle of the figure are those who are 
relatively indifferent. The figure shows a positive correlation between the voting cost 
and the preference for Democrats, implying that voters with high preference intensity 
31
Republicans Democrats 
­1 ­.5 
0 .5 
1 C 
os t c 
(x ) 
­10 ­5 0 5 10 Preference b(x) 
Figure 5: Scatter plot of b(xn) and c(xn). The figure plots b(xn) and c(xn) for each xn when the state-specific preference dummy is set to the mean, Σλs/S. The diameter of the circles is proportional to the mass of voters with characteristics xn and εn. 
for Democrats tend to have high cost of voting, while voters with high preference 
intensity for Republicans tend to have low cost of voting. The figure also shows that 
voters with negative cost of voting are largely Republican supporters. 
Second, Figure 6 plots the histogram of the utility difference, b(xn) (top panel), 
and the proportion of voters who turn out for given levels of b(xn) (bottom panel). 
Note that the top panel of the figure is constructed by weighting b(xn) by the distrib-
ution of xn and εn. The top panel shows that the distribution of the utility difference 
is roughly centered around zero, and has a slightly fatter tail on the Democrat’s side. 
The bottom panel shows that there is high turnout among voters with high prefer-
ence intensity for either party. This results is consistent with the theoretical result of 
Campbell (1999) in which he shows that an alternative preferred by a minority with 
strong preference intensity is likely to win. The panel also shows that the turnout is 
higher among Republican supporters than Democratic supporters at the same level 
of preference intensity. 
32
Figure 6: Histogram of Preference Intensity and Franction of Tunrout by Preference Intesity. The top panel plots the histogram of the utility difference, b(xn). The bottom panel plots the proportion of those who turn out for given levels of preference intensity. 
33
7 Counterfactual Experiments 
In our first counterfactual, we consider what the outcome of the election would be if 
the preferences of all the eligible voters are aggregated. In the results section above, 
we show that preference, voting cost, and perception of effi cacy are correlated, and 
that preferences of those who turn out do not necessarily reflect the preferences of 
the general population. In this counterfactual, we quantify the degree to which this 
discrepancy affects preference aggregation. 
In this counterfactual, we compute the election outcome by setting the voting cost 
to zero. Then, individuals vote for Democrats or Republicans depending on the sign 
of b̂s(xn)+ξ̂m+εn, where b̂s(·) and ξ̂m are the estimates of the net utility difference and county-level preference shock.26 Hence, we calculate the counterfactual county-level 
vote shares, ṽD,m and ṽR,m, as 
ṽD,m ≡ ∫ 
Φ ( b̂s(xn) + ξ̂m 
) dFx,m(xn), 
ṽR,m ≡ 1− ṽD,m. 
Note that our counterfactual results are robust to equlibrium adjustments to voters’ 
perception of effi cacy because a voter’s decision depends only on the sign of the utility 
difference. 
Democrats Republicans Turnout Rate Democrats Republicans Actual 48.3% 51.7% 55.1% 208 268 
Counterfactual 54.1% 45.9% 100.0% 300 176 (3.2%) (3.2%) n.a. (68.6) (68.6) 
Two­Party Vote Share # of Electors 
Table 6: Counterfactual Outcome Under Full Turnout. The table compares the actual outcome with the counterfactual outcome in which all voters turn out. The reported outcomes do not include the results for the 11 states that we drop from the sample. Standard errors are reported in prenthesis. 
In Tables 6 and 7 we compare the actual outcomes to the counterfactual outcomes 
26Note that there is a unique value of (ξ̂m, η̂m) that rationalizes the actual vote outcome given our estimates of voter preferences, costs and perception of effi cacy. We use these values of (ξ̂m, η̂m) to compute our counterfactual. 
34
for the 39 states in our sample. The first row of Table 6 reports the actual vote 
share, turnout rate, and the number of electors for the two parties. We report our 
counterfactual results in the second row. We find that the Democratic vote share in 
the counterfactual increases from 48.3% to 54.1%, reflecting our earlier finding that 
the utility difference and the voting costs are positively correlated. 
In terms of the number of electors, we find that the results are overturned in 8 
states at the estimated parameters, and the number of electors for the Democrats 
increases by 92 from 208 to 300. Overall, the Democrats would have won the 2004 
Presidential election if the preferences of all voters had been aggregated. Although 
there are 11 states that are not in our sample, 300 electors are larger than the number 
of electors needed to win the election (270).27 The standard errors in our parameter 
estimates translate to about a 82% probability that the number of electors for De-
mocrats exceeds 270. Note that this probability is the lower bound which assumes 
that all states not included in our sample vote for the Republicans electors. 
Table 7 presents the state-level breakdown of the counterfactual results. The two-
party vote share of the Democrats increases under compulsory voting in all states, 
but there is a considerable heterogeneity in the change across states. For example, in 
Texas, we find that the change in the two-party vote share for the Democrat is more 
than 10 percentage points (from 38.5% to 49.8%), while, in Minnesota, the change 
is only 1.7 percentage points. In general, the increase tends to be large for states 
with low turnout. The shaded rows in the table correspond to the states in which the 
winning party under the counterfactual switches from the actual result. There are 8 
such states including key states such as Florida and Ohio. 
In our second counterfactual, we examine how the outcomes change as we vary the 
level of turnout. We compute the outcomes corresponding to different levels of turnout 
(from 10% to 100% in increments of 10%) by adding (or subtracting) a constant to 
the cost of voting for all voters. Table 8 reports the results. We find a monotonic 
increase for both the vote share and the number of electors in favor of Democrats as 
the turnout increases, except for the change in the number of electors between 10% 
and 20% turnout. We also find that the election results would be overturned at a 
voter turnout level between 70% and 80%, at least for the subset of the states in our 
sample. Unlike the counterfactual of the compulsory voting discussed above, however, 
27There are a total of 538 electors including states that are excluded from our sample. The candidate needs 270 electors to win. 
35
Turnout Rate 
Actual Actual Actual Alabama 37.1% 42.9% (2.7%) 54.0% 0 0 (0.0) Arkansas 45.1% 51.2% (3.4%) 49.7% 0 6 (3.0) California 55.0% 64.1% (5.0%) 47.7% 55 55 (12.7) Colorado 47.6% 53.8% (3.2%) 59.2% 0 9 (2.6) Florida 47.5% 52.3% (2.8%) 57.0% 0 27 (9.7) Georgia 41.6% 48.8% (3.3%) 50.2% 0 0 (4.6) Idaho 30.7% 38.1% (2.8%) 58.1% 0 0 (0.0) Illinois 55.2% 59.9% (3.1%) 55.4% 21 21 (4.3) Indiana 39.6% 46.1% (3.1%) 52.4% 0 0 (1.1) Iowa 49.7% 52.3% (2.0%) 66.4% 0 7 (2.3) Kansas 37.1% 44.2% (3.0%) 57.4% 0 0 (0.0) Kentucky 40.0% 44.7% (2.5%) 56.1% 0 0 (0.0) Louisiana 42.7% 47.7% (2.6%) 57.3% 0 0 (1.0) Maryland 56.6% 61.5% (2.8%) 57.9% 10 10 (1.5) Michigan 51.7% 54.8% (2.2%) 63.5% 17 17 (4.2) Minnesota 51.8% 53.5% (1.5%) 73.4% 10 10 (2.3) Mississippi 40.1% 45.6% (2.7%) 52.7% 0 0 (0.0) Missouri 46.4% 49.2% (2.0%) 62.9% 0 0 (3.6) Montana 39.7% 45.1% (2.6%) 61.8% 0 0 (0.0) Nevada 48.7% 57.5% (4.8%) 47.4% 0 5 (1.4) New Jersey 53.4% 60.3% (3.7%) 55.2% 15 15 (3.5) New Mexico 49.6% 56.3% (3.9%) 53.1% 0 5 (1.4) New York 59.3% 65.2% (3.6%) 50.1% 31 31 (4.0) North Carolina 43.8% 49.2% (3.0%) 53.5% 0 0 (5.4) North Dakota 36.1% 42.0% (2.5%) 62.9% 0 0 (0.0) Ohio 48.9% 51.4% (1.9%) 64.9% 0 20 (7.7) Oklahoma 34.4% 42.1% (3.1%) 55.0% 0 0 (0.0) Oregon 52.1% 54.9% (2.2%) 65.6% 7 7 (1.7) Pennsylvania 51.3% 54.3% (2.4%) 60.5% 21 21 (5.4) South Carolina 41.4% 47.3% (3.1%) 50.3% 0 0 (0.9) South Dakota 39.2% 43.5% (2.0%) 66.5% 0 0 (0.0) Tennessee 42.8% 47.7% (2.7%) 53.3% 0 0 (1.9) Texas 38.5% 49.8% (4.5%) 45.7% 0 0 (14.7) Utah 26.7% 35.0% (2.9%) 53.7% 0 0 (0.0) Virginia 45.9% 51.7% (2.9%) 56.6% 0 13 (5.5) Washington 53.6% 57.9% (3.0%) 59.9% 11 11 (2.5) West Virginia 43.5% 48.9% (3.0%) 52.5% 0 0 (1.6) Wisconsin 50.2% 52.1% (1.5%) 71.4% 10 10 (2.9) Wyoming 29.7% 37.3% (2.8%) 62.0% 0 0 (0.0) 
Total 48.3% 54.1% (3.2%) 55.1% 208 300 (68.6) 
Counterfactual 
Two­Party Vote Share of Democrats # of Electors for Democrats 
Counterfactual 
Table 7: State-level simulation results with compulsory voting. Shaded rows corre-spond to the states in which the winning party under the counterfactual differs from the actual data. Total number of electors is 538 (the total number of electors for the states included in our data is 476), and 270 electors are needed to win the election.. 
36
Turnout Democrats Republicans Democrats Republicans 100% 54.1% 45.9% 54.1% 300 176 
90% 47.7% 42.4% 52.9% 300 176 80% 41.2% 38.8% 51.5% 281 195 70% 35.1% 34.9% 50.2% 225 251 60% 29.3% 30.7% 48.9% 220 256 
(Actual) 55.1% 26.6% 28.5% 48.3% 208 268 50% 23.8% 26.2% 47.6% 198 278 40% 18.5% 21.5% 46.2% 198 278 30% 13.4% 16.6% 44.8% 72 404 20% 8.7% 11.3% 43.4% 62 414 10% 4.3% 5.7% 43.0% 120 356 
Vote Share ElectorsTwo­Party Democrat Share 
Table 8: Election Outcomes at Various Levels of Turnout. We change the constant term in the voter’s cost function to compute the election outcome under various levels of turnout. 
this counterfactual exercise (other than the 100% turnout case) has a limitation that 
we cannot account for possible endogenous changes in the perception of effi cacy. 
References 
Akerlof, George A and William T Dickens, “The economic consequences of cognitive dissonance,”The American Economic Review, 1982, pp. 307—319. 
Atkeson, Lonna Rae, “"Sure, I voted for the winner!" Overreport of the primary vote for the party nominee in the national election studies,” Political Behavior, 
1999, 21 (3), 197—215. 
Barkume, Anthony J, “Identification of preference for election outcomes from aggregate voting data,”Public Choice, 1976, 27 (1), 41—58. 
Bendor, Jonathan, Daniel Diermeier, and Michael Ting, “A behavioral model of turnout,”American Political Science Review, 2003, 97 (02), 261—280. 
Berry, Steven T, “Estimating discrete-choice models of product differentiation,” The RAND Journal of Economics, 1994, 25 (2), 242—262. 
37
Brunell, Thomas L and John DiNardo, “A propensity score reweighting ap-
proach to estimating the partisan effects of full turnout in American presidential 
elections,”Political Analysis, 2004, 12 (1), 28—45. 
Brunnermeier, Markus K and Jonathan A Parker, “Optimal Expectations,” American Economic Review, 2005, 95, 4. 
Campbell, Colin M, “Large electorates and decisive minorities,”Journal of Polit-ical Economy, 1999, 107 (6), 1199—1217. 
Cascio, Elizabeth U and Ebonya Washington, “Valuing the Vote: The Redis-tribution of Voting Rights and State Funds Following the Voting Rights Act of 
1965,”The Quarterly Journal of Economics, 2013. 
Casella, Alessandra, “Storable votes,”Games and Economic Behavior, 2005, 51 (2), 391—419. 
Citrin, Jack, Eric Schickler, and John Sides, “What if everyone voted? Sim-ulating the impact of increased turnout in senate elections,”American Journal of 
Political Science, 2003, 47 (1), 75—90. 
Coate, Stephen andMichael Conlin, “A group rule: Utilitarian approach to voter turnout: Theory and evidence,”American Economic Review, 2004, pp. 1476—1504. 
, , and Andrea Moro, “The performance of pivotal-voter models in small-scale elections: Evidence from Texas liquor referenda,” Journal of Public Economics, 
2008, 92 (3), 582—596. 
Degan, Arianna and Antonio Merlo, “A structural model of turnout and voting in multiple elections,”Journal of the European Economic Association, 2011, 9 (2), 
209—245. 
DellaVigna, Stefano, John A List, Ulrike Malmendier, and Gautam Rao, “Voting to tell others,”Technical Report 2015. 
DeNardo, James, “Turnout and the Vote: The Joke’s on the Democrats,”American Political Science Review, 1980, 74 (02), 406—420. 
Dhillon, Amrita and Susana Peralta, “Economic theories of voter turnout,”The Economic Journal, 2002, 112 (480), F332—F352. 
38
Downs, Anthony, An economic theory of democracy, New York, 1957. 
Duffy, John andMargit Tavits, “Beliefs and voting decisions: A test of the pivotal voter model,”American Journal of Political Science, 2008, 52 (3), 603—618. 
Feddersen, Timothy and Alvaro Sandroni, “A theory of participation in elec-tions,”The American Economic Review, 2006, pp. 1271—1282. 
Feddersen, Timothy J, “Rational choice theory and the paradox of not voting,” Journal of Economic Perspectives, 2004, pp. 99—112. 
Fujiwara, Thomas, “Voting Technology, Political Responsiveness, and Infant 
Health: Evidence from Brazil,”Econometrica, 2015, 83 (2), 423—464. 
Gordon, Brett R and Wesley R Hartmann, “Advertising effects in presidential elections,”Marketing Science, 2013, 32 (1), 19—35. 
Haile, Philip A and Elie Tamer, “Inference with an incomplete model of English auctions,”Journal of Political Economy, 2003, 111 (1), 1—51. 
Hansford, Thomas G and Brad T Gomez, “Estimating the electoral effects of voter turnout,”American Political Science Review, 2010, 104 (02), 268—288. 
Harsanyi, John C, “Rule utilitarianism, rights, obligations and the theory of ratio-nal behavior,”Theory and Decision, 1980, 12 (2), 115—133. 
Hotz, V Joseph and Robert A Miller, “Conditional choice probabilities and the estimation of dynamic models,” The Review of Economic Studies, 1993, 60 (3), 
497—529. 
Husted, Thomas A and Lawrence W Kenny, “The Effect of the Expansion of the Voting Franchise on the Size of Government,” Journal of Political Economy, 
1997, pp. 54—82. 
Jäckel, Peter, “A note on multivariate Gauss-Hermite quadrature,” 
Technical Report 2005. Sourced from: www.pjaeckel.webspace. virgin-
media.com/ANoteOnMultivariateGaussHermiteQuadrature.pdf. 
Kanazawa, Satoshi, “A possible solution to the paradox of voter turnout,” The 
Journal of Politics, 1998, 60 (04), 974—995. 
39
Karp, Jeffrey A and Susan A Banducci, “Political effi cacy and participation in twenty-seven democracies: How electoral systems shape political behaviour,” 
British Journal of Political Science, 2008, 38 (02), 311—334. 
Kroth, Verena, Valentino Larcinese, and JoachimWehner, “A Better Life For All? Democratization and Electrification in Post-Apartheid South Africa,”2013. 
Lalley, P Steven and E Glen Weyl, “Quadratic Voting,”2015. 
Ledyard, John O, “The pure theory of large two-candidate elections,” Public Choice, 1984, 44 (1), 7—41. 
Leighley, Jan E and Jonathan Nagler,Who Votes Now?: Demographics, Issues, Inequality, and Turnout in the United States, Princeton University Press, 2013. 
Levine, David K and Thomas R Palfrey, “The paradox of voter participation? A laboratory study,”American political science Review, 2007, 101 (01), 143—158. 
Lijphart, Arend, “Unequal Participation: Democracy’s Unresolved Dilemma Pres-idential Address,”American political science review, 1997, 91 (01), 1—14. 
Martinez, Michael D and JeffGill, “The effects of turnout on partisan outcomes in US presidential elections 1960—2000,” Journal of Politics, 2005, 67 (4), 1248— 
1274. 
McDonald, Michael P and Samuel L Popkin, “The myth of the vanishing voter,”American Political Science Review, 2001, 95 (4), 963—974. 
Merlo, Antonio, “Whither political economy? Theories, facts and issues,”in Whit-ney Newey Richard Blundell and Torsten Persson, eds., Advances in Economics and 
Econometrics, Theory and Applications: Ninth World Congress of the Econometric 
Society, Vol. I, Cambridge: Cambridge University Press, 2006, pp. 381—421. 
Miller, Grant, “Women’s suffrage, political responsiveness, and child survival in American history,”The Quarterly Journal of Economics, 2008, 123 (3), 1287. 
Minozzi, William, “Endogenous Beliefs in Models of Politics,”American Journal of Political Science, 2013, 57 (3), 566—581. 
40
Myatt, David, “A rational choice theory of voter turnout,”London Business School, 2012. 
Palfrey, Thomas R and Howard Rosenthal, “A strategic calculus of voting,” 
Public Choice, 1983, 41 (1), 7—53. 
and , “Voter participation and strategic uncertainty,”American Political Sci-
ence Review, 1985, 79 (01), 62—78. 
Riker, WilliamH and Peter C Ordeshook, “A Theory of the Calculus of Voting,” American political science review, 1968, 62 (01), 25—42. 
Shachar, Ron and Barry Nalebuff, “Follow the leader: Theory and evidence on political participation,”American Economic Review, 1999, pp. 525—547. 
Smith, Mark A, “The contingent effects of ballot initiatives and candidate races on turnout,”American Journal of Political Science, 2001, pp. 700—706. 
Strömberg, David, “How the Electoral College influences campaigns and policy: the probability of being Florida,”The American Economic Review, 2008, 98 (3), 
769—807. 
Tucker, Harvey J and James DeNardo, “Does heavy turnout help Democrats in presidential elections?,”American Political Science Review, 1986, 80 (04), 1291— 
1304. 
8 Appendix 
8.1 Appendix A: Data Construction 
In this Appendix, we explain how we construct the joint distribution of demographic 
characteristics and citizenship status at the county level. We first use the 5% Pub-
lic Use Microdata Sample of the 2000 U.S. Census (hereafter PUMS), which is an 
individual-level dataset, to estimate the covariance matrix between the demographic 
variables and citizenship information within each public use microdata area (PUMA). 
In particular, we estimate the joint distribution of the discrete demographic charac-
teristics (Race, Hispanic, Citizenship) by counting the frequency of occurence, and 
41
then estimate a covariance matrix for the continuous demographic variables (Age, 
Income, years of schooling) for each bin. Because the PUMA and counties do not 
necessarily coincide, we estimate covariance matrices for each PUMA and then use 
the correspondence chart provided in the PUMS website to obtain estimates at the 
county level. 
In the second step, we construct the joint distribution of demographic character-
istics by combining the covariance matrix estimated in the first step and the mar-
ginal distributions of each of the demographic variables at the county level obtained 
from Census Summary File 1 through File 3. We discretize continuous variables into 
coarse bins. We discretize age into 3 bins, income into 6 bins: (1) $0-$25,000, (2) 
$25,000-$50,000, (3)$50,000-$75,000, (4) $75,000-$100,000, (5) $100,000-$150,000, (6) 
$150,000-) and years of schooling into 5 bins: (1) Less than 9th grade, (2) 9th-12th 
grade with no diploma, (3) highschool graduate, (4) some college with no degree or 
associate degree, (5) bachelor degree or higher. so that there are 1,620 bins in to-
tal. The joint distribution of demographic characteristics that we create gives us a 
probability mass over each of the1,620 bins for each county. 
Finally, we augment the census data with religion data obtained from Religious 
Congregations and Membership Study 2000. This data has information on the share 
of the population with adherence to either “Evangelical Denominations”or “Church 
of Jesus Christ of Latter-day Saints”at the county level. Because the Census does 
not collect information on religion, we do not know the correlation between the re-
ligion variable and the demographic characteristics in the Census. Thus, we assume 
independence of the religion variable and other demographic variables. As a result, 
there are 3,240 bins in our demographics distribution. 
8.2 Appendix B: Identification of c(·), p(·), and Fη in the gen-eral case 
In this Appendix, we show that c(·), p(·), and Fη are identified even when the max operator in equation (11) binds with positive probability. Note that our argument in 
the main text considered only the case in which the max operator never binds. Recall 
42
that 
Φ−1 (1− vD,m)− Φ−1 (vR,m) 
2︸ ︷︷ ︸ ≡Ym 
= max 
{ 0, c(x̄m) 
p(x̄m) + 
ηm p(x̄m) 
} , ηm ⊥ x̄m. (16) 
In this appendix, we work with the normalization that the value of p(·) at some x̄m = x0 as p(x0) = 1. This amounts to a particular normalization of variance of η. 
Note that the distribution of Ym (the left hand side of equation (16)) conditional on 
x̄m = x0 is a truncated distribution with mass at zero. Figure 7 illustrates this when 
the mass at zero is less than 50% and Fη is symmetric and single peaked at zero. 
First, we present our identification discussion for the case that Fη is symmetric 
and single peaked at zero. As Figure 7 illustrates, the median of Ym conditional on 
x̄m = x0 directly identifies c(x0) under these assumptions. Also, the density of η, fη, 
is identified above the point of truncation. Formally, fη(F−1η (t)) is identified for any 
t > t(x0), where 
t(x0) = Pr (Ym = 0|x0) . 
Hence, fη(0) is identified from the height of the density of Ym at the median. 
Now consider x1 6= x0. Assume again that t(x1) < 0.5. Then, c(x1)/p(x1) is 
identified from the conditional median of Ym and p(x1)fη(0) is identified by the height 
of the conditional density of Ym at the median. Given that fη(0) is identified, c(x1) 
and p(x1) are both identified. Moreover, Fη is identified over its full support if there 
exists suffi cient variation in x, i.e., infx t(x) = 0 
We now consider the case in which Fη is not restricted to be symmetric and single 
peaked and t(x0) may be less than 0.5. The distribution of Ym is identified above 
t(x0) as before. Now consider x1 6= x0. Similar as before, we identify p(x1)fη(F−1η (τ)) 
for τ above t(x1).28 If we let τ be any number larger than max{t(x0), t(x1)}, both fη(F 
−1 η (τ)) and p(x1)fη(F−1η (τ)) are identified. Hence p(x1) is identified. Similarly, 
p(·) is identified for all x. 
We now consider identification of c(·). We present two alternative assumptions on Fη and show that c(·) can be identified under either assumption. First, assume that the median of η is zero, Med(η) = 0, and that there exists x = x2 such that 
28Note that we identify fη/p(x1) ( F−1η/p(x1)(t) 
) , where fη/p(x1)(·) and F 
−1 η/p(x1) 
(·) are the density 
of η/p(x1) and the inverse distribution of η/p(x1), respectively. Note that fη/p(x1) ( F−1η/p(x1)(t) 
) = 
p(x1)fη(F −1 η (t)). 
43
Figure 7: The distribution of Ym conditional on x = x0 and x = x1 when the dis-tribution of η is symmetric and single peaked, and t(x0), t(x1) < 0.5, where t(x) is the probability that Ym is equal to zero conditioanl on x. Note that the distribu-tion of Ym is truncated at zero. The conditional median of Ym identifies c(x0) and c(x1)/p(x1), and the height of the density at the conditional median identifies fη(0) and p(x1)fη(0). 
44
t(x2) < 1/2. The latter assumption means that more than half of the counties have 
turnout less than 100% when x = x2. Then, the median of Ym conditional on x2 
identifies c(x2)/p(x2). Now consider any x1 6= x2 and let τ be any number larger 
than max{t(x2), t(x1)}. Let z1 and z2 be the τ quantile of Ym conditional on x1 and 
x2, respectively. z1 and z2 are clearly identified. Then, 
p(x1) [ F−1η/p(x1)(τ)− F−1η/p(x1)(1/2) 
] = p(x2) 
[ F−1η/p(x2)(τ)− F−1η/p(x2)(1/2) 
] ⇔ p(x1) 
[ z1 − 
c(x1) 
p(x1) 
] = p(x2) 
[ z2 − 
c(x2) 
p(x2) 
] ⇔ c(x1) 
p(x1) = z1 − 
p(x1) 
p(x2) 
( z2 − 
c(x2) 
p(x2) 
) . (17) 
Given that all of the terms on the right hand side of (17) are identified, c(x1)/p(x1) 
is identified. 
Alternatively, assume that E(η) = 0 and infx t(x) = 0. We now show that c(·) is identified under these alternative assumptions. Intuitively, this latter assumption 
means that there exist values of x for which the max operator is never binding. In 
this case, we can fully recover the distribution of Fη(·). Then we can identify the distribution of c(x)/p(x) + ηm/p(x) for any x. Hence we identify c(·)/p(·). 
45