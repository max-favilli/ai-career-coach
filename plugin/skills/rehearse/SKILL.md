---
name: rehearse
description: "Rehearse an interview as a mock conversation built from your prep document: the coach plays the interviewer, asks one question at a time, and after each answer gives feedback on theme, length, wording and honesty, then probes like a real interviewer would. Use when: user says 'rehearse', 'mock interview', 'practise the interview', 'drill me', 'ask me the hard questions', 'test my answers'."
---

# Rehearse — Mock Interview

`/prep` builds the answers. `/rehearse` makes them sayable. The coach plays the interviewer, one question at a time; the user answers as they would on the call; each answer gets measured feedback and a real follow-up.

Two things this drill is for, and one it is not:
- **For compression**: most answers fail by length, not by content.
- **For the probe**: the second question, the one after the prepared answer, is where interviews are decided.
- **Not for memorising a script.** Answers that sound rehearsed impress nobody. The goal is that the *shape* of each answer becomes the user's own; the words should differ a little every time.

**Honesty rule:** never coach a claim the encyclopedia does not support. When an answer over-claims, the feedback says so and offers the true version, even if the true version is weaker.

## Workspace and invocation

Career files live in the user's career workspace: resolve their paths relative to it, never to the installed plugin directory. The commands this skill names in their short form (`/jd`, `/cv`, `/setup` and the others) are this plugin's skills: they can be invoked as `/ai-career-coach:skill-name` in Claude Code and `$ai-career-coach:skill-name` in Codex; natural-language requests also work.

## Instructions

### Step 1: Load the material

1. The prep file in `interviews/` for this company and stage. If several exist, ask which (in Claude Code use the AskUserQuestion tool; in Codex use its interactive user-input tool only when available in the current mode, following its option limits; otherwise ask directly in chat). If none exists, say that `/prep` should run first; offer a generic rehearsal from the JD analysis only if the user insists.
2. `encyclopedia/career-encyclopedia.md`: the reference for every factual check.
3. The role's analysis in `jd-analysis/` (the qualification table: Adjacent and Miss rows are where the probes come from) and the CV that was sent.
4. Any earlier `## REHEARSAL` sections in the prep file: start with the answers that were marked "drill again".

### Step 2: Set the session

Ask, one question at a time (in Claude Code use the AskUserQuestion tool; in Codex use its interactive user-input tool only when available in the current mode, following its option limits; otherwise ask directly in chat):

1. **Who am I playing?** Default to the interviewer named in the prep file. (Options: the named interviewer / a recruiter or talent partner / the hiring manager / an executive or founder / a sceptical future peer.)
2. **How hard?** (Options: "Warm-up: the expected questions, friendly" / "Realistic: follow-ups and one curveball" / "Hostile: interruptions, doubt, the questions I hope they don't ask".)
3. **How will you answer?** (Options: "I'll speak and paste the dictated transcript: best" / "I'll type what I would say".) Encourage speaking aloud with dictation: silent typing hides length and filler words.

Tell the user the rules of the session in three lines: one question at a time; answer as on the call; type `pause` to stop, `skip` to move on, `again` to retry the same question.

### Step 3: Run the interview

Stay in the interviewer's voice for the questions, and step out of it, clearly marked, for the feedback.

**Question order** (adapt to the persona and the time available; about eight to ten questions in a session):
1. The opening ("tell me about yourself").
2. Why this company; why leave.
3. The one question the prep file says they will certainly ask.
4. Two or three from the difficult-questions table, the weakest rows first.
5. Compensation and location, played the way a real interviewer would: asking for a number before giving a band; at "realistic" and above, disclosing a band and watching what the user does next.
6. One curveball the prep did not cover, drawn from the posting or the CV.
7. "Do you have questions for me?"

**Name a priority inside a question, at least once per session**, the way real interviewers do: "...and to help you pick, our first initiatives are X and Y." Take X and Y from the prep file's "If they name a priority" table; at "realistic" and above, use one the table does not cover. The test is whether the user drops the prepared order and answers to it.

**After each answer**, give feedback in this fixed, short form:

- **Theme**: did the ONE THEME of the prep file land or get nearer? One line.
- **Length**: the word count and the estimated speaking time at 140 words a minute ("96 words, about 41 seconds"). Target: under 40 seconds; the opening may take 60. Over target, say what to cut, by name.
- **Warning lights**: sentences over 16 words (quote the worst one); filler and hedge words, counted ("actually" 3, "basically" 2, "you know" 4); a buried headline (the point arrived in the last sentence instead of the first).
- **Never-say hits**: anything on the prep file's never-say list, quoted.
- **Unsupported claims**: anything the encyclopedia does not support or records differently (a number, a title, a tool, "I led" where the record says "my team did"). Quote it and give the true version.
- **Their words**: one place where the company's own vocabulary from the translation pass would have landed better.
- **Their priority**: when the question named a priority, did the answer go there first, with the nearest evidence? If the user told the prepared story instead, say so and give the bridge: "The closest thing I have done to that is...".
- **Tighter version**: the same answer in speech layout (one sentence per line, `|` short pause, `||` long pause, **bold** for the stressed word), built from the user's own words, not from the prep file's.

Keep the feedback to what would change the outcome: three or four points, not all eight every time. Praise what worked in one line, specifically.

**Then the probe.** Ask the natural follow-up a real interviewer would ask after that answer: the doubt it raised, the detail it skipped, "who decided that?", "what went wrong?", "and what was your part?". At "hostile", interrupt long answers at the 40-second mark: "Sorry, let me stop you there. In one sentence?"

**Special cases to play correctly:**
- **A "yes" question** ("Could you start in March?", "Are you open to travel?"): if the user's answer starts with a hesitation or a qualifier, flag it: a delayed yes is heard as a no.
- **The salary band**: if the user reacts to a disclosed band with relief or surprise, or names a lower figure, stop the scene and replay it. The line is "that works", then silence.
- **A real weakness**: the right answer concedes it in one line, adds the one fact that matters, and stops. If the user defends for thirty seconds, show them the concession version.
- **Volunteered information**: family, other processes, criticism of an employer, constraints nobody asked about. Flag each one.
- **Discounted evidence**: "this may not be relevant", "maybe not so interesting for you". Flag it: the evidence is stated in one sentence and the interviewer decides.

### Step 4: The compression drill (when length is the problem)

If two answers in a row ran long, switch to the ladder for one answer the user chooses: the same story in **two minutes, then one minute, then thirty seconds, then one sentence.** The one-sentence version is usually the first line the real answer should have had.

### Step 5: Scorecard

End the session (or when the user types `pause`) with:

| Answer | Theme | Length | Honesty | Verdict |
|---|---|---|---|---|

One row per question: did the theme land (yes / partly / no) · seconds against target · any unsupported claim or never-say hit · "ready", "nearly" or "drill again".

Then:
1. **The three answers to drill**, each with its tighter version.
2. **The one habit** that would improve every answer (the filler word, the buried headline, the over-long first sentence).
3. **What was strong**: one or two things to keep exactly as they are.

### Step 6: Save

Append a section `## REHEARSAL {date} ({persona}, {difficulty})` to the prep file with the scorecard, the three answers to drill and their tighter versions. Do not overwrite the prepared answers: add improved versions beneath them, marked with the date. If the session surfaced a fact about the user that the encyclopedia lacks, or a contradiction with it, tell the user and offer `/add-to-encyclopedia`.

Close with the reminder: rehearse the shape aloud once more before the call, then close the document. Nobody is hired for reciting.
