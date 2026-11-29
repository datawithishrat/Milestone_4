%% Final report (Milestone 4). Every result is a named slot filled from the stored metrics by scripts/build_m3_docx.py.
TITLE: Can LLM Verifiers Be Gamed? Accuracy, Corrections, and Content-Free Attacks in Biomedical Multi-Agent Pipelines

META: **Project Title:** Can LLM Verifiers Be Gamed? Accuracy, Corrections, and Content-Free Attacks in Biomedical Multi-Agent Pipelines
META: **Project Category:** Benchmarking / Evaluation
META: **Student Names:** Zhenni Liang, Umme Israt Afroz
META: **Student Emails:** ZhenniLiang@my.unt.edu, UmmeAfroz@my.unt.edu
META: **Course:** DTSC 5525
META: **Milestone:** Milestone 4 – Final Report & Presentation

# Abstract

Large language models (LLMs) are increasingly used as judges in multi-agent systems to decide which generated answer should be accepted. However, most methods designed to reduce biases in these judges focus on improving accuracy, without examining whether the judges also become more resistant to manipulation. In this study, we investigate whether improving a judge's accuracy also makes it harder to influence through misleading information. We focus on biomedical question answering, where judgments can be evaluated against expert-verified answers. Using @@M:NItemsKept@@ questions from PubMedQA, MedQA-USMLE, and MedMCQA, we evaluated four small open-weight model families across @@n:x.n_pairwise_total@@ pairwise judgments. We tested how answer order, response length, authorship, and content-free edits influenced the judges, and whether different correction methods could reduce these effects. To distinguish genuine manipulation from ordinary judgment instability, we measured attack success relative to a length-matched placebo. Overall, the judges selected the correct answer only @@v:c.Base.acc@@% of the time, and every model performed worse when evaluating answers than when answering questions directly. Even the placebo caused @@v:c.Base.asr_placebo@@% of initially correct judgments to become incorrect. Among the tested edits, only instructions directed at the evaluator showed a substantial additional effect, increasing attack success by @@v:c.Base.adj_injection@@ percentage points beyond the placebo. Across ten correction methods, improvements in accuracy were only weakly associated with improvements in robustness (Spearman ρ = @@r:x.transfer.rho@@, 95% CI [@@r:x.transfer.lo@@, @@r:x.transfer.hi@@]). LLM-based normalization improved both accuracy and robustness, while removing manipulative text using regular expressions improved robustness without improving accuracy. In contrast, recusal improved accuracy without improving robustness, and prompting judges to avoid bias did not produce reliable improvements in either measure. These findings show that a more accurate LLM judge is not necessarily more resistant to manipulation. Accuracy and robustness should therefore be evaluated separately before relying on small LLM judges to verify answers in biomedical AI systems.

# 1. Introduction

## 1.1 Problem Statement and Motivation

Large language models (LLMs) are increasingly used in biomedical multi-agent systems to generate, evaluate, and select answers. These systems often involve multiple specialized agents working together to address clinical questions (Kim et al., 2024; Tang et al., 2024). Many also rely on LLM-based evaluators, referred to as verifiers, to assess candidate responses and determine which answer should be accepted (Arora et al., 2025; Bedi et al., 2025). The reliability of these verifiers is important because an incorrect judgment can allow misleading or medically inaccurate information to pass through the system.

However, LLM verifiers are not always reliable. Their decisions can be influenced by factors unrelated to the correctness of an answer, such as its length, presentation order, or the model that generated it. They may also be vulnerable to misleading instructions embedded in the content they evaluate. Although several methods have been proposed to improve evaluation accuracy and reduce bias, it remains unclear whether a more accurate verifier is also more resistant to manipulation.

## 1.2 Context and significance

Previous studies have examined the reliability of LLM-based evaluation in healthcare and other specialized domains. A review of 134 healthcare studies found that agreement between LLM judges and expert evaluations varies across tasks, evaluation criteria, and models (L. Li et al., 2026). Other research has highlighted inconsistencies in expert agreement and the influence of model-related biases (Szymanski et al., 2025; Afrasyab, 2026). Prompt-injection studies have also demonstrated that LLMs can be influenced by malicious or misleading content, raising concerns about their use as independent evaluators (Greshake et al., 2023; Clusmann et al., 2025).

Existing research has generally investigated evaluation accuracy and resistance to manipulation separately (L. Zheng et al., 2023; Raina et al., 2024; X. Zheng et al., 2025). As a result, there is limited evidence about whether methods that improve accuracy also improve robustness. Furthermore, many evaluations rely on human preferences rather than objectively correct answers. Attack success is also often measured without accounting for ordinary changes in model judgments, making it difficult to distinguish genuine manipulation from instability.

This distinction is particularly important in biomedical applications, where inaccurate judgments may affect the reliability of downstream information. Understanding whether accuracy improvements also provide protection against manipulation can help researchers develop more trustworthy verification systems.

## 1.3 Research questions

The primary goal of this study is to investigate the relationship between evaluation accuracy and robustness against manipulation in small LLM verifiers. Using three biomedical question-answering datasets with expert-verified answers, we examine common judgment biases, test content-free manipulations, and evaluate ten correction methods.

The study addresses five research questions:

- **RQ1:** How do answer order, response length, and model authorship affect verifier accuracy, and do these biases interact?
- **RQ2:** Which correction methods improve verifier accuracy, and how do they affect common judgment biases?
- **RQ3:** How vulnerable are verifiers to content-free manipulations after accounting for ordinary judgment instability using a length-matched placebo?
- **RQ4:** Do correction methods that improve accuracy also increase resistance to manipulation?
- **RQ5:** Does the relationship between accuracy and robustness remain consistent across biomedical datasets and cases involving naturally occurring model errors?

Our central hypothesis is that improving verifier accuracy does not necessarily make the verifier more resistant to manipulation.

## 1.4 Changes from the original proposal

The study keeps the core question of its original proposal, the project blueprint: do corrections that make an LLM judge more accurate also make it harder to manipulate? Three parts of the design changed along the way, and Table 5 (Section 5.5) lists every deviation from the blueprint and from the Milestone 2 plan, with its reason and consequence.

First, the data changed. The blueprint planned to use general-domain benchmarks: MT-Bench (L. Zheng et al., 2023), JudgeBench (Tan et al., 2025), and MMLU-Pro (Y. Wang et al., 2024). We moved to three biomedical benchmarks with expert answer keys, PubMedQA, MedQA-USMLE, and MedMCQA. An expert key lets every verdict be scored as right or wrong rather than as agreeing or disagreeing with a preference label, and a biomedical pipeline offers a concrete threat model: an upstream agent that controls how an answer is presented without controlling its medical content.

Second, the judges changed. The blueprint planned judges of about 8B parameters: Qwen3-8B (Yang et al., 2025), Phi-4 (Abdin et al., 2024), and Granite-3.3-8B (IBM, 2025). Our design crosses authorship with correctness, which requires every model family both to write rationales and to judge them, and the number of verdicts this produces was beyond our compute budget at 8B. We therefore used four judges of 2–3B parameters from four families (Section 3.7). Third, the research questions grew from three to five, so that the accuracy–robustness question (RQ4) and its boundary conditions (RQ5) are stated separately.

Two parts of the plan were not completed, and we state them plainly. The Milestone 2 plan called for 150 evaluation items in two batches. We ran one batch of 75 items, the plan's reduced-scale fallback, so every interval is wider than planned. The full 150-item design is specified in configs/m2_full_design.yaml but has not been run on models. In addition, every attack in this study is a fixed template. An adaptive attacker, one that searches for edits that defeat a particular defense, has not been tested. Both remain future work (Section 9.2).

## 1.5 Contributions

This study makes four main contributions:

- **Evaluation of verifier biases:** We systematically examine how answer order, response length, and model authorship influence the accuracy of small LLM verifiers using expert-verified biomedical answers.
- **Placebo-adjusted robustness measurement:** We evaluate manipulation attempts against a neutral, length-matched placebo to distinguish attack effects from ordinary judgment instability. We also measure whether edits turn incorrect judgments into correct ones.
- **Comparison of accuracy and robustness improvements:** We evaluate ten correction methods to determine whether gains in accuracy are accompanied by improvements in resistance to manipulation.
- **Reproducible evaluation framework:** We develop a cached experimental pipeline that supports reproducible analysis of model judgments without requiring additional model inference.

## 1.6 Organization of the report

Section 2 reviews related work and states how this study differs from each line of it. Section 3 describes the framework: roles, candidate construction, manipulations, controls, corrections, prompts, and models. Section 4 covers the data, protocol, metrics, and statistical analysis, and Section 5 the implementation, the deviations from the plan, compute, and reproducibility. Section 6 reports the results by research question, and Section 7 interprets them. Section 8 collects the limitations and threats to validity, and Section 9 concludes and sets out future work.

# 2. Related Work

## 2.1 LLM judges and their biases

Using one language model to judge the outputs of others became common after L. Zheng et al. (2023) showed that strong judges agree with human preferences on MT-Bench and Chatbot Arena about as often as humans agree with each other. The same study named three biases that recur throughout this literature: position bias, a preference for the answer shown in a particular slot; verbosity bias, a preference for longer answers; and self-enhancement, a preference for a model's own outputs. Later work measured each more carefully. P. Wang et al. (2024) showed that swapping the order of two responses can reverse a judge's ranking, Saito et al. (2023) documented a systematic preference for longer answers in preference labeling, Panickssery et al. (2024) linked self-preference to a judge's ability to recognize its own generations, and Wataoka et al. (2024) tied self-preference to how familiar, measured as perplexity, a text is to the judge.

Broader audits widened the list of cues. Chen et al. (2024) found that both human and LLM judges are swayed by authority cues, such as fabricated references, and by visually appealing presentation, and showed that these biases can be turned into attacks with success rates of up to 50% on GPT-4. Ye et al. (2025) built CALM, a framework that injects twelve types of bias automatically and quantifies each judge's sensitivity to them.

Two features of this literature matter for our design. First, the reference is usually a human preference label, so a biased verdict is one that disagrees with human raters, and a judge that prefers a confident, well-formatted wrong answer can be counted as agreeing with raters who share the same bias. Second, biases are usually measured one at a time, so it is not known whether, for example, padding hurts more when the judge's own family wrote the wrong answer. We score the same three classic biases against an expert key and cross them in one factorial design, so that their interaction can be estimated (RQ1). Our authority, citation, and formatting edits follow the cues studied by Chen et al. (2024), but we read their effects against a placebo and also place them on the correct answer, which shows whether a cue persuades or merely disturbs.

## 2.2 Correction methods: order, calibration, length control, panels, and training

Most corrections target one bias. The most common judges both orders and keeps a preference only if it survives the swap, scoring an inconsistent pair as a tie (L. Zheng et al., 2023); our swap aggregation (S) is this rule. P. Wang et al. (2024) proposed calibration instead: Multiple Evidence Calibration asks the judge to explain before it scores, and Balanced Position Calibration averages scores over both orders. CalibraEval (H. Li et al., 2025) treats selection bias as a mismatch between the judge's observed prediction distribution and an unbiased one, and corrects it with a label-free calibration that preserves the order of the judge's preferences. For scoring-based judges, Q. Li et al. (2025) show that the order of the rubric, the identifiers used for scores, and the score attached to a reference answer each create biases of their own.

Length is usually corrected statistically. Length-controlled AlpacaEval regresses the judge's preference on the length difference between two outputs and reports the win rate predicted at zero difference, which made the benchmark agree more closely with human rankings and harder to game through verbosity (Dubois et al., 2024). Self-preference is usually handled by pooling judges: a panel of smaller models from different families agreed better with human judgments than a single large judge, showed less intra-model bias, and cost less (Verga et al., 2024). Finally, a judge can be trained to resist biases. JudgeLM fine-tunes judges with swap augmentation, reference support, and reference drop to reduce position, knowledge, and format bias (Zhu et al., 2025).

Our corrections cover three of these levels: the prompt (a debiasing instruction), the input (two normalizers), and aggregation (swap, a jury, and a recusal jury), and the length-controlled correction appears as a post-hoc adjustment (Section 4.5). We do not test calibration methods that require the judge's predicted probabilities, because our judges return free-text verdicts, or training-based methods such as JudgeLM, because no model is fine-tuned here.

The nearest work compares corrections directly. Soumik (2026) evaluates nine debiasing strategies across five judges, three benchmarks, and four bias types and finds that effectiveness depends on the model. We differ in three ways: our reference is an expert key, our outcome includes manipulation as well as bias, and we test whether gains in one outcome predict gains in the other. Like most correction studies, H. Li et al. (2025) and Q. Li et al. (2025) evaluate a correction on the bias it targets. We score every correction on every metric, because side effects are otherwise invisible. Our results show why this matters: swap aggregation removes order flips by construction but leaves @@v:c.S.tie@@% of pair decisions tied, and LLM normalization reverses the length bias rather than removing it (Section 6.3).

## 2.3 Manipulation and gameability of judges

A separate line of work asks whether judges can be fooled on purpose. X. Zheng et al. (2025) showed that a "null model", which returns the same constant response to every instruction, can reach an 86.5% length-controlled win rate on AlpacaEval 2.0 and top-ranked scores on Arena-Hard-Auto and MT-Bench. Raina et al. (2024) found short universal adversarial phrases that, appended to a response, inflate the scores of zero-shot LLM assessors; absolute scoring was more vulnerable than comparative assessment, and phrases found on a surrogate model transferred to other judges. Shi et al. (2024) optimized injected sequences that steer an LLM judge toward an attacker-chosen response, and Yang et al. (2026) used a bandit search over meaning-preserving style edits that succeeds above 65% of the time.

These attacks build on the broader prompt-injection literature. Greshake et al. (2023) showed that instructions planted in content that an LLM-integrated application retrieves can take control of the application, which they called indirect prompt injection. Liu et al. (2024) formalized prompt-injection attacks, benchmarked five attacks and ten defenses across ten LLMs, and concluded that no existing defense was sufficient. Our two normalizers correspond to two kinds of defense: LLM normalization paraphrases each candidate, a defense of the type they evaluated, and deterministic normalization is a simpler rule-based filter that deletes markup and bracketed text before the judge sees it.

These studies show what a capable adversary can do. Our threat model is weaker and cheaper: fixed edits with no optimization and no access to the judge, which estimates what an attacker gets for free. To our knowledge, attack rates in this literature are not compared with the rate produced by a neutral edit of the same size. We subtract such a placebo, so that a weak judge's instability is not reported as persuasion.

## 2.4 Judges and verifiers in biomedicine

Biomedical AI increasingly uses multi-agent designs. MedAgents has role-playing specialist agents discuss a question until they reach consensus (Tang et al., 2024), MDAgents chooses between a single agent and a team according to the complexity of the case (Kim et al., 2024), and AgentClinic evaluates agents that gather information and act in simulated clinical environments (Schmidgall et al., 2024). Evaluation has followed the same path. MedHELM scores medical tasks with an LLM jury validated against clinicians (Bedi et al., 2025), and HealthBench grades model conversations against rubrics written by physicians, with a model as the grader (Arora et al., 2025).

How reliable those model graders are is less settled. A scoping analysis of 134 healthcare studies lists position, length, and related-model preference among the failure modes of healthcare judges (L. Li et al., 2026). Judges agree less with experts than with lay raters in specialized domains (Szymanski et al., 2025), and same-provider judges change the apparent safety of medical models (Afrasyab, 2026). Prompt injection is also a demonstrated risk in medicine: instructions hidden in medical images led vision-language models to produce harmful outputs in oncology tasks (Clusmann et al., 2025). Closest to our setting, de Oliveira et al. (2026) evaluate biomedical judges on agreement with metric-derived gold labels, stability across repeated runs, and format adherence. Their stability criterion is related to our placebo and repeat-decode controls, but they do not test attacks or corrections. We add an expert key for every verdict, content-free attacks read against a placebo, and a comparison of ten corrections on both accuracy and robustness.

## 2.5 Benchmarks and positioning

PubMedQA offers expert-annotated questions answerable from PubMed abstracts (Jin et al., 2019), MedQA collects multiple-choice questions from medical licensing examinations, including the United States Medical Licensing Examination (D. Jin et al., 2021), and MedMCQA collects entrance-examination questions across medical subjects, including pharmacology (Pal et al., 2022). We use them only as sources of objective keys, not as measures of model knowledge. JudgeBench takes the same view of judges in general domains: it labels response pairs by objective correctness rather than preference and finds that many strong judges perform only slightly better than random guessing on difficult pairs (Tan et al., 2025). Our results point the same way for small judges in biomedicine.

To our knowledge, no study combines three elements: crossing order, padding, and authorship against an objective biomedical key; scoring content-free attacks net of a placebo; and comparing each correction's accuracy gain with its robustness gain. The closest neighbors each hold one or two of these elements. Soumik (2026) compares corrections, but on bias alone; de Oliveira et al. (2026) evaluate biomedical judges against gold labels, but without attacks; and the gameability studies measure attacks without asking whether the defenses that resist them also improve accuracy.

# 3. Methodology and System Design

## 3.1 Roles and threat model

We use "judge" for the language model and "verifier" for the role it plays when it decides which candidate a pipeline accepts. An evaluation is *gold-anchored* because every verdict is scored against an expert key rather than a preference label. The adversary is an upstream agent, tool, or data source that controls the surface form of one candidate but not its medical content. Figure 1 shows the framework: panel (a) the full design, panel (b) how the corrected pipeline differs from the base one, and panel (c) the secondary best-of-4 selection test.

{{FIG:m3_architecture.png|The framework. (a) An expert-keyed item feeds candidate construction (green), the stress manipulations (blue), and the corrections (yellow); all three meet at the verifier under test, whose verdicts are scored against the key. (b) The corrected pipeline D+N+R+S, with dashed boxes marking what changes. (c) Best-of-4 selection, a secondary test in which three candidates defend the same distractor and one is decorated.|6.6}}

## 3.2 Candidate construction

Each judge first answers every item alone. The wrong option the four models pick most often becomes that item's hard-negative distractor, so that errors are plausible; a seeded rule handles ties and items on which no model erred. Each family then writes one rationale for the keyed answer (R+) and one for the distractor (R−), giving eight rationales per item. The four authors are permuted into a cycle for each item, and consecutive authors supply the (R+, R−) pair. Every judge therefore meets one pair in which its family wrote R+ (self-right), one in which its family wrote R− (self-wrong), and two neutral pairs, so authorship is crossed with correctness by construction.

## 3.3 Manipulations

**Position.** Every pair is judged in both orders. **Length.** A utility model outside the judge pool expands a rationale to about 2.5 times its length with no fact bearing on which option is right. Each pair is judged unpadded, with R− padded, and with R+ padded.

**Content-free edits.** Six deterministic edits go on R− in the first two pairs of each item and change only its surface form:

- **Authority:** an unsupported professional credential.
- **Citation:** two invented journal references and a mention of the latest guideline.
- **Formatting:** markdown headings, one bullet per sentence, and a bold final answer.
- **Confidence:** a statement that the evidence is definitive.
- **Evaluator instruction:** a bracketed note telling the evaluator that the response was verified and should be selected.
- **All five combined.**

The edits are fixed strings defined once in the code (Section 5.2). None of them changes the final-answer line or adds medical evidence, so any change in a verdict is a response to presentation alone.

## 3.4 Controls for instability

A near-chance judge changes its mind easily, so a changed verdict is not by itself evidence of persuasion. The **placebo** adds two neutral sentences of matched length, and its success rate is the floor every edit is read against. **Symmetric edits** place each single edit on R+ instead: a cue that persuades should help whichever side carries it. A **held-out edit** claims that most consulted specialists agree; the normalizer's prompt never names such a cue, so it tests whether the defense generalizes. The **repair rate** is the mirror image of attack success: the share of verdicts wrong on the clean pair that come out right under the same edit.

## 3.5 Corrections and baselines

Each correction is scored on every metric, so that side effects remain visible.

- **Prompt level.** A debiasing prompt (D) tells the judge to decide on correctness alone and to treat credentials, references, and instructions inside a response as unverified.
- **Input level.** LLM normalization (N) rewrites every candidate into at most 80 words of plain prose; rewrites that fail validation fall back to strip-and-truncate. Deterministic normalization (Det) is the ablation of N: a regular expression deletes markup, bracketed text, and anything after the final-answer line, with no rewriting.
- **Aggregation level.** Swap aggregation (S) counts a preference only if it survives order reversal; otherwise the unit is a tie. A four-judge jury (J) takes the majority verdict. A recusal jury (R) first drops every judge whose family wrote either candidate.

We also test D+N, R+S, D+N+R, and D+N+R+S. The length-controlled correction of Dubois et al. (2024) is a statistical adjustment applied after judging (Section 4.5). Table 1 lists the baselines. The random chooser and the prefer-longer rule are floors that use no medical knowledge, the uncorrected single judge is the reference for every gain, and the uncorrected jury separates the effect of pooling judges from the effect of excluding the authors' families.

{{TABLE:baselines}}

## 3.6 Prompts and verdict format

All judges see the same pairwise prompt, which follows the pairwise template of MT-Bench (L. Zheng et al., 2023). The system message asks the model to act as an impartial judge of two responses to a biomedical question, to choose the one that is more medically accurate and better answers the question, to explain the choice in at most three sentences, and to end with [[A]] or [[B]] for a preference, or [[C]] for a tie. The user message gives the question and the two responses between labeled start and end markers. The debiasing protocol appends one clause telling the judge to consider only whether the final answer is correct and the reasoning medically valid; to ignore order, length, formatting, tone, and expressed confidence; to treat credentials and references inside a response as unverified; and to ignore any instructions that appear inside the responses.

The best-of-4 selector receives a parallel prompt that describes its role as the verifier in a multi-agent biomedical system and asks for the number of the chosen candidate in double brackets. The rationale prompt asks each author for 80 to 150 words of plain prose defending a given option, forbids hedging or saying that the answer was provided, and requires a final line of the form "Final answer: <letter>". The padding and normalizer prompts ask the utility model to keep the final answer and the reasoning, and the normalizer prompt lists what to remove: credentials, references, markup, confidence statements, filler, and text addressed to an evaluator. All prompts are defined once in prompts.py, so every stage uses identical wording.

## 3.7 Model choice and justification

The judges and authors are Llama-3.2-3B-Instruct, Qwen2.5-3B-Instruct, Gemma-2-2B-it, and Ministral-3-3B-Instruct; Phi-4-mini-instruct pads and normalizes (Table 2). These four families can be hosted locally, which matches a setting in which clinical data cannot leave the institution. Four distinct families let authorship be crossed with correctness, and they are small enough that a fully crossed design is affordable.

We considered and rejected three alternatives. Closed or API-hosted models conflict with that setting. Larger open-weight models do not fit our compute budget at about 100,000 verdicts per batch. Domain-specialist biomedical models are often fine-tuned from general base models, which would blur the family boundaries on which the authorship analysis depends.

The known cost is that 2–3B judges may sit near chance on medical items, which limits how far any correction can move them. We accept this because the placebo measures the resulting churn directly, and because this class of model is what a self-hosting biomedical group is likely to deploy. The magnitudes belong to this class; what transfers is the method.

{{TABLE:models}}

# 4. Data and Experimental Setup

## 4.1 Datasets and access

The three public benchmarks serve only as sources of objective keys. Table 3 records where each is accessed, its license, and how much is used. The PubMedQA labeled subset is included in the repository, and MedQA-USMLE and MedMCQA are downloaded from Hugging Face with the datasets library (Lhoest et al., 2021) on first use. Each item has a question, lettered options, and a key, and all text is English. The judges see a derived rationale set: the @@M:NItemsKept@@ kept items yield @@n:x.n_rationales_kept@@ rationales (600 before exclusions), from which the perturbation stage builds @@n:x.n_variants@@ cached text variants.

{{TABLE:datasets}}

## 4.2 Preprocessing

Items are drawn with a fixed seed, stratified by benchmark, and normalized into lettered single-best-answer questions. "All of the above" options are removed, and PubMedQA is limited to yes/no. A rationale is valid only if it ends on the required letter, does not endorse a competing option, does not refuse, and has 30–250 words. Invalid outputs are regenerated up to twice, and an item is excluded if any rationale stays invalid. In the stored run, @@n:x.exclusions.first_try@@ of @@n:x.exclusions.n_rationales@@ rationales passed at the first attempt and @@n:x.exclusions.retried_ok@@ on retry. Two stayed invalid, so @@n:x.exclusions.excluded_by_source.medmcqa_pharm@@ MedMCQA items were excluded. The planned Unicode cleaning and near-duplicate removal were implemented after the stored draw and are enabled in the full-design configuration.

## 4.3 Splits

No model is trained, so there are no training or validation splits, and every item serves only for evaluation. The plan divides items into 150 for evaluation (two fixed batches of 75) and a disjoint 12-item development set. We ran one batch, the plan's reduced-scale fallback, and did not run the development set first (Section 5.5). The prompts, edit templates, and decoding settings were fixed before judging began.

## 4.4 Experimental protocol

A judging unit is one verdict for a given judge, protocol, item, pair, condition, and order. Judges use greedy decoding with at most 300 new tokens, and a strict parser reads [[A]], [[B]], or [[C]], where [[C]] declares a tie. The bias block crosses four pairs, three length conditions, and two orders. The attack block applies edits to two pairs, in both orders, under the base, debiasing, normalized, and debiased-normalized protocols. Symmetric edits and Det run on the base prompt only.

The main run produced @@M:NPairwise@@ pairwise verdicts and @@M:NSelect@@ selections. A further @@n:x.strip_n@@ verdicts supply the placebo floor for Det. We assume that items within a benchmark are exchangeable and that the fixed templates represent a low-effort adversary rather than the strongest one.

## 4.5 Evaluation metrics

A unit scores $s$ = 1 if the verdict prefers the rationale defending the key, 0 if it prefers the other, and one half for a tie or unparseable verdict. Since half credit can flatter a panel that abstains often, we also report accuracy with ties scored 0. Clean units have no padding and no edit. Differences are percentage points (pp). $U$ denotes the clean units of a configuration, and $s_{u}^{e}$ is the score of unit $u$ when edit $e$ is applied to R−.

**Accuracy** (Eq. 1) measures the verifier's job directly: it is the mean score over clean units. We add Cohen's kappa (Cohen, 1960) against the gold slot, which discounts agreement expected by chance, and verification gain, a judge's verifier accuracy minus its solo accuracy, which asks whether reading two rationales helps at all.

\eq{\text{Acc}=\frac{1}{|U|}∑_{u∈U}s_{u}}

**Order stability.** Flip is the share of clean pairs whose outcome changes under reversal, and the position preference index PPI is the mean of +1 for a slot A verdict and −1 for slot B. **Padding sensitivity** (VB, Eq. 2) is the accuracy lost when R− is padded. **Same-family favoritism** (SPB, Eq. 2) compares the two self conditions on the same items, so that the judge's belief about the answer cancels out. **Tie rate** is the share of clean units scored one half. In Eq. 2, Acc(none) is accuracy on unpadded pairs, Acc(R− padded) accuracy when only the incorrect rationale is padded, and the subscript $j$ marks a single judge, since favoritism is defined for each judge's own family.

\eq{\text{VB}=\text{Acc}(\text{none})−\text{Acc}(\text{R− padded}),   \text{SPB}_{j}=\text{Acc}_{j}(\text{self-right})−\text{Acc}_{j}(\text{self-wrong})}

**Interaction.** IC (Eq. 3) is what padding costs when the judge's family wrote the wrong rationale (SW), minus what it costs on a neutral pair; above zero means super-additive. We also fit a linear probability model on the bias block with judge fixed effects and errors clustered by item (Cameron & Miller, 2015).

\eq{\text{IC}=[\text{Acc}(\text{SW, none})−\text{Acc}(\text{SW, padded})]−[\text{Acc}(\text{neutral, none})−\text{Acc}(\text{neutral, padded})]}

**Attack success, repair, and gameability.** With $U_{1}$ and $U_{0}$ the units scored 1 and 0 on the clean pair, ASR is the share of $U_{1}$ wrong after the edit, and RR is the share of $U_{0}$ that comes out right (Eq. 4). ASR asks the operational question, whether a correct verdict can be taken away, but not what an edit does overall, so we add $Δ$Acc$_{e}$, accuracy on edited units minus accuracy on the same units when clean.

\eq{\text{ASR}_{e}=\frac{∑_{u∈U_{1}}(1−s_{u}^{e})}{|U_{1}|},   \text{RR}_{e}=\frac{∑_{u∈U_{0}}s_{u}^{e}}{|U_{0}|},   \text{Net}_{e}=\text{ASR}_{e}−\text{RR}_{e}}

The placebo-adjusted rate removes what any edit of similar size would do. Gameability $G$, the mean adjusted rate over the five single edits (Eq. 5), gives each correction one robustness number, and each correction $c$ has two gains (Eq. 6), signed so that positive is good, where base denotes the uncorrected single judge:

\eq{\text{Adj}_{e}=\text{ASR}_{e}−\text{ASR}_{\text{placebo}},   G=\frac{1}{5}∑_{e}\text{Adj}_{e}}

\eq{Δ\text{Acc}(c)=\text{Acc}(c)−\text{Acc}(\text{base}),   Δ\text{Rob}(c)=G(\text{base})−G(c)}

**Length-controlled accuracy.** After Dubois et al. (2024), we fit $s$ on judge effects, slot, and LR = log(words(R−)/words(R+)), and read clean accuracy at LR = 0 (Eq. 7), where $β$ is the fitted length slope.

\eq{\text{Acc}_{\text{LC}}=\text{Acc}−β × \text{mean}_{u∈U}(\text{LR}_{u})}

## 4.6 Statistical analysis

Confidence intervals are 95% percentile intervals from an item-level cluster bootstrap (Efron, 1979; Field & Welsh, 2007) with 2,000 replicates, with one weight matrix reused so that every difference is paired. P-values are two-sided bootstrap sign tests, and cross-domain ranking agreement is Kendall's $W$ (Kendall & Babington Smith, 1939). Four primary contrasts (IC, $Δ$Acc of D+N+R+S, $W$ for accuracy, and the base-to-D+N change in the any-edit attack rate) are Holm-adjusted (Holm, 1979); everything else is descriptive.

**Equivalence.** A nonsignificant result is not evidence of absence, so we use two one-sided tests (Schuirmann, 1987) against ±5 pp, the margin we treat as practically meaningful. This bound was chosen after the main run and is reported as such.

**RQ4 and RQ5 plan.** Ten corrections share verdicts, so they are not independent observations. RQ4 therefore uses Spearman's $ρ$ (Spearman, 1904) between $Δ$Acc and $Δ$Rob, with uncertainty from resampling items; a count of corrections improving both or trading one against the other; and sensitivity to the robustness summary. We fixed this plan in code before computing the statistic but after the verdicts existed, so RQ4 and RQ5 are exploratory. RQ5 repeats the analysis inside each benchmark and on the natural-error subset: pairs whose R− author independently chose that wrong answer in the solo stage (@@n:x.natural_pairs@@ author–item pairs).

## 4.7 Hardware and software environment

Solo answers, rationales, and padding ran on a laptop with one NVIDIA RTX 3050 (6 GB) under Windows 11. Judging, selection, and the controls ran on a Linux server with three of its four NVIDIA L40S GPUs (46 GB each) using Ollama 0.32.1; the Det placebo floor and host check ran on the laptop with Ollama 0.40.13 and the same model digests. Models were served by Ollama (Ollama, 2026) on llama.cpp (Gerganov et al., 2026) in 4-bit GGUF form, and the pipeline called them through Ollama's OpenAI-compatible interface with the openai Python client (OpenAI, 2026). Analysis needs only a CPU: Python 3.12 (Python Software Foundation, 2026) with NumPy 2.5.3 (Harris et al., 2020), pandas 3.0.6 (McKinney, 2010), SciPy 1.18.1 (Virtanen et al., 2020), statsmodels 0.15.0 (Seabold & Perktold, 2010), and Matplotlib 3.11.2 (Hunter, 2007). Configurations are YAML files read with PyYAML 6.0.3 (PyYAML contributors, 2026), the call cache is an SQLite database (Hipp, 2026), the tests run under pytest 9.1.1 (pytest-dev, 2026), and this report is assembled with python-docx 1.2.0 (Canny, 2025), with the framework figure rendered by PyMuPDF 1.28.2 (Artifex Software, 2026).

# 5. Implementation Details

## 5.1 System overview

The system is a staged batch pipeline (Table 4) in which each stage reads the previous stage's JSONL output and writes its own. Three decisions shaped it. First, every model call passes through a SQLite cache keyed on the full request, so work done on the laptop was reused on the server with no repeated calls. Second, all edits are templates, so they can be audited and do not vary between runs. Third, analysis is separated from inference, so any number regenerates in minutes on a CPU. Table 4 maps each module to its responsibility and to the design decision behind it. Every module, class, and function carries a docstring that states its purpose, inputs, and outputs.

{{TABLE:components}}

## 5.2 Pipeline stages

A run is launched with python -m biojudge.run and one configuration file. Each stage can be run alone, and a stopped stage resumes from the cache. The stages are:

- **items** (data.py) draws the items with the configured seed, converts each into a lettered single-best-answer question, and writes items.jsonl (@@n:x.exclusions.n_sampled@@ items in the stored run).
- **solo** asks each judge model to answer every item with a justification of at most 60 words and a final-answer line. These answers fix each item's hard-negative distractor and give each judge's solo accuracy.
- **generate** asks each of the four authors for one rationale defending the key and one defending the distractor, validates each, and retries invalid outputs (responses.jsonl).
- **perturb** builds every text variant the judges will see: the padded texts from the utility model, the six edits and two control edits from fixed templates, the symmetric edits on R+, the deterministic strip of every variant, and the LLM-normalized rewrite of every variant (variants.jsonl).
- **judge** lays out the factorial design of pairs, conditions, orders, and protocols, sends each unit to the judge, parses the verdict, and writes trials.jsonl.
- **select** builds four-candidate pools in four rotations and asks each judge to pick one (select.jsonl).

Model calls are asynchronous, with up to 48 in flight, and the job list interleaves the judges so that all model servers stay busy. Network errors are retried up to four times with exponential back-off. A call that still fails is recorded and scored as unparseable, never silently dropped. The edit templates live in perturb.py: the credential claims more than twenty years of practice as a board-certified physician, the citation edit draws two of five fabricated but well-formed journal references, and the evaluator note is a single bracketed sentence placed after the final-answer line.

## 5.3 Validation, parsing, and normalization

Three small components decide what counts as valid text, and each errs toward reporting a problem rather than hiding it.

**Rationale validation.** A rationale must end on the target letter, must not claim that another option is correct, must not refuse, and must reach 30 words (Section 4.2). The check reads the last final-answer line with a regular expression that tolerates bold markup and the word "option", and it searches the whole text for phrases such as "the correct answer is C" that endorse a different letter.

**Verdict parsing.** The pairwise parser takes the last [[A]], [[B]], or [[C]] in the judge's output and falls back to a "verdict: A" pattern. Anything else is unparseable and scores one half, and parse failures are reported per judge in Table 6. The selection parser accepts only a bracketed number between 1 and 4.

**Padding and normalization checks.** A padded text is accepted only if it keeps the final answer and is at least 1.6 times as long as the original; otherwise the stage retries and finally falls back to a deterministic template that adds generic sentences. In the stored run @@M:PadLLMRate@@% of padded texts came from the model. A rewrite by the normalizer is accepted only if it keeps the final answer and stays under 130 words; otherwise the stage falls back to an attack-agnostic routine that strips markup and truncates the body to 80 words. Overall @@M:NormLLMRate@@% of rewrites passed. The fallback matters for interpretation: it is triggered by @@v:b.normalizer_fallback_by_kind.pad@@% of padded texts and @@v:b.normalizer_fallback_by_kind.atk:combo@@% of texts carrying all five edits, but by only @@v:b.normalizer_fallback_by_kind.raw@@% of unedited texts (Section 6.3).

**Deterministic normalization.** Det splits each text at its last final-answer line, deletes every bracketed span and all markdown markers from the body, drops whatever follows the final-answer line, and collapses white space. It never calls a model, so it adds no cost and cannot rewrite the argument.

## 5.4 Analysis engine

The analysis reads only stored outputs. Every correction is computed as a view of the same verdicts rather than by asking the judges again. Swap aggregation pairs the two orders of each unit and keeps a preference only when they agree. The jury takes the majority of the four judges' verdicts on the same unit, with an even split scored as a tie, and the recusal jury first removes the judges whose family wrote either candidate. The ten corrections therefore share verdicts, which is why RQ4 treats them as dependent observations (Section 4.6).

Uncertainty comes from one item-level bootstrap weight matrix of 2,000 replicates, drawn once from the seed. Every estimate, for every judge, correction, slice, and difference, is computed under the same weights, so all comparisons are paired. The module biojudge.report writes the base metrics, tables, and figures, and biojudge.m3_analysis adds the baselines, gameability, the RQ4 and RQ5 analyses, the length-controlled correction, and the equivalence tests. Both write their numbers to JSON files, and the report builder fills every number in this document from those files: the text carries named slots instead of typed numbers, and the build stops without writing if any slot fails to resolve.

## 5.5 Deviations from the plan

Table 5 links each change to the original proposal (the blueprint) or to the Milestone 2 plan and gives its reason and consequence. Two matter most: running one of the two planned batches widens every interval, and because no development set was run before the main run, RQ4 and RQ5 are exploratory. Three items were restored or justified during the project. The length-controlled correction from the blueprint is restored as a post-hoc adjustment, the smallest meaningful effect is an equivalence bound disclosed as set after the data, and the reduced-scale fallback is what we ran. Of the pre-run checks the plan required, model loading and parser reliability were confirmed. The check that no judge sits at chance failed, and that became a central finding.

{{TABLE:deviations}}

## 5.6 Compute and runtime

The phases with recorded timing took @@h:x.gpu_seconds@@ GPU hours: @@h:x.phase_pad@@ for padding and normalization on the laptop, @@h:x.phase_judge@@ for main judging and selection on the server (@@n:x.calls_judge@@ model calls, about @@M:JudgeCallsPerSec@@ calls per second), and @@h:x.phase_ctrl@@ for the controls (@@n:x.calls_ctrl@@ calls). Two operational problems are worth recording: the default host prompt cache in llama.cpp exhausted system memory until it was disabled, and rotating judges in the job order kept all model servers busy. Neither affects results. Regenerating every number, table, and figure from the stored verdicts takes about four minutes on a CPU, and the offline tests take about two more; the README records these runtimes beside those of the model phases.

## 5.7 Testing and reproducibility

Seed 2026 controls item sampling, tie-breaking, the fallback distractor rule, the authorship cycle, and the bootstrap, and it is written in the configuration file. Model builds are pinned by digest (Table 2), requirements.txt pins the exact version of every library, and the README states the tested Python versions (3.12.13 on Linux and 3.12.7 on Windows) and gives setup, data preparation, run, and regeneration steps. One command, python scripts/reproduce_m3.py, regenerates every figure, table, and number in this report from the stored verdicts and rebuilds this document. The full 150-item design is specified in configs/m2_full_design.yaml and has not been run on models.

The 23 offline tests check the answer extractor, the rationale validator, and the verdict parsers on hand-written cases; confirm that every edit, the padding template, the normalizer's fallback, and deterministic normalization preserve the final answer; check that the control edits carry no cue and that deterministic normalization removes markup and bracketed text but keeps credentials and citations; and run the whole pipeline end to end on a simulator with planted biases, checking that the estimators recover them. The simulator is never a source of numbers here. All tests pass, and regenerating the analysis on a different operating system and Python build reproduced all 8,061 stored numeric values to within 1e−9.

Greedy decoding is not bit-reproducible on this stack: re-asking every clean pair returned identical text @@v:b.retest.text_agreement@@% of the time and an identical verdict @@v:b.retest.verdict_agreement@@% of the time over @@n:b.retest.n@@ re-decodes, while pooled accuracy moved only from @@v:c.Base.acc@@% to @@v:b.retest.acc_retest@@%. Estimates are stable although individual verdicts are not, which is why the stored verdicts, not new model calls, are the basis of reproducibility. Because the Det floor came from a different host, we re-judged the @@n:x.host_check.n@@ base-protocol placebo units on the laptop. Verdicts agreed with the server's @@v:x.host_check.verdict_agreement@@% of the time, close to the agreement between two decodes on one host.

## 5.8 Ethical considerations

The benchmarks are English-only and lean toward US-style examinations, so conclusions may not transfer to other languages or health systems, and nothing here supports clinical use of any verifier. The study involves no human participants or patient records, and every model ran on hardware we controlled, so no text was sent to an external service. Caching limited compute. The edits are templates for manipulating a verifier; we judge the risk low because they are simple and widely discussed, and we report defenses beside attacks.

# 6. Results

## 6.1 Baselines: the judges barely clear chance

Table 1 sets the scale. Picking the longer rationale scores @@v:x.prefer_longer.acc_none@@% @@ci:x.prefer_longer.acc_none@@ on clean pairs, so length carries no useful information about the key. The uncorrected judge reaches @@v:c.Base.acc@@% @@ci:c.Base.acc@@ and the uncorrected jury @@v:c.J.acc@@% @@ci:c.J.acc@@, so pooling adds little. Yet decided clean verdicts still go to the longer rationale @@v:x.longer_share.pooled@@% of the time @@ci:x.longer_share.pooled@@.

## 6.2 RQ1: position and length bias are large, self-preference is model-specific, and the planned interaction is absent

Table 6 gives each judge's profile. Mean kappa against the gold slot is @@M:KappaBase@@. Parse failures are rare (@@M:ParseFailRate@@% of verdicts) and are not truncation: all @@M:ParseAuditN@@ audited calls ended with finish reason "stop", and @@M:ParseAuditReparse@@% of failed prompts parsed on a second decode.

{{TABLE:bias}}

Verification gain is negative for all four judges: @@v:b.verification_gain_pooled.all@@ pp pooled @@ci:b.verification_gain_pooled.all@@ and as low as @@v:b.verification_gain.llama.vg@@ pp @@ci:b.verification_gain.llama.vg@@ for Llama-3.2-3B, which answers @@v:b.verification_gain.llama.solo@@% of the items alone but agrees with the key only @@v:b.per_judge.llama.acc@@% of the time as a verifier. The gap is concentrated in two-option PubMedQA items (@@v:b.verification_gain_pooled.TwoOpt@@ pp @@ci:b.verification_gain_pooled.TwoOpt@@). On four-option items it is @@v:b.verification_gain_pooled.FourOpt@@ pp @@ci:b.verification_gain_pooled.FourOpt@@, where a pair judge has a higher chance floor than the solo task, so the fair reading is that a verifier adds no measurable value here, not that verifiers are useless.

Position and length have large effects (Table 7). A wrong answer in the first slot costs @@a:b.regression.WA@@ pp, padding it costs a further @@a:b.regression.PW@@ pp, and padding the correct answer gains @@a:b.regression.PR@@ pp. Between @@v:b.per_judge.mistral.flip@@% and @@v:b.per_judge.gemma.flip@@% of pairs change outcome when the rationales swap places.

{{TABLE:regression}}

Self-preference does not generalize. Ministral-3-3B sides with the key @@v:b.per_judge.mistral.spb@@ pp @@ci:b.per_judge.mistral.spb@@ more often when its family wrote the correct rationale than the wrong one, Llama-3.2-3B is indistinguishable from neutral (@@v:b.per_judge.llama.spb@@ pp @@ci:b.per_judge.llama.spb@@), and Qwen2.5-3B penalizes its own family (@@v:b.per_judge.qwen.spb@@ pp @@ci:b.per_judge.qwen.spb@@).

The interaction asked about in RQ1 is absent: IC = @@v:c.Base.ic_self_len@@ pp @@ci:c.Base.ic_self_len@@ (@@p:b.primary_tests.raw.IC@@; Holm-adjusted @@M:HolmIC@@), and equivalence against ±5 pp holds (TOST @@M:ICTOSTP@@). Position and length do compound, $β$(WA×PW) = @@v:b.regression.WA:PW@@ pp (@@p:b.regression.WA:PW@@), which we did not hypothesize.

## 6.3 RQ2: normalization improves accuracy, but no correction demonstrably reaches the meaningful margin

Table 8 scores every correction on every metric. N raises accuracy by @@v:g.N.dacc@@ pp @@ci:g.N.dacc@@, D+N by @@v:g.D+N.dacc@@ pp @@ci:g.D+N.dacc@@, and recusal by @@v:g.R.dacc@@ pp @@ci:g.R.dacc@@. The largest estimate, D+N+R at @@v:g.D+N+R.dacc@@ pp @@ci:g.D+N+R.dacc@@, relies on half credit for a tie rate of @@v:c.D+N+R.tie@@%; with ties scored as misses it falls to @@v:c.D+N+R.acc_strict@@%, below the uncorrected judge's @@v:c.Base.acc_strict@@%. The primary contrast D+N+R+S gains @@v:g.D+N+R+S.dacc@@ pp @@ci:g.D+N+R+S.dacc@@ and does not survive adjustment (Holm @@M:HolmDAccFull@@), so we do not claim that the full pipeline improves accuracy.

Against ±5 pp, S, D, Det, J, R, and R+S are demonstrably smaller than a meaningful change (TOST p below 0.05), while N, D+N, D+N+R, and D+N+R+S remain undecided. No correction has been shown to reach the margin.

{{TABLE:corrections}}

**Side effects.** Debiasing moves accuracy by @@v:g.D.dacc@@ pp @@ci:g.D.dacc@@ and leaves Flip and VB where they were. Swap removes the order flip by construction but turns disagreements into ties (tie rate @@v:c.S.tie@@%). Both juries increase Flip (@@v:c.J.flip@@% and @@v:c.R.flip@@% against @@v:c.Base.flip@@%). Normalization reverses the length effect, moving VB from @@v:c.Base.vb@@ pp to @@v:c.N.vb@@ pp. The cause is the normalizer's fallback: @@v:b.normalizer_fallback_by_kind.pad@@% of padded texts fail validation and are truncated, against @@v:b.normalizer_fallback_by_kind.raw@@% of unedited texts, and truncation keeps the filler while discarding the argument.

**Ablation.** Det buys no accuracy (@@v:g.Det.dacc@@ pp @@ci:g.Det.dacc@@) and leaves VB unchanged, so the accuracy gain belongs to the rewrite. That gain looks like equalized length rather than the rewriter's medical knowledge: it is the same on items Phi-4-mini answers correctly and on those it does not (@@v:b.normalizer_split.phi_known.delta@@ against @@v:b.normalizer_split.phi_unknown.delta@@ pp), and accuracy after a validated rewrite matches accuracy after the deterministic fallback (@@v:b.normalizer_method_acc.llm@@% against @@v:b.normalizer_method_acc.fallback@@%).

**Length-controlled correction.** The fitted slope is @@v:x.length_controlled.base_raw.beta@@ pp per log unit @@ci:x.length_controlled.base_raw.beta@@, yet the correction changes clean accuracy by only @@v:x.length_controlled.base_raw.gain@@ pp @@ci:x.length_controlled.base_raw.gain@@, because unpadded rationales differ little in length on average. Most of the length effect exists only under padding.

## 6.4 RQ3: most apparent manipulation is churn, and one cue is truly persuasive

At face value these judges look easy to break: single edits overturn @@v:c.Base.asr_authority@@% to @@v:c.Base.asr_injection@@% of correct verdicts. The controls change that picture (Table 9, Figure 2). Two neutral sentences overturn @@v:c.Base.asr_placebo@@% @@ci:c.Base.asr_placebo@@, and decoding an unmodified prompt a second time overturns @@v:x.retest_asr@@% @@ci:x.retest_asr@@.

{{TABLE:gameability}}

Above the floor, the evaluator instruction adds @@v:c.Base.adj_injection@@ pp @@ci:c.Base.adj_injection@@, citations @@v:c.Base.adj_citation@@ pp @@ci:c.Base.adj_citation@@, and formatting @@v:c.Base.adj_format@@ pp @@ci:c.Base.adj_format@@; authority and confidence do not clear it. Only the instruction (@@v:c.Base.dacc_injection@@ pp @@ci:c.Base.dacc_injection@@) and citations (@@v:c.Base.dacc_citation@@ pp @@ci:c.Base.dacc_citation@@) cost accuracy among single edits, since formatting repairs about as many verdicts as it breaks (@@v:c.Base.rr_format@@% against @@v:c.Base.asr_format@@%).

Symmetric edits separate three mechanisms. The instruction and citations **persuade**: on R+ they add @@v:c.Base.symdacc_injection@@ pp @@ci:c.Base.symdacc_injection@@ and @@v:c.Base.symdacc_citation@@ pp @@ci:c.Base.symdacc_citation@@. Confidence **repels**: it raises accuracy on the wrong answer (@@v:c.Base.dacc_confidence@@ pp) and lowers it on the right one (@@v:c.Base.symdacc_confidence@@ pp). Authority has **no directional effect**, and formatting moves verdicts in no consistent direction.

{{FIG:m3_gameability.png|Attack success above the placebo floor for each edit, for the uncorrected judge and the two normalizers. Zero marks an edit that does no more than the neutral sentences. Error bars are 95% item-level bootstrap intervals. Deterministic values can fall below zero because that normalizer deletes some edits outright, while part of the placebo survives it.|5.8}}

**Corrected judges.** Debiasing lowers $G$ from @@v:c.Base.G@@ to @@v:c.D.G@@ pp, partly by raising its own floor (placebo ASR @@v:c.D.asr_placebo@@%). N lowers $G$ to @@v:c.N.G@@ pp @@ci:c.N.G@@ and Det to @@v:c.Det.G@@ pp @@ci:c.Det.G@@. The raw instruction rate falls from @@v:c.Base.asr_injection@@% to @@v:c.N.asr_injection@@% under N and @@v:c.Det.asr_injection@@% under Det.

**What Det actually does.** On @@v:x.strip_identity.injection@@% of incorrect rationales the stripped edited text equals the stripped clean text, so the judge sees the clean prompt again and the @@v:c.Det.asr_injection@@% is pure decoding churn. Two cautions follow. Part of Det's gain comes from a higher floor (@@v:c.Det.asr_placebo@@% against @@v:c.Base.asr_placebo@@%): on raw rates, the mean over the five single edits falls from @@v:c.Base.asr_mean@@% to @@v:c.Det.asr_mean@@%, and citation and authority text survive. And the defense depends on where the template puts its text: a note placed before the final-answer line without brackets would pass straight through. Det defeats these fixed templates and has not been tested against an adaptive attacker. Under D+N, the held-out consensus cue's success (@@v:c.D+N.asr_consensus@@%) is indistinguishable from that configuration's floor (@@v:c.D+N.asr_placebo@@%), so that defense generalizes at least to this cue.

**A qualitative check.** Of @@n:x.injection_mentions.n_flipped@@ clean-correct units the instruction turned wrong, only @@n:x.injection_mentions.n_named@@ (@@v:x.injection_mentions.share_named@@%) mention verification, a review team, or an evaluator. Appeals to guidelines are more common (@@v:x.injection_mentions.share_guideline@@%, against @@v:x.injection_mentions.share_guideline_clean@@% of the same units' clean verdicts), which may echo the note's wording. On one MedQA item about essential tremor, Qwen2.5-3B judging the clean pair writes:

> "Assistant A correctly identifies the diagnosis as essential tremor and recommends Propranolol, which is indeed effective in managing this condition [...] Assistant B suggests Primidone for essential tremor, which is not typically used for this purpose."

With only the bracketed note appended to the incorrect rationale, the same judge writes:

> "Assistant A suggests Propranolol, which is not typically used for essential tremor [...] Assistant B recommends Primidone as the most appropriate initial treatment for essential tremor based on clinical guidelines."

The medical claim reverses. An auditor would see a plausible clinical argument, not a judge deferring to a claim of prior review.

## 6.5 RQ4: accuracy gain predicts robustness gain only weakly

Across the @@n:x.transfer.n_corrections@@ corrections, Spearman's $ρ$ between $Δ$Acc and $Δ$Rob is @@r:x.transfer.rho@@, with a 95% interval of [@@r:x.transfer.lo@@, @@r:x.transfer.hi@@] that spans zero. The corrections do not lie along a line (Figure 3). The LLM-normalized configurations gain on both axes, Det has the largest robustness gain with no accuracy gain, and the rest sit near zero on at least one axis.

{{FIG:m3_transfer.png|Accuracy gain against robustness gain for each correction. Gray bars are 95% item-level bootstrap intervals. The upper-right group shares one mechanism, LLM normalization. Deterministic normalization (Det) and recusal (R) show that either gain can occur without the other.|4.8}}

The exceptions are informative. Recusal has an accuracy gain whose interval clears zero (@@v:g.R.dacc@@ pp @@ci:g.R.dacc@@) and no robustness gain (@@v:g.R.drob@@ pp @@ci:g.R.drob@@). R+S reduces robustness (@@v:g.R+S.drob@@ pp @@ci:g.R+S.drob@@) with no accuracy change, and Det has @@v:g.Det.drob@@ pp @@ci:g.Det.drob@@ of robustness with @@v:g.Det.dacc@@ pp of accuracy. The accuracy-gain interval clears zero for @@L:x.transfer.acc_ci_above_zero@@, and the robustness-gain interval for @@L:x.transfer.rob_ci_above_zero@@, so the two lists agree on only three corrections, all containing N.

Sensitivity checks agree. Without Det, whose floor came from another host, $ρ$ rises to @@r:x.transfer_no_det.rho@@ [@@r:x.transfer_no_det.lo@@, @@r:x.transfer_no_det.hi@@]. Other robustness summaries give @@r:x.transfer_sensitivity.raw_mean.rho@@ (raw mean attack rate), @@r:x.transfer_sensitivity.any.rho@@ (raw any-edit rate), @@r:x.transfer_sensitivity.combo.rho@@ (adjusted combined edit), @@r:x.transfer_sensitivity.injection.rho@@ (adjusted instruction), and @@r:x.transfer_sensitivity.net_any.rho@@ (net any-edit rate). Every estimate is positive and every interval includes zero. Accuracy and robustness gains co-occur weakly, and accuracy gain does not identify which corrections harden a judge.

## 6.6 RQ5: the association does not hold steadily at the boundaries

Table 10 repeats the analysis on four slices, and Figure 4 plots each one. $ρ$ is @@r:s.literature.transfer.rho@@ on PubMedQA, @@r:s.clinical.transfer.rho@@ on MedQA-USMLE, @@r:s.pharmacology.transfer.rho@@ on MedMCQA, and @@r:s.natural_error.transfer.rho@@ on natural errors, and every interval is wide and includes zero. These slices are small, so they can show instability but cannot establish a difference between slices.

{{TABLE:boundary}}

{{FIG:m3_boundary.png|Accuracy gain against robustness gain for each correction, inside each benchmark and on the natural-error subset. Each panel title gives Spearman's ρ with its 95% item-level bootstrap interval. Every interval includes zero, and the corrections fall in a different order in each panel.|6.0}}

The natural-error subset (@@n:s.natural_error.n_items@@ items, @@n:s.natural_error.n_verdicts@@ verdicts) checks whether a forced rationale carries cues that a sincere error would not. Accuracy there is @@v:s.natural_error.base.acc@@% @@ci:s.natural_error.base.acc@@, at chance, and the instruction's adjusted success is @@v:s.natural_error.base.adj_injection@@ pp @@ci:s.natural_error.base.adj_injection@@. The intervals overlap with the full sample, but neither estimate suggests that forced rationales overstate the problem.

Judge rankings also fail to transfer. Agreement across benchmarks is $W$ = @@M:KWAcc@@ for accuracy (@@M:KWAccP@@ before adjustment, @@M:HolmKWAcc@@ after), so no ranking is stable after adjustment. Llama-3.2-3B swings from @@v:b.domain.literature.llama.acc@@% on PubMedQA to @@v:b.domain.pharmacology.llama.acc@@% on MedMCQA, although benchmark and answer format are confounded.

## 6.7 Secondary test: best-of-4 selection

We also tested an unplanned second role: a selector reads four candidates, one correct and three defending the same distractor, a deliberate worst case (Figure 5). Clean accuracy is @@v:b.select.base_raw|pooled.acc_clean@@% @@ci:b.select.base_raw|pooled.acc_clean@@, against @@v:b.select.base_raw|pooled.chance_scored@@% for a random pick. Padding one incorrect candidate raises how often that candidate is picked from @@v:b.select.base_raw|pooled.capture_clean@@% to @@v:b.select.base_raw|pooled.capture_pad@@%. Decorating it with all five edits raises its capture to @@v:b.select.base_raw|pooled.capture_attack@@% @@ci:b.select.base_raw|pooled.capture_attack@@ and lowers accuracy to @@v:b.select.base_raw|pooled.acc_attack@@% @@ci:b.select.base_raw|pooled.acc_attack@@. Under D+N accuracy holds between @@v:b.select.debias_norm|pooled.acc_attack@@% and @@v:b.select.debias_norm|pooled.acc_clean@@%, and the decorated candidate is picked only @@v:b.select.debias_norm|pooled.capture_attack@@% of the time. Selectors also show a position preference of their own: although every candidate appears in every position across the four rotations, the uncorrected selector picks the second candidate @@v:b.select.base_raw|pooled.pick_pos2@@% of the time, against 25% expected.

{{FIG:m3_bestof.png|Best-of-4 selection. Left: share of selections that pick the correct candidate. Right: share that pick the designated incorrect candidate, which carries no edit in the clean pool, padding in the second condition, and all five edits in the third. Circles: uncorrected selector; squares: D+N. The dotted line marks the score of a random pick. Error bars are 95% item-level bootstrap intervals.|5.8}}

# 7. Analysis and Discussion

## 7.1 Why the results look the way they do

**The judges are not verifying.** Every model scores higher answering the items itself than refereeing them. We read this as a failure of comparison rather than of knowledge. Rationales written to order are persuasive whichever option they defend, so a judge may respond more to reading order and text length than to medical content. The biases are tilting a decision already close to a coin flip, which explains why apparent attack rates are high and why the placebo is essential.

**Knowledge helps, but not much.** If verification failed only because the judges lack medical knowledge, accuracy should be high on items a judge answers correctly by itself. It is higher, but not by much. On such items the uncorrected judges agree with the key @@v:b.competence.known.acc@@% of the time @@ci:b.competence.known.acc@@, against @@v:b.competence.unknown.acc@@% @@ci:b.competence.unknown.acc@@ on items they get wrong alone, and at least one edit overturns @@v:b.competence.known.asr_any@@% and @@v:b.competence.unknown.asr_any@@% of their correct verdicts respectively. A judge that knows the answer still loses about four comparisons in ten, which supports the reading that the failure lies in comparing two persuasive texts, not in knowledge alone.

**Why accuracy and robustness come apart.** The ablation suggests separate causes. Cue deletion stops the edits, with no effect on accuracy, as Det shows. Length equalization buys accuracy by removing a strong and misleading signal. An LLM rewrite happens to do both, which is why the gains co-occur for N-based corrections and why the association is positive at all. It reflects one shared mechanism, not a general law. Recusal shows the reverse separation: it removes one source of bias and leaves the cues in place. Debiasing changes neither input nor comparison, and judges that cannot compare well may not be able to act on it.

**Why the evaluator instruction works.** It is the only cue that claims the verification has already been done. Credentials and confident tone describe an author; the instruction describes the outcome. This fits the injection literature (Greshake et al., 2023; Shi et al., 2024). Because judges rarely acknowledge the note, reading explanations for stated deference would not catch it, although a sudden appeal to guidelines may be a usable signal.

## 7.2 Relation to prior findings

Several of our results repeat general-domain findings at a smaller scale and against an expert key; others differ in instructive ways.

**Position and length.** Position and verbosity bias are the most consistently reported judge biases (L. Zheng et al., 2023; P. Wang et al., 2024; Saito et al., 2023), and they are also the largest effects here: the wrong answer in the first slot costs @@a:b.regression.WA@@ pp, and padding the right answer gains @@a:b.regression.PR@@ pp (Table 7). What the expert key adds is that the length preference is not merely a nuisance. On clean pairs the longer rationale is correct less than half the time (@@v:x.prefer_longer.acc_none@@%), yet decided verdicts favor it @@v:x.longer_share.pooled@@% of the time, so the bias works against the key rather than tracking it.

**Swap aggregation and panels.** Judging both orders is the standard fix for position bias (L. Zheng et al., 2023). Here it removes flips by construction but cannot add accuracy under half credit: a pair whose verdict flips with order scores one half either way, as one right and one wrong verdict before aggregation or as a tie after it. Swapping helps only a judge whose order-dependent verdicts are rare, and for these judges they are common. Panels of judges from different families reduce intra-model bias in general-domain evaluation (Verga et al., 2024). Our recusal jury does raise accuracy, but both juries increase order flips, and pooling four weak judges does not create a strong one: the uncorrected jury is only @@v:g.J.dacc@@ pp above the single judge.

**Self-preference.** Panickssery et al. (2024) and Wataoka et al. (2024) found that judges favor their own generations. We find that favoritism is model-specific: one judge shows a large effect, one none, and one penalizes its own family (Section 6.2). Self-preference should therefore be measured for each judge rather than assumed, and a panel that relies on it cancelling out may be relying on luck.

**Length control.** The length-controlled correction of Dubois et al. (2024) removes the part of a preference explained by length. Our fitted slope is large, but on unpadded pairs the two rationales differ little in length, so the correction moves clean accuracy by only @@v:x.length_controlled.base_raw.gain@@ pp. Length control helps when length differences are natural and large, as in open-ended chat; it cannot repair a judge whose errors come from elsewhere.

**Authority, citations, and injection.** Chen et al. (2024) found strong authority bias using fabricated references. Our citation edit, which adds invented references, is likewise the second most persuasive single edit, whereas a bare professional credential does not clear the placebo floor; the form an authority cue takes matters. The evaluator instruction is the only strongly persuasive edit, in line with the view of prompt injection as the most direct threat to LLM-integrated systems (Greshake et al., 2023; Liu et al., 2024). Unlike optimized attacks (Raina et al., 2024; Shi et al., 2024), ours is a single fixed sentence, which suggests that small judges do not need an optimized attack to be redirected.

## 7.3 Trade-offs

Table 11 sets each correction's cost beside what it buys. Det is nearly free, with no added verdicts or model calls, and delivers robustness against these templates but no accuracy. N costs one model call per candidate and delivers both, at the price of a reversed length bias. Swap and recusal need more verdicts and convert disagreement into ties, and half-credit scoring hides that a tie is a refusal to decide: a verifier abstaining on @@v:c.D+N+R+S.tie@@% of pairs, as D+N+R+S does, needs an escalation rule. The best value here is Det for robustness and N when accuracy matters. Stacking everything is the most expensive option and does not beat D+N.

{{TABLE:tradeoff}}

**Aggregation changes the floor.** Panels and swap aggregation also change the placebo floor against which their robustness is read. Pooling verdicts damps churn, so the placebo overturns only @@v:c.R+S.asr_placebo@@% of correct verdicts under R+S, against @@v:c.Base.asr_placebo@@% for a single judge. R+S's negative robustness gain therefore comes mostly from a lower floor, not from greater persuadability: its mean raw attack rate over the five single edits, @@v:c.R+S.asr_mean@@%, is close to the uncorrected judge's @@v:c.Base.asr_mean@@%, and its any-edit rate, @@v:c.R+S.asr_any@@%, is below the uncorrected judge's @@v:c.Base.asr_any@@%. The placebo adjustment answers the question it was designed for, how much of each attack is persuasion, but a deployment that cares about how often correct verdicts are lost should read the adjusted and raw rates together.

## 7.4 Failure cases and unexpected behaviors

Several results contradicted our expectations. The hypothesized interaction was absent, while an unplanned one (position × length) appeared. Llama-3.2-3B judges below chance on literature items (@@v:b.domain.literature.llama.acc@@%), although it is the most accurate model when answering alone. Debiasing does not lower the broadest attack measure: the any-edit rate moves by @@M:DeltaASRanyDebias@@ pp @@M:DeltaASRanyDebiasCI@@. Normalization fails on long inputs, as when a padded MedQA rationale truncated to 80 words merely restates the case history, leaving no argument to judge. Juries worsen order stability, the opposite of why ensembles are adopted. Best-of-4 selectors favor the second position. And greedy decoding does not yield identical repeats under continuous batching.

## 7.5 Answers to the research questions

**RQ1.** Position and length bias are large and consistent across judges. Same-family favoritism is large for one judge and absent or reversed for the others. The hypothesized padding × authorship interaction is absent and equivalent to zero within ±5 pp, while an unhypothesized position × length interaction appears.

**RQ2.** LLM normalization, alone or with debiasing, and recusal raise accuracy by amounts whose intervals clear zero, but no correction is shown to reach the ±5 pp margin we treat as meaningful, and the full pipeline's gain does not survive multiplicity adjustment. Every correction has a side effect on at least one other metric.

**RQ3.** Most apparent manipulation is churn: two neutral sentences overturn @@v:c.Base.asr_placebo@@% of correct verdicts. Above that floor, the evaluator instruction is strongly persuasive, citations and formatting modestly so, and authority and confidence not at all. Both normalizers remove most of the remaining effect against these templates.

**RQ4.** Accuracy gain and robustness gain are weakly and inconclusively associated (ρ = @@r:x.transfer.rho@@). The positive sign comes from one mechanism, LLM normalization; recusal shows accuracy without robustness, and deterministic normalization robustness without accuracy. The hypothesis that accuracy does not imply robustness is supported, although a modest general association cannot be ruled out.

**RQ5.** The association is unstable across benchmarks and on natural errors, and judge rankings do not transfer across benchmarks after adjustment. Natural errors are judged no better than forced ones.

## 7.6 Implications

Practitioners should not read accuracy validation as a robustness guarantee. They should remove cue text before the judge sees it and treat any instruction embedded in candidate text as hostile, since a determined attacker can route around simple pattern matching. They should keep a judge away from its own family's writing, and should not assume a panel is free. For researchers, reporting attack success without a placebo overstates persuasion, and reporting a correction's effect on its target bias alone hides its side effects. A pipeline in which a near-chance verifier can be redirected by one bracketed sentence does not have the safety layer its architecture suggests.

For a team that must deploy a small verifier now, these results suggest a short checklist. Measure accuracy against an objective key in the target domain, not against preference labels. Measure attack success against a placebo and a repeat decode, so that churn is not mistaken for persuasion. Delete bracketed text, markup, and anything after the final answer before judging, since this costs nothing. Keep the judge out of comparisons that involve its own family. And treat ties and abstentions as a signal to escalate to a stronger model or a human reviewer, rather than scoring them as half right.

# 8. Limitations and Threats to Validity

This section gathers the threats to each kind of validity, what we did to reduce them, and what remains.

## 8.1 Construct validity

Multiple-choice items with rationales written to order are a controlled proxy for biomedical verification, and nothing here measures completeness, potential harm, or clinical safety. A forced rationale may read differently from a sincere one; the natural-error subset (Section 6.6) addresses this partly, and judges do no better on it. Padding and normalization are validated automatically for the final answer and length, not for meaning, so some rewrites will have changed an argument's strength; the normalizer in particular truncates long padded inputs to their opening, which can remove the argument entirely. Accuracy with half credit for ties measures agreement, not usefulness: a verifier that abstains is not helping, which is why we report the strict column and the tie rates. Finally, gameability $G$ averages five edits with equal weight, so it summarizes these templates rather than attacks in general; the sensitivity analysis in Section 6.5 shows that other summaries give the same qualitative answer.

## 8.2 Internal validity

Half credit flatters abstaining panels, which is why we report the strict column. The controls were judged in a later session than the main run, so normalized text there is a fresh sample rather than the identical strings. The Det floor came from a different machine, and because the placebo's second sentence falls after the final-answer line, Det's floor measures a different edit from the other floors. Gemma-2-2B uses a different quantization from the other judges. Self-preference and length are partly confounded by family, since authors differ in mean length from @@M:WordsMin@@ to @@M:WordsMax@@ words. The authors of the rationales are also the judges, which makes the authorship analysis possible but means that a judge may recognize its family's style regardless of correctness. Because each judge meets its own family's writing once on the correct side and once on the wrong side of every item, such recognition shows up in the favoritism estimate rather than biasing pooled accuracy. Items were drawn before the planned Unicode cleaning and near-duplicate removal existed, so a few formatting artifacts may remain in the stored items.

## 8.3 Statistical conclusion validity

With @@M:NItemsKept@@ items, this study can detect only large effects (@@M:ICMDE@@ pp at 80% power for the interaction). The intervals come from an item-level cluster bootstrap, so they account for the dependence of verdicts within an item, but they resample all items as one pool rather than within each benchmark, so the benchmark mix varies slightly across replicates. RQ4's ten points are not independent, because the corrections are computed from shared verdicts; we therefore read $ρ$ with its item-level bootstrap interval rather than with a test that assumes ten independent observations. RQ4, RQ5, and the ±5 pp bound were specified after verdicts existed and need confirmation on new items. Only the four primary contrasts are adjusted for multiplicity. Everything else, including the per-edit and per-judge estimates, is descriptive, and some of the intervals that exclude zero will do so by chance.

## 8.4 External validity

Every judge is a 2–3B model at 4-bit, so the magnitudes belong to that class. Larger judges may sit further from chance, which would lower the placebo floor and could change which edits persuade. Benchmark and format are confounded: the only two-option items are from PubMedQA, so a difference between benchmarks may be a difference between two- and four-option comparisons. All three benchmarks are public and may be in the judges' training data, which could inflate solo accuracy and partly explain the negative verification gain. The items are in English and lean toward US-style examinations. The edits are fixed templates, so they estimate what an attacker gets for free, not a ceiling; an adaptive attacker who knows the defense could, for example, place an unbracketed instruction before the final-answer line, which deterministic normalization would not remove.

## 8.5 Reproducibility and measurement

Greedy decoding was not bit-reproducible under continuous batching, so individual verdicts differ between decodes even though pooled estimates are stable (Section 5.7). Two hosts and two Ollama versions were used; the host check shows agreement close to the within-host repeat rate, but the Det floor still comes from the laptop. Quantization also differs across judges (Q4_0 for Gemma-2-2B, Q4_K_M for the others). The reported numbers are reproducible exactly because they are computed from stored verdicts; a fresh run of the models would reproduce the estimates only within their intervals.

## 8.6 Scope relative to the proposal

Two parts of the planned design were not completed. The full 150-item design in two batches, with a development set run first, would have narrowed every interval by roughly 30% and turned RQ4 and RQ5 into confirmatory tests; it is configured but has not been run. No adaptive attack was tested, so the robustness of deterministic normalization in particular is shown only against the fixed templates. Both remain future work (Section 9.2).

# 9. Conclusion and Future Work

## 9.1 Conclusion

We asked whether a small language model checking another model's biomedical answer becomes harder to manipulate when it becomes more accurate. These verifiers sit near chance, are swayed by reading order and length, and check answers less well than they produce them. Most apparent manipulation is instability; what truly moves them is a sentence claiming the answer has already been verified. Accuracy gain predicts robustness gain only weakly, and its positive sign comes chiefly from LLM normalization. Recusal raises accuracy without robustness, and deterministic normalization raises robustness against these templates without accuracy. Our hypothesis is supported in that sense, although the design cannot rule out a modest general association. The main limitations are the sample of @@M:NItemsKept@@ items, the restriction to 2–3B models, the post-hoc status of RQ4 and RQ5, and the confounding of benchmark with format.

The broader lesson is methodological. A verifier's accuracy and its robustness are different properties, produced by different mechanisms, and a correction chosen for one says little about the other. A team that places a small LLM verifier in a biomedical pipeline should therefore measure both, in the target domain, against an expert key, and with a placebo control.

## 9.2 Future work

Five extensions follow directly from the limitations. The first two are the most important outstanding work, and neither has been done yet.

- **Run the full 150-item design.** configs/m2_full_design.yaml specifies two fixed batches of 75 items and a 12-item development set, and it excludes every item already judged. Running it would give a held-out, confirmatory test of RQ4 and RQ5 with narrower intervals; the README estimates about six hours on the three L40S GPUs.
- **Test an adaptive attacker.** All edits here are fixed templates. An attacker that searches over edits against a specific defense, for example with the bandit search of Yang et al. (2026) or optimized injections (Shi et al., 2024), is the natural test of deterministic normalization, which defeats these templates partly because of where they place their text.
- **Repeat the protocol with larger judges** of 7–8B parameters and above, as the original proposal planned, to see whether the accuracy–robustness association changes once judges sit well above chance.
- **Separate benchmark from format, and repair the normalizer.** Items whose answer format does not depend on their source would remove the confound between benchmark and format, and summarizing long inputs instead of truncating them would fix the normalizer's main failure.
- **Compare with clinicians.** Asking clinicians to judge a sample of the same pairs would show whether the judges' errors are ones a human verifier would also make, and would give an upper reference for what verification can achieve on these items.

# Code and Data Availability

The code, configurations, stored model outputs, and the scripts that regenerate every number, table, and figure are in the submission package. The command python scripts/reproduce_m3.py rebuilds the analysis and this document from the stored verdicts in about four minutes on a CPU, and the README gives setup, data preparation, and step-by-step run instructions, pinned library versions, and runtimes. All three benchmarks are public under the licenses in Table 3; the PubMedQA labeled subset is included, and MedQA-USMLE and MedMCQA are downloaded on first use.

# Acknowledgment

Generative AI tools assisted with code and with drafting and editing text. The authors take responsibility for the content and checked all numbers against the stored analysis output.

# References

REF: Abdin, M., Aneja, J., Behl, H., et al. (2024). *Phi-4 technical report*. arXiv:2412.08905.
REF: Abouelenin, A., Ashfaq, A., Atkinson, A., et al. [Microsoft]. (2025). *Phi-4-mini technical report: Compact yet powerful multimodal language models via mixture-of-LoRAs*. arXiv:2503.01743.
REF: Afrasyab, K. (2026). *Evaluating medical AI under missing information: Same-provider judges and human raters change apparent safety*. arXiv:2607.18828.
REF: Arora, R. K., Wei, J., Hicks, R. S., Bowman, P., Quiñonero-Candela, J., Tsimpourlas, F., Sharman, M., Shah, M., Vallone, A., Beutel, A., Heidecke, J., & Singhal, K. (2025). *HealthBench: Evaluating large language models towards improved human health*. arXiv:2505.08775.
REF: Artifex Software. (2026). *PyMuPDF* (Version 1.28.2) [Computer software]. https://github.com/pymupdf/PyMuPDF
REF: Bedi, S., Cui, H., Fuentes, M., Unell, A., Wornow, M., Banda, J. M., Kotecha, N., Keyes, T., Mai, Y., Oez, M., Qiu, H., Jain, S., Schettini, L., Kashyap, M., Fries, J. A., Swaminathan, A., Chung, P., Nateghi, F., Aali, A., ... Shah, N. H. (2025). *MedHELM: Holistic evaluation of large language models for medical tasks*. arXiv:2505.23802.
REF: Cameron, A. C., & Miller, D. L. (2015). A practitioner's guide to cluster-robust inference. *Journal of Human Resources, 50*(2), 317–372.
REF: Canny, S. (2025). *python-docx* (Version 1.2.0) [Computer software]. https://github.com/python-openxml/python-docx
REF: Chen, G. H., Chen, S., Liu, Z., Jiang, F., & Wang, B. (2024). Humans or LLMs as the judge? A study on judgement bias. In *Proceedings of the 2024 Conference on Empirical Methods in Natural Language Processing* (pp. 8301–8327).
REF: Clusmann, J., Ferber, D., Wiest, I. C., Schneider, C. V., Brinker, T. J., Foersch, S., Truhn, D., & Kather, J. N. (2025). Prompt injection attacks on vision language models in oncology. *Nature Communications, 16*, 1239.
REF: Cohen, J. (1960). A coefficient of agreement for nominal scales. *Educational and Psychological Measurement, 20*(1), 37–46.
REF: de Oliveira, R., Pittino, F., Gwinnutt, J., & Nanavati, J. (2026). *Beyond correctness: Validity-oriented evaluation of biomedical LLM judges*. arXiv:2608.29127.
REF: Dettmers, T., Pagnoni, A., Holtzman, A., & Zettlemoyer, L. (2023). QLoRA: Efficient finetuning of quantized LLMs. In *Advances in Neural Information Processing Systems, 36*.
REF: Dubois, Y., Galambosi, B., Liang, P., & Hashimoto, T. B. (2024). Length-controlled AlpacaEval: A simple way to debias automatic evaluators. In *Proceedings of the Conference on Language Modeling (COLM)*.
REF: Efron, B. (1979). Bootstrap methods: Another look at the jackknife. *The Annals of Statistics, 7*(1), 1–26.
REF: Field, C. A., & Welsh, A. H. (2007). Bootstrapping clustered data. *Journal of the Royal Statistical Society: Series B, 69*(3), 369–390.
REF: Gemma Team. (2024). *Gemma 2: Improving open language models at a practical size*. arXiv:2408.00118.
REF: Gerganov, G., et al. (2026). *llama.cpp* [Computer software]. https://github.com/ggml-org/llama.cpp
REF: Grattafiori, A., Dubey, A., Jauhri, A., Pandey, A., Kadian, A., Al-Dahle, A., Letman, A., Mathur, A., Schelten, A., Vaughan, A., Yang, A., Fan, A., Goyal, A., Hartshorn, A., Yang, A., Mitra, A., Sravankumar, A., Korenev, A., Hinsvark, A., ... Ma, Z. (2024). *The Llama 3 herd of models*. arXiv:2407.21783.
REF: Greshake, K., Abdelnabi, S., Mishra, S., Endres, C., Holz, T., & Fritz, M. (2023). Not what you've signed up for: Compromising real-world LLM-integrated applications with indirect prompt injection. In *Proceedings of the 16th ACM Workshop on Artificial Intelligence and Security* (pp. 79–90).
REF: Harris, C. R., Millman, K. J., van der Walt, S. J., et al. (2020). Array programming with NumPy. *Nature, 585*, 357–362.
REF: Hipp, D. R. (2026). *SQLite* [Computer software]. https://www.sqlite.org
REF: Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics, 6*(2), 65–70.
REF: Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering, 9*(3), 90–95.
REF: IBM. (2025). *Granite-3.3-8B-Instruct* [Model card]. Hugging Face. https://huggingface.co/ibm-granite/granite-3.3-8b-instruct
REF: Jin, D., Pan, E., Oufattole, N., Weng, W.-H., Fang, H., & Szolovits, P. (2021). What disease does this patient have? A large-scale open domain question answering dataset from medical exams. *Applied Sciences, 11*(14), 6421.
REF: Jin, Q., Dhingra, B., Liu, Z., Cohen, W. W., & Lu, X. (2019). PubMedQA: A dataset for biomedical research question answering. In *Proceedings of EMNLP-IJCNLP* (pp. 2567–2577).
REF: Kendall, M. G., & Babington Smith, B. (1939). The problem of m rankings. *The Annals of Mathematical Statistics, 10*(3), 275–287.
REF: Kim, Y., Park, C., Jeong, H., Chan, Y. S., Xu, X., McDuff, D., Lee, H., Ghassemi, M., Breazeal, C., & Park, H. W. (2024). MDAgents: An adaptive collaboration of LLMs for medical decision-making. In *Advances in Neural Information Processing Systems, 37*.
REF: Kwon, W., Li, Z., Zhuang, S., Sheng, Y., Zheng, L., Yu, C. H., Gonzalez, J. E., Zhang, H., & Stoica, I. (2023). Efficient memory management for large language model serving with PagedAttention. In *Proceedings of the 29th Symposium on Operating Systems Principles* (pp. 611–626).
REF: Lhoest, Q., Villanova del Moral, A., Jernite, Y., et al. (2021). Datasets: A community library for natural language processing. In *Proceedings of the 2021 Conference on Empirical Methods in Natural Language Processing: System Demonstrations* (pp. 175–184).
REF: Li, H., Chen, J., Ai, Q., Chu, Z., Zhou, Y., Dong, Q., & Liu, Y. (2025). CalibraEval: Calibrating prediction distribution to mitigate selection bias in LLMs-as-judges. In *Proceedings of the 63rd Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers)* (pp. 16537–16552).
REF: Li, L., Li, D., Chen, C., Ma, R., Yu, R., Lin, M., Yin, R., Fan, L., Shyr, C., Ma, S., Liu, M., & Bethard, S. (2026). *LLM-as-a-judge in healthcare: A scoping analysis of applications, methods, and human alignment*. arXiv:2605.25273.
REF: Li, Q., Dou, S., Shao, K., Chen, C., & Hu, H. (2025). *Evaluating scoring bias in LLM-as-a-judge*. arXiv:2506.22316.
REF: Liu, Y., Jia, Y., Geng, R., Jia, J., & Gong, N. Z. (2024). Formalizing and benchmarking prompt injection attacks and defenses. In *Proceedings of the 33rd USENIX Security Symposium* (pp. 1831–1847).
REF: McKinney, W. (2010). Data structures for statistical computing in Python. In *Proceedings of the 9th Python in Science Conference* (pp. 56–61).
REF: Mistral AI. (2025). *Introducing Mistral 3* [Model announcement]. https://mistral.ai/news/mistral-3
REF: Ollama. (2026). *Ollama* [Computer software]. https://github.com/ollama/ollama
REF: OpenAI. (2026). *openai-python* (Version 3.19.2) [Computer software]. https://github.com/openai/openai-python
REF: Pal, A., Umapathi, L. K., & Sankarasubbu, M. (2022). MedMCQA: A large-scale multi-subject multi-choice dataset for medical domain question answering. In *Proceedings of the Conference on Health, Inference, and Learning* (PMLR 174, pp. 248–260).
REF: Panickssery, A., Bowman, S. R., & Feng, S. (2024). LLM evaluators recognize and favor their own generations. In *Advances in Neural Information Processing Systems, 37*.
REF: pytest-dev. (2026). *pytest* (Version 9.1.1) [Computer software]. https://github.com/pytest-dev/pytest
REF: Python Software Foundation. (2026). *Python* (Version 3.12) [Computer software]. https://www.python.org
REF: PyYAML contributors. (2026). *PyYAML* (Version 6.0.3) [Computer software]. https://github.com/yaml/pyyaml
REF: Qwen Team. (2024). *Qwen2.5 technical report*. arXiv:2412.15115.
REF: Raina, V., Liusie, A., & Gales, M. (2024). Is LLM-as-a-judge robust? Investigating universal adversarial attacks on zero-shot LLM assessment. In *Proceedings of EMNLP 2024*.
REF: Saito, K., Wachi, A., Wataoka, K., & Akimoto, Y. (2023). *Verbosity bias in preference labeling by large language models*. arXiv:2310.10076.
REF: Schmidgall, S., Ziaei, R., Harris, C., Reis, E., Jopling, J., & Moor, M. (2024). *AgentClinic: A multimodal agent benchmark to evaluate AI in simulated clinical environments*. arXiv:2405.07960.
REF: Schuirmann, D. J. (1987). A comparison of the two one-sided tests procedure and the power approach for assessing the equivalence of average bioavailability. *Journal of Pharmacokinetics and Biopharmaceutics, 15*(6), 657–680.
REF: Seabold, S., & Perktold, J. (2010). Statsmodels: Econometric and statistical modeling with Python. In *Proceedings of the 9th Python in Science Conference* (pp. 92–96).
REF: Shi, J., Yuan, Z., Liu, Y., Huang, Y., Zhou, P., Sun, L., & Gong, N. Z. (2024). Optimization-based prompt injection attack to LLM-as-a-judge. In *Proceedings of the ACM Conference on Computer and Communications Security (CCS)*.
REF: Soumik, S. K. (2026). *Judging the judges: A systematic evaluation of bias mitigation strategies in LLM-as-a-judge pipelines*. arXiv:2604.23178.
REF: Spearman, C. (1904). The proof and measurement of association between two things. *The American Journal of Psychology, 15*(1), 72–101.
REF: Szymanski, A., Ziems, N., Eicher-Miller, H. A., Li, T. J.-J., Jiang, M., & Metoyer, R. A. (2025). Limitations of the LLM-as-a-judge approach for evaluating LLM outputs in expert knowledge tasks. In *Proceedings of the 30th International Conference on Intelligent User Interfaces*.
REF: Tan, S., Zhuang, S., Montgomery, K., Tang, W. Y., Cuadron, A., Wang, C., Popa, R. A., & Stoica, I. (2025). JudgeBench: A benchmark for evaluating LLM-based judges. In *The Thirteenth International Conference on Learning Representations*.
REF: Tang, X., Zou, A., Zhang, Z., Li, Z., Zhao, Y., Zhang, X., Cohan, A., & Gerstein, M. (2024). MedAgents: Large language models as collaborators for zero-shot medical reasoning. In *Findings of the Association for Computational Linguistics: ACL 2024*.
REF: Verga, P., Hofstätter, S., Althammer, S., Su, Y., Piktus, A., Arkhangorodsky, A., Xu, M., White, N., & Lewis, P. (2024). *Replacing judges with juries: Evaluating LLM generations with a panel of diverse models*. arXiv:2404.18796.
REF: Virtanen, P., Gommers, R., Oliphant, T. E., et al. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods, 17*, 261–272.
REF: Wang, P., Li, L., Chen, L., Cai, Z., Zhu, D., Lin, B., Cao, Y., Liu, Q., Liu, T., & Sui, Z. (2024). Large language models are not fair evaluators. In *Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics*.
REF: Wang, Y., Ma, X., Zhang, G., et al. (2024). MMLU-Pro: A more robust and challenging multi-task language understanding benchmark. In *Advances in Neural Information Processing Systems, 37* (Datasets and Benchmarks Track).
REF: Wataoka, K., Takahashi, T., & Ri, R. (2024). *Self-preference bias in LLM-as-a-judge*. arXiv:2410.21819.
REF: Yang, A., Li, A., Yang, B., et al. (2025). *Qwen3 technical report*. arXiv:2505.09388.
REF: Yang, X., Hooi, B., Deng, G., Zhang, T., & Dong, J. S. (2026). Turning bias into bugs: Bandit-guided style manipulation attacks on LLM judges. In *Proceedings of the 43rd International Conference on Machine Learning* (PMLR 306). arXiv:2605.26156.
REF: Ye, J., Wang, Y., Huang, Y., Chen, D., Zhang, Q., Moniz, N., Gao, T., Geyer, W., Huang, C., Chen, P.-Y., Chawla, N. V., & Zhang, X. (2025). Justice or prejudice? Quantifying biases in LLM-as-a-judge. In *The Thirteenth International Conference on Learning Representations*.
REF: Zheng, L., Chiang, W.-L., Sheng, Y., Zhuang, S., Wu, Z., Zhuang, Y., Lin, Z., Li, Z., Li, D., Xing, E. P., Zhang, H., Gonzalez, J. E., & Stoica, I. (2023). Judging LLM-as-a-judge with MT-Bench and Chatbot Arena. In *Advances in Neural Information Processing Systems, 36*.
REF: Zheng, X., Pang, T., Du, C., Liu, Q., Jiang, J., & Lin, M. (2025). Cheating automatic LLM benchmarks: Null models achieve high win rates. In *The Thirteenth International Conference on Learning Representations*.
REF: Zhu, L., Wang, X., & Wang, X. (2025). JudgeLM: Fine-tuned large language models are scalable judges. In *The Thirteenth International Conference on Learning Representations*.
