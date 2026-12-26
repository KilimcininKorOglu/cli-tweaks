---
name: analytics-kit
description: >
  Works with Google Analytics 4. The `admin` mode reads and changes account and
  property configuration with the Admin API, and the `report` mode builds
  reports with the Data API. Enables the API, sets up credentials and installs
  the client library for the project language.
license: MIT
metadata:
  author: KilimcininKorOglu
  version: "1.0.0"
  category: analytics
argument-hint: "[admin <configuration task> | report <report description>]"
disable-model-invocation: true
---

# Google Analytics kit

Two modes, one per API. The first word of the argument selects the mode, and the rest is a short description of the task or the report.

| Mode     | API       | What it does                                                                                                                                                                                                                                                             |
|----------|-----------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `admin`  | Admin API | Reads and changes the configuration of Google Analytics 4 accounts and properties: account summaries, properties, data streams, custom dimensions and metrics, key events, Measurement Protocol secrets, data retention and product links. It does not read report data. |
| `report` | Data API  | Reads report data from a property. It does not change the configuration, and it does not cover the tracking code of a site or an app.                                                                                                                                    |

If the first word is neither `admin` nor `report`, ask which mode to run with `AskUserQuestion`. Do not infer it: the `admin` mode can change a live property.

Run only the steps of the chosen mode. Never enable, authenticate or write code for the other API.

## Process

Shared steps:

1. Find the project language.
2. Enable the API of the mode.
3. Choose the scope and authenticate.
4. Install the client library.

Then, for `admin`:

5. Choose the Admin API version.
6. Write the call.
7. Report.

Or, for `report`:

5. Write the report request.
6. Check the fields.
7. Report.

## 1. Find the project language

| File                                 | Language | Reference                                    |
|--------------------------------------|----------|----------------------------------------------|
| `requirements.txt`, `pyproject.toml` | Python   | [references/python.md](references/python.md) |
| `package.json`                       | Node.js  | [references/nodejs.md](references/nodejs.md) |
| `go.mod`                             | Go       | [references/go.md](references/go.md)         |
| `pom.xml`, `build.gradle`            | Java     | [references/java.md](references/java.md)     |
| `composer.json`                      | PHP      | [references/php.md](references/php.md)       |
| `*.csproj`                           | .NET     | [references/dotnet.md](references/dotnet.md) |
| `Gemfile`                            | Ruby     | [references/ruby.md](references/ruby.md)     |

When no file decides it, ask the user with `AskUserQuestion`. Read the section of the chosen language file that has the name of the mode (`Admin API` or `Data API`) before you write any code. Do not read the other section.

In `report` mode, ask for the numeric property ID. The request names the property in the form `properties/<numeric ID>`, as in the reference example `properties/1234`.

## 2. Enable the API of the mode

Enabling a service changes the Cloud project. Show the active project and ask for confirmation before you enable it.

For `admin`:

```bash
gcloud config get-value project
gcloud services enable analyticsadmin.googleapis.com --quiet
gcloud services list --enabled --filter="analyticsadmin.googleapis.com"
```

For `report`:

```bash
gcloud config get-value project
gcloud services enable analyticsdata.googleapis.com --quiet
gcloud services list --enabled --filter="analyticsdata.googleapis.com"
```

If `gcloud` is not installed, tell the user. Do not install it.

## 3. Choose the scope and authenticate

Never write a key file or a token into the project. Sign in with Application Default Credentials.

### Scope in `admin` mode

A method accepts one of two OAuth scopes. Take the scope from the method, not from the kind of task:

| Scope                                    | Methods in the Admin API `v1beta`                                                                                                                                                                                        |
|------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `analytics.readonly` or `analytics.edit` | `get` and `list` methods, `runAccessReport`, `accounts.getDataSharingSettings`, `properties.getDataRetentionSettings`                                                                                                    |
| `analytics.edit` only                    | Every `create`, `patch`, `delete` and `archive` method, `properties.updateDataRetentionSettings`, `properties.acknowledgeUserDataCollection`, `accounts.provisionAccountTicket` and `accounts.searchChangeHistoryEvents` |

Two methods look like reads and still need `analytics.edit`: `accounts.searchChangeHistoryEvents` and `properties.acknowledgeUserDataCollection`. The access bindings of the Admin API `v1alpha` use the user management scopes `analytics.manage.users.readonly` and `analytics.manage.users`.

For a read-only task:

```bash
gcloud auth application-default login --scopes="https://www.googleapis.com/auth/cloud-platform,https://www.googleapis.com/auth/analytics.readonly"
```

For a task that changes the configuration, replace `analytics.readonly` with `analytics.edit`. The Google account that signs in needs a role on the account or property that allows the change.

### Scope in `report` mode

The documented way for a local run is Application Default Credentials with the two scopes below. Report data is read-only, so use `analytics.readonly` and nothing else:

```bash
gcloud auth application-default login --scopes="https://www.googleapis.com/auth/cloud-platform,https://www.googleapis.com/auth/analytics.readonly"
```

The Google account that signs in needs read access to the Analytics property. A service account is another documented option. The Data API quickstart gives no steps for granting a service account access to a property, so read the quickstart before you use one:

https://developers.google.com/analytics/devguides/reporting/data/v1/quickstart-client-libraries

## 4. Install the client library

Each reference file has the install command and a complete example for each mode. The minimum runtime version differs per library and it changes with each release. Read it from the package metadata with the command in the reference, and compare it with the runtime of the project before you install.

## `admin` mode

### 5. Choose the Admin API version

The Admin API `v1beta` is the stable version. Use it unless the task needs a feature that only the Admin API `v1alpha` has. Every `v1beta` method also exists in `v1alpha`.

The Admin API `v1beta` has these resources: `accounts`, `accountSummaries`, `properties`, `conversionEvents`, `customDimensions`, `customMetrics`, `dataStreams` with `measurementProtocolSecrets`, `firebaseLinks`, `googleAdsLinks` and `keyEvents`.

Only the Admin API `v1alpha` has these resources: `accessBindings` (account and property), `adSenseLinks`, `audiences`, `bigQueryLinks`, `calculatedMetrics`, `channelGroups`, `displayVideo360AdvertiserLinks` and their proposals, `expandedDataSets`, `reportingDataAnnotations`, `rollupPropertySourceLinks`, `searchAds360Links`, `subpropertyEventFilters`, `subpropertySyncConfigs`, and under a data stream `eventCreateRules`, `eventEditRules` and `sKAdNetworkConversionValueSchema`.

Only the Admin API `v1alpha` has these methods on resources that `v1beta` also has: `properties.createRollupProperty`, `properties.provisionSubproperty`, `properties.submitUserDeletion`, the get and update methods for attribution, Google signals and reporting identity settings, `properties.getUserProvidedDataSettings`, and for a data stream the get and update methods for data redaction and enhanced measurement settings and `getGlobalSiteTag`.

Check a method against the discovery document before you use it. The documents list every resource and method with its scopes:

```bash
curl -s "https://analyticsadmin.googleapis.com/\$discovery/rest?version=v1beta"
curl -s "https://analyticsadmin.googleapis.com/\$discovery/rest?version=v1alpha"
```

Import the version by name. Two Admin API libraries resolve an unversioned import to `v1alpha`: the Python package (`google.analytics.admin`) and the Node.js package (`require('@google-analytics/admin')` and its default export). Every Admin API reference example names the version in the import. The Go gRPC library and the Ruby gem have only `v1alpha`. Their references say how to reach `v1beta`.

### 6. Write the call

- A property is named `properties/<numeric ID>` and an account `accounts/<numeric ID>`. Ask the user for the ID.
- `accountSummaries.list` is the best first call. It returns every account the signed-in user can see, with the properties of each account. In a summary, `name` is the identifier of the summary and `account` is the resource name `accounts/<ID>` that other calls take.
- A method that changes the configuration changes a live property. Before you run a `create`, `patch`, `delete` or `archive` call, name the resource and the change, and ask the user for confirmation with `AskUserQuestion`. A `patch` call needs an update mask that lists the fields to change.
- Page through a list with the page token. The client libraries do it for you in their iteration helpers.

The full reference of the methods is here: https://developers.google.com/analytics/devguides/config/admin/v1/rest

Data access reports (`runAccessReport`) are described here: https://developers.google.com/analytics/devguides/config/admin/v1/access-api.md.txt

### 7. Report

After the code is written, report:

1. The Admin API version, the scope and the resources that the code uses.
2. Which steps ran: the API enablement, the sign-in, the install and the call. State plainly when the call did not run, for example because no credentials were available.
3. Which reference example was compiled or imported, and which one was only written.
4. For a change, the exact resource and fields that the call changes, and whether the user confirmed it.

## `report` mode

The report mode reads report data through the Data API `v1beta`, the version that every Data API client library in this skill uses.

### 5. Write the report request

A request names a property, the metrics, the dimensions and the date ranges. Every Data API example in the references sets all four.

- Use relative dates such as `28daysAgo`, `yesterday` and `today`, so that the code does not hold a fixed date.
- Take every field name from the schema, and write it exactly as the schema does: https://developers.google.com/analytics/devguides/reporting/data/v1/api-schema
- Use `limit` and `offset` to page through a large result.

Common fields, as examples:

| Kind       | Names                                                                      |
|------------|----------------------------------------------------------------------------|
| Dimensions | `city`, `country`, `date`, `deviceCategory`, `eventName`, `pageTitle`      |
| Metrics    | `activeUsers`, `eventCount`, `sessions`, `screenPageViews`, `totalRevenue` |

### 6. Check the fields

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

### 7. Report

After the code is written, report:

1. The property ID, the metrics, the dimensions and the date range that the report uses.
2. Which steps ran: the API enablement, the sign-in, the install and the request. State plainly when the report request did not run, for example because no credentials were available.
3. Which reference example was compiled or imported, and which one was only written.
