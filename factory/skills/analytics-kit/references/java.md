# Java client libraries

The Admin API and the Data API use two artifacts. Read only the section of the mode that you run.

## Admin API

Artifact: `com.google.analytics:google-analytics-admin`. It holds the `v1beta` and the `v1alpha` clients in the packages `com.google.analytics.admin.v1beta` and `com.google.analytics.admin.v1alpha`. Credentials: Application Default Credentials, as the main skill file describes.

### Check the artifact version

Read the latest version from Maven Central and compare the Java requirement with `java -version`:

```bash
curl -s https://repo1.maven.org/maven2/com/google/analytics/google-analytics-admin/maven-metadata.xml
```

Use the value of the `release` element in place of `LATEST_VERSION` below.

### Install

Maven:

```xml
<dependency>
  <groupId>com.google.analytics</groupId>
  <artifactId>google-analytics-admin</artifactId>
  <version>LATEST_VERSION</version>
</dependency>
```

Gradle:

```groovy
implementation 'com.google.analytics:google-analytics-admin:LATEST_VERSION'
```

### Example

Lists every account that the signed-in user can see, with its properties. `iterateAll` follows the page tokens. The client holds a gRPC channel, so the example closes it with try-with-resources.

```java
import com.google.analytics.admin.v1beta.AccountSummary;
import com.google.analytics.admin.v1beta.AnalyticsAdminServiceClient;
import com.google.analytics.admin.v1beta.ListAccountSummariesRequest;
import com.google.analytics.admin.v1beta.PropertySummary;

public class ListAccountSummaries {
  public static void main(String[] args) throws Exception {
    ListAccountSummariesRequest request = ListAccountSummariesRequest.newBuilder().build();

    try (AnalyticsAdminServiceClient client = AnalyticsAdminServiceClient.create()) {
      for (AccountSummary summary : client.listAccountSummaries(request).iterateAll()) {
        System.out.printf("%s %s%n", summary.getDisplayName(), summary.getAccount());
        for (PropertySummary property : summary.getPropertySummariesList()) {
          System.out.printf("  %s %s%n", property.getDisplayName(), property.getProperty());
        }
      }
    }
  }
}
```

## Data API

Artifact: `com.google.analytics:google-analytics-data`. The artifact `com.google.cloud:google-cloud-analytics-data` does not exist on Maven Central. Credentials: Application Default Credentials, as the main skill file describes.

### Find the current version

```bash
curl -s https://repo1.maven.org/maven2/com/google/analytics/google-analytics-data/maven-metadata.xml | rg -o '<release>[^<]+'
```

Use the number that the command prints in place of `RELEASE_VERSION` below. Check the minimum Java version of the project against the Java level of the artifact before you add it.

### Install

Maven, inside `<dependencies>`:

```xml
<dependency>
  <groupId>com.google.analytics</groupId>
  <artifactId>google-analytics-data</artifactId>
  <version>RELEASE_VERSION</version>
</dependency>
```

Gradle:

```groovy
implementation 'com.google.analytics:google-analytics-data:RELEASE_VERSION'
```

### Example

```java
import com.google.analytics.data.v1beta.BetaAnalyticsDataClient;
import com.google.analytics.data.v1beta.DateRange;
import com.google.analytics.data.v1beta.Dimension;
import com.google.analytics.data.v1beta.Metric;
import com.google.analytics.data.v1beta.RunReportRequest;
import com.google.analytics.data.v1beta.RunReportResponse;

public class DataApiDemo {
  public static void main(String[] args) throws Exception {
    try (BetaAnalyticsDataClient client = BetaAnalyticsDataClient.create()) {
      RunReportRequest request =
          RunReportRequest.newBuilder()
              .setProperty("properties/PROPERTY_ID")
              .addDimensions(Dimension.newBuilder().setName("city"))
              .addMetrics(Metric.newBuilder().setName("activeUsers"))
              .addDateRanges(DateRange.newBuilder().setStartDate("28daysAgo").setEndDate("today"))
              .build();

      RunReportResponse response = client.runReport(request);
      response
          .getRowsList()
          .forEach(
              row ->
                  System.out.printf(
                      "%s, %s%n",
                      row.getDimensionValues(0).getValue(), row.getMetricValues(0).getValue()));
    }
  }
}
```
