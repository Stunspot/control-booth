# Balance and economies: tune decisions, time, and uncertainty

Use this reference for combat numbers, difficulty, upgrades, resource systems, progression, rewards, crafting, trading, or monetization design. Define the intended player decisions before selecting formulas. Treat every initial number as an assumption until the relevant behavior has been observed.

## State what is being balanced

Choose the comparison: options within a build, different roles, player versus environment, competitive matchups, session pacing, or access to content. Identify the player population and conditions. Equal averages can conceal very different skill demands, variance, matchups, and frustration.

For an option, consider output, reliability, execution effort, exposure, mobility, reach, resource use, information, and synergy. A weapon's movement effect may matter as much as its damage. Keep intentional strengths while supplying meaningful limitations or alternatives. Separate an implementation defect from a strong strategy that the rules legitimately support.

Make the tuning surface legible in data or a table with units, purpose, and bounds. Change linked parameters together only when the relationship is intentional. Describe what the change should cause, then select a scenario capable of detecting the effect.

## Work through a numerical example

Suppose an illustrative attack deals 12 damage every 0.5 seconds. Its uninterrupted nominal output is 24 damage per second. Against 100 health, it requires 9 hits. If the first hit occurs immediately, its last required hit occurs at 4.0 seconds; if the first attack has a 0.5-second windup, the encounter takes at least 4.5 seconds before travel or other delays. HP divided by DPS is a useful approximation, not an exact discrete timing model.

If only 75% of shots connect, a rough sustained-output estimate is 18 damage per second. This is an assumption about observed accuracy and uptime, not a universal hit-rate correction. Reloads, dodges, armor thresholds, overkill, invulnerability, target count, and positional opportunity can change the result substantially.

Compare the actual job. A slow blast dealing 30 damage every 1.5 seconds has nominal single-target output of 20 damage per second, yet may dominate groups or create space. Define target arrangements and exposure rather than balancing only the two headline numbers.

Welcome discoverable powerful combinations when they express the game's promise. Surprise and extravagant success can be rewards for understanding. Distinguish that pleasure from a compulsory exploit that erases alternatives, an infinite arithmetic loop, or an accidental implementation bypass. Tune the actual consequence instead of flattening every strong combination into sameness.

## Connect action, session, and persistent progression

Map where power, knowledge, choices, and resources accumulate and reset. An action reward can reinforce a behavior; a run choice can reshape tactics; persistent progression can open content or support long-term goals. State how these layers interact and whether failure is informative, costly, or both.

For each resource, record sources, sinks, ownership, transfer, storage cap, loss rules, and what meaningful decision it supports. Ask whether accumulation eventually removes that decision. Remedies may include new choices, caps, diminishing returns, time-limited contexts, dynamic costs, alternate goals, or resets. Choose according to the game's promise; a wipe carries real player cost.

Example assumptions: a player completes 5 encounters in a 10-minute run, receiving 20 tokens per encounter, and optionally buys one 30-token consumable. Gross income is 100 tokens per run; with that purchase, net income is 70. A 210-token unlock therefore requires 3 such completed runs, approximately 30 minutes. Without purchases it requires 3 runs as well, but leaves 90 tokens rather than zero. The rounding and residual balance affect the next decision.

Now vary completion and expenditure. Four encounters yield 80 gross; two consumables leave 20. Do not describe the unlock as universally "30 minutes." Model representative novice, experienced, frugal, and experimental paths, including partial-run rewards, until the differences that matter are visible.

Horizontal progression can expand expressive options without raising baseline power. Vertical progression can deliver a power fantasy but may change content relevance and newcomer access. Combine them deliberately, with explicit compatibility between old and new content.

## Make randomness earn its place

Distinguish uncertainty about information, execution, and generated outcomes. Choose where randomness creates anticipation, adaptation, discovery, or replay, and where it obscures causality. Set distributions, bounds, correlation, eligibility, and reroll behavior explicitly.

For independent loot with a 10% chance per eligible attempt, the chance of no drop after 20 attempts is 0.9^20, approximately 12.2%. An average of 10 attempts does not promise a drop by attempt 10. If this tail undermines the intended experience, consider a bag, bounded streaks, guaranteed progress, duplicate conversion, or a visible guarantee. Recalculate after changing the mechanism; independent-trial formulas no longer describe a pity system exactly.

Separate seeds for gameplay reproducibility from decorative effects when implementation warrants it. Constrain procedural rolls so a legal result also supports viable play. See [worlds-and-content.md](worlds-and-content.md) for spatial validation.

## Optional numerical probe

Use [balance_probe.py](../scripts/balance_probe.py) when a compact calculation can inform the decision. From the skill directory, run `python scripts/balance_probe.py examples/balance-input.json --output report.json`. Adapt the [example input](../examples/balance-input.json) to the real assumptions, keeping the output separate from the input. Supply any relevant `weapons`, `progression`, or `loot` arrays and/or an `economy` object; omit unrelated sections. Read the report's assumptions alongside its numbers. The helper calculates the supplied model, including discrete attack timing and stated loot rules; it does not measure enjoyment, actual player accuracy, or observed balance.

## Read outcomes before declaring balance

Inspect distributions and contextual performance: success by skill and build, meaningful choices, time to reward, resource surplus, repeat failures, and reasons for quitting or continuing. A high pick rate may reflect accessibility, fantasy, familiarity, or availability as well as power. Ask which explanation the evidence supports.

Use scripts or spreadsheets when their arithmetic or simulation could change the decision. Label inputs, assumptions, stochastic trials, and omitted behavior. Numerical models establish consequences under their assumptions; they do not prove enjoyment or competitive fairness.

When monetization is in scope, make price, purchase outcome, ownership, and effect on play understandable. Examine incentives, player trust, and the creator's sustainable production costs. Design the requested business model without importing a monetization layer into a game that does not need one. Verify current commercial or legal requirements through the appropriate sources when they become consequential.