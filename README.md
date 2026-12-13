# Website Uptime Automation

A beginner-friendly Python + Flask prototype for the AI Automations assessment.

## What it demonstrates

- Polls a **local mock endpoint** (`/mock/health`).
- Uses a workflow with trigger, validation, transformation, decision and logged output.
- Simulates UP (HTTP 200) and DOWN (HTTP 503) responses.
- Deduplicates repeated failure alerts during one incident.
- Detects recovery and allows a new alert if a later incident occurs.
- Uses bounded retries (maximum 3 attempts).
- Uses a mock notification connector and a human approval/rejection step.
- Records events in `logs/uptime_logs.csv`.
- Rejects invalid synthetic events.

No real company, website, email, messaging service or external action is contacted.

## Requirements

- Python 3.10 or newer
- VS Code (recommended)
- Internet is needed only to install the Python packages the first time.

## Setup on Windows

1. Extract the ZIP file.
2. Open the extracted `website_uptime_automation` folder in VS Code.
3. Open **Terminal → New Terminal**.
4. Create a virtual environment:

   ```bash
   py -m venv .venv
   ```

5. Activate it:

   ```bash
   .venv\\Scripts\\activate
   ```

6. Install packages:

   ```bash
   py -m pip install -r requirements.txt
   ```

7. Run the application:

   ```bash
   py app.py
   ```

8. Open this address in your browser:

   `http://127.0.0.1:5000`

## Setup on macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 app.py
```

Then open `http://127.0.0.1:5000`.

## How to demonstrate the workflow

1. On first load, the dashboard checks the local mock website.
2. Click **Set website DOWN**. A failure should be detected and one alert should appear.
3. Keep the website DOWN and click **Check now** several times. The log should show `DUPLICATE_SUPPRESSED`, not a new alert each time.
4. Click **Set website UP**. The log should show `RECOVERY`.
5. Click **Set website DOWN** again. A new incident and a new alert should be created.
6. Click **Approve (simulate)** or **Reject**. Approval only prints a mock notification in the terminal; it does not send anything externally.
7. Click **Run invalid-event test** to demonstrate validation.
8. Click **Download CSV** to export the log.

## Workflow mapping

| Assessment term | Implementation |
|---|---|
| Trigger | Dashboard polling calls `/api/check` |
| Local mock endpoint | `/mock/health` |
| Validation | `UptimeMonitor.process_event()` checks required fields and types |
| Transformation | HTTP status code becomes `UP` or `DOWN` |
| Decision | Incident state determines alert creation, suppression or recovery |
| Logged output | CSV file in `logs/` |
| Mock connector | Approval prints a simulated notification |
| Bounded retries | `max_retries=3` in `monitor.py` |
| Human approval | Approve/reject buttons for pending alerts |

## Important note about the response time

The prototype records `response_time` as `null` because response-time measurement is not needed for the required acceptance checks. The field is included in the event schema and validated.

## Before submission

- Run the demo from a clean start.
- Check that `logs/uptime_logs.csv` contains the expected events.
- Add your own name and assessment details to the presentation/implementation notes.
- Do not commit virtual-environment folders or real secrets to GitHub.
