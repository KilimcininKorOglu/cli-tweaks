---
name: pg-insert-perf
description: >
  Scans the project for single-row-in-a-loop Postgres inserts, oversized
  connection pools, and missing batching or COPY; reports the expected gains;
  on request implements buffered batch inserts or COPY with backpressure.
license: MIT
metadata:
  author: KilimcininKorOglu
  version: "1.0.0"
  category: database
argument-hint: "[scan | fix]"
---

# Postgres Insert Performance

Move write paths from row-at-a-time INSERTs to batched INSERT / `COPY FROM` behind a small in-memory buffer, and right-size the connection pool. Measured on a local M3 Max (Hatchet benchmarks, 2025): single connection loop ≈2k rows/s → 20-connection pool ≈16k → single batched query ≈37k → 20 buffered batch writers ≈80k → buffered `COPY` ≈92k rows/s. Above ~20 connections throughput plateaued and then fell.

**Default behavior is `scan` (dry-run).** Batching changes failure semantics (one bad row fails the batch), latency, and `RETURNING` availability. Apply only after review.

## Usage

```
/pg-insert-perf          # Scan only: report findings and estimated gains (DEFAULT)
/pg-insert-perf scan     # Same as default
/pg-insert-perf fix      # Implement the changes from the scan
```

## How It Works

### Phase 1: Project Scan

Run `scripts/pg-insert-perf.scan.sh` from the project root, then read the flagged locations. Detect the driver:

| Language | Driver / pool                           | Batch API                           | COPY API                                  |
|----------|-----------------------------------------|-------------------------------------|-------------------------------------------|
| Go       | pgx/v5 + pgxpool, database/sql + lib/pq | `conn.SendBatch(ctx, &pgx.Batch{})` | `conn.CopyFrom(ctx, table, cols, src)`    |
| Node.js  | pg, postgres.js, knex, prisma           | multi-row VALUES / `sql\`...\``     | `pg-copy-streams`                         |
| Python   | psycopg3, asyncpg, SQLAlchemy           | `executemany` / `execute_values`    | `cursor.copy()` / `copy_records_to_table` |
| Rust     | tokio-postgres, sqlx                    | multi-row VALUES / `UNNEST`         | `copy_in`                                 |

Identify and classify every write path:

1. **Loop inserts**: `for ... { INSERT ... }` or per-item `exec`/`execute`. Highest-value target.
2. **Per-request single inserts**: one row per HTTP request/event. Candidate for a shared buffer if volume > ~500/s.
3. **Already batched**: multi-row VALUES, `UNNEST`, `SendBatch`, `COPY`. Leave alone; check batch size.
4. **Pool configuration**: `MaxConns`, `max`, `pool_size`, `max_connections`. Flag > 20 per app instance without a documented reason; flag "unbounded".
5. **`RETURNING *` usage**: if the returned row is not consumed, drop it (blocks `COPY`).
6. **Network topology**: DB in another cloud/region adds ms per round-trip; batching matters even more there.

### Phase 2: Report

For each write path output: location, current pattern, rows/s ceiling (from the table above), proposed pattern, and the latency cost (buffered writes add ~flush-interval of latency; ~10 ms at batch ≈25 is the usual sweet spot).

Report pool findings separately with the recommended size (start at `min(20, 2 × CPU cores of the DB)` and measure).

### Phase 3: Implementation (fix)

#### 3.1 Choose the mechanism

| Situation                                                 | Use                                                         |
|-----------------------------------------------------------|-------------------------------------------------------------|
| Need `RETURNING` (ids, defaults)                          | batched INSERT (`SendBatch` or multi-row VALUES / `UNNEST`) |
| Fire-and-forget rows, ids generated client-side or unused | `COPY FROM`                                                 |
| Rows arrive continuously (OLTP)                           | buffer → flush on interval OR size, whichever first         |
| One-off bulk load (migration, seed)                       | single `COPY` of everything                                 |
| Upserts (`ON CONFLICT`)                                   | multi-row INSERT / `UNNEST`; COPY cannot upsert             |

#### 3.2 Buffer with backpressure (Go, pgx)

Properties: flushes when the flush interval elapses **or** the buffer is full; when full, `Add` blocks. That is the backpressure. One buffer owns one connection at a time; run N buffers to use N pool connections. The channel holds up to `maxSize` rows and the in-progress `batch` up to `maxSize` more, so size memory for about `2 × maxSize × numBuffers` rows resident.

```go
type Row struct{ Args []byte }

type Buffer struct {
    ch       chan Row
    pool     *pgxpool.Pool
    maxSize  int
    interval time.Duration
}

func NewBuffer(pool *pgxpool.Pool, maxSize int, interval time.Duration) *Buffer {
    return &Buffer{ch: make(chan Row, maxSize), pool: pool, maxSize: maxSize, interval: interval}
}

// Add blocks when the buffer is full (intentional backpressure).
func (b *Buffer) Add(ctx context.Context, r Row) error {
    select {
    case b.ch <- r:
        return nil
    case <-ctx.Done():
        return ctx.Err()
    }
}

const writeTimeout = 10 * time.Second

// Run writes batches until ctx ends, then drains the channel and writes the rest.
// It returns the first write error. Stop the producers before you cancel ctx, because
// a row that Add accepts after the drain is never written.
func (b *Buffer) Run(ctx context.Context) error {
    t := time.NewTicker(b.interval)
    defer t.Stop()
    batch := make([]Row, 0, b.maxSize)
    flush := func() error {
        if len(batch) == 0 {
            return nil
        }
        // A cancelled ctx must not abort a write, or the shutdown loses the batch.
        wctx, cancel := context.WithTimeout(context.WithoutCancel(ctx), writeTimeout)
        defer cancel()
        if err := b.write(wctx, batch); err != nil {
            return fmt.Errorf("flush %d rows: %w", len(batch), err)
        }
        batch = batch[:0]
        return nil
    }
    add := func(r Row) error {
        batch = append(batch, r)
        if len(batch) >= b.maxSize {
            return flush()
        }
        return nil
    }
    for {
        var err error
        select {
        case <-ctx.Done():
            for len(b.ch) > 0 {
                if err := add(<-b.ch); err != nil {
                    return err
                }
            }
            return flush()
        case r := <-b.ch:
            err = add(r)
        case <-t.C:
            err = flush()
        }
        if err != nil {
            return err
        }
    }
}
```

`context.WithoutCancel` needs Go 1.21.

**COPY writer** (fastest, no RETURNING):

```go
func (b *Buffer) write(ctx context.Context, rows []Row) error {
    _, err := b.pool.CopyFrom(ctx,
        pgx.Identifier{"tasks"},
        []string{"args"},
        pgx.CopyFromSlice(len(rows), func(i int) ([]any, error) {
            return []any{rows[i].Args}, nil
        }),
    )
    return err
}
```

**Batched INSERT writer** (when you need ids back). Add an id channel to `Row`:

```go
type Row struct {
    Args []byte
    ID   chan int64 // make(chan int64, 1): the writer must never block on a caller
}

func (b *Buffer) write(ctx context.Context, rows []Row) error {
    args := make([][]byte, len(rows))
    for i, r := range rows { args[i] = r.Args }
    // UNNEST: one statement, one round-trip, RETURNING works, arbitrary batch size.
    // ORDER BY ord makes the sequence hand out ids in input order.
    res, err := b.pool.Query(ctx,
        `INSERT INTO tasks (args)
         SELECT a FROM UNNEST($1::jsonb[]) WITH ORDINALITY AS u(a, ord) ORDER BY ord
         RETURNING id`, args)
    if err != nil {
        return err
    }
    ids, err := pgx.CollectRows(res, pgx.RowTo[int64])
    if err != nil {
        return err
    }
    if len(ids) != len(rows) {
        return fmt.Errorf("inserted %d rows, got %d ids", len(rows), len(ids))
    }
    // RETURNING promises no row order, so sort before matching ids to rows.
    slices.Sort(ids)
    for i, r := range rows { r.ID <- ids[i] }
    return nil
}
```

The match holds for an ascending `bigserial` or `bigint` identity column. For ids that do not ascend, such as random UUIDs, generate the id in the client and insert it with the row. After `Add`, the caller waits on `r.ID` and on `gctx.Done()`, because a failed batch sends no id.

`SendBatch` is the alternative when rows go to different tables or statements differ; it pipelines N statements in one round-trip inside an implicit transaction.

Start N buffers:

```go
g, gctx := errgroup.WithContext(ctx)
for _, b := range buffers { // len(buffers) ≤ pool MaxConns
    b := b
    g.Go(func() error { return b.Run(gctx) })
}
// Pass gctx to Add: a failed buffer cancels it, so no producer blocks on a dead buffer.
err := g.Wait() // the first write error, with the row count of the batch that failed
```

Route rows to buffers by hash or round-robin. Keep `len(buffers) ≤ MaxConns` so flushes never wait on the pool.

#### 3.3 Pool sizing

```go
cfg.MaxConns = 20 // start here; benchmark 10/20/40, keep the knee
cfg.MinConns = 4
cfg.MaxConnLifetime = 30 * time.Minute
```

Never set the application pool near the server's `max_connections`. Connection storms saturate Postgres' lock manager and write latency explodes. If many app instances share one DB, put PgBouncer (transaction mode) in front and keep per-instance pools small.

#### 3.4 Other languages (patterns, same rules)

- **Node (pg):** `INSERT ... SELECT * FROM UNNEST($1::jsonb[])` or `pg-copy-streams`; pool `max: 10–20`.
- **Python (psycopg3):** `with cursor.copy("COPY tasks (args) FROM STDIN") as cp: cp.write_row(...)`; asyncpg `copy_records_to_table`. Pool 10–20.
- **Rust (sqlx):** bind arrays + `UNNEST`; tokio-postgres `copy_in`.

### Phase 4: Verification

```bash
# 1. Build + tests
<build-cmd> && <test-cmd>

# 2. Throughput/latency at batch sizes 1, 10, 25, 50, 100, 500. Pick the knee.
#    Report rows/s and p50/p99 write latency for each. Expect ~25 to saturate.

# 3. Confirm pool never waits on acquire
#    pgxpool: pool.Stat().EmptyAcquireCount() should stay ~0 under load

# 4. Confirm server-side connection count is bounded
psql -c "SELECT count(*), state FROM pg_stat_activity GROUP BY state;"

# 5. Confirm no lock contention regression
psql -c "SELECT wait_event_type, wait_event, count(*) FROM pg_stat_activity WHERE wait_event IS NOT NULL GROUP BY 1,2;"
```

Report before/after rows/s and latency in the same format for both.

## Rules

- **Default to `scan` mode.** Never modify code without explicit `fix`.
- Never raise the pool above ~20 per instance as an "optimization". More connections past the knee lowers throughput and raises latency.
- Always bound the buffer and block on full. An unbounded buffer turns a DB slowdown into an OOM.
- Always flush on shutdown (`ctx.Done()`); otherwise buffered rows are lost.
- Always flush on interval even when nearly empty: a 3-row batch after 10 ms is correct; waiting for 100 rows at low traffic is a latency bug.
- Use `COPY` only when `RETURNING` and `ON CONFLICT` are not needed. Otherwise `UNNEST`/multi-row INSERT.
- Prefer `UNNEST` over generated `VALUES ($1),($2),...`: fixed statement text, no parameter-count limit issues (Postgres caps a single statement at 65535 bind parameters; `UNNEST` passes one array parameter and sidesteps it), plan cache friendly.
- Batch size: aim for the smallest size that saturates throughput (usually 25–100). Larger batches add latency without throughput.
- One batch = one transaction. If per-row failure isolation matters, validate before buffering or split into smaller batches on error; do not silently drop the batch.
- Do not batch across tables with FK dependencies in one COPY; order table writes within a transaction instead.
- Keep single-row `INSERT ... RETURNING` for genuinely low-volume, latency-sensitive paths (user-facing create with immediate id use). Batching is for volume.
- Measure on the real topology. 2 ms of network latency cuts single-row throughput ~5×; the benefit of batching scales with round-trip cost.
- If the DB is CPU-saturated, batching helps less; report that separately rather than pushing batch sizes up.
