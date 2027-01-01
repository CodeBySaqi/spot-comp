# Binance Spot Competition → Telegram Bot

A Telegram bot that scrapes Binance's **Spot Trading Competition** pages and posts a
**"Rank 1001+ proportional share"** reward-estimator card — showing which rank has which
volume, total volume, total users, the rank‑1000 cutoff volume, and your projected reward
for any trade size. It also lists **every running spot campaign** from Binance's Spot
Colosseum page and auto-detects **new campaigns** as they appear there.

Example card:

```
📐 XPL Trading Tournament
Main pool 3,200,000 XPL · tail pool 800,000 XPL
Pairs: XPL/USDT · XPL/USDC

🏆 Top ranks
🥇 关山飞渡 — $2,135,654
🥈 liangliang1 — $163,178
🥉 wudi523 — $129,854
#4 rabin092 — $59,077
#5 happyyybtc — $56,577
🎯 #1000 (cutoff) — $29,728

👥 All eligible: 26,331 users · $649,658,547 total volume

📉 Tail (rank 1001+): 25,331 users · $32,976,535 total volume
📈 Rate: 24.2597 XPL (~$2.16) per $1,000 volume
🧮 Rule: (your volume ÷ tail volume) × 800,000 XPL, max 500.0000 XPL

🎁 Volume → reward (× vs old equal split)
$60,000 → 500.0000 XPL (~$44.56) · 15.83× · CAPPED
$10,000 → 242.60 XPL (~$21.62) · 7.68×
$1,000 → 24.26 XPL (~$2.16) · 0.77×

ℹ️ Top-1000 tier pays 700.0000 XPL (~$62.39) each — a different tier, not this one.
⚠️ Live estimate — tail volume keeps growing, so your share shrinks unless you keep trading.

🕒 Updated: 2026-08-20 15:59 UTC · ⏳ Ends: 2026-08-27 06:00 UTC
🔗 binance.com/en/activity/trading-competition/spot-altcoin-festival-wave-XPL1
```

---

## How it works (data sources)

The bot uses **public** endpoints (the same ones the binance.com web app calls —
no API key, no login):

| Data | Endpoint |
|------|----------|
| Competition detail (reward tiers, pools, cap, pairs, dates) | `POST /bapi/composite/v1/public/growth-paas/resource/single` |
| Activities (Main pool + Sprint rounds) | `POST /bapi/composite/v1/public/growth-paas/resource/list` |
| Leaderboard (ranks, volumes, totals) | `POST /bapi/composite/v1/friendly/growth-paas/resource/summary/list` |
| Token price | `GET https://data-api.binance.vision/api/v3/ticker/price` |

For a token like `XPL` the bot resolves the competition code by trying patterns such as
`spot-altcoin-festival-wave-xpl1` (you can also pass the exact code from the Binance URL).

The card math (matches Binance's "Proportional Share Rewards Calculation Logic"):

```
tail volume     = eligibleTradingVolume − sum(volumes of ranks 1..1000)
tail users      = eligibleUserCount − 1000
rate per $1000  = tailPool / tailVolume × 1000
reward(vol)     = min( vol / tailVolume × tailPool , cap )
× vs equal split = reward(vol) / (tailPool / tailUsers)
```

---

## Setup

### 1. Install

```bash
cd spotcomp-bot
python -m venv .venv && source .venv/bin/activate   # optional
pip install -r requirements.txt
```

### 2. Create the bot

1. In Telegram, talk to **@BotFather** → `/newbot` → copy the **bot token**.
2. (Optional) Create a **channel**, add your bot as **administrator** so it can post.

### 3. Configure

```bash
cp config.example.json config.json
# edit config.json:
#   bot_token   → token from BotFather
#   channel_id  → "@your_channel"  (leave "" to only reply to commands)
#   watchlist   → tokens/codes to track, e.g. ["XPL", "PYTH"]
```

### 4. Run

```bash
python bot.py
```

The bot polls updates and, in a background thread, refreshes every `refresh_minutes`.
It posts a fresh card to the channel **only when the leaderboard volumes change**
(total volume, tail volume, rank‑1 / rank‑1000 cutoff, top‑5 ranks, user counts).
Binance's `updatedTime` stamp alone does **not** trigger a post. The last volumes are
remembered in `state.json`, so restarts won't cause duplicate posts.

To test without Telegram (prints the cards to the terminal):

```bash
python bot.py --cli XPL        # one competition
python bot.py --cli            # whole watchlist
```

---

## Tests

Offline unit tests for the card math and formatting (`cards.py`), plus
Data Structures & Algorithms solutions in `dsa/` (ARIN-1108 course work):

- `union_find.py` — disjoint-set union with path compression
- `dijkstra.py` — Dijkstra's shortest path with reconstruction
- `traversal.py` — BFS and DFS graph traversal, BFS shortest path
- `kruskal.py` — Kruskal's minimum spanning tree (forest) on Union-Find
- `prim.py` — Prim's minimum spanning tree (forest) with a heap; same input/output shape as Kruskal's, so the two totals cross-check
- `bellman_ford.py` — Bellman-Ford shortest path with negative weights and negative-cycle detection; same input/output shape as Dijkstra's, so the two cross-check
- `floyd_warshall.py` — Floyd-Warshall all-pairs shortest paths with path reconstruction; handles negative weights and raises on negative cycles, cross-checked against Dijkstra and Bellman-Ford
- `topological_sort.py` — Topological sort (Kahn's algorithm) for directed acyclic graphs with cycle detection; every node named as a key or only as a neighbour appears exactly once
- `strongly_connected.py` — Strongly connected components (Kosaraju's algorithm) in O(V + E); every node appears exactly once, cross-checked against brute-force reachability
- `astar.py` — A* search with an admissible heuristic (zero heuristic falls back to Dijkstra's); path and cost, cross-checked against Dijkstra on 30 random graphs
- `knapsack.py` — 0/1 knapsack (dynamic programming) with optimal item reconstruction; max value and chosen items, cross-checked against brute force on 40 random instances
- `kmp.py` — Knuth-Morris-Pratt string search in O(n + m); every occurrence including overlaps, cross-checked against a naive scan on 90 random texts
- `rabin_karp.py` — Rabin-Karp string search with a rolling hash in O(n + m) average time; hash collisions never cause false matches (every candidate is verified), cross-checked against a naive scan and KMP on 130 random texts
- `lcs.py` — Longest common subsequence (dynamic programming) in O(m * n); length plus one reconstructed subsequence, cross-checked against brute force on 40 random strings
- `edit_distance.py` — Edit distance / Levenshtein distance (dynamic programming) in O(m * n); minimum edits plus one cheapest edit script, cross-checked against brute force on 30 random strings
- `lis.py` — Longest increasing subsequence (patience sorting) in O(n log n); length plus one reconstructed subsequence, cross-checked against brute force on 40 random sequences
- `graph_coloring.py` — Graph colouring (greedy Welsh-Powell + exact chromatic number via backtracking); greedy valid within Δ + 1, exact cross-checked against brute force on 30 random graphs
- `boyer_moore.py` — Boyer-Moore string search (bad-character + good-suffix rules) in O(n + m) preprocessing; scans right to left and skips whole windows, cross-checked against a naive scan and KMP on 150 random texts
- `z_algorithm.py` — Z-algorithm string search with the linear-time Z-function in O(n + m); one pass finds every occurrence including overlaps, cross-checked against a naive scan and KMP on 150 random texts
- `manacher.py` — Manacher's algorithm for the longest palindromic substring in O(n); odd/even radii reused across mirrored centres, plus a palindromic-substring count, cross-checked against brute force on 210 random texts
- `merge_sort.py` — Merge sort (divide and conquer) in O(n log n); stable, returns a new sorted list plus an in-place variant reusing one auxiliary buffer, cross-checked against `sorted()` on 210 random lists
- `quick_sort.py` — Quick sort (partitioning) in O(n log n) average time; median-of-three pivot plus three-way (Dutch flag) partition so sorted input and many duplicates stay fast, explicit stack keeps depth O(log n), cross-checked against `sorted()` on 210 random lists
- `heap_sort.py` — Heap sort (binary max-heap) in guaranteed O(n log n) time with no bad case; bottom-up heap build in O(n), in-place variant uses O(1) extra space, key variant is stable via an index tie-breaker, cross-checked against `sorted()` on 210 random lists
- `radix_sort.py` — Counting sort and LSD radix sort (non-comparison sorting) in O(n + k) / O(d * (n + base)); stable counting pass with a key function and a guard against absurd key ranges, radix handles negatives and huge magnitudes via a min-offset, cross-checked against `sorted()` on 420 random lists
- `segment_tree.py` — Segment tree with lazy propagation in O(log n) per operation; range sum/min/max queries, range-add and point assignment over half-open ranges, cross-checked against a brute-force list on 60 random operation sequences
- `fenwick_tree.py` — Fenwick tree (binary indexed tree) in O(log n) per operation; point updates, prefix/range sums over half-open ranges, and find-by-prefix-sum via binary lifting, cross-checked against a brute-force list on 60 random operation sequences
- `trie.py` — Trie (prefix tree) for dictionary and autocomplete queries in O(word length); insert/delete with dead-branch pruning, prefix counts without walking every match, sorted prefix listing with a limit, cross-checked against a plain set on 600 random insert/delete operations
- `avl_tree.py` — AVL tree (self-balancing BST) in worst-case O(log n) per operation; rotations keep sorted input from degenerating into a linked list, insert/delete report whether the key set changed, floor/ceiling queries, cross-checked against a plain set on 600 random insert/delete operations
- `max_flow.py` — Maximum flow (Dinic's algorithm) in O(V^2 E); level graph plus blocking flow with current-arc pointers, min-cut partition from the residual graph, cross-checked against brute-force min cut on 60 random graphs
- `suffix_array.py` — Suffix array + LCP array (Kasai) for substring queries over a fixed text; doubling construction in O(n log^2 n), pattern find/count by binary search, longest repeated substring and distinct-substring count from the LCP array, cross-checked against naive suffix sorting and brute-force substrings on 180 random texts
- `aho_corasick.py` — Aho-Corasick multi-pattern string search in O(n + matches); a trie of patterns plus failure links (KMP lifted to a tree) scans the text once for the whole dictionary, reporting overlaps and suffix patterns, cross-checked against a naive per-pattern scan on 150 random texts
- `sparse_table.py` — Sparse table for static range queries in O(1) after O(n log n) preprocessing; overlapping power-of-two blocks answer range min/max (and any idempotent op, e.g. gcd) with no updates, argmin included, cross-checked against brute-force scans on 180 random arrays
- `huffman.py` — Huffman coding for optimal prefix-free compression; merging the two rarest nodes with a min-heap builds the minimum-size code in O(n log n), encode/decode round trip with truncated-input detection, optimality cross-checked against brute-force tree shapes on small alphabets
- `lca.py` — Lowest common ancestor with binary lifting in O(log n) per query after O(n log n) preprocessing; parent-array input validated as a single tree, kth-ancestor/ancestor/distance queries from the same table, cross-checked against naive parent climbing on 100 random trees

```bash
pip install -r requirements-dev.txt
python -m pytest tests -q
```

The Binance API is faked in the tests (no network, no Telegram), so they run
anywhere with just pytest installed.

## Commands

| Command | Effect |
|---------|--------|
| `/comp TOKEN` (or `/spotcomp`) | Full estimator card for a token or competition code |
| `/tracks CODE` | All tracks of a multi-track campaign (Spot / bStock / TradFi / Futures) |
| `/tracks CODE N` | ONLY track #N — 1=Spot, 2=bStock, 3=TradFi, 4=Futures |
| `/price TOKEN` | 24h live ticker price (e.g. `/price btc`) |
| `/reward` | Reward-distribution dates table (active + recently ended) |
| `/campaigns` | List **all running spot campaigns** (prize, end time, buttons) |
| `/comps` | One-line status of all tracked competitions |
| `/watch TOKEN` | Start tracking a competition |
| `/unwatch TOKEN` | Stop tracking |
| `/channels` / `/addchannel` / `/removechannel` | Manage broadcast channels (admin) |
| `/now` | Refresh + post cards immediately |
| `/help` | Help |

**Short aliases** — long codes like `202609tradersleague4` can be called as
`tl4`, `tradersleague4`, `league4`, `carnival`, etc. (see `code_aliases` in
config.json — add your own). E.g. `/tracks tl4`, `/tracks 2` (bStock), `/comp tl4`.

---

## 24/7 deployment (alwaysdata)

Run the bot under a supervisor so it survives crashes and VPS restarts:

1. `cp config.example.json config.json` and fill in `bot_token`, `channels`, `admin_ids`, `jina_api_key`.
2. `python3 -m venv venv && venv/bin/pip install -r requirements.txt`
3. Register **`supervise_bot.sh`** as an alwaysdata service (Advanced → Services):
   - Command: `/home/<user>/spot-comp/supervise_bot.sh`
   - Working directory: `/home/<user>/spot-comp`
4. The script auto-restarts the bot if it crashes, and cleanly kills it on service
   restart (no orphaned `bot.py` → no Telegram 409 conflicts).

To update code later: `git pull`, then `touch .reload` (the bot self-restarts).

---

## Config reference

```jsonc
{
  "bot_token": "…",            // required
  "channel_id": "@chan",       // optional auto-post target
  "refresh_minutes": 15,       // how often to re-check
  "watchlist": ["PYTH","RE"],  // starting list — auto-expanded when track_all_running is true
  "announce_new": true,        // post 🆕 message when a new competition appears on the Colosseum page
  "post_on_update_only": true, // post to channel only when leaderboard VOLUMES change
  "auto_remove_ended": true,   // auto-remove competitions from the watchlist once they end
  "track_all_running": true,   // auto-track EVERY running campaign (no manual /watch needed)
  "campaigns_cache_minutes": 30 // how long to cache the /campaigns result
}
```

### Where `/campaigns` and new-campaign detection come from

Everything runs off Binance's official **Spot Colosseum** hub
(`https://www.binance.com/en/events/spot-colosseum`) — the single page that lists all
currently-running spot campaigns. New campaigns appear there automatically, so:

- **`/campaigns`** reads that page and lists every running campaign (prize + end time).
- **Every refresh cycle** the bot re-checks the page. When a *new* campaign appears,
  it posts a 🆕 announcement **and starts tracking it automatically** — its cards get
  posted from then on. When one ends, it's removed (and announced 🏁).
- With **`track_all_running: true`** (default) the bot tracks **every** running
  campaign with zero setup — the watchlist is maintained fully automatically. Set it
  to `false` if you prefer to hand-pick competitions with `/watch`.

The page's HTML is bot-protected, so the bot reads it through a text-reader proxy
(no key needed). Binance occasionally region-blocks some reader IPs; if the page can't
be read, the bot logs a warning and simply skips that cycle rather than guessing.

State files (`watchlist.json`, `state.json`) are created automatically.

---

## Notes & disclaimer

- This uses **unofficial, undocumented** endpoints of Binance. They can change or rate-limit
  at any time. The bot is written defensively (retries + backoff) but has no guarantees.
- Data is a **live estimate**: the tail keeps growing, so the estimated share shrinks until
  settlement. Binance's own leaderboard is the source of truth.
- Respect Binance's Terms of Use; don't hammer the endpoints (keep `refresh_minutes` ≥ 5).
