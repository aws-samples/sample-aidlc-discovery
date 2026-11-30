---
name: discovery-competitors
display_name: "AI-DLC Discovery: Competitors"
icon: "🔭"
description: "Competitor research for AI-DLC Discovery: the team names up to three competitors and says what it believes about them, then the skill gathers public evidence on who each serves, how it is positioned, its pricing, and what its customers praise and complain about, compared with the team's own product. Each belief gets a verdict with sources. Use when the team wants to check its view of competitors or alternatives before or alongside the Signals phase."
trigger: "competitors competitor-research alternatives"
patterns:
  - pattern: '(?i)\b(?:competitor|competitive)\b.{0,20}?\b(?:research|analysis|landscape|review)\b'
    confidence: 0.85
  - pattern: '(?i)\bwho (?:are|is) our competitors?\b'
    confidence: 0.85
inputs:
  - name: project
    description: "Project folder name under discovery/. Ask if it is missing."
    type: string
    required: true
tools: [web_search, file_read, file_write]
version: "3.0.0"
license: MIT-0
---

# AI-DLC Discovery: Competitors

## Overview

The team usually knows its competitors already. This skill puts that knowledge on record, then gathers public evidence to support or challenge it. The result is a short, consistent comparison of the team's product with up to three competitors, from the customer's point of view, that the Signals phase can read.

## Workflow

### Step 1: The team's view
- **Mode**: `agentic`
- **Input**: The team
- **Output**: The product, up to three competitors, and the team's expectations, as given
- **Validate**: The product is described and at least one competitor is named
- **On failure**: If the team names no competitor, offer the search in Step 2

Ask one round with three questions, in this format:

```markdown
**Q1** - **Your product**: In a sentence or two, what is your product and who is it for?

---

**Q2** - **Competitors**: Which competitors or alternatives do customers compare you with? Name up to three. Spreadsheets or doing nothing count. Shall I also run a short search for others you may have missed?

**Recommendation:** Yes to the search.

---

**Q3** - **What you believe**: What do you expect the research to show? For example: "We are seen as the cheaper option and they are the premium one. Our pricing matches that, so we serve smaller customers." Skip if nothing comes to mind.

**Recommendation:** List what you believe, even if unsure. Each belief gets a verdict.
```

Write each expectation in the team's words; do not improve it or ask follow-ups. If the team skips Q3, accept it and do not ask again.

### Step 2: Suggest competitors (optional)
- **Mode**: `agentic`
- **Tool**: `web_search`
- **Input**: The product description and the named competitors
- **Output**: Up to three suggestions, one line each on why it is relevant
- **Validate**: The team confirms the final list, which never exceeds three
- **On failure**: If the search finds nothing credible, say so and keep the team's list

Run only if the team accepted the search. Keep it short: a few searches, not a survey of the market. If the team already named three, a suggestion can only replace one of them, and the team chooses.

### Step 3: Gather the evidence
- **Mode**: `agentic`
- **Tool**: `web_search`
- **Input**: The product and the confirmed competitors
- **Output**: A filled comparison table and a source list
- **Validate**: Every cell has a source or says "Not found"
- **On failure**: Write "Not found" rather than guess

Gather five dimensions for the team's product and each competitor, and nothing else:

| Dimension | Where to look |
|-----------|---------------|
| Who it serves | Its own website, case studies |
| Positioning | Its home page and product pages: the claim it leads with |
| Pricing | Its public pricing page; say when pricing is "contact sales" |
| What customers praise | Review sites, app stores, forums |
| What customers complain about | Review sites, app stores, forums |

Search with the team's expectations in mind: look for evidence that would confirm or contradict each one. Prefer recent sources and say when a source is more than two years old. Summarize what reviewers say; quote at most one short line per cell, with no reviewer names.

### Step 4: Verdicts and the report
- **Mode**: `agentic`
- **Tool**: `file_write`
- **Input**: The expectations from Step 1 and the evidence from Step 3
- **Output**: `discovery/{{project}}/signals/competitor-research-YYYY-MM-DD.md`
- **Validate**: Every expectation has a verdict; every claim has a source
- **On failure**: If the evidence is thin, give the verdict "No evidence" and say what was searched

Give each expectation one verdict: **Supported**, **Challenged**, or **No evidence**, with one line of reasoning and its sources. Then write two to four points on what this means for Discovery, each labelled **Known** (backed by a source), **Assumed**, or **Needs evidence**. Write them as customer problems and outcomes: what customers use today, what it costs them, and where it fails them. Save the file, then summarize it in the chat in at most five lines, leading with any challenged expectation.

### Step 5: Feedback
- **Mode**: `agentic`
- **Tool**: `file_write`
- **Input**: The team
- **Output**: The team's answer in the report's Feedback section
- **Validate**: The answer is recorded as given
- **On failure**: If the team does not answer, write "No answer."

Ask one question: "Did this change your view of your competitors, and was anything missing?" Record the answer as given.

## Output

`discovery/{{project}}/signals/competitor-research-YYYY-MM-DD.md`:

```markdown
# Competitor research: [product], [date]

## Our expectations
- **E1.** [the team's words]
  Verdict: Supported | Challenged | No evidence. [one line] ([source])

## Comparison
| | [Our product] | [Competitor 1] | [Competitor 2] | [Competitor 3] |
|---|---|---|---|---|
| Who it serves | | | | |
| Positioning | | | | |
| Pricing | | | | |
| What customers praise | | | | |
| What customers complain about | | | | |

## What this means for Discovery
- [point] (Known | Assumed | Needs evidence)

## Sources
1. [title](url), accessed [date]

## Feedback
[the team's answer]
```

## Lessons Learned

### Do
- Record the team's expectations before any search, in its own words.
- Cite every cell, or write "Not found".
- Stop at three competitors and five dimensions.

### Don't
- Gather company size, funding, revenue, hiring, or market share. They rarely change what to build.
- Invent pricing or sentiment when a search comes up empty.
- Soften a verdict that challenges the team.

### Common Failures
- **Marketing copy as evidence.** A competitor's own site shows positioning and pricing, not what customers think. Use reviews and forums for praise and complaints.
- **Too few reviews.** Say how many sources a sentiment cell rests on; one review is an anecdote.

### When to Ask the User
- Which competitors to keep when a suggestion would exceed three.
- Whether a competitor that serves a different segment belongs in the comparison.
