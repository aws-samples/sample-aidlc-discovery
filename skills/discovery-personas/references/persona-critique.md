# Persona critique

The end of Prototype. Each persona reacts to the first build in its own voice, so the team sees where the idea serves its customers and where it breaks. The findings drive the team's iteration, and Validate uses them as the main evidence for the valuable and usable risks.

## Inputs

- Every persona in `working-backwards/personas/`
- The version to critique, `prototype/v[N].html` (the one `index.html` copies), walked through screen by screen
- Which surface each persona walks, from `personaSurfaces` in the version's `PROTOTYPE` settings
- `working-backwards/prfaq.md` and `riskiest-assumption.md`
- The Signal Analysis Report, for the quotes behind each persona

## For each persona

Stay in the persona's role, use its communication style, and ground every reaction in its pain points and quotes. Start each answer with `**[Persona: Name]**`.

1. **Walk through.** Go through the flow on the real screens of your surface, as this person, in their usual context (device, time pressure, place), and record every step (see "Record the walkthroughs"). Say where you would hesitate, get stuck, or give up. A persona who does not do this task themselves walks it from their own role: a buyer asks whether it would be worth paying for, and what it would change for the people they buy it for; someone the users turn to for help asks what it would change in their own work.
2. **My pain.** Which of my pain points does this solve? Quote the feedback lines that match. Which does it leave unsolved?
3. **My workflow.** Where does it not fit how I work today? Be specific about steps that would not work for me.
4. **Switching.** What would make me drop my current workaround for this? What would stop me?
5. **The riskiest assumption.** From where I stand, is it true? Why?
6. **Day one.** On a scale of 1 to 10, how likely am I to use this on day one, and why?

The satisfied persona answers one more question: what does this change that already works for me, and what would I lose?

## Record the walkthroughs

The team watches each persona's walk in the prototype's **Personas** view, so record it the way the persona did it, click by click, on the screens as they are built:

1. Read the screen templates of the persona's surface in the version file (`data-surface` is the surface `personaSurfaces` gives the persona). A click is an element with a `data-target`; record its `data-target`. It leads where its `data-go` points. `data-set`, `data-toggle`, `data-inc`, and `data-dec` change what the screen shows, and the persona stays on the screen. An element with none of these does nothing: the persona stays on the screen and reacts to that. Never move a persona to a screen the prototype cannot reach from where they are.
2. Start where this persona's path starts. A persona whose flow is an edge case may start at the screen where it branches off.
3. One step per screen, plus a step for each moment that matters on it: what they look at, what they think, where they hesitate. End where they finish, stop, or give up.
4. Give each step a mood: `ok`, `hesitate`, `stuck`, or `gave-up`. Link a step to the finding it shows with the finding's number in the table.

Decide each step the way the persona would, from what the screen shows:

- **Never decide by the ids.** A `data-target` id (for example `continue`) is not on the screen. Decide only by the text, labels, headings, and layout the screen shows; the id only records the choice.
- **Read an icon's `aria-label` as its meaning.** An icon with no text carries an `aria-label` that says what it means to the user. Real users do not always understand an icon, so the persona may hesitate at one that is unclear.
- **Use only what is visible now.** An element with `data-show` is hidden unless the state matches. Follow how the earlier steps changed the state, and use only the elements visible in that state.
- **Read your own surface.** The same screen can be laid out and shown differently in each surface, and its content and elements may differ: What differs in `prototype/notes.md` lists how. When personas on different surfaces find different problems on the same screen, say in the findings whether a surface's difference explains it, and whether it is a different sample or a feature only one surface has.

Write the steps into the version file's `persona-walkthroughs` block, the only change to that file, in the format its comment shows: `id` is the persona's file name without `.md`, `target` is the `data-target` of the element clicked, `look` is text the persona reads or looks for, copied as the screen shows it: one piece of text, never two pieces joined or put in your own words (`lookTarget` is the `data-target` of an element they look at), `say` is what the persona thinks, in the project language and in their voice, at most two sentences. Leave `target` out when the persona only looks, or stops. Do not write the surface in the steps; `personaSurfaces` holds it. When `index.html` is a copy of that version, write the same block into it so the copy stays exact. Before saving, check every step against rule 1 in the persona's surface: an element with that `data-target` is on that screen and visible in the current state, and the next step is on the screen it leads to. The Personas view (`#/replay`) also flags a step that does not fit with a **Replay check** line; when one shows, fix the step.

## Rules

1. **Stay grounded.** A reaction with no link to the persona's evidence is labeled Assumed.
2. **Be direct.** Personas say what does not work. A critique with no problems is not useful.
3. **Personas are not customers.** They are synthetic. Say so in the summary: the real-user test happens in the follow-up.

## Output

The walkthroughs in `prototype/v[N].html` (and `index.html` when it copies that version), and `discovery/[project]/prototype/persona-critique.md`:

```markdown
# Persona critique: [use case]

## [Persona name]
- Surface: [label]
- Walk-through: where they got stuck, by screen ([replay](v[N].html#/replay/[id]/1))
- Pain solved: [...] ([customer quote, written as the project language rule says]) | Pain not solved: [...]
- Workflow fit: [...]
- Switching: what would make them switch, what would stop them
- Riskiest assumption: holds / does not hold / unclear, because [...]
- Day-one adoption: [1-10], because [...]

(one section per persona)

## What the critique shows
| Finding | Personas | Surface | See it | Points to risk | Fix in the iteration? |
| Gets stuck at [screen] | [names] | [label] | [[name], step [n]](v[N].html#/replay/[id]/[n]) | Usable | yes / no, because [...] |
| Does not solve [pain] | [names] | [label] | [[name], step [n]](v[N].html#/replay/[id]/[n]) | Valuable | yes / no, because [...] |

Synthetic personas, not customers: test these findings with real users in the follow-up.
```
