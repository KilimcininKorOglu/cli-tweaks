# Node.js client libraries

The Admin API and the Data API use two packages. Read only the section of the mode that you run.

## Admin API

Package: `@google-analytics/admin`. Credentials: Application Default Credentials, as the main skill file describes.

The default export `AnalyticsAdminServiceClient` is the `v1alpha` client. Take the client from `v1beta`, as the example does. For `v1alpha`, take it from `v1alpha`.

### Check the Node.js requirement

Read the minimum Node.js version of the package and compare it with `node --version`:

```bash
npm view @google-analytics/admin engines.node
```

### Install

```bash
npm install @google-analytics/admin
```

If `npm` is not available, tell the user. Do not install Node.js.

### Example

Lists every account that the signed-in user can see, with its properties. The `Async` method returns an iterator that follows the page tokens. The method without `Async` returns the first page only.

```javascript
const {v1beta} = require('@google-analytics/admin');

async function listAccountSummaries() {
  const client = new v1beta.AnalyticsAdminServiceClient();

  for await (const summary of client.listAccountSummariesAsync({})) {
    console.log(`${summary.displayName} ${summary.account}`);
    for (const property of summary.propertySummaries) {
      console.log(`  ${property.displayName} ${property.property}`);
    }
  }
}

listAccountSummaries().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
```

## Data API

Package: `@google-analytics/data`. Credentials: Application Default Credentials, as the main skill file describes.

### Check the Node.js requirement

Read the minimum Node.js version of the package and compare it with `node --version`:

```bash
npm view @google-analytics/data engines
```

### Install

```bash
npm install @google-analytics/data
```

### Example

```javascript
const { BetaAnalyticsDataClient } = require("@google-analytics/data");

async function runReport(propertyId) {
  const client = new BetaAnalyticsDataClient();

  const [response] = await client.runReport({
    property: `properties/${propertyId}`,
    dateRanges: [{ startDate: "28daysAgo", endDate: "today" }],
    dimensions: [{ name: "city" }],
    metrics: [{ name: "activeUsers" }],
  });

  for (const row of response.rows ?? []) {
    console.log(`${row.dimensionValues[0].value}, ${row.metricValues[0].value}`);
  }
}

runReport("PROPERTY_ID").catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
```
