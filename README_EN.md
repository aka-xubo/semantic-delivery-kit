# Semantic Delivery Kit

Define a shared business language with ontology, freeze delivery promises with acceptance criteria, and implement those promises through TDD with reviewable evidence.

[中文](./README.md)

Semantic Delivery Kit is a composable set of Agent Skills that connects business semantics, acceptance criteria, code implementation, and delivery evidence into one traceable proof chain.

It does not treat a passing test as automatic proof that a user requirement has been satisfied. Test results are evidence; the final verdict must still be made against a frozen acceptance baseline.

## Why Semantic Delivery Kit

AI coding workflows can generate code, run tests, and report success while still leaving critical gaps:

- Business terms may carry different meanings across requirements, code, and tests.
- Acceptance criteria may be coupled to APIs, class names, or UI details instead of business outcomes.
- A test can pass without proving that the test covers the user's actual request.
- Requirements, acceptance criteria, tests, production code, and verdicts may lack reviewable traceability.

> A passing test proves that the test executed successfully. It does not, by itself, prove that the requirement has been satisfied.

## How It Works

```mermaid
flowchart LR
    A["Business sources"] --> B["Business Ontology<br/>Define semantics"]
    B -->|"confirmed ontology"| C["Dev Verify / Define<br/>Freeze an AC"]
    C -->|"frozen baseline + ac_ref"| D["Dev AC TDD<br/>Implement one AC"]
    D -->|"test result + code references + AC trace"| E["Dev Verify / Judge<br/>Review evidence"]
    E --> F["PASS / FAIL / UNVERIFIED"]
```

The workflow contains two explicit human gates:

1. Ontology candidates become versioned `CONFIRMED` entries only after item-by-item human approval.
2. REQs and ACs become a formal `FROZEN` baseline only after explicit user confirmation.

## Included Skills

### `business-ontology`

Extracts and maintains versioned project business ontology from requirements, policies, meeting notes, issues, web pages, and engineering materials.

It defines Domain, Object Type, Property, Value Type, Link Type, sources, status, versions, and human confirmation. It does not define Actions, ACs, tests, or code bindings.

### `dev-verify`

Defines REQ/AC acceptance baselines from confirmed ontology and judges whether structured evidence proves the requested business outcome.

It distinguishes an explicit mismatch from missing proof. A successful command or green test is never accepted as sufficient evidence on its own.

### `dev-ac-tdd`

Consumes confirmed ontology and one AC from a frozen baseline, then implements that AC through RED-GREEN-REFACTOR using real production code.

It submits test results, test references, production code references, and AC traceability. It does not create ontology, modify ACs, or issue the final verdict.

## Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/aka-xubo/semantic-delivery-kit.git
cd semantic-delivery-kit
```

### 2. Install the Skills

Copy the three directories into the Skills directory used by your Agent. The target Agent must be able to discover directories containing `SKILL.md`.

```bash
export AGENT_SKILLS_DIR="<your-agent-skills-directory>"

cp -R business-ontology "$AGENT_SKILLS_DIR/"
cp -R dev-verify "$AGENT_SKILLS_DIR/"
cp -R dev-ac-tdd "$AGENT_SKILLS_DIR/"
```

For OpenAI Codex, the default can be expressed as:

```bash
export AGENT_SKILLS_DIR="${CODEX_HOME:-$HOME/.codex}/skills"
```

### 3. Start with a business request

```text
After an employee is transferred to a new department, the employee belongs
to the new department and no longer belongs to the original department.
```

Ask the Agent to proceed in order:

```text
1. Use business-ontology to propose ontology candidates.
2. Publish the required ontology after item-by-item confirmation.
3. Use dev-verify to define the REQ and atomic ACs.
4. Freeze the acceptance baseline after confirmation.
5. Use dev-ac-tdd to implement AC-001 and prepare evidence.
6. Use dev-verify to judge AC-001 and its REQ from that evidence.
```

## Complete Example

The runnable [employee transfer example](./examples/employee-transfer/) contains:

- The original requirement and human confirmation records.
- A validated `organization@1.0.0` ontology release.
- `BASELINE-001@1` with one frozen AC.
- Runnable Go production code and behavior test.
- AC-to-test and code traceability.
- A structured TDD evidence package.
- An independent Verify verdict.

Run it from the repository root:

```bash
python3 business-ontology/scripts/validate_ontology.py \
  examples/employee-transfer/ontology

cd examples/employee-transfer/implementation
go test ./...
```

## Input and Output Contracts

| Stage | Main input | Main output | Human gate |
|---|---|---|---|
| Ontology / Propose | Business sources and existing ontology | Candidate change set and open questions | Review each candidate |
| Ontology / Publish | Confirmed change set | Exact-version `CONFIRMED` references | Approve publication |
| Verify / Define | User request and confirmed ontology | REQ, atomic ACs, baseline Actions | Confirm and freeze baseline |
| AC TDD / Execute | `baseline_ref`, one `ac_ref`, ontology slice, codebase | Test results, code references, AC trace | No new business semantics |
| Verify / Judge | Frozen baseline, evidence, original artifacts | AC verdict, REQ summary, evidence gaps | Review evidence when needed |

Complete schemas and examples are located under each Skill's `references/` directory.

## Design Principles and Boundaries

- Business semantics must have traceable sources.
- AI may propose ontology, but only humans can confirm it.
- Formal verification requires a frozen acceptance baseline.
- `dev-ac-tdd` implements one AC at a time.
- GREEN does not equal PASS.
- Missing evidence produces `UNVERIFIED`, not `FAIL`.
- Each Skill stays within its own responsibility boundary.

```text
Business Ontology defines business meaning.
Dev Verify defines and judges the delivery promise.
Dev AC TDD implements the promise and submits evidence.
```

## Project Structure

```text
semantic-delivery-kit/
├── README.md
├── README_EN.md
├── business-ontology/
├── dev-verify/
├── dev-ac-tdd/
├── examples/
│   └── employee-transfer/
└── docs/
    └── semantic-delivery-proof-chain.md
```
