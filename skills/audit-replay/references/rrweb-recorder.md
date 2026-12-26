# rrweb recording

Download rrweb and create a recorder script:

**Files to add:**

| File           | Source                                                                            | Size   |
|----------------|-----------------------------------------------------------------------------------|--------|
| `rrweb.min.js` | bundled UMD build of the current stable `rrweb` 2.0.x; exposes the global `rrweb` | ~170KB |
| `recorder.js`  | Custom (see below)                                                                | ~1KB   |

**rrweb version note:** Pin the **current stable** `rrweb` 2.0.x; the main `rrweb` package still ships a bundled build that exposes the global `rrweb`. Do NOT use `@latest`, and do NOT switch to the scoped `@rrweb/all` / `@rrweb/record` packages here; those are still on `2.0.0-alpha` releases. Vendor the bundled/UMD file locally; the ES-module (`.js`) builds do not expose a global via a plain `<script>` tag.

**recorder.js template:**

```javascript
(function () {
    if (typeof rrweb === 'undefined') return;
    // Consent gate (Phase 10): recording is personal-data processing; do NOT record
    // without consent. Consent banner + opt-out + getCookie helper: see references/admin-ui.md.
    if (!/(^|; )replay_consent=accepted(;|$)/.test(document.cookie)) return;

    var events = [];
    var sessionId = null;
    var seq = 0;

    rrweb.record({
        emit: function (event) { events.push(event); },
        maskAllInputs: true,             // masks <input> values only
        maskTextSelector: '.pii',        // masks VISIBLE text inside PII-bearing elements
        blockSelector: '.rr-block',      // elements not recorded at all (rendered as placeholders)
        checkoutEveryNms: 5 * 60 * 1000  // periodic full snapshot so a replay can start mid-session
    });

    function send(payload, useBeacon) {
        var body = JSON.stringify(payload);
        if (useBeacon) {
            // Blob preserves Content-Type application/json (a raw string would send text/plain)
            navigator.sendBeacon('/api/replay', new Blob([body], { type: 'application/json' }));
            return;
        }
        var xhr = new XMLHttpRequest();
        xhr.open('POST', '/api/replay');  // ADJUST endpoint path
        xhr.setRequestHeader('Content-Type', 'application/json');
        xhr.onload = function () {
            if (xhr.status === 200) {
                try { sessionId = JSON.parse(xhr.responseText).sessionId; }
                catch (e) { console.error('replay: invalid session response', e); }
            }
        };
        xhr.send(body);
    }

    // Batch send every 10 seconds
    setInterval(function () {
        if (events.length === 0) return;
        send({ sessionId: sessionId, seq: seq++, events: events.splice(0), url: location.href }, false);
    }, 10000);

    // Send remaining events on page close (Blob keeps the JSON content type)
    window.addEventListener('beforeunload', function () {
        if (events.length === 0) return;
        send({ sessionId: sessionId, seq: seq++, events: events, url: location.href }, true);
    });
})();
```

**Injection:** Add `<script>` tags at the end of `<body>` in the main layout template. Do NOT inject in admin pages. **Gate the recorder on user consent** (see Phase 10); `recorder.js` must return early unless consent is given.

**Replay ingest endpoint:** POST route that receives batches and calls `SaveReplayEvents`. Returns `{sessionId}` for subsequent batches.

**Server-side safeguards:**
- Limit request body size, but leave headroom for the initial full-DOM snapshot, which can exceed 1MB on complex pages; use ~4-8MB (or accept the first snapshot batch separately). A hard 1MB cap silently rejects the first batch and leaves the replay unplayable.
- Reject requests without a valid `visitor_id` cookie
- Rate limit: max 10 requests per minute per visitor_id

**SPA support:** rrweb's single `record()` call already captures SPA route changes as DOM mutations; you do NOT need to restart recording per route. Only add the hook below if you want per-route segmentation (a separate replay per view). Detect real navigation by patching the History API, NOT a `MutationObserver`, which fires on every DOM change, not just navigation:

```javascript
// For SPA: detect real route changes via the History API
(function () {
    function onRouteChange() {
        // flush the current batch with the old URL, then start a new session
        // (reuse recorder's send(); reset sessionId = null and seq = 0)
    }
    ['pushState', 'replaceState'].forEach(function (m) {
        var orig = history[m];
        history[m] = function () {
            var r = orig.apply(this, arguments);
            onRouteChange();
            return r;
        };
    });
    window.addEventListener('popstate', onRouteChange);
})();
```
