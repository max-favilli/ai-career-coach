---
name: dimensions
description: "Define or refine the scoring dimensions used to evaluate job descriptions against your profile. Use when: user says 'dimensions', 'scoring criteria', 'change how jobs are scored'."
---

# Dimensions — Define Scoring Criteria

Define or refine the scoring dimensions used by `/jd` to evaluate job descriptions against your profile.

## Workspace and invocation

Career files live in the user's career workspace: resolve their paths relative to it, never to the installed plugin directory. The commands this skill names in their short form (`/jd`, `/cv`, `/setup` and the others) are this plugin's skills: they can be invoked as `/ai-career-coach:skill-name` in Claude Code and `$ai-career-coach:skill-name` in Codex; natural-language requests also work.

Every question in this skill is asked one at a time, waiting for the answer: in Claude Code use the AskUserQuestion tool; in Codex use its interactive user-input tool only when available in the current mode, following its option limits; otherwise ask directly in chat. A free-text answer must always be possible.

## Instructions

### Step 1: Check current state

Check if `dimensions.md` exists in the workspace root.

**If it exists:** Read it, display the current dimensions in a concise summary, then ask:
"Your current dimensions are shown above. What would you like to do?"
- Options: "Refine these" / "Add a new dimension" / "Start over" / "They're fine, done"

If the user already said what to change, do that without asking. When refining, work from the saved dimensions and weights, not from the defaults: keep every custom dimension and weight the user does not ask to replace. If they are fine as they are, stop without rewriting the file.

**If it doesn't exist:** Check if `encyclopedia/career-encyclopedia.md` has content. If the encyclopedia is missing or empty, tell the user to run `/setup` first and stop. Otherwise read it, especially the Career Aspirations section: Step 2b needs it.

### Step 2: Present the default dimensions

Always start from these five defaults. They are the starting set: do not rename, merge or drop any of them unless the user asks.

1. **Hard Skills Match** — Technologies, tools, platforms, technical competencies. How well do the JD's technical requirements overlap with proven skills in the encyclopedia?
   - Scores high: significant overlap with hands-on skills
   - Scores low: JD requires deep expertise in technologies the user hasn't used

2. **Domain Match** — Industry, business model, domain expertise. How familiar is the user with this sector?
   - Scores high: direct experience in the industry or closely adjacent ones
   - Scores low: completely unfamiliar industry with domain-specific requirements

3. **Leadership Match** — Scope, team size, seniority level, organizational complexity. Does the role match their leadership experience?
   - Scores high: role scope aligns with proven leadership track record
   - Scores low: significant gap in team size, budget, or organizational complexity (either too big or too small)

4. **Culture & Values Match** — Company culture signals from JD language vs. what energizes the user (from encyclopedia Career Aspirations).
   - Scores high: JD signals align with what the user thrives in
   - Scores low: red flags like bureaucracy, micromanagement, values misalignment, or culture the user explicitly wants to avoid

5. **Career Trajectory Fit** — Does this role move the user toward their stated career goals? Does it advance their narrative or is it lateral/backwards?
   - Scores high: clear step toward career aspirations, develops target capabilities
   - Scores low: lateral move, dead-end, or pulls away from goals

**Scoring anchors** — these calibration rules are saved in the "Scoring anchors" block of `dimensions.md` (Step 3):

> **How to score:** Default to 5 (neutral) when information is ambiguous or missing. Only score higher with clear evidence from the JD and encyclopedia. A company that doesn't disclose salary is a 5 on compensation, not a 9. A JD that doesn't mention team size is a 5 on leadership match, not an assumption.
>
> - **9-10:** Exceptional match — direct, proven, deep experience
> - **7-8:** Strong match — significant overlap, minor gaps
> - **5-6:** Neutral or partial — some match, some unknowns
> - **3-4:** Weak — meaningful gaps or misalignment
> - **1-2:** Hard blocker — fundamental mismatch or missing requirement

Present all five to the user.

### Step 2b: Propose additions from the user's own profile

The defaults fit most people. The encyclopedia may show that something else matters to this user. Look for it, and propose it; the user decides.

1. Read what the encyclopedia records, mainly under Career Aspirations: a salary minimum, location or attendance limits, a company size or stage preference, what energizes and what drains, anything stated as a deal-breaker.
2. Derive **zero to three** candidate dimensions, each from a recorded line. Examples of the shape, not a list to copy: a recorded salary minimum suggests "Compensation Fit"; a recorded location limit suggests "Location & Attendance Fit"; a recorded preference for small companies suggests "Company Stage Fit".
3. Propose them ONE at a time (in Claude Code use the AskUserQuestion tool; in Codex use its interactive user-input tool only when available in the current mode, following its option limits; otherwise ask directly in chat). Quote the line of the encyclopedia the proposal comes from, say what the dimension would measure and what scores high and low. Options: "Add it" / "Add it with changes" / "No".
4. **Never invent facts about the user.** A proposal needs a recorded basis. If the encyclopedia records nothing beyond what the five defaults already cover, propose nothing and say so. Do not guess preferences from the user's job titles or industry.

Then ask: "Anything else to change?"
- Options: "No, save them" / "I want to adjust weights" / "I want to add a dimension of my own" / "I want to remove one"

If the user wants to add a dimension of their own, ask for:
- Name
- What it measures
- What scores high vs. low

### Step 2c: Weights

**The default is equal weight: every dimension has weight 1.** Do not ask about weights unless the user chose "adjust weights" or said that one thing matters more than the rest.

For weight adjustment, ask about each dimension ONE at a time: "How much should {dimension} count?"
- Options: "Normal (1)" / "Double (2)" / "Triple (3)" / "Half (0.5)"

Explain once what the weights do: `/jd` shows one overall score, the weighted mean of the dimension scores (sum of score × weight, divided by the sum of the weights, one decimal). With equal weights that is the plain average.

### Step 3: Save dimensions

Save to `dimensions.md` in workspace root:

```markdown
# Scoring Dimensions

> Used by /jd to evaluate job descriptions against your profile.
> Customize with /dimensions at any time.
> Last updated: {date}

## Weights

| # | Dimension | Weight |
|---|---|---|
| 1 | {Dimension Name} | 1 |
| 2 | {Dimension Name} | 1 |

Overall score = sum of (score × weight) / sum of weights, rounded to one decimal. Equal weights give the plain average.

## Scoring anchors

Default to 5 (neutral) when information is ambiguous or missing. Only score higher with clear evidence from the JD and the encyclopedia. A company that doesn't disclose salary is a 5 on compensation, not a 9. A JD that doesn't mention team size is a 5 on leadership match, not an assumption.

- **9-10:** Exceptional match: direct, proven, deep experience
- **7-8:** Strong match: significant overlap, minor gaps
- **5-6:** Neutral or partial: some match, some unknowns
- **3-4:** Weak: meaningful gaps or misalignment
- **1-2:** Hard blocker: fundamental mismatch or missing requirement

## Dimensions

### 1. {Dimension Name}
- **Description:** {what it measures}
- **Scores high when:** {criteria}
- **Scores low when:** {criteria}

(repeat for each dimension; one row per dimension in the Weights table, weight 1 unless the user chose otherwise)
```

When refining an existing file that still has a `**Weight:** High / Medium / Low` line per dimension, move the weights into the Weights table as 3 / 2 / 1 and tell the user. Add the "Scoring anchors" block if the file lacks it.

### Step 4: Confirm

Show the final dimensions with their weights and confirm with the user. Tell them these will be used by `/jd` to score every job description they analyze, and that the overall score is the weighted mean.
