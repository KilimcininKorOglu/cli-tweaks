# Java client library

Artifact: `com.google.analytics:google-analytics-admin`. It holds the `v1beta` and the `v1alpha` clients in the packages `com.google.analytics.admin.v1beta` and `com.google.analytics.admin.v1alpha`. Credentials: Application Default Credentials, as the main skill file describes.

## Check the artifact version

Read the latest version from Maven Central and compare the Java requirement with `java -version`:

```bash
curl -s https://repo1.maven.org/maven2/com/google/analytics/google-analytics-admin/maven-metadata.xml
```

Use the value of the `release` element in place of `LATEST_VERSION` below.

## Install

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

## Example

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
