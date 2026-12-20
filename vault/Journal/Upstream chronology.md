*Archive  /  December 2026*    ·    [[Source record]]   ·   [[Lab Notebook]]

# From a room to a delayed estimate

The local checkout stops after one commit. A read-only GitHub query returned nine commits for `romantrnt/object-tracking`. The dates and files come from those records. Each link opens the original change. The short descriptions below summarize the visible work.

| Day · UTC | Commit | Recorded change |
|---|---|---|
| 17 · 19:52:58 | [3f779da](https://github.com/romantrnt/object-tracking/commit/3f779da7bcf3c100fb2cd72f4228e326c51d3e7b) | Repository initialization |
| 17 · 20:23:29 | [df1e82b](https://github.com/romantrnt/object-tracking/commit/df1e82b122113bc48ff229c849e1bffdd3cc9915) | Rust simulator, nine locations, field template and three reports |
| 17 · 20:39:38 | [1f71ffd](https://github.com/romantrnt/object-tracking/commit/1f71ffdb45c64990dc27b953a350f75ca75e82e7) | Independent shielding of the two optical directions |
| 18 · 00:36:58 | [dcc2d09](https://github.com/romantrnt/object-tracking/commit/dcc2d09dd976ff74c458e1a8ec93d118e9d4de9c) | Peak errors, recovery metrics, localized documentation |
| 18 · 00:55:54 | [2acf6e2](https://github.com/romantrnt/object-tracking/commit/2acf6e2d9652e48a09a926db66b0f814bdff56f2) | Radio cadence and delay, delivery decisions |
| 18 · 01:53:58 | [d8e29a6](https://github.com/romantrnt/object-tracking/commit/d8e29a6d7a12c67d4192e912e5737214b2a3302b) | Grip coverage and two versus four stations |
| 18 · 02:34:23 | [3f1cd3b](https://github.com/romantrnt/object-tracking/commit/3f1cd3b295ab9397557ca202bb830bfc3b3b0b6f) | Paired geometry, occlusion and range tests |
| 18 · 02:51:40 | [6a581fd](https://github.com/romantrnt/object-tracking/commit/6a581fd0bc677df2b500f996cdcea2a227e096db) | Cross-language links, citation and validation |
| 20 · 00:42:06 | [5e98fcf](https://github.com/romantrnt/object-tracking/commit/5e98fcf37e4c6dd621b0ee91a004971c18347181) | Body-frame IMU, delayed fusion and wall prediction |

The [offline index](../lab/history/development/upstream.json) preserves each subject in its original language, UTC timestamp, full SHA, target and returned file list. The GitHub connector was queried for recent commits in descending committer-date order, then once for each of the nine SHAs. No author contact information or credentials are stored here.

**Reading the sequence.** The recovery and radio experiments predate the range-level filter. The last change adds another clock and a two-source delayed observation model. Comparing the numbers from these experiments as if they measured one tracker would mix motions, units of replication and clock models.

The dates locate committed work. The order of design meetings, abandoned code and unpublished tests cannot be inferred. New experiments start with [[01 Rebuild]].
