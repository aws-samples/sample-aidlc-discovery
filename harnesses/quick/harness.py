"""AWS Quick Desktop: a plugin folder that holds the skill, imported from a zip or a folder."""

NAME = "AWS Quick"
FORMAT = "quick-plugin"
ARCHIVE = "zip"

# How the entry skill tells the assistant to load a module.
ROUTING = "Each job lives in its own module, a companion file of this skill. Before you start any phase or job, load its module by calling `file_read` on its path, for example `file_read(\"modules/discovery-signals.md\")`, and follow it from the top. Never do a phase's work without its module loaded. Load a module's `references/` files the same way, only when the module says so. These files ship with the skill; they are not in the user's folders, so do not search the user's folders for them. If a relative path such as `modules/discovery-signals.md` does not resolve, put the skill's full installed folder path in front of it. When the user asks for one job on its own, load just that module."

# The skills are written in this harness's words: no tool is renamed, and every slot keeps the wording in skills/.
TOOLS: dict[str, str] = {}
REPEATS = ""
REWRITES = None
