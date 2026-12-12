# M4 Design Investigation Record

## Product Slice
Memory Bank and Curator Retrieval. The curator creates practice sets with up to 10 problems, learners complete the problems, and the curator can retrieve the learner's results and specific missed problems.

## Initial Question
How should the system store practice sets, learner attempts, and session results so the curator can retrieve which problems the learner missed

## Planned Evidence
Module 4 Investigation Brief.    Lab Evidence Record.    Requirements and acceptance criteria.    M3 Product Backlog.    Memory Bank and Curator Retrieval Lab.

## Evidence Actually Used
- Use-case boundary / actor-goal framing
- Behavior/state flow and two-attempt simulation
- Data-model/schema and Memory Bank constraint stress tests
- Interface/wireframe comparison and state audit
- Design complication and critique

## Findings
### Use-Case Boundary / Question Framing
How can the system preserve each attempt so the curator can tell whether the learner answered correctly on the first try, second try, or missed the problem?

### Behavior / State
The system needs to track the attempt number and answer status so it knows when to allow another attempt and when to reveal the correct answer.

### Data / Persistence
The model showed that storing only a final score would not tell the curator which problems the learner missed. Separate Attempt records are needed to preserve each answer and attempt number.

### Memory Bank Constraint
The system needs to enforce the 10-problem limit outside the interface. Otherwise, another interface could bypass the rule. The storage layer should also protect the limit when the database is implemented.

**Constraint boundary selected:** logic

### Interaction
I realized that a final score is not enough for the curator. The system needs to preserve the learner's session and individual problem attempts so the curator can review specific missed problems later.

## Layer Boundary Notes
**Business behavior that should remain outside the interface:**
The two-attempt rule, answer checking, feedback outcome, and answer-reveal decision should live in the business logic. The interface should only receive the result and display it.

**Data that can be stubbed now:**
Practice sets, problems, learners, sessions, and attempts can be stored in temporary lists and dictionaries. The data layer can later be replaced with JSON or a database without putting storage code inside the business logic.

## New Complication
**Response:** Revise state boundary

The learner's first attempt needs to be saved before the program closes. Otherwise, the system could lose the information needed to continue the practice session or report the learner's activity later. Attempt information should be stored outside the interface so it can be retrieved when needed.

## Build-Readiness Decision
**Disposition:** Revise

**Design decision:**
The Memory Bank and Curator Retrieval design is workable, but the attempt and session information must be preserved outside the interface. The 10-problem limit will be enforced through business logic with storage support.

## Revision From Initial Thinking
Initially, I focused on creating practice sets and recording final scores. The investigation showed that separate Attempt records and persistent session information are needed to retrieve specific missed problems.

## Tradeoff Accepted
The design requires more records and additional logic, but it provides better tracking and supports future retrieval.

## Unresolved Uncertainty
It is not yet clear whether learners must be able to resume an unfinished session after closing the program or what permissions multiple curators should have.

## Next Question
How should unfinished sessions be retrieved and resumed while protecting the learner's saved attempt history?

## Three-Layer Prototype Bridge
How should unfinished sessions be retrieved and resumed while protecting the learner's saved attempt history?

## Trace Back to Product Work
The design connects to the requirement to preserve learner practice activity and allow later retrieval. It also supports the backlog items for retry after an incorrect response and recording learner activity.
