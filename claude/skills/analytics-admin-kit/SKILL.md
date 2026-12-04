---
name: analytics-admin-kit
description: >
  Reads and changes the configuration of Google Analytics accounts and
  properties with the Admin API: it enables the API in the Cloud project, sets
  up Application Default Credentials with the right scope, installs the client
  library for the project language, picks the API version and checks that the
  chosen version has the method it needs.
license: MIT
metadata:
  author: KilimcininKorOglu
  version: "1.0.0"
  category: analytics
argument-hint: "[configuration task]"
disable-model-invocation: true
---

# Google Analytics Admin API

Reads and changes the configuration of Google Analytics 4 accounts and properties: account summaries, properties, data streams, custom dimensions and metrics, key events, Measurement Protocol secrets, data retention and product links. The argument is a short description of the task. This skill does not read report data. Use `analytics-reporting-kit` for reports.

## Process

1. Find the project language.
2. Enable the API.
3. Choose the scope and authenticate.
4. Choose the API version.
5. Install the client library.
6. Write the call.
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

## 2. Enable the API

Enabling a service changes the Cloud project. Show the active project and ask for confirmation before you enable it:

```bash
gcloud config get-value project
gcloud services enable analyticsadmin.googleapis.com --quiet
gcloud services list --enabled --filter="analyticsadmin.googleapis.com"
```

If `gcloud` is not installed, tell the user. Do not install it.

## 3. Choose the scope and authenticate

A method accepts one of two OAuth scopes. Take the scope from the method, not from the kind of task:

| Scope | Methods in `v1beta` |
|-------|---------------------|
| `analytics.readonly` or `analytics.edit` | `get` and `list` methods, `runAccessReport`, `accounts.getDataSharingSettings`, `properties.getDataRetentionSettings` |
| `analytics.edit` only | Every `create`, `patch`, `delete` and `archive` method, `properties.updateDataRetentionSettings`, `properties.acknowledgeUserDataCollection`, `accounts.provisionAccountTicket` and `accounts.searchChangeHistoryEvents` |

Two methods look like reads and still need `analytics.edit`: `accounts.searchChangeHistoryEvents` and `properties.acknowledgeUserDataCollection`. The access bindings of `v1alpha` use the user management scopes `analytics.manage.users.readonly` and `analytics.manage.users`.

Sign in with Application Default Credentials. For a read-only task:

```bash
gcloud auth application-default login --scopes="https://www.googleapis.com/auth/cloud-platform,https://www.googleapis.com/auth/analytics.readonly"
```

For a task that changes the configuration, replace `analytics.readonly` with `analytics.edit`. The Google account that signs in needs a role on the account or property that allows the change. Never write a key file or a token into the project.

## 4. Choose the API version

`v1beta` is the stable version. Use it unless the task needs a feature that only `v1alpha` has. Every `v1beta` method also exists in `v1alpha`.

`v1beta` has these resources: `accounts`, `accountSummaries`, `properties`, `conversionEvents`, `customDimensions`, `customMetrics`, `dataStreams` with `measurementProtocolSecrets`, `firebaseLinks`, `googleAdsLinks` and `keyEvents`.

Only `v1alpha` has these resources: `accessBindings` (account and property), `adSenseLinks`, `audiences`, `bigQueryLinks`, `calculatedMetrics`, `channelGroups`, `displayVideo360AdvertiserLinks` and their proposals, `expandedDataSets`, `reportingDataAnnotations`, `rollupPropertySourceLinks`, `searchAds360Links`, `subpropertyEventFilters`, `subpropertySyncConfigs`, and under a data stream `eventCreateRules`, `eventEditRules` and `sKAdNetworkConversionValueSchema`.

Only `v1alpha` has these methods on resources that `v1beta` also has: `properties.createRollupProperty`, `properties.provisionSubproperty`, `properties.submitUserDeletion`, the get and update methods for attribution, Google signals and reporting identity settings, `properties.getUserProvidedDataSettings`, and for a data stream the get and update methods for data redaction and enhanced measurement settings and `getGlobalSiteTag`.

Check a method against the discovery document before you use it. The documents list every resource and method with its scopes:

```bash
curl -s "https://analyticsadmin.googleapis.com/\$discovery/rest?version=v1beta"
curl -s "https://analyticsadmin.googleapis.com/\$discovery/rest?version=v1alpha"
```

Import the version by name. Two libraries resolve an unversioned import to `v1alpha`: the Python package (`google.analytics.admin`) and the Node.js package (`require('@google-analytics/admin')` and its default export). Every reference example names the version in the import. The Go gRPC library and the Ruby gem have only `v1alpha`. Their references say how to reach `v1beta`.

## 5. Install the client library

Each reference file has the install command and a complete example. The minimum runtime version differs per library and it changes with each release. Read it from the package metadata with the command in the reference, and compare it with the runtime of the project before you install.

## 6. Write the call

- A property is named `properties/<numeric ID>` and an account `accounts/<numeric ID>`. Ask the user for the ID.
- `accountSummaries.list` is the best first call. It returns every account the signed-in user can see, with the properties of each account. In a summary, `name` is the identifier of the summary and `account` is the resource name `accounts/<ID>` that other calls take.
- A method that changes the configuration changes a live property. Before you run a `create`, `patch`, `delete` or `archive` call, name the resource and the change, and ask the user for confirmation with `AskUserQuestion`. A `patch` call needs an update mask that lists the fields to change.
- Page through a list with the page token. The client libraries do it for you in their iteration helpers.

The full reference of the methods is here: https://developers.google.com/analytics/devguides/config/admin/v1/rest

Data access reports (`runAccessReport`) are described here: https://developers.google.com/analytics/devguides/config/admin/v1/access-api.md.txt

## 7. Report

After the code is written, report:

1. The API version, the scope and the resources that the code uses.
2. Which steps ran: the API enablement, the sign-in, the install and the call. State plainly when the call did not run, for example because no credentials were available.
3. Which reference example was compiled or imported, and which one was only written.
4. For a change, the exact resource and fields that the call changes, and whether the user confirmed it.
