# Implementation Notes – Website Uptime Automation

## 1. Overview
This project is a standalone prototype that monitors a locally hosted mock website endpoint. It demonstrates automated polling, input validation, transformation, decision-making, alert deduplication, recovery detection and execution logging.

## 2. Tools and technologies
- Python: application and workflow logic.
- Flask: local web application and mock endpoint.
- Requests: HTTP polling of the local endpoint.
- HTML, CSS and JavaScript: dashboard and user controls.
- CSV: persistent execution log.
- Git/GitHub: source-code version control and submission.

## 3. Workflow
1. Trigger: the dashboard calls the check route automatically every 10 seconds.
2. Poll: the monitor requests the local `/mock/health` endpoint.
3. Bounded retry: failed requests or server-error responses are retried up to three times.
4. Validation: required event fields and data types are checked.
5. Transformation: HTTP 200 is normalized to UP; other responses are normalized to DOWN.
6. Decision: the monitor creates one alert when a new failure incident begins, suppresses duplicate alerts while the incident continues, and records recovery when the endpoint returns to UP.
7. Human approval: a pending alert can be approved or rejected. Approval invokes only a mock connector.
8. Logging: workflow outcomes are appended to a CSV file.

## 4. Testing plan and expected results
| Test | Action | Expected result |
|---|---|---|
| Normal | Set mock website UP and check | UP status; health-check log |
| Failure | Set mock website DOWN and check | DOWN status; one pending alert |
| Duplicate | Check repeatedly while DOWN | Duplicate suppressed; no new alert |
| Recovery | Set mock website UP and check | Recovery log; incident closed |
| New incident | Set DOWN after recovery | A new alert is created |
| Invalid input | Run invalid-event test | Event rejected and validation log added |
| Approval | Approve a pending alert | Mock notification printed; no external message |
| Retry | Poll while endpoint returns HTTP 503 | At most three attempts |

## 5. Safety and scope
The prototype contacts only its own local Flask endpoint. It does not integrate with a real company, external website, email provider or messaging service. The approval action is simulated. No credentials are required.
