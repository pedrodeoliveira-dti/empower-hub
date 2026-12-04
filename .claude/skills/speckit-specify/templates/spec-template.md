# Specification: ADO-[ID] [TITLE]

**Work Item**: [ADO-[ID]](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/[ID]) · [TYPE]
**Stack**: [iOS | Android | Mockoon] · **Branch**: `[feature|bugfix|spike]/ADO-[ID]-[slug]`
**Source**: [pbi.md](pbi.md) (fetched [DATE])
**Created**: [DATE] · **Status**: Draft

## Bug Details *(Bug only — remove for other work item types)*

- **Current behavior**: [What happens today] [Source: ADO-[ID] — Repro Steps]
- **Expected behavior**: [What should happen instead] [Source: …]
- **Repro steps**:
  1. [Step from the work item]
- **Environment**: [App version, OS / device, account or role — only what the work item states]

## User Scenarios & Testing *(mandatory)*

<!--
  Prioritize user stories as journeys ordered by importance (P1 = most critical).
  Each story must be INDEPENDENTLY TESTABLE: implementing only that story still
  delivers a viable slice of value.
-->

### User Story 1 - [Brief Title] (Priority: P1)

[Describe this user journey in plain language]

**Why this priority**: [Value, and why this priority] [Source: ADO-[ID] — …]

**Independent Test**: [How this story alone is tested, and what value it delivers]

**Acceptance Scenarios**:

1. **Given** [initial state], **When** [action], **Then** [expected outcome]
2. **Given** [initial state], **When** [action], **Then** [expected outcome]

---

[Add more user stories as needed, each with a priority]

### Edge Cases

- What happens when [boundary condition]?
- How does the app handle [error, offline, empty or permission-denied state]?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The app MUST [specific capability]
- **FR-002**: Users MUST be able to [key interaction]
- **FR-003**: The app MUST [behavior] [NEEDS CLARIFICATION: specific question]

### Key Entities *(include only if the work item involves data)*

- **[Entity]**: [What it represents, key attributes, relationships, without implementation]

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: [Measurable, technology-agnostic outcome]
- **SC-002**: [Measurable, technology-agnostic outcome]

## Third-Party Contract Impact *(include only if an API or Mockoon route is touched)*

- **Consumers**: [MyIsn.iOS | MyIsn.Android | Mockoon | other]
- **Change**: [Additive | Breaking]: [before → after, in behavior terms]
- **Mockoon**: [Route that must mirror the contract, or "not affected"]

## Security & Privacy Considerations *(include only if the work item touches login/session, Jumio/identity verification, the ISN ID wallet, geolocation, documents/certificates, worker forms, or personal data)*

<!-- Behavior terms only: what must never be shown, stored, logged or sent, and to whom.
     Verified manually in /speckit-finish (security-review skill); never by a scanner. -->

- [What must be protected, and the observable rule, e.g. "The ISN ID QR code is never shown on a locked screen"] [Source: …]

## Assumptions

<!-- Only assumptions with a source. Anything unsourced goes to Open Questions. -->

- [Assumption] [Source: ADO-[ID] — field | comment by [name], [date] | Rev [n]]

## Out of Scope

- [Explicitly excluded behavior] [Source: …]

## Open Questions

- [Question that the work item does not answer, and why it matters]
