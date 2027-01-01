# Task Flows and Information Architecture

Use this reference when users are lost, navigation is overloaded, pages compete, or the product structure does not match user goals.

## Define top tasks

Collect or infer the 3–5 tasks that matter most. For each:

| Field | Example |
|---|---|
| User | New patient, returning customer, admin, first-time buyer |
| Goal | Book appointment, compare plan, reorder, invite teammate |
| Entry point | Search ad, app home, email link, settings |
| Success signal | Confirmation, booking ID, activated workspace, receipt |
| Critical steps | Search → choose → details → form → confirm |
| Failure points | No availability, unclear price, login required, form error |
| Evidence | Analytics, support tickets, recordings, interviews, advisory |

Do not invent task volumes. If no research exists, label the task list `advisory` and recommend validation.

## Map the flow

Use a simple flow:

```text
Entry → Orientation → Decision/Input → Confirmation → Success/Recovery
```

For each step record:

- screen/URL;
- user action;
- system response;
- required information;
- next action;
- possible error;
- recovery path;
- state after completion.

### Happy path

The shortest credible route to success.

### Error path

Validation, failed payment, no results, permission denied, network timeout, session expiry.

### Recovery path

How the user returns to safety without losing entered data.

## IA audit

### Navigation labels

- Use user language, not org-chart labels.
- Labels should predict destination content.
- Avoid clever labels for primary navigation.
- Group by user goal or object, not internal team structure.

### Navigation structure

Check:

- primary nav has a small number of stable destinations;
- current location is visible;
- back behavior is predictable;
- deep links open the correct screen/state;
- breadcrumbs reflect hierarchy on web;
- mobile navigation does not hide essential actions behind ambiguous menus;
- bottom navigation has at most roughly five top-level destinations;
- desktop sidebars support scanning, expansion, active state, and collapse where needed.

### Findability

- Search is available for large catalogs/content sets.
- Search placeholder suggests real content types.
- Filters and facets use understandable values.
- Empty search results offer corrections, popular options, or a next action.
- Related items and recent items reduce recall burden.

### Orientation

Every screen should answer:

1. Where am I?
2. What can I do here?
3. What happened before?
4. What happens next?

## IA deliverables

### Sitemap

```text
Home
├── Solutions
│   ├── For clinics
│   └── For home services
├── Pricing
├── Resources
└── Account
    ├── Billing
    ├── Team
    └── Integrations
```

### Flow map

Use Mermaid when the output supports it:

```mermaid
flowchart TD
  A[Landing page] --> B[Choose service]
  B --> C[Select time]
  C --> D[Enter details]
  D --> E{Valid?}
  E -- No --> D
  E -- Yes --> F[Confirmation]
  F --> G[Calendar invite / SMS]
```

### Navigation recommendation table

| Current label/structure | Problem | Proposed label/structure | Evidence |
|---|---|---|---|
| “Solutions” | Users do not know it contains pricing | “Services & pricing” | Advisory / recording |

## Common IA failures

- Every department gets a top-level nav item.
- Primary actions are buried in menus.
- Multiple pages target the same user intent.
- Back button exits a multi-step form and loses data.
- Filters use internal codes.
- Search results are not grouped or filtered.
- Mobile menu duplicates desktop without prioritizing tasks.
- Dashboards expose every feature instead of the user's current job.

## Validation

- First-click test: where users click for a task.
- Tree test: can users find a category in the IA without visual design?
- Usability test: observe completion and hesitation.
- Analytics: entry/exit pages, search terms, funnel drop-off.
- Support tickets: language users use when lost.
