# Node.js client library

Package: `@google-analytics/data`. Credentials: Application Default Credentials, as the main skill file describes.

## Check the Node.js requirement

Read the minimum Node.js version of the package and compare it with `node --version`:

```bash
npm view @google-analytics/data engines
```

## Install

```bash
npm install @google-analytics/data
```

## Example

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
