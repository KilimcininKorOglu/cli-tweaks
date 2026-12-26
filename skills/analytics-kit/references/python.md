# Python client libraries

The Admin API and the Data API use two packages. Read only the section of the mode that you run.

## Admin API

Package: `google-analytics-admin`. Credentials: Application Default Credentials, as the main skill file describes.

The unversioned import `google.analytics.admin` is the `v1alpha` client. Import `google.analytics.admin_v1beta` for the stable version, as the example does. For `v1alpha`, import `google.analytics.admin_v1alpha`.

### Check the Python requirement

Read the minimum Python version of the package and compare it with `python3 --version`:

```bash
curl -s https://pypi.org/pypi/google-analytics-admin/json | python3 -I -c 'import sys, json; print(json.load(sys.stdin)["info"]["requires_python"])'
```

### Install

Use a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install google-analytics-admin
```

If `pip` is not available, tell the user. Do not install Python.

### Example

Lists every account that the signed-in user can see, with its properties:

```python
from google.analytics.admin_v1beta import AnalyticsAdminServiceClient
from google.analytics.admin_v1beta.types import ListAccountSummariesRequest


def list_account_summaries() -> None:
    client = AnalyticsAdminServiceClient()
    request = ListAccountSummariesRequest()

    for summary in client.list_account_summaries(request=request):
        print(f"{summary.display_name} {summary.account}")
        for prop in summary.property_summaries:
            print(f"  {prop.display_name} {prop.property}")


if __name__ == "__main__":
    list_account_summaries()
```

## Data API

Package: `google-analytics-data`. Credentials: Application Default Credentials, as the main skill file describes.

### Check the Python requirement

Read the minimum Python version of the package and compare it with `python3 --version`:

```bash
curl -s https://pypi.org/pypi/google-analytics-data/json | python3 -I -c 'import sys, json; print(json.load(sys.stdin)["info"]["requires_python"])'
```

### Install

Use a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install google-analytics-data
```

If `pip` is not available, tell the user. Do not install Python.

### Example

```python
from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import (
    DateRange,
    Dimension,
    Metric,
    RunReportRequest,
)


def run_report(property_id: str) -> None:
    client = BetaAnalyticsDataClient()
    request = RunReportRequest(
        property=f"properties/{property_id}",
        dimensions=[Dimension(name="city"), Dimension(name="date")],
        metrics=[Metric(name="activeUsers"), Metric(name="sessions")],
        date_ranges=[DateRange(start_date="28daysAgo", end_date="today")],
    )
    response = client.run_report(request)

    for row in response.rows:
        city, date = (value.value for value in row.dimension_values)
        users, sessions = (value.value for value in row.metric_values)
        print(f"{city} {date} users={users} sessions={sessions}")


if __name__ == "__main__":
    run_report("PROPERTY_ID")
```
