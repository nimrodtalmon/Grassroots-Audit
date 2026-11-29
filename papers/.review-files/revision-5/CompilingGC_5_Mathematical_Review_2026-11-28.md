# Compiling Grassroots Contracts into vGLP · revision (5)

28 November 2026 · Compiling GC (5), 27 pages · Grassroots Contracts Calculus (21), 15 pages · OSPM, 82 pages

**Verdict.** The source definitions in Compiling GC now agree with the revised Calculus on the issues raised in the last review. The three previous counterexamples concerning source semantics, Stand and Cancel are repaired. Theorem 7.1 still needs work. A reachable three-person execution falls outside the stated codomain of the platform mapping. Two further arguments are needed to compile every contract allowed by the new source syntax. None of these examples depends on contention, timing or an unresponsive person.

## 1. A person can approve a proposal naming someone they do not know

**Compiling GC 4.1, 4.9(2), 4.11(7), 4.13(1), 6.2 and Theorem 6.4, proof of safety (2).** Request and Approve share one approval class at each guard. Definition 4.13 permits that class in the guard’s volitional state only if the guard knows every agent it names in an act of the class. The compiled program checks acquaintances when someone makes a Request or a Stand. It accepts a yes to a pending approval question without that check.

Use the following source implication, with primitive predicates and three distinct agents. Only the holders P and Q participate.

```text
P:seen(R) ← P:peer(Q), Q:peer(P), Q:listed(R)   guarded by P,Q
```

1. Establish p, q and r. Let p and q acquaint, and q and r acquaint. Leave p and r unacquainted. The source peer facts can be produced by the introductory implication with the two peer effects. A unary implication can add q’s listed(r) from its peer(r). The compiler’s control acquaintances and the source’s peer facts are distinct. Choose the two pairs above for both. Leave seen(r) absent at p.
2. Both p and q qualify as initiators under 2.2. The variable R occurs in the head and in q’s primitive body, so the implication meets Agent provenance. The peer atoms connect the two holders. As a possible initiator, p **names** r under 4.1 because its own primitive body does not supply R. In contrast, q obtains R from listed(R).
3. Let q request and propose the act. At p, Start records the pending question. Receipt of the proposal tells p the value r, but it does not create the control fact knows(r). Let p answer yes. The pending, unanswered question satisfies 4.11(7).
4. From the reading of this yes until dispatch, 6.2 places the common approval class in p’s projected volition. Definition 4.13 forbids that configuration because p does not know r. The failure occurs before the vote or the decision. The fairness conditions cannot fix a failure on this safe prefix.

**Repair.** Apply the acquaintance requirement to the act a person originates. For an answer to a received proposal, authorize the pending attempt or the agents introduced by that proposal. State the corresponding admissibility condition on the projected approval class. Check A.11 as well as 6.2 after making this change. Simply adding the Request acquaintance check to Approve would instead prevent a willing recipient from answering in this example and would require a new liveness argument.

## 2. An act can be named even when its transaction class does not exist

**Compiling GC 2.6–2.9, 4.3–4.4, 4.9(2), §6 request dispatch.** A proper ground instance is an act. A source class is an equivalence class of *induced transactions*. Lemma 4.4(2) starts with an act of a given class. An incoming request supplies an implication name, its participants and its head. The manuscript moves from this key to an actual class without establishing that the class exists.

Take a computable predicate `firstHalt(e,n)` that tests by finite simulation whether machine e first halts at step n. Add the following implication to a contract with an introductory peer implication and a unary act that can add an integer seed. No other implication adds done. E and N are integers.

```text
P:done(E) ← P:peer(Q), P:seed(N), Q:firstHalt(E,N)   guarded by P
```

The initiator p obtains Q and N from its body and E from the head. The computable atom is proper, the peer edge connects the holders, and the head is primitive. Fix p and q. At p store peer(q) and seed(0), leave done(e) absent and the lock empty. For every e, the instance with N = 0 is an act and locally ready at p. The request key omits N.

- If e halts at step m, a transaction with that head and those participants exists at a configuration with seed(m). By 4.3 the locally ready instance with N = 0 belongs to that class even when m differs from 0. The remote test may subsequently cause q to refuse. That is a legitimate protocol outcome.
- If e never halts, no configuration induces a transaction with this key. There is no class of Definition 2.9 to request, although the same local test and the same syntactic construction of an act succeed.

Thus deciding whether this input names a semantic class would decide halting. The problem is independent of standing requests and persists with ordinary integers and a decidable order. **Repair.** Use syntactic keys for protocol requests, including keys with no induced transaction, and project onto actual classes in the mathematical map. Prove that an empty key can never decide an attempt and that it cannot introduce a spurious liveness obligation. Alternatively, provide a decidable validity condition on keys and state that restriction in the compiler theorem.

## 3. The generated Request implications need a finite description for sets of agents

**Compiling GC §2, Appendix A pp. 13–14, Lemma 4.14.** The construction makes one Request implication for each shape of a value named by the person, with a variable for every agent in it and an input knows fact for each such agent. The finiteness proof appeals to types without recursion. Both manuscripts expressly admit `Set(A)` as an answer type. For agent identifiers, the finite sets have unbounded cardinality, even in a type with no recursive type declaration.

For example, declare `archive` and `offer` to take a single set-valued argument, and use

```text
P:archive(S) ← P:peer(Q), Q:offer(S)   guarded by P
```

Here S is one value of type `Set(Key)`, with keys denoting agents. The source has a legal initiator, a connected graph and provenance for S in q’s positive primitive body. At p, S is named from the head. For arbitrarily large k, q may offer a set of k distinct identifiers. The compiler is defined for G before any population is fixed. The printed expansion needs arbitrarily many variables and acquaintance inputs, even though every individual request is finite. Encoding each finite set as a list in §6 does not prove finiteness of the CVA contract in §4.

**Repair.** Give one finite rule for a set-valued input and prove that its collective acquaintance test and its declaration of agent provenance are legal in the Calculus. The elementwise argument convention is a candidate, with an explicit empty-set case. Specify how the resulting code compares lists modulo set equality. A narrower theorem could bound the number of agent occurrences in values supplied by the person while still permitting sets obtained from stored inputs. This issue is separate from the fixed number of *participants* of a source act.

## 4. What the revision has repaired

| Earlier question | Verification on Compiling GC (5) and Calculus (21) |
|---|---|
| Primitive heads and local updates | Calculus 7–11 and Compiling GC 2.5–2.9 agree on primitive stores and the effect of every head literal. In the old state {person, a}, an attempted joint addition of a and b fails locally in 4.1. Lemma 4.2 now proves the required conjunction of local domain tests. |
| Request and liveness classes | Both papers group transactions by their participants and ground head. Two implications with the same head and complementary bodies give one class whenever they induce transactions. This resolves the earlier source disagreement. Section 2 also imports scoped body negation, proper ground instances, initiators, Agent provenance, Volition and introductory implications. The grassroots statement 3.3–3.4 agrees with Calculus 22–23. |
| Stand and priority | Rule 4.9(3) requires an empty lock even for a request denoting no classes. With that condition met, freedom for all its classes can be checked on the finitely many pending questions using decidable membership. Section 4 fixes a decidable total order on identifiers. Both witnesses from the preceding review are excluded. |
| Cancel and overlapping standing requests | By 4.7 and 4.12(16), cancelling U consumes the standing approval for U and preserves that for V, even when the same request covers both. Withdraw ends the request itself. A.6–A.7 now agree with the rules on this point. |
| Shortened proofs | The schedule before A.14 now stops if the source has ended and no idle pair can be served. A.15 states the head-of-stream property conditionally on reading. A.18 supplies eventual service under the stronger run assumptions. |

Two details in the shorter exposition deserve clarification. In Appendix A, the computable atom c for a protocol precondition is evaluated on the **local store**. Section 2.5 specifies an algorithm on a **ground atom**. Give its store argument or define store-relative evaluation, including which stored atoms it can inspect. This matters for tests such as absence of a lock. Also distinguish a fixed local time or place from a changing external reading. If a reading can change while a participant is locked, A.2 needs a snapshot or a rule for validating the vote. The time/place issue is already tracked in [the Calculus audit](https://github.com/udi-shapiro/Grassroots-Audit/issues/170).

## 5. Relation to Calculus and recovery of OSPM

| OSPM | Current result and boundary |
|---|---|
| Proposition 3.20, atomic commitment | Proposition 4.16 gives agreement and validity for safe runs and termination under liveness and responsiveness. The Cancel repair preserves the distinction between a pre-decision abort and an irrevocable decision. The three findings above concern generation, request classes and the platform map. |
| Theorem 3.24, CVA implementation | Theorem 4.20 states forward correctness and a preimage for each correct, strongly fair source run. The role of the two idle schedules and steadiness is explicit. Its scope is the Calculus source restricted by 4.3, and the construction of the implementing CVA contract still depends on §4.14. |
| Theorem 5.19 and Proposition 5.20, compilation to vGLP | Theorem 6.4 and Proposition 6.5 are the intended counterparts. The first finding is a counterexample to the stated platform map. The grassroots property in 6.5 is VMAT’s, which the proposition explicitly cites. The stronger bilateral-guard condition of Calculus 22 is stated for the source and the CVA contract. |
| OSPM 6.3, 6.7, 6.10–6.12, widgets and GLP with persons | Theorem 7.1 composes two maps to vGLP. OSPM had a third map, a correctness theorem for it, completeness for programs with complete widgets and a grassroots result at GLP with persons. Compiling GC §5 uses ground answers and §7 defers the lower implementation. A companion statement must match this Answer semantics and the hypotheses of 6.3 before composing. |
| OSPM §5.4 and §§7–8, source constructs | A finite set of implications has a fixed maximum number of holder variables per implication. An unbounded set of identifiers in one argument does not make them participants or guards of one act. Calculus §6.3 now explicitly places a role used as a guard, coinciding roles and several other implemented constructs outside the presented logic. A translation of state-dependent roles or cross-agent readings needs to preserve the atomic effect, guards and request class. No such general preservation theorem was found in the supplied papers. |

**Correct Figure 2 of Calculus when switching the reference.** Its caption assigns all three arrows from levels 3 to 6, and their composition, to reference [9], which is OSPM. Its CVA box still lists discovery, introduction and delivery. Compiling GC 3.2 has only Acquaint and Deliver as non-unary implications. If the figure describes the new cascade, name those two, cite 4.20 and 6.4 for the first two arrows, and identify the third as deferred until there is a matching companion theorem. The 106 corpus checks reported in Calculus §6 concern Commute, Return and Recover. The paper expressly excludes its §3.1 well-formedness conditions from those checks.

**Edit for brevity.** A short opening paragraph could give the three endpoints, identify the two maps and place the strongly fair converse at the first map only. Replace repeated parenthetical “the Grassroots Contracts Calculus (in preparation)” by a single numbered cross-reference in §2 and §3. Keep the local-domain test and common-class definition in the text. Correct “Reqests” in A.4 and A.6. In both papers, say that ground atoms are equal when their **predicates** agree and their corresponding arguments are equal.

## Editions and record

| Manuscript examined | Pages | SHA-256 of the examined PDF |
|---|---:|---|
| Compiling GC (5) | 27 | `a89666ff9cc1f406e73bf158f0849ea75b58f6579dcf043b6015dea3de5233c6` |
| Calculus (21) | 15 | `d5878672951baf395d2c9ce3b421ce7121403116ffe9de723ea716dcecf79121` |
| OSPM, full version | 82 | `e3464b339edf997c66f97cb211efd57210ffcd18f3abc6f4f059aaaed6ea33a7` |

I compared the full text of both Calculus (21) uploads, including the copy in the other conversation. All 15 pages agree. The review concerns the supplied manuscripts and the specified transitions. It does not use an executable compiler run as evidence. The two public PDF files at the [GLP papers snapshot](https://github.com/EShapiro2/GLP/tree/63f6a723b95b9c12942d652674312bf23ce7b63c/papers) under Calculus and vGLP differ in bytes from these uploads.

The [revision (4) review](https://github.com/udi-shapiro/Grassroots-Audit/pull/221) was merged and received an independent audit verification. I found no direct response from the compiler project on that PR or findings [#216](https://github.com/udi-shapiro/Grassroots-Audit/issues/216) and [#217](https://github.com/udi-shapiro/Grassroots-Audit/issues/217) at review time. The [Calculus response on the shared finding](https://github.com/udi-shapiro/Grassroots-Audit/issues/220#issuecomment-7239038474) reported the plan to import its definitions. This update verifies the changes against the manuscripts and retains the preceding review in the audit history.
