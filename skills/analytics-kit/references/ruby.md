# Ruby client libraries

The Admin API and the Data API use two gems. Read only the section of the mode that you run.

## Admin API

Gem: `google-analytics-admin-v1alpha`. Credentials: Application Default Credentials, as the main skill file describes.

Ruby has no `v1beta` gem. The wrapper gem `google-analytics-admin` depends on the `v1alpha` gem, and its default client is `v1alpha`. Use the `v1alpha` gem directly, as the example does.

### Check the Ruby requirement

Read the minimum Ruby version of the gem and compare it with `ruby --version`:

```bash
curl -s https://rubygems.org/api/v1/versions/google-analytics-admin-v1alpha.json | python3 -I -c 'import sys, json; print(json.load(sys.stdin)[0]["ruby_version"])'
```

### Install

```bash
gem install google-analytics-admin-v1alpha
```

Or add `gem "google-analytics-admin-v1alpha"` to the `Gemfile` and run `bundle install`.

If `gem` is not available, tell the user. Do not install Ruby.

### Example

Lists every account that the signed-in user can see, with its properties. The paged response follows the page tokens while the loop runs.

```ruby
require "google/analytics/admin/v1alpha"

client = Google::Analytics::Admin::V1alpha::AnalyticsAdminService::Client.new

client.list_account_summaries(Google::Analytics::Admin::V1alpha::ListAccountSummariesRequest.new).each do |summary|
  puts "#{summary.display_name} #{summary.account}"
  summary.property_summaries.each do |property|
    puts "  #{property.display_name} #{property.property}"
  end
end
```

## Data API

Gem: `google-analytics-data-v1beta`. Credentials: Application Default Credentials, as the main skill file describes.

### Check the Ruby requirement

Read the minimum Ruby version of the gem and compare it with `ruby --version`:

```bash
curl -s https://rubygems.org/api/v1/versions/google-analytics-data-v1beta.json | ruby -rjson -e 'puts JSON.parse(STDIN.read).first["ruby_version"]'
```

### Install

```bash
gem install google-analytics-data-v1beta
```

Or add this line to the `Gemfile` and run `bundle install`:

```ruby
gem "google-analytics-data-v1beta"
```

### Example

```ruby
require "google/analytics/data/v1beta"

Ga = Google::Analytics::Data::V1beta

client = Ga::AnalyticsData::Client.new

request = Ga::RunReportRequest.new(
  property: "properties/PROPERTY_ID",
  dimensions: [Ga::Dimension.new(name: "city")],
  metrics: [Ga::Metric.new(name: "activeUsers")],
  date_ranges: [Ga::DateRange.new(start_date: "28daysAgo", end_date: "today")]
)

response = client.run_report(request)
response.rows.each do |row|
  puts "#{row.dimension_values.first.value}, #{row.metric_values.first.value}"
end
```
