---
name: discovery-gtm
display_name: "AI-DLC Discovery: Go-to-market"
icon: "📣"
description: "Optional go-to-market plan for AI-DLC Discovery, offered after Validate when the team commits: the positioning line, how the team reaches its first adopters, the business model and pricing hypothesis, the launch stages with what each needs to move on, and what sales, support, and marketing need before the limited release. It builds on the first adopters, the viability check, and the success criteria Discovery already has, and never writes them again. Use when the user asks for a go-to-market or launch plan, pricing, or how to position the product."
trigger: "gtm go-to-market launch pricing"
patterns:
  - pattern: '(?i)\b(?:go-to-market|gtm|launch plan|pricing hypothesis)\b'
    confidence: 0.85
  - pattern: '(?i)\bhow (?:do|will|should) we (?:position|launch|price)\b'
    confidence: 0.80
inputs:
  - name: project
    description: "Project folder name under discovery/."
    type: string
    required: true
tools: [file_read, file_write]
version: "3.2.0"
license: MIT-0
---

# AI-DLC Discovery: Go-to-market

## Overview

This skill is optional. It answers one question: if we build it, how does it reach the people who use it first? Most of what a go-to-market plan needs is already in Discovery, and this skill reads it rather than writing it again: the first adopters and design partners are in the riskiest assumption, the viability check is in the risk review, and the success criteria, the adoption owner, and when to stop are there too. The plan adds the parts nothing else covers: the positioning line, how to reach the first adopters, the business model and pricing, the launch stages, and what other teams need before the limited release.

It runs once, after the Validate decision, and only when the team asks for it. Every part is a hypothesis with an owner, except the positioning, which comes from the press release.

## Workflow

### Step 1: Ask, and check the inputs
- **Mode**: `deterministic`
- **Tool**: `file_read`
- **Input**: `validate/decision.md`, `validate/risk-review.md`, `working-backwards/prfaq.md`, `working-backwards/riskiest-assumption.md`, the personas, `signals/signal-summary.md`, and `discovery/data/competitors/competitor-research-*.md` if it exists
- **Output**: The team's answer (draft the plan or skip it), and the inputs loaded
- **Validate**: The decision is commit; the riskiest assumption has its "Who tests it first" section; the risk review has its viability check and success criteria
- **On failure**: If the decision is pivot or park, say there is nothing to launch yet and stop. If an input is missing, name it and the skill that writes it

When the user asked for the plan, or the `gtm` config key is `always`, go to Step 2. When it is `never`, do not offer the plan; run it only if someone asks for it. Otherwise (`ask`, the default), after the decision is recorded, ask one question:

```markdown
**Q1** - **Go-to-market plan (optional)**: Do you want a short go-to-market plan before the Handoff? It adds the positioning line, how you reach your first adopters, a pricing hypothesis, the launch stages, and what sales and support need. Skip it if the build team plans the launch, or if this is an internal tool.

**Recommendation:** [Yes, draft it | No, skip it], because [one line from the decision and the product].
```

Recommend yes when the feature is sold or priced, when its first adopters are reached through other teams (sales, account managers, partners), or when it launches in stages, such as a pilot. Recommend skipping it for an internal tool, or for a change inside a product customers already use that needs no price, no new channel, and no staged launch. Record the answer in `PROJECT.md` as a row `| Go-to-market | Drafted or Skipped | Confirmed |`; when the config key decided it, write `Set by config` as the status. If the team skips it, stop: nothing else in Discovery needs it, and the team can ask for it later.

### Step 2: Draft the plan
- **Mode**: `agentic`
- **Tool**: `file_write`
- **Input**: The inputs from Step 1
- **Output**: `discovery/{{project}}/validate/gtm.md`
- **Validate**: The positioning names the main alternative; every launch stage has an exit condition taken from the success criteria; every viability concern has an enablement line or "none"; every claim has an evidence label
- **On failure**: If the positioning and the press release disagree, do not change either one: say what differs and ask the team which is right (shared rule 11)

Write five parts, in this order:

1. **Positioning.** One line, taken from the press release:
   > For **[first adopters]** who **[problem]**, **[product or feature]** is a **[category]** that **[benefit]**. Unlike **[the main alternative]**, it **[differentiator]**.

   The first adopters are the segment in `riskiest-assumption.md`. The main alternative is what those customers use today, from the Signal Analysis Report and the competitor research when there is one. Doing nothing, a spreadsheet, or a workaround count as alternatives. When the honest alternative is doing nothing, the benefit has to be bigger than the cost of changing: say so. Label every claim.
2. **Reaching the first adopters.** For the segment and the design partners already named, without renaming or adding any: the channel that reaches them (in the product, sales, customer success, partners), the one message they hear first, and what they need to try it (access, data, a contact). Roles, not names.
3. **Business model and pricing** (hypothesis). Whether it is included to keep customers, an upgrade or add-on, or a new product; the pricing hypothesis, and any evidence customers would pay, with its label. For an AI feature, the cost to serve per active user per month, and whether the price or the retention it brings covers it. Name an owner role. A price is a hypothesis to test, never a decision.
4. **Launch stages** (hypothesis). Internal use, design partners, limited release, general availability. For each stage, what has to be true to move on: name the success criterion by its number in the risk review, and its target. Do not set new targets. When `decision.md` has conditions before the build, the first stage starts only after they are met. Repeat the "Stop if" line from the risk review as it is.
5. **Enablement.** For each area in the viability check with a concern, what that team needs before the limited release (a script, a help article, training, an approval) and the owner role from the check. An area with "none" stays "none".

Then list the go-to-market assumptions that are still open, as questions for the build. Show the team the positioning line in full, summarize the rest in at most five lines, and ask what it changes.

## Output

`discovery/{{project}}/validate/gtm.md`:

```markdown
# Go-to-market: [product or feature]

Builds on: first adopters in `../working-backwards/riskiest-assumption.md`; viability check, success criteria, adoption owner, and stop rule in `risk-review.md`.

## Positioning
> For ... Unlike ..., it ...

[evidence label for each claim, and its source]

## Reaching the first adopters
| Who | Channel | First message | What they need to try it |

## Business model and pricing
**Model:** [included | upgrade or add-on | new product] (Assumed | Needs evidence)
**Pricing hypothesis:** [...] (Assumed | Needs evidence), owner: [role]
**Cost to serve (AI features only):** [...] per active user per month; covered by [price | retention | not yet known]

## Launch stages
| Stage | Who | Move on when | Criterion |
|-------|-----|--------------|-----------|
| Internal use | | | #[n] |
| Design partners | | | #[n] |
| Limited release | | | #[n] |
| General availability | | | #[n] |

**Stop if:** [as in the risk review]

## Enablement
| Area | Owner role | Needed before the limited release |

## Open go-to-market hypotheses
- [question for the build]
```

## Lessons Learned

### Do
- Take the positioning from the press release, so the two stay the same.
- Link to the first adopters, the viability check, and the success criteria instead of copying them.
- Tie each launch stage to a success criterion the follow-ups already check.
- Ask once, and accept "skip": the brief is complete without this plan.

### Don't
- Offer it after a pivot or park.
- Set new targets, a second adoption owner, or a second stop rule.
- Forecast revenue or market size.
- Write pricing as a decision; it is a hypothesis with an owner.
- Leave "doing nothing" out of the alternatives.

### Common Failures
- **The positioning is a slogan.** It must name who, the problem, and the alternative; if a word could fit any product, replace it with the actual benefit.
- **The launch stages have dates and no conditions.** Each stage moves on when a criterion is met, not on a date.
- **The plan repeats the risk review.** Link to it; this file holds only the five parts above.

### When to Ask the User
- Whether to draft the plan at all.
- Which channel really reaches the first adopters.
- Whether there is any evidence customers would pay, and who owns pricing.
