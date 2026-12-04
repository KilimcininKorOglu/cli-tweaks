# Node.js client library

Package: `@google-analytics/admin`. Credentials: Application Default Credentials, as the main skill file describes.

The default export `AnalyticsAdminServiceClient` is the `v1alpha` client. Take the client from `v1beta`, as the example does. For `v1alpha`, take it from `v1alpha`.

## Check the Node.js requirement

Read the minimum Node.js version of the package and compare it with `node --version`:

```bash
npm view @google-analytics/admin engines.node
```

## Install

```bash
npm install @google-analytics/admin
```

If `npm` is not available, tell the user. Do not install Node.js.

## Example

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
