# AI-DLC Discovery Configuration

## Data Sources

```yaml
# How the customer data comes in: production | signal-briefs | synthetic
data_input: "production"

# Where it is: a folder relative to the working folder<!--only:quick-->, or an AWS Quick Space name<!--/only-->.
# Recommended folder: "discovery/data/", which Handoff keeps out of git.
data_location: "discovery/data/"
```

## Output Settings

```yaml
# Where to save generated artifacts (default: discovery/[project]/ in the working folder)
output_folder: "discovery/"

# Document format for generated reports
doc_format: "markdown"  # markdown | docx
```

## Run Settings

```yaml
# Project folder name under output_folder (empty: ask)
project: ""

# The human language the team works in, such as "English" or "Japanese"; not a programming language,
# and not the language of the feedback (empty: the language the team writes in)
project_language: ""

# true: run all phases without checkpoints or questions (automated tests only)
unattended: false

# The optional go-to-market plan, after a commit decision: ask | always | never
#   ask:    offer it in one question (unattended runs skip it)
#   always: draft it without asking
#   never:  do not offer it; it still runs when someone asks for it
gtm: "ask"
```

## Analysis Settings

```yaml
# Default time window for feedback analysis (days)
default_days: 30

# Maximum feedback items to include in LLM context
max_context_items: 50

# Default number of end-user personas, the satisfied customer included (a buyer persona comes on top)
default_persona_count: 3

# Default categories (comma-separated, or "auto" for AI detection)
categories: "auto"
```

## Survey Settings

```yaml
# Default survey theme
survey_theme:
  primary_color: "#3B82F6"
  background_color: "#FFFFFF"
  text_color: "#1F2937"
  border_radius: "8px"

# Default rating type: stars | nps | emoji | scale
default_rating_type: "stars"
```
