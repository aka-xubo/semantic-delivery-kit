---
version: beta
name: Semantic Delivery Proof Chain
description: Anthropic-inspired editorial explainer for the relationship between business ontology, AC-driven TDD implementation, and development verification.
colors:
  background: "#F5F1E8"
  surface: "#FFFDF8"
  text: "#181817"
  mutedText: "#68655F"
  border: "#C9C3B7"
  accent: "#D85B3F"
  ontology: "#397A64"
  ontologySoft: "#E5EFE9"
  verify: "#486A92"
  verifySoft: "#E6EDF4"
  tdd: "#765B8F"
  tddSoft: "#EEE8F2"
typography:
  display: "Georgia, Times New Roman, serif"
  body: "Arial, Helvetica, sans-serif"
  mono: "SFMono-Regular, Consolas, Liberation Mono, monospace"
spacing:
  xs: "6px"
  sm: "10px"
  md: "18px"
  lg: "28px"
  xl: "48px"
radii:
  sm: "2px"
  md: "6px"
shadows:
  panel: "0 10px 30px rgba(24, 24, 23, 0.06)"
motion:
  fast: "160ms"
  normal: "360ms"
  slow: "720ms"
---

# Semantic Delivery Proof Chain Design System

## Overview

The page is an editorial systems diagram, not a product landing page. It explains how three independent Skills form one delivery proof chain without merging their responsibilities:

```text
Business Ontology
-> Verify defines and freezes an AC
-> AC-driven TDD implements real code and runs tests
-> Verify reviews the evidence semantics and issues the verdict
```

The strongest message is that TDD does not define business meaning or acceptance criteria, and a passing test does not independently mean the requirement has passed verification.

## Information Architecture

### First Viewport

- Keep the restrained top bar, editorial heading, view switch, and immediate explanatory diagram.
- Update the headline and supporting copy to name ontology, AC-driven TDD, and Verify.
- Preserve the two views: `关系总览` and `员工调入示例`.

### Relationship Overview

Use a four-phase horizontal flow on desktop:

```text
01 Business Ontology
-> 02 Verify / Define
-> 03 AC-driven TDD / Execute
-> 04 Verify / Judge
```

The two Verify phases use the same blue visual identity and must be visibly labeled as two modes of the same Skill, not two independent systems.

- `Business Ontology`: confirmed objects, properties, values, and relations.
- `Verify / Define`: REQ, atomic AC, baseline action, and `FROZEN` baseline.
- `AC-driven TDD / Execute`: AC-to-test mapping, RED-GREEN-REFACTOR, real production code, and final test result.
- `Verify / Judge`: semantic evidence review and `PASS / FAIL / UNVERIFIED` verdict.

The connection from TDD to the final Verify phase is labeled `test result + code references + AC trace`. This is evidence submission, not an automatic pass signal.

### Employee Transfer Example

Expand the current example from two columns into a compact proof chain:

1. Confirmed ontology defines Employee, Department, and `belongsToDepartment`.
2. Verify freezes `BASELINE-001@1 / AC-001` and defines `TransferEmployee` as a baseline action.
3. TDD maps Participants, Preconditions, Action, and Expected Outcome into Arrange, Act, and Assert.
4. GREEN comes from real production code such as `EmployeeService.TransferEmployee`, not a mocked Service.
5. Final test output and code references return to Verify.
6. Verify checks whether the passing test semantically proves the AC before issuing a verdict.

Do not turn this example into a full code tutorial. Show only the critical test call, assertion, production symbol, and evidence references.

## Supporting Sections

### Responsibility Boundary Band

Replace the two-column boundary with three columns:

- `Business Ontology answers`: what exists, what values mean, and how objects relate.
- `AC-driven TDD answers`: how one frozen AC is implemented through test-first real code.
- `Verify answers`: what must be proven and whether submitted evidence proves it.

Make the forbidden ownership transfers explicit:

- Ontology does not define Action, AC, tests, or code bindings.
- TDD does not create ontology entries, change AC, design API protocols, or issue verdicts.
- Verify does not use a bare `Tests passed` message as sufficient proof.

### Delivery Sequence

Use seven compact steps:

1. Read sources.
2. Propose ontology.
3. Human confirms and publishes ontology.
4. Verify defines and freezes one AC.
5. TDD performs RED-GREEN-REFACTOR and implements real code.
6. TDD submits final test results, test references, production code references, and AC trace.
7. Verify performs AC-focused semantic review and issues `PASS / FAIL / UNVERIFIED`.

On mobile, preserve the same semantic order vertically.

## Components

- Panels have thin borders, 6px radius, and minimal shadow.
- Ontology uses green accents; Verify uses blue; TDD uses restrained violet; human confirmation and warnings use coral.
- Do not create a nested card for every phase. Use one framed flow surface with compact phase panels and connector labels.
- Repeated semantic items are compact rows, not nested cards.
- Code-like references use monospace text and visible version identifiers.
- TDD status chips may show `RED`, `GREEN`, and `REFACTOR`, but they describe method discipline, not persisted execution history.
- Evidence should appear as a compact bundle containing test result, test reference, production reference, and AC trace.

## Layout

- Desktop primary flow is left-to-right across four phases. Use responsive grid constraints so phase labels and evidence references do not resize the layout.
- At narrower desktop widths, allow the final Verify phase to wrap to a second row while preserving connector order.
- Mobile flow is top-to-bottom with clear numbered phases and downward connectors.
- Use full-width bands for supporting explanations; avoid decorative section cards.
- Keep a visible hint of the responsibility boundary section below the first viewport on common desktop and mobile sizes.

## Motion

- A small signal travels forward through ontology, frozen AC, TDD, and evidence submission.
- The signal must pause visually at the final Verify phase to reinforce that judgment is separate from test execution.
- Hover raises only the primary phase panels by 2px.
- Respect `prefers-reduced-motion`.

## Content Rules

- Use `dev-ac-tdd` as the TDD Skill name where exact naming matters.
- Use `FROZEN baseline`, `ac_ref`, `action_ref`, `code reference`, and `test result` as visible traceability terms.
- State that GREEN requires real production code.
- State that Repository implementation is determined by project composition and is not the central proof claim.
- Explain Verify's code inspection as an AC-focused semantic review, not a general code quality review.
- Keep the distinction between dynamic evidence and semantic judgment visible:

```text
TDD test result = the test executed and passed
Verify semantic review = the test and code path actually prove the AC
```

## Do

- Keep the strongest message factual: ontology defines meaning; Verify freezes and judges the promise; TDD implements the promise and submits evidence.
- Show both human confirmation and baseline freezing as explicit gates.
- Show that Verify appears before and after TDD in different modes.
- Keep exact ontology, baseline, AC, Action, test, and code references visible in the example.
- Preserve the existing editorial density and warm paper-like foundation.

## Don't

- Do not imply that ontology defines commands, actions, acceptance criteria, tests, or code bindings.
- Do not imply that TDD automatically invokes ontology or Verify.
- Do not imply that TDD designs HTTP APIs or that database integration is always part of the TDD evidence.
- Do not equate GREEN or exit code 0 with an AC `PASS` verdict.
- Do not expand Verify into general style, performance, security, or architecture review.
- Do not use gradients, oversized pills, glass effects, decorative blobs, or nested cards.
- Do not copy Anthropic branding, logo, or marketing copy.
