# Downloaded NFL source data

Official download URLs, sizes, and SHA-256 hashes are in `manifest.json`.

The 2026 play-by-play parquet contains 23,822 rows and 372 columns. All 200
project cases match uniquely on `game_id` and `play_id`, and all have non-missing
`ep`, `epa`, `opp_td_prob`, and `opp_fg_prob` values.

`ep` is a pre-outcome estimate, with action-specific special handling for actual
field-goal attempts in the play-by-play builder. It should not be treated as
an action-neutral estimate for every counterfactual option. `epa` reflects the realized play and must
not be used as a pre-decision feature. The scoring probabilities describe the
current state, not separate counterfactual actions. No `go_ep`, `fg_ep`, or
`punt_ep` columns occur in this play-by-play file.

The nfl4th RDS was subsequently inspected with a temporary Python reader. It has
51,484 rows and six columns: `game_id`, `play_id`, `go_boost`, `go_wp`, `punt_wp`,
`fg_wp`. All 200 project cases match. No action EP or success probabilities occur
in this RDS. Its hash also differs from the original key's frozen estimates hash.

The separate development prototype additionally uses `ep_model.rda` from
nflverse/fastrmodels, `fd_model.rds` from nfl4th's model_archive release, and
`punt_data.rds` from nfl4th/data-raw. URLs and hashes are in the manifest. See
`../EP_SPEC.md` for assumptions, validation, and reproduction commands.

These are fresh upstream downloads, not guaranteed to reproduce the earlier
frozen files. The play-by-play SHA-256 differs from the hash recorded in the
original case key. Matching identifiers alone does not establish numeric identity.
The project case CSV was subsequently enriched with calculated action EP for
all 200 cases; its original game states and reference answers are preserved.
