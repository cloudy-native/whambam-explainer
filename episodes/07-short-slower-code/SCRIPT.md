# Short: whambam is also a GitHub Action

YouTube Short, 1080x1920, about 38 s. Situations series (open-ended). Draft 3, 2026-11-18: leads with the GitHub Action and shows a real
failing pull request on github.com. Wording rules as episode 01.

## s01 · SITUATION · whambam is a GitHub Action
> Hook from frame 0: "whambam is also a GITHUB ACTION". The workflow step types in (real lines from load-test.yml). Real github.com captures of
> github.com/cloudy-native/whambam-action-demo: the pull request list (✗ and ✓), the job summary's comparison table, the "Required checks failing"
> merge box. Cards p99 5 → 17 ms; burst "FAIL!" on the check. End card as the series.
> Source: run 44224919769 on PR #2 (job summary: p50 3.9 → 15.99 ms, p99 5.3 → 17.34 ms, +227.29%; check p99<+25%: actual 17.34 ms, limit 6.62 ms);
> ruleset "Require the load test" on main (merge box: "Required checks failing"). The PR adds one 12 ms lookup per request (app.py, find_team).
whambam isn't only a command-line tool. Its repo is also a GitHub Action. Add one step to your workflow, and every pull request gets load-tested against main. This pull request adds one small lookup to every request. It looks harmless. The job summary says otherwise: p ninety-nine went from five milliseconds to seventeen, more than three times slower. The limit was twenty-five percent, so the check fails. Make that check required, and GitHub blocks the merge. Catch slower code before it ships. Free and open source, for macOS, Linux and Windows. whambam dot dev.
