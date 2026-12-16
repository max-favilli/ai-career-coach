---
name: prep
description: "Prepare for an interview or screening call: generate a preparation document with what this interviewer checks, ONE THEME, a spoken opening, the hard questions with answers written for speaking, compensation and location protocols, questions to ask and a never-say list; and afterwards record what happened on the call. Use when: user says 'prep', 'prepare me for the interview', 'I have a call with X', 'interview prep', 'X invited me', or pastes a transcript or notes after a call ('here is how it went')."
---

# Prep — Interview Preparation

A correct answer is two-thirds of the job. The other third is whether it can be **said**: short, in the company's own words, and memorable enough to be repeated by the interviewer to someone else. This skill produces a preparation document built for speaking, and after the call turns the transcript or notes into a record the next round can build on.

**Honesty rule:** every claim in the document must be supported by the encyclopedia. Gaps are prepared as honest answers, never papered over. Never coach a claim the encyclopedia does not support.

## Workspace and invocation

Career files live in the user's career workspace: resolve their paths relative to it, never to the installed plugin directory. The commands this skill names in their short form (`/jd`, `/cv`, `/setup` and the others) are this plugin's skills: they can be invoked as `/ai-career-coach:skill-name` in Claude Code and `$ai-career-coach:skill-name` in Codex; natural-language requests also work.

## The speaking method (apply it to every answer you write)

1. **ONE THEME.** Before writing anything, decide the single sentence the interviewer should repeat to a colleague afterwards. Every answer exists to remind them of it. A detail that does not serve it is cut, however true.
2. **Under about 40 seconds, or structured.** An interview is a conversation: the listener stays attentive because they may speak next. An answer much longer than 40 seconds silently becomes a speech, and attention drops. Keep answers short and stop; let them ask the follow-up. Only the opening may run to about a minute.
3. **Translation pass.** Stopping at "what I want to say" is half the work. Convert it into the company's world: collect the exact nouns and phrases of the posting, the site and the interviewer, and use those words instead of the candidate's own jargon. For a non-technical screener, prefer names they can tick off a list over concepts they would have to understand.
4. **Packaging.** For the answers that matter most, correct is not finished. Package the point with one of three devices:
   - **Contrast**: "not X, but Y"; "most teams measure output, we measured what reached the customer".
   - **Three-part list, longest item last**: the third item is the one that lands.
   - **Puzzle, then solution**: raise the question the listener is already asking, then answer it.
5. **Speech layout.** Write rehearsed answers the way they will be spoken, never as paragraphs:
   - one sentence per line;
   - a sentence over 16 words is a warning light: split it;
   - `|` marks a short pause, `||` a long pause;
   - **bold** marks the one stressed word of a line.
6. **Concede the true and obvious, then be boring.** When a weakness is real (a title gained recently, a missing degree, no experience of the industry), say it plainly in one line, add the one fact that matters, and stop. Denial or a long defence invites the probe; a calm concession ends it.
7. **Answer "yes" questions instantly.** A pause before "yes" is heard as reluctance. For hard questions, put the pause after a short acknowledgement, never before it.
8. **Prepare the shape, not a script.** Answers that sound memorised impress nobody. The document is for building and rehearsing the shape aloud; it is closed before the call.
9. **Their stated priorities outrank the prepared order.** Interviewers often say on the call what the posting left out: what the seat must fix first, sometimes as an aside inside a question ("we are mostly focused on X and Y, so pick your examples accordingly"). From that moment the next answer goes there: the nearest evidence, in their words, opened with a spoken bridge ("The closest thing I have done to that is..."). The nearest evidence beats the best story.
10. **Never discount your own evidence aloud.** "This is probably not interesting for you" tells the listener to stop listening. Say it in one sentence and let them decide.

## Instructions

### Step 1: Which mode?

- The user has a call coming → **Prepare** (Steps 2–6).
- The user pastes a transcript, a file path to one, or notes after a call → **Record the call** (Step 7).

### Step 2: Load context

1. `encyclopedia/career-encyclopedia.md`. If missing, tell the user to run `/setup` first.
2. The role's analysis in `jd-analysis/`. If several could match, ask which (in Claude Code use the AskUserQuestion tool; in Codex use its interactive user-input tool only when available in the current mode, following its option limits; otherwise ask directly in chat). If there is none, ask for the posting and run `/jd` first: prep without a qualification table is guesswork.
3. **What they have**: the Live row in `pipeline.md` (or `jd-log.md`): which CV file was sent, the form answers, any figure already stated. Read that exact CV: the interviewer will quote it, and nothing said on the call may contradict it.
4. Earlier files for the same company in `interviews/` (previous rounds, "CALL HELD" sections): facts learned, corrections owed.
5. If present: `interviews/speaking-playbook.md` and `cv-checklist.md`. Both are optional files of the user's own; no command creates them, so skip them without comment when they are absent. Also any standing rules in `CLAUDE.md`, or `AGENTS.md` in Codex (claims never to make).

### Step 3: Ask only what you cannot find

One question at a time (in Claude Code use the AskUserQuestion tool; in Codex use its interactive user-input tool only when available in the current mode, following its option limits; otherwise ask directly in chat), and only if the invitation or the records do not say:
- Who is the interviewer, and what is their role? (recruiter or talent partner / hiring manager / future peer / executive or founder)
- When, how long, which channel (video, phone, on site)? The date of the call goes into the file name (Step 5).
- Has anything changed since the application (another offer, a new constraint)?

### Step 4: Research, briefly

- **The interviewer**: role, tenure, background, anything they have published or said in public about the topic of the role.
- **The company since the posting**: news, funding, leadership changes, the product in their own words.
- Search with company and person names only. **Never put the user's name or details into a search or any outside service.**
- Cite the sources at the end of the document. Mark anything you could not verify.

### Step 5: Write the document

Save to `interviews/{company}-{stage}-prep-{YYYY-MM-DD}.md` (stage: `screen`, `hiring-manager`, `round2`, `final`…). **The date is the date of the call**, not the day the document is written, so that each round has one file and `/rehearse` finds the right one. If the call has no date yet, use today's date and rename the file once the date is fixed. Sections, in this order:

**Header.** With whom (name, role, contact if known) · the seat (title, posting link, what the posting leaves unstated) · the route (when and how the user applied, with which CV file, what was stated) · the analysis verdict in one line · the meeting link.

**0. What this call is.** What this kind of interviewer checks, concretely:
- a *recruiter* checks that the CV is real, that you want it, that you are available and affordable, and the local practicalities (presence, language);
- a *hiring manager* checks whether you can do this job and whether they want you in the room every week;
- a *peer* checks whether you will make their life easier or harder;
- an *executive or founder* checks judgement, and whether they would trust you with the thing they care most about.
Then the **ONE THEME** sentence, and the **translation pass**: a list of the company's own phrases to use, and any slogan not to quote back.
Then a block **"If they name a priority I have not prepared"**:
- the instruction: write down the two or three things they say the seat must fix first; from then on answer to those before anything prepared;
- the bridge sentence, written out: "The closest thing I have done to that is...";
- a short table `If they name... | Nearest evidence (say it) | Limit`, organised **by business function or problem, not by project**: the functions this company's site, news and posting suggest (for example product development, planning, finance, sales and customers, operations, people, cost). One or two spoken lines per row from the encyclopedia, each with its claim ceiling. Where the encyclopedia holds nothing close, write the honest row ("nothing close; the nearest is...") instead of leaving it out: a gap prepared is an answer, a gap discovered live is a silence.

**1. Opening, "tell me about yourself"** (45–60 seconds, speech layout). Three chapters, the longest and most relevant last, ending on why this posting. Then "(Stop. Let them ask.)".

**2. Why this company** (30 seconds). Three reasons, the last one the strongest and specific to them. True reasons only.

**3. Why leave / why now** (30 seconds). Concede the obvious, then be boring: what is finished, what comes next, why this seat is that. A never-list for this answer: no grievances, no workload, no criticism of an employer, no other processes.

**4. The one question they will certainly ask.** Every seat has one: the requirement the posting underlines, or the gap the CV shows. Name it, write the 40-second answer in speech layout, then a **deeper-material section**:
- what the question is really asking (often two or three questions in one);
- the frame that turns the constraint into a preference or a strength, if that is true;
- two to four **receipts** from the encyclopedia: 30 seconds each, each with names, dates and a result, and each with its claim ceiling ("say X, never Y");
- the concrete mechanics, for "how, exactly?";
- the likely follow-up probes with one-line answers;
- a second version of the 40-second answer, for the day the first one feels rehearsed.

**5. Difficult questions.** A table: `Question | Answer`. Build it from every Adjacent and Miss row of the qualification table and from every awkward fact of the CV (dates, titles, education, gaps, short tenures, language levels, notice period, team size, industry change). Speech layout inside the cells where the wording matters. Each answer concedes what is true and ends early.

**6. Compensation protocol.** Packages are structured differently by country and company, so a bare number means different things on each side of the table. Therefore:
- **structure first, number second**: ask how the package is built (fixed, variable, equity, car, pension) and what the band is;
- if pressed for a figure first, give the prepared sentence: the fixed figure from the user's own floor for this kind of seat, "with bonus and benefits on top", and "I am happy to hear your band";
- **once a band is disclosed, say "that works" and stop.** Never reveal that the band is above what you would have asked. From that moment the user's number for this company is the band's midpoint or higher;
- never fold bonus or equity into the base, never go below the floor, never name a figure from another process.
Write the exact sentences.

**7. Location and presence protocol.** Ask before answering: "What presence does the role need, week by week?" Then the prepared answer. Do not volunteer relocation, family circumstances or constraints nobody asked about; if asked directly, answer truthfully and briefly.

**8. Questions to ask** (five, about eight minutes). Ones that only someone who understood the posting would ask: the reporting line and counterpart, what exists today versus what is to be built, where the boundary of the scope sits, what the first 90 days must deliver, next steps and timeline. For a founder or executive add runway or strategy; never ask what the website answers.

**9. Never say.** One dense line: every claim the analysis marks as a Miss or as over-claiming, the user's standing rules, other processes and recruiters, criticism of employers, and anything confidential the user holds about third parties.

**10. What they have.** The CV file, its length, how its summary opens, what its plain-statement paragraph discloses, any cover note. "They may quote it; agree with it."

**11. Logistics.** Link, join three minutes early, camera at eye level, the CV open, water. "After the call: paste the transcript or your notes and I record it."

Finish by telling the user the ONE THEME, the three things to rehearse aloud, and that `/rehearse` runs a mock interview from this file.

### Step 6: Offer the drill

Offer `/rehearse`. Remind the user once: rehearsal is aloud; silent reading is not rehearsal.

### Step 7: Record the call

When the user provides a transcript or notes:

1. Save a transcript as `interviews/{company}-{stage}-transcript-{date}.txt` if it is not already in the workspace. Here too `{date}` is the date of the call.
2. Append to the prep file a section `## CALL HELD {date}` (the date of the call) with:
   - **Outcome** in two lines, and the next step with its date and the name and role of the next interviewer.
   - **What they said**: every new fact the posting did not contain (reporting line, team, scope, band, timeline, process).
   - **Priorities they named**: each thing the interviewer said the seat must fix or that they are "mostly focused on", quoted, and for each whether the user answered it with evidence, touched it in a sentence, or told the prepared story instead. A named priority that went unanswered is the first thing to repair in the next round.
   - **What the user said**: the claims and figures now on record with this company, each checked against the encyclopedia. Flag any statement the encyclopedia does not support or records differently: it must be corrected or kept consistent in the next round.
   - **Lessons**: what went against the prep or the user's standing rules, stated plainly and without scolding, each with the better line for next time.
   - **Did not come up**: prepared topics to keep ready.
3. Update the Live row in `pipeline.md` (status, next action and date) and append a dated section to the analysis file; revise the score if the call changed the picture, and say why.
4. Add genuinely new facts about the user to the encyclopedia (or flag contradictions for the user to resolve). Disclosed bands and terms belong in the analysis file.
5. If a compensation band was disclosed, write the rule for this company from now on: the midpoint or above.

Then give an honest read of how it went: the signals for, the signals against, and nothing the transcript does not support.
