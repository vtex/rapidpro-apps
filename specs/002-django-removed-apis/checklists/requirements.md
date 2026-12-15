# Engineering Spec Quality Checklist: Replace Django 4.0 and 4.1 APIs removed from weni-rp-apps

**Purpose**: Validate the engineering spec before planning or implementation
**Created**: 2026-12-15
**Feature**: [spec.md](../spec.md)

## Origin

- [x] Product Spec is `none`, and the origin section matches the format required by the constitution, field for field
- [x] Problem and acceptance criteria are concrete and observable
- [x] Every acceptance criterion maps to a test in this repository

## Technical Completeness

- [x] Scope in this repository is bounded, and what other repos own is named
- [x] Current state references real paths in this codebase
- [x] Technical approach names the components affected and the flow between them
- [x] Every changed public interface appears in Contracts with its SemVer impact
- [x] Backward compatibility or a deprecation path is stated for each breaking change
- [x] Data model and migration reversibility are covered, or the feature persists nothing
- [x] Peak load is declared as a peak, with its window
- [x] Observability states what is logged, with which context, and which correlation identifier
- [x] Failure handling states timeouts, retriable failures, bounds and idempotency
- [x] The trust boundary and the server-side authorization check are identified

## Verifiability

- [x] Every success or acceptance criterion maps to a test in this repository
- [x] Flow coverage covers complete use cases, not only isolated methods
- [x] Failure paths are covered, not only the success path
- [x] Rollout and rollback are described, and rollback is safe

## Constitution

- [x] Every principle this feature touches has a row in Constitution Alignment
- [x] Every departure from a MUST is justified in the spec, not left to the code
- [x] No obligation of the constitution is left as an unfilled placeholder

## Notes

- Iteration 1: all items pass.
- The spec persists nothing, so `Data Model and Migrations` was removed. Peak load is the host's existing production peak, with zero added resolver work, in the production hour Flows already sizes for.
- AC-4 and AC-5 are pull-request checks (`django-upgrade --skip django_urls`, diff guard), mapped in Test Strategy the same way spec 001 maps its diff guard. AC-1, AC-2 and AC-3 map to `UrlRoutesParityTest`, `AppConfigParityTest`, `DeprecationBaselineTest` and `WarningFilterTest`.
- No `[NEEDS CLARIFICATION]` markers. The `django_urls` → `path()` conflict is recorded as D-1, not left open: the scope forbids that rewrite, and the acceptance command skips that fixer.
- No Product Spec, so there is no divergence.
