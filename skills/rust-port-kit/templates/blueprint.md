# Port blueprint: <project name>

## 1. Legacy audit

- Language and build system:
- Size (files and lines, from a command that ran):
- Entry points and how the program is run:

### Latent bugs and undefined behaviour

| File and line | Problem | What the port does |
|---------------|---------|--------------------|
| `path/file.c:123` | Reads an uninitialized value | Initializes it, and the report names the change |

## 2. Target crate layout and mapping

| Legacy file and symbol | Rust module and item | Change |
|------------------------|----------------------|--------|
| `src/engine.c::step` | `src/engine.rs::step` | Mutable global replaced by an argument |

## 3. API changes at call sites

For each important call site, show the legacy call and the Rust call side by side, taken from real code.

## 4. Verification plan

- Golden outputs and the seeds or inputs that produce them:
- Hostile inputs to test:
- Epsilon for floating-point output, and the reason for it:

## 5. Performance plan

- Workload used for every stage:
- Stages to measure: legacy, safe Rust, profile-guided build:

## 6. Phases and open questions

1. Phase one:
2. Phase two:

Open questions:
