# The hunt add-on

These scripts power the automated job hunt of AI Career Coach: `/hunt`, `/brief`, and reading a posting straight from a link in `/jd` and `/screen`. They are optional. Every other command works without them.

- If you installed the plugin from this GitHub repository (Claude Code marketplace or Codex), the scripts came with it, and `/hunt` copies them into your career workspace by itself. You do not need this page.
- If you installed the plugin from Anthropic's plugin directory, you received the skills only. Add the scripts by hand as described here.

## What you need

- Python 3.9 or newer.
- Two common Python packages: `requests` and `beautifulsoup4`.
- For the screening step of the hunt: the Claude Code command-line program on the same machine. Without it the hunt still runs and lists what passed your filters, unscreened.

## Add the scripts to your workspace

1. Get a copy of this repository: on its GitHub page choose **Code**, then **Download ZIP**, and unpack it. A `git clone` works as well.
2. Copy these items from the repository's `scraper/` folder into a `scraper/` folder inside your career workspace (the folder where `/setup` created your encyclopedia):
   - `job_hunter.py`
   - `linkedin_jd_scraper.py`
   - the `sources/` folder
   - `hunt-config.example.json`
3. Install the two packages for the Python you will run the scripts with:
   ```
   python -m pip install requests beautifulsoup4
   ```
4. In your career workspace, ask for `/hunt`. It finds the scripts, interviews you for your search settings and writes the configuration.

Shortcut for steps 2 and 3: after step 1, ask for `/install-add-ons` in your career workspace and tell it where you unpacked the repository. It copies the four items into place, checks Python and the two packages, and never downloads anything itself.

To update later, repeat steps 1 and 2. Your settings (`scraper/hunt-config.json`) and everything the hunt has saved (`scraper/hunt/`, `scraper/digest/`) are separate files and stay as they are.

## What the scripts do, and do not do

- They read public job lists: company career sites through the public job-board interfaces of six applicant-tracking systems, and, only if you switch it on, LinkedIn's public pages, read logged out. Automated access is against LinkedIn's User Agreement even for public pages; `/hunt` says so before you decide.
- They use no login, no cookie and no key of any kind.
- They write only inside your workspace's `scraper/` folder and to the queue file of your pipeline.
- They never apply and never contact anyone.

The full reference, with every setting and flag, is in [COMMANDS.md](../COMMANDS.md). What leaves your machine is described in [PRIVACY.md](../PRIVACY.md).
