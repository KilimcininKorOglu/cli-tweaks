---
name: analytics-reporting-kit
description: >
  Builds Google Analytics reports with the Data API: it enables the API in
  the Cloud project, sets up Application Default Credentials, installs the
  client library for the project language, runs a report request and checks
  that the metrics and dimensions can be queried together.
license: MIT
metadata:
  author: KilimcininKorOglu
  version: "1.0.0"
  category: analytics
argument-hint: "[report description]"
disable-model-invocation: true
---

# Google Analytics Data API

Reads report data from a Google Analytics 4 property through the Data API `v1beta`, the version that every client library in this skill uses. The argument is a short description of the report. This skill does not cover the Admin API or the tracking code of a site or an app.

## Process

1. Find the project language.
2. Enable the API.
3. Authenticate.
4. Install the client library.
5. Write the report request.
6. Check the fields.
7. Report.

## 1. Find the project language

| File | Language | Reference |
|------|----------|-----------|
| `requirements.txt`, `pyproject.toml` | Python | [references/python.md](references/python.md) |
| `package.json` | Node.js | [references/nodejs.md](references/nodejs.md) |
| `go.mod` | Go | [references/go.md](references/go.md) |
| `pom.xml`, `build.gradle` | Java | [references/java.md](references/java.md) |
| `composer.json` | PHP | [references/php.md](references/php.md) |
| `*.csproj` | .NET | [references/dotnet.md](references/dotnet.md) |
| `Gemfile` | Ruby | [references/ruby.md](references/ruby.md) |

When no file decides it, ask the user with `AskUserQuestion`. Read the reference of the chosen language before you write any code.

Ask for the numeric property ID. The request names the property in the form `properties/<numeric ID>`, as in the reference example `properties/1234`.

## 2. Enable the API

Enabling a service changes the Cloud project. Show the active project and ask for confirmation before you enable it:

```bash
gcloud config get-value project
gcloud services enable analyticsdata.googleapis.com --quiet
gcloud services list --enabled --filter="analyticsdata.googleapis.com"
```

If `gcloud` is not installed, tell the user. Do not install it.

## 3. Authenticate

The documented way for a local run is Application Default Credentials with the two scopes below:

```bash
gcloud auth application-default login --scopes="https://www.googleapis.com/auth/cloud-platform,https://www.googleapis.com/auth/analytics.readonly"
```

The Google account that signs in needs read access to the Analytics property. A service account is another documented option. The Data API quickstart gives no steps for granting a service account access to a property, so read the quickstart before you use one:

https://developers.google.com/analytics/devguides/reporting/data/v1/quickstart-client-libraries

Never write a key file or a token into the project.

## 4. Install the client library

Each reference file has the install command and a complete example. The minimum runtime version differs per library and it changes with each release. Read it from the package metadata with the command in the reference, and compare it with the runtime of the project before you install.

## 5. Write the report request

A request names a property, the metrics, the dimensions and the date ranges. Every example in the references sets all four.

- Use relative dates such as `28daysAgo`, `yesterday` and `today`, so that the code does not hold a fixed date.
- Take every field name from the schema, and write it exactly as the schema does: https://developers.google.com/analytics/devguides/reporting/data/v1/api-schema
- Use `limit` and `offset` to page through a large result.

Common fields, as examples:

| Kind | Names |
|------|-------|
| Dimensions | `city`, `country`, `date`, `deviceCategory`, `eventName`, `pageTitle` |
| Metrics | `activeUsers`, `eventCount`, `sessions`, `screenPageViews`, `totalRevenue` |

## 6. Check the fields

Some dimensions and metrics cannot be queried together. `checkCompatibility` reports, for each field of a planned request, whether it is compatible with the others. Run it before the report. Read the field list of a property with `getMetadata`. This is the Python form:

```python
from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import (
    CheckCompatibilityRequest,
    Compatibility,
    Dimension,
    Metric,
)


def check_compatibility(property_id: str) -> None:
    client = BetaAnalyticsDataClient()
    request = CheckCompatibilityRequest(
        property=f"properties/{property_id}",
        dimensions=[Dimension(name="itemName"), Dimension(name="date")],
        metrics=[Metric(name="activeUsers"), Metric(name="totalRevenue")],
    )
    response = client.check_compatibility(request)

    for item in response.dimension_compatibilities:
        ok = item.compatibility == Compatibility.COMPATIBLE
        print(f"dimension {item.dimension_metadata.api_name}: {ok}")
    for item in response.metric_compatibilities:
        ok = item.compatibility == Compatibility.COMPATIBLE
        print(f"metric {item.metric_metadata.api_name}: {ok}")
```

## 7. Report

After the code is written, report:

1. The property ID, the metrics, the dimensions and the date range that the report uses.
2. Which steps ran: the API enablement, the sign-in, the install and the request. State plainly when the report request did not run, for example because no credentials were available.
3. Which reference example was compiled or imported, and which one was only written.
