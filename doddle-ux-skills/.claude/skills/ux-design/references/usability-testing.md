# Usability Testing

Use this reference to plan a moderated/unmoderated usability test or synthesize notes. Customer interviews and surveys are not usability tests: usability testing observes task performance.

## Choose the test question

Good questions:

- Can a new user complete the primary task without help?
- Which navigation label do users choose?
- Where do users misunderstand the form?
- Does the mobile checkout flow prevent errors?
- Can keyboard/screen-reader users complete the flow?

Avoid asking users whether they “like” the design before observing behavior.

## Test scope

For a first round, use:

- 3–5 representative participants for qualitative issue discovery;
- 3–5 critical tasks;
- one realistic starting point per task;
- a prototype, staging URL, or production flow;
- note-taker/recording permission.

Do not present 5 users as statistically representative of all users.

## Task design

Each task should:

- describe a goal, not the interface steps;
- use realistic data and context;
- have a clear completion criterion;
- avoid wording that points to the answer.

### Example

Weak: “Click the Pricing link in the header.”

Strong: “You want to see how much the team plan costs for 8 people. Find the price and start a trial if it fits.”

## Task script template

```text
Task: <goal>
Starting point: <URL/screen>
Success criterion: <observable result>
Context/data: <account, order, patient, etc.>
Follow-up: What did you expect to happen?
```

## Facilitation

- Ask the participant to think aloud.
- Do not lead or teach unless the session is specifically testing onboarding.
- If stuck, first observe and note the duration; ask what they are looking for.
- Intervene only when the participant is blocked or uncomfortable.
- Record exact labels, clicks, hesitations, errors, and verbal expectations.

## Observation sheet

| Time | Task | Action | Expected | Observed | Severity | Quote |
|---|---|---|---|---|---|---|
| 02:10 | Book visit | Opened date picker | Choose date | Tapped unavailable date with no explanation | High | “Why can't I pick this?” |

## Metrics to record

For qualitative tests, record:

- task success: yes / partial / no;
- time on task;
- number of errors;
- help requests;
- back/navigation loops;
- subjective confidence after each task;
- severity of observed issues.

Do not calculate statistical significance from a small qualitative sample.

## Severity synthesis

For each issue combine:

1. frequency observed;
2. impact on task completion;
3. user frustration/time cost;
4. whether recovery is possible.

Use the shared severity model in `evidence-and-severity.md`.

## Report structure

1. Test goals and participant profile.
2. Tasks and method.
3. Executive summary.
4. Task-by-task results.
5. Ranked issues with clips/timestamps/quotes.
6. Positive findings to preserve.
7. Recommended redesign changes.
8. Retest plan.

## Retest criteria

For each major fix, define:

- the task that failed;
- expected behavior after the fix;
- what observation would confirm it;
- whether the same task should be rerun with new participants.

## Remote/unmoderated tests

- Keep tasks short and unambiguous.
- Prototype must support the critical path.
- Capture screen, clicks, and audio where permitted.
- Include post-task confidence and one open-text question.
- Review recordings for hesitation, not only final success.

## Accessibility testing with users

- Recruit participants who use the relevant assistive technology.
- Do not treat one screen-reader user as representative of all assistive setups.
- Ask about their normal settings and tools.
- Observe whether the interface's announced structure matches the visual task flow.
