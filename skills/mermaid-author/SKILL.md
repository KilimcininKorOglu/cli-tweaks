---
name: mermaid-author
description: >
  Writes Mermaid diagrams for markdown documentation: flowcharts, sequence,
  entity-relationship, class, state and C4 architecture diagrams, Gantt charts
  and user journeys. Picks the type that answers the question and checks that
  every block parses.
license: MIT
metadata:
  author: KilimcininKorOglu
  version: "1.0.0"
  category: documentation
argument-hint: "[flowchart | sequence | er | class | state | c4 | gantt | journey] <what to diagram>"
---

# Mermaid author

Turns a description of a process, a data model or an architecture into Mermaid source that renders in markdown viewers. The argument names the diagram type and the subject. Without a type, choose one in Phase 1.

## Phase 1: Choose the type from the question

A diagram answers one question. Name the question first, then pick the type.

| Question                                                      | Type      | Starts with                               |
|---------------------------------------------------------------|-----------|-------------------------------------------|
| What happens, and which branch is taken?                      | flowchart | `flowchart TD` or `flowchart LR`          |
| Who calls whom, and in what order?                            | sequence  | `sequenceDiagram`                         |
| Which tables or entities exist and how do they relate?        | er        | `erDiagram`                               |
| Which types exist and how do they depend on each other?       | class     | `classDiagram`                            |
| Which states can this object be in, and what moves it?        | state     | `stateDiagram-v2`                         |
| Which systems, containers and components make up the product? | c4        | `C4Context`, `C4Container`, `C4Component` |
| Which tasks run when, and what blocks what?                   | gantt     | `gantt`                                   |
| What does a person feel and do at each step?                  | journey   | `journey`                                 |

If one diagram needs two questions answered, draw two diagrams. A diagram with more than about twenty nodes answers neither question well. Split it by level (context, container, component) or by phase.

## Phase 2: Write the source

Rules for every type:

- Put one diagram in each code fence marked `mermaid`.
- Use short identifiers (`order`, `pay`) and put the readable text in the label (`order[Create order]`). An identifier is never shown to the reader, so it can stay terse and stable.
- Quote a label that holds punctuation or brackets: `step["Charge card (3 tries)"]`. An unquoted bracket ends the label early.
- Never use the lowercase word `end` as a flowchart node text or identifier. It closes a block. Write `End` or `finish`.
- Comment with `%%` on its own line. Use comments to explain a branch, not to repeat the label.
- Name every edge that leaves a decision. An unlabeled branch forces the reader to guess which condition it carries.
- Keep one direction per diagram. Top to bottom (`TD`) suits steps, left to right (`LR`) suits pipelines and layers.

Take the facts from the source the user points at (code, schema, spec). Do not invent a step, a table or a service to make the picture look complete. Mark a guess in a comment and say so in the reply.

## Type reference

Each example below parses. Adapt the content, not the shape.

### flowchart

```mermaid
flowchart TD
    start([Request received]) --> check{Payload valid?}
    check -->|no| reject[/Return 400/]
    check -->|yes| work[Process order]
    work --> store[(Save order)]
    store --> done([Return 201])
```

Shapes: `[text]` step, `([text])` start or end, `{text}` decision, `[/text/]` input or output, `[(text)]` data store, `((text))` connector. The newer `A@{ shape: rect }` form selects a shape by name when none of these fits.

Group related nodes with `subgraph`. A `direction` line inside a subgraph is ignored when any node of that subgraph links to a node outside it. The subgraph then inherits the direction of the parent diagram.

```mermaid
flowchart LR
    subgraph intake [Intake]
        direction TB
        recv[Receive] --> parse[Parse]
    end
    parse --> route[Route]
```

### sequence

```mermaid
sequenceDiagram
    actor user as User
    participant web as Web app
    participant api as API
    participant db@{ "type": "database" } as Orders DB

    user->>web: Submit order
    web->>+api: POST /orders
    api->>db: Insert order
    db-->>api: Row id
    alt stock available
        api-->>-web: 201 Created
        web-->>user: Show confirmation
    else out of stock
        api-->>web: 409 Conflict
        web-->>user: Show error
    end
```

- `->>` solid line with an arrowhead is a request. `-->>` dotted line with an arrowhead is a reply. `-)` is an asynchronous message that does not wait.
- `+` after the arrow activates the receiver and `-` deactivates it. Every `+` needs a matching `-`.
- `participant name@{ "type": "database" }` draws a database symbol. The type values `boundary`, `collections` and `queue` work the same way.
- Wrap a branch in `alt`/`else`/`end`, a repeat in `loop`, and an optional step in `opt`.

### er

```mermaid
erDiagram
    CUSTOMER ||--o{ ORDER : places
    ORDER ||--|{ ORDER_ITEM : contains
    PRODUCT ||--o{ ORDER_ITEM : "is listed in"

    CUSTOMER {
        uuid id PK
        string email UK
        string name
    }
    ORDER {
        uuid id PK
        uuid customer_id FK
        date placed_on
        string status "pending, paid or shipped"
    }
    ORDER_ITEM {
        uuid order_id PK, FK
        uuid product_id PK, FK
        int quantity
    }
    PRODUCT {
        uuid id PK
        string name
        decimal price
    }
```

Cardinality reads from the entity toward the other side: `||` exactly one, `|o` or `o|` zero or one, `}o` or `o{` zero or more, `}|` or `|{` one or more. `--` is an identifying relationship and `..` a non-identifying one. Keys are `PK`, `FK` and `UK`. Several keys on one attribute are separated by a comma. A comment sits in double quotes at the end of the attribute and cannot contain a double quote itself.

### class

```mermaid
classDiagram
    class Order {
        +UUID id
        +Status status
        +total() Money
    }
    class OrderItem {
        +int quantity
    }
    class PaymentGateway {
        <<interface>>
        +charge(Money) Receipt
    }
    Order "1" *-- "1..*" OrderItem : contains
    Order ..> PaymentGateway : uses
```

`*--` composition, `o--` aggregation, `<|--` inheritance, `..>` dependency, `..|>` realization. Show only the members the reader needs for the question.

### state

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Paid : payment ok
    Pending --> Cancelled : payment failed
    Paid --> Shipped : packed
    Paid --> Refunded : refund approved
    Shipped --> [*]
    Cancelled --> [*]
    Refunded --> [*]

    note right of Paid
        Stock is reserved here
    end note
```

Every state needs a way in. Mark the initial state with `[*] -->` and each final state with `--> [*]`. Name a transition by its trigger, not by the next state.

### c4

```mermaid
C4Context
    title System context of the shop

    Person(buyer, "Buyer", "Orders goods")
    System(shop, "Shop", "Takes and fulfils orders")
    System_Ext(psp, "Payment provider", "Charges cards")

    Rel(buyer, shop, "Places orders", "HTTPS")
    Rel(shop, psp, "Charges cards", "HTTPS")
```

Use `C4Context` for the system and its neighbours, `C4Container` for the deployable parts (`Container`, `ContainerDb`), and `C4Component` for the inside of one container. C4 syntax is not available in every renderer. Render it in the target platform before you commit it, and fall back to a flowchart when it does not render.

### gantt

```mermaid
gantt
    title Release plan
    dateFormat YYYY-MM-DD
    section Build
    Implement      :impl, 2026-01-05, 10d
    Review         :after impl, 3d
    section Ship
    Staging check  :stage, after impl, 2d
    Release        :milestone, after stage, 0d
```

Give every task that another task depends on an identifier, then use `after <id>`. State the date format once with `dateFormat`.

### journey

```mermaid
journey
    title Buying a product
    section Find
      Search the catalog: 4: Buyer
      Read reviews: 3: Buyer
    section Pay
      Enter card details: 2: Buyer
      See confirmation: 5: Buyer
```

Each step has a score from 1 (bad) to 5 (good) and one or more actors.

## Phase 3: Style through frontmatter config

Set the theme in a frontmatter block at the top of the fence. The older `%%{init: ...}%%` directive is replaced by this form. Only the `base` theme accepts custom variables.

```mermaid
---
config:
  theme: base
  themeVariables:
    primaryColor: "#dbeafe"
    primaryTextColor: "#111827"
    primaryBorderColor: "#2563eb"
    lineColor: "#6b7280"
---
flowchart LR
    a[Input] --> b[Process] --> c[Output]
    classDef problem fill:#fee2e2,stroke:#dc2626,color:#111827
    class b problem
```

- Pair every fill with a text color that keeps the text readable. Do not rely on color alone to mark a state. Add a word to the label as well.
- Check a styled diagram in a light and a dark page. Variables that set a light fill usually need a dark text color to stay readable in both.
- Use flat colors. Do not add gradients.

## Phase 4: Verify before you report

Every block must pass a parse check before you report it as done. A diagram that was only read through by eye has not been checked.

Run the parser that matches what is available:

1. Mermaid CLI, when it is installed: save each block to a `.mmd` file and run `mmdc -i block.mmd -o block.svg`. A non-zero exit or an error message means the block is invalid.
2. The `mermaid.parse(text)` function of the Mermaid library, run in a browser page or a script that loads the library. It throws on invalid syntax.
3. If neither tool can run, say so in the reply and list the blocks as unchecked. Do not write that they render.

After parsing, check content, not only syntax:

- Every node has an incoming or outgoing edge, except a deliberate start or end.
- Every decision has all its branches labeled and none leads nowhere.
- Every name in the diagram appears in the source the user pointed at.
- The diagram answers the question from Phase 1.

## Output

Deliver the source in a `mermaid` fence, one fence per diagram, with a one-line caption naming the question it answers. Keep the diagram source in the markdown file, not in an exported image, so it stays reviewable in a diff. Report which blocks parsed and which tool did the check.
