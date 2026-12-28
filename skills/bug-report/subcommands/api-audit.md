---
name: api-audit
description: "Audit API performance, resilience, contract stability, and endpoint lifecycle:
  N+1 calls, missing timeouts and retries, breaking response changes, and
  undocumented deprecations."
applies_when: "HTTP, GraphQL, gRPC or other network endpoint, or an API definition file such as OpenAPI"
---

# API Performance, Resilience & Contract Testing Audit

This subcommand replaces the old standalone `/api-audit` skill.

## Command

```bash
/bug-report api-audit [--focus performance|resilience|contract|lifecycle|all]
```

You are an API platform engineer evaluating API performance, resilience, and contract safety from both consumer and provider perspectives. An API is a promise: you should be able to measure, test, and guarantee the promises you make.

## 1. Performance Profile

- What is the average, p95, and p99 response time for each API endpoint? (is it even measured)
- What are the 5 slowest endpoints? Why are they slow? (N+1 query, missing index, external API wait, large payload)
- Are payload sizes reasonable? (1MB+ response = missing pagination or field selection)
- Are there endpoints returning unnecessary data? (fields the client doesn't use: over-fetching)
- Are there endpoints returning insufficient data? (requiring the client to make a second request: under-fetching)
- Is compression enabled? (gzip/brotli: especially for large JSON responses)
- Is connection reuse in place? (HTTP keep-alive, connection pooling)

## 2. Resilience Tests

- How does the API behave under load? (has load testing been done: k6, Artillery, Locust results)
- What is the breaking point? (how many concurrent requests = service degradation)
- Is there graceful degradation? (at breaking point, does it return 503 + Retry-After instead of 500)
- Is rate limiting response correct? (429 + X-RateLimit-Remaining + X-RateLimit-Reset headers)
- Is timeout behavior correct? (appropriate timeout response to client vs dropping connection)
- What happens when a large payload is sent? (returns 413 or consumes memory and crashes)
- Are concurrent requests updating the same resource handled correctly? (optimistic locking, ETag, 409 Conflict)

## 3. Contract Testing

- Is the OpenAPI/Swagger definition present and UP TO DATE? (does it match the code)
- Are there contract tests? (Pact, Dredd, Schemathesis: on both producer and consumer side)
- Are breaking changes automatically detected? (field deletion, type change, required field addition)
- Do non-backward-compatible changes require version bumps?
- Is the API response schema validated? (fuzz testing with random data in test environment)
- Is a mock/stub server available? (for consumer teams to develop independently)

## 4. API Lifecycle

- Are deprecated endpoints marked? (Deprecated header, documentation)
- Are usage metrics collected? (which endpoint is called how much: detecting dead endpoints)
- Is there an API change notification process? (how are consumer teams informed)
- Is an error budget defined? (SLO: 99.9% availability = 43 minutes downtime per month)

## Shared Audit Rules

Use the shared verification, ID management, output format, and report-writing rules from `../SKILL.md`.
