# Ruby client library

Gem: `google-analytics-data-v1beta`. Credentials: Application Default Credentials, as the main skill file describes.

## Check the Ruby requirement

Read the minimum Ruby version of the gem and compare it with `ruby --version`:

```bash
curl -s https://rubygems.org/api/v1/versions/google-analytics-data-v1beta.json | ruby -rjson -e 'puts JSON.parse(STDIN.read).first["ruby_version"]'
```

## Install

```bash
gem install google-analytics-data-v1beta
```

Or add this line to the `Gemfile` and run `bundle install`:

```ruby
gem "google-analytics-data-v1beta"
```

## Example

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
