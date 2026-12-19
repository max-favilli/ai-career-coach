---
name: install-add-ons
description: "Put the optional hunt scripts into the user's career workspace: find them in the installed plugin or in a copy of the repository the user downloaded themselves, copy the four script items into the workspace, and check what the scripts need. Never downloads or installs anything itself. Use when: user says 'install add-ons', 'install the hunt scripts', 'add the scripts', 'the hunt says the scripts are missing', or another skill reports that the scripts are not in this copy of the plugin."
---

# Install add-ons — Put the Hunt Scripts in Place

The plugin's skills are instructions: they need nothing installed. One part of the plugin is different. The automated job hunt (`/hunt`, `/brief`) and reading a posting straight from a link (`/jd`, `/screen`) run a small set of scripts on the user's own machine. A copy of the plugin installed from its GitHub repository carries those scripts. A copy installed from Anthropic's plugin directory does not: the directory accepts instructions and images only, so there the scripts are an optional add-on.

This skill puts the scripts into the workspace. It copies files that are already on the user's machine. **It never downloads anything and never installs a package without the user's agreement.**

## The four items

`job_hunter.py`, `linkedin_jd_scraper.py`, the `sources/` folder and `hunt-config.example.json`. They belong in a `scraper/` folder inside the career workspace (the folder where `/setup` created the encyclopedia).

## Step 1: Are they already there?

If `scraper/job_hunter.py` and `scraper/sources/` exist in the workspace, say so and go to Step 4. If the user asked to update them, continue with Step 2 and treat the copy as a replacement of exactly those four items.

## Step 2: Find a source on this machine

Look in this order and stop at the first that has `scraper/job_hunter.py` and `scraper/sources/`:

1. **The installed plugin.** Three levels above this skill's directory (`../../../scraper/`), or with an available file-search tool, such as Glob or `rg --files`, for `job_hunter.py` inside the installed plugin. A copy installed from GitHub has it.
2. **A folder the user names.** A copy of the plugin's repository that the user downloaded and unpacked themselves, or checked out with their own version-control tool.

If neither exists, say this and stop:

"The scripts are not on this machine yet. They live in the plugin's GitHub repository: https://github.com/max-favilli/ai-career-coach. On that page choose Code, then Download ZIP, and unpack it anywhere. Then tell me where the folder is and I copy the scripts into your workspace. The page https://github.com/max-favilli/ai-career-coach/blob/main/scraper/README.md has the same steps if you prefer to copy them by hand. Everything except the automated hunt works without them."

Do not fetch the repository yourself, by any tool, even if the user asks: tell them it is one download they do with their browser, and wait.

## Step 3: Copy, and only copy

1. Check that the source really is this plugin's repository or installed copy: it holds `scraper/job_hunter.py`, `scraper/linkedin_jd_scraper.py`, `scraper/sources/` and `scraper/hunt-config.example.json`. If something is missing, say what and stop.
2. Tell the user in one line what you are about to copy and where, then copy the four items into the workspace's `scraper/` folder (create the folder if needed).
3. Copy nothing else. Never touch `scraper/hunt-config.json`, `scraper/hunt/`, `scraper/digest/`, `scraper/screening-log.md` or `scraper/out/`: those are the user's settings and results, and an update must leave them as they are.
4. If the workspace is a git repository, the personal files of the hunt must be ignored there (`/setup` and `/hunt` take care of that); the four script items are not personal and need no entry.
5. Say what you copied, and from where.

## Step 4: What the scripts need

1. Python 3.9 or newer. Check with the version flag of the Python the user will run the scripts with; if it is missing or older, say so and point to python.org. Do not install Python.
2. Two common Python packages: `requests` and `beautifulsoup4`. Check whether they can be imported. If one is missing, name it, tell the user that the add-on page of the repository shows how to add it, and offer to add it for them with their package installer; do it only on a clear yes.
3. For the screening step of the hunt: the Claude command-line program on the same machine. Without it the hunt still runs and lists what passed the filters, unscreened.
4. Prove it: the script's dry run (its `--dry-run` flag) needs no network and no model. Before `/hunt` has written a configuration it reports that none exists yet, which is the expected result here.

## Step 5: Hand over

Say in two lines what is in place and what comes next: "Run `/hunt` to set up your searches" for a new user, or "nothing else to do" after an update.

## What this skill never does

- It never downloads the scripts or anything else.
- It never installs a package or a program without the user's clear yes.
- It never copies anything but the four script items, and never overwrites the user's settings or results.
- It never runs a hunt, and never turns the LinkedIn source on.
