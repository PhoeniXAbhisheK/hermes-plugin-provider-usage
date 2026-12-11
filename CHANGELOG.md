# Changelog

Notable changes to the Provider Usage plugin. Versions follow the tags in this
repository; the date is the release date.

## Unreleased

Providers and backend:

- [behaviour] ElevenLabs: the credits used in the current billing period against
  the plan allowance, with the reset date, read from
  `GET /v1/user/subscription` with `ELEVENLABS_API_KEY`. Hidden when the key is
  unset or rejected.

## 0.4.4 (2026-12-01)

Panel:

- [behaviour] Chart stretches with no readings, such as while the app was
  closed, and the inferred lead-in from the window start are drawn as a solid
  line at reduced opacity instead of a faint dashed line (#79). The projection
  and the alert line stay dashed.

Providers and backend:

- [behaviour] History for a window whose reset has passed is dropped on the
  next collection or load, so a window the provider stopped reporting no
  longer stays in `history.json` (#80).

## 0.4.3 (2026-11-27)

Panel:

- [behaviour] The reset text in an expanded row switches between the
  countdown and the local reset date and time with a click (#75). The choice
  applies to every provider and survives restarts. Hovering a quota in the
  rows shows both forms.

## 0.4.2 (2026-11-18)

Panel:

- [behaviour] A yellow watch level marks a window on pace to run out before
  its reset but not yet close; amber stays for close run-outs, alert levels,
  and run-outs on rows with no known duration. Yellow never enters Needs
  attention or fires an alert.
- [behaviour] A window with a known length, no reset and no use yet shows an
  idle note instead of an empty chart and dash stats.
- [behaviour] Expanded rows chart history over the whole current window,
  including samples that survive a restart.
- [behaviour] Pace values near 1x use two decimals, such as 1.00x or 1.04x, so
  on-pace rows do not look flat next to a yellow row.

Providers and backend:

- [behaviour] Weekly and monthly windows are judged by the window average,
  not a six-hour trailing burst, so low use no longer lands in Needs
  attention before the reset.
- [behaviour] Usage history is persisted at
  `<HERMES_HOME>/plugin-data/provider-usage/history.json` and survives
  restarts.
- [behaviour] Anthropic weekly plan limits render per model, such as Fable,
  when the OAuth reply carries them. When Hermes answers for Anthropic, the
  backend reads the per-model limits from the OAuth usage endpoint at most
  once every 15 minutes.
- [behaviour] The Anthropic tag shows Pro, Max, Max 5x, Max 20x, Team,
  Enterprise or another plan name from `~/.claude.json` first. Without a
  local plan, it reads the OAuth profile at most once a day and caches only
  the plan fields; otherwise it shows Subscription.
- [behaviour] Anthropic asks the DirectSDK provider before Hermes' anthropic
  helper (#69). DirectSDK asks Claude Code for the current login, while the
  helper resolves a token from `~/.claude/.credentials.json` that can still
  belong to a signed-out account. A DirectSDK reading no longer uses the disk
  token for the per-model extra read or the plan read.
- [behaviour] OpenCode's tag reads Go instead of Plan; the provider name is
  OpenCode.
- [behaviour] Kimi booster balance renders as an indicative row that never
  flags or alerts (#58).

## 0.4.1 (2026-11-09)

Panel:

- [behaviour] Pins replace the eye toggles. Your saved eye choices carry over as
  pins. With nothing pinned, the status bar follows the provider of the chat you
  are in, and from four or seven pins the bar steps down to a compact form.
- [behaviour] The bar shows each provider's most used window unless you choose
  one with "Show in status bar". It used to show the 5h window.
- The popover is sorted by risk, with a Needs attention group, All / Pinned
  filters, Pin all / Unpin all, and `+N more` when a provider has more windows
  than fit.
- Clicking a provider opens one tab per window with a usage chart over the whole
  window (now marker, projected path, alert line) and Burn, At reset and Pace.
- Alerts can be set per window with "Alert at": 50, 70, 80, 90, 95 or off, 80 by
  default.
- [behaviour] Windows of a known length share the labels 5h, Weekly and Monthly
  across providers, so OpenCode's 7d reads Weekly and Anthropic's current session
  and week read 5h and Weekly.
- When the panel is newer than the running backend, it says so ("Restart the
  Hermes dashboard to finish updating.") instead of showing wrong values.

Providers and backend:

- Keep the last reading when the Hermes usage helper refuses, instead of
  dropping the provider for one refresh (#20).
- [behaviour] Codex reads only the OAuth access token from `~/.codex/auth.json`.
  The `OPENAI_API_KEY` entry is never sent to the ChatGPT backend. Affected
  tests: `test_platform_key_is_never_sent`,
  `test_credentials_reach_only_their_own_hosts`.
- [behaviour] Provider error text in the payload is sanitized: one line, control
  and invisible characters stripped, capped at 120 characters, the request's
  credential and any token-shaped string redacted, and anything outside a
  curated message reduced to a shape such as `timeout` or `HTTP 500`. Affected
  tests: `test_error_payload_has_no_credentials`,
  `test_error_rows_are_single_line_and_capped`.
- A failed provider is logged server-side with the credential redacted, so the
  shape shown in the panel stays diagnosable.
- [behaviour] One collection is bounded in wall-clock time: 30 seconds overall and
  12 seconds per provider. A provider past its budget shows its last reading marked
  stale, or a `timeout` row when there is none. A second worker is never started
  for a provider whose previous read is still running.
- [behaviour] A panel with a warm cache answers from the cache while a refresh
  runs, and only one collection runs at a time.
- [behaviour] The refresh button asks for a live helper read; scheduled polls keep
  answering from a snapshot up to 4 minutes old.
- [behaviour] A provider that answers with no rows is left out instead of showing a
  card with a fabricated 0%.
- [behaviour] Codex windows are labelled by their own length: 5h, Weekly or
  Monthly. A monthly-only plan used to show as 5h. The tag shows the account's
  plan instead of always Plus.
- [behaviour] Balances in different currencies get distinct rows and separate
  history, so two DeepSeek balances no longer collide.
- Computed reset times are rounded to the minute and compared within a tolerance,
  so an alert does not re-fire on every poll.
- `fetched_at` is UTC in the payload; the panel still shows local time.
- [behaviour] Anthropic and Codex keep a last reading for up to six hours, but
  once it is more than ten minutes old the backend tries the provider's own token
  at most once per five minutes. A failed or rate-limited attempt keeps the newest
  reading available, so a good reading is never replaced by an older one.
- Kimi shows its monthly pools again: the coding usage endpoint now reports them
  under `usages`, which is read alongside the older `usage` block (#58).
- Anthropic reads plan limits through Nous' Claude Subscription DirectSDK plugin
  when Hermes has no Anthropic sign-in, before the Claude Code token on disk (#22).
- GitHub Copilot shows on Hermes 0.22.5 or older only. Hermes 0.22.6 moved Copilot
  out of core into the `github-copilot` plugin, which does not report usage yet,
  so the card stays hidden on newer Hermes.
- Python 3.11 or newer is required, matching Hermes.

## 0.3.1 (2026-10-23)

- MiniMax: read M Plan subscription keys and the percentage meter.
- Z.AI: read quota limits from the data envelope (#17).

## 0.3.0 (2026-10-21)

- Show Nous credit balances as money rows (#15).
- Honor a provider 429 `retry-after` and keep the last reading while held (#14).

## 0.2.1 (2026-10-15)

- Read `.env` and credential files as UTF-8 explicitly (#7).
- Carry the profile context into the provider fetcher threads (#10).
- Add the catalog banner and the README hero image.

## 0.2.0 (2026-10-02)

- OpenCode: reject a 403 key, guard non-JSON bodies, add the Kimi region
  fallback and the Anthropic fallback (#3).
- Add issue and pull request label automation (#4).

## 0.1.0 (2026-09-22)

- First package: agent manifest, dashboard backend, desktop status bar item
  and popover.
