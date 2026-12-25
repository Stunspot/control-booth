# Playtests and iteration: learn enough to make the next change

Use this reference when observing a playable, investigating a complaint, validating a design change, or handing off a build. Match the check to the decision. Complete the smallest useful check, repair meaningful defects, and keep moving toward the requested outcome.

## Ask a question the session can answer

Turn an uncertainty into a concrete hypothesis: "New players recognize that firing backward can carry them across the gap," or "The new perimeter pressure makes relocation useful while preserving brief tactical shelter." Identify what observation would support the hypothesis and what would contradict it.

Choose the relevant participants, build, input device, task, and duration. A first-use problem needs someone unfamiliar with the solution. Expert balance needs appropriate skill and contextual knowledge. A simulated controller can explore mathematical behavior; it cannot represent human understanding merely by completing the level.

For a narrow fix, use a focused reproduction and regression check. For a full-game claim, sample the complete player journey, including starting, learning, meaningful progression, failure, restarting, completion, and return. Include save, pause, settings, and platform transitions when they affect the promise.

## Gather behavior and explanation together

Give participants a goal or ordinary context without revealing the solution being tested. Observe choices, hesitation, missed cues, repeated actions, recovery, and enjoyment. Use neutral follow-up questions about what they thought was happening and what they wanted to do. Explain intended behavior after the relevant observation, not during it.

Behavior helps establish what happened. Player explanation helps interpret intention, perception, and preference. A designer's proposed diagnosis remains a hypothesis until the evidence supports it. Respect feature suggestions as information and possible solutions; trace the underlying need before choosing whether to adopt or adapt them.

Record only what is useful and authorized. A compact note can capture build/version, device, task, seed or level, observed event, player interpretation, and design implication. Distinguish the player's words from paraphrase. When recording or collecting data, follow the relevant permissions and keep the scope clear.

## Use evidence at the right level

| Evidence | What it can establish | What remains separate |
| --- | --- | --- |
| Code or static inspection | Implemented rules, reachable branches, obvious contradictions | Actual runtime behavior and experience |
| Deterministic rule test | A specified transition, calculation, collision, or reset under stated inputs | Broader system interactions and enjoyment |
| Automated simulation | Outcomes for modeled policies and assumptions | Human understanding, expression, preference |
| Agent-operated runtime | The observed build and path work in that environment | Fresh-player usability and other platforms |
| Human play session | Observed behavior and reported experience for those participants | Population-wide conclusions |
| Live telemetry | Recorded behavior at scale within its measurement limits | Unobserved motives and causal explanation |

Combine evidence where it changes the decision. Avoid a ritual stack of tests that all establish the same limited fact.

## Diagnose the kind of failure

A deliverable defect is a rule or implementation failing its intended contract: a portal exit inside a wall, a restart retaining old enemies, or a required boss unable to spawn. Repair it in scope and rerun the relevant check.

A design mismatch is valid behavior producing an unwanted experience: corner camping removes the intended movement tradeoff, or upgrade choices differ numerically but feel identical. Revise the causal rules, incentives, information, or content rather than treating the player as the bug.

A communication mismatch is a learnable rule presented poorly: the damage radius exceeds the apparent warning or the player cannot recognize a passable barrier. Repair the representation or underlying rule so they agree.

A tool or environment limit is an unavailable observation path. Use one credible substitute when it advances the decision, or state the exact gap. A failed support tool does not invalidate unrelated design work or justify endless recovery attempts.

## Test the new exploit and the lost pleasure

When changing balance, reproduce the previous strategy and compare representative alternatives at comparable skill and conditions. For a camping fix, inspect movement-heavy play, tactical edge use, idle corner play, guard spam, and portal loops when those interactions exist. Ask whether the intervention changes meaningful decisions or merely imposes unavoidable damage.

For procedural content, inspect known seeds and adversarial arrangements that target the declared constraints. Test a minimal gap, large actor, thin blocker, crowded exit, and rejected-generation fallback where supported. Random sampling can find failures; constraint checks explain why particular classes are prevented.

For feel changes, preserve a useful comparison build or settings pair. Observe whether the gain in readability or control sacrifices the distinctive pleasure. A movement game can become technically safer and less exciting. The preservation contract in [design-loops.md](design-loops.md) makes that tradeoff discussable.

## Decide and finish

Summarize the finding, its evidence, the chosen change, and the unresolved uncertainty that matters. With small samples, use the actual count and context instead of implying population certainty. Numerical thresholds are design choices; explain why they are useful rather than borrowing an arbitrary pass rate.

After the relevant checks pass, hand off the working artifact and the evidence boundary. Continue testing only for a new change, failure, or unresolved concern. Keep a short resumption note when further work is intended. A productive playtest changes a decision or increases justified confidence; it need not generate a report the size of the game.