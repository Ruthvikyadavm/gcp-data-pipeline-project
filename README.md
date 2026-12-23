# NYC taxi trips on Google Cloud

How does taxi demand change by hour and pickup zone? This project follows trip records from CSV files to a dashboard. A separate Kafka experiment shows how Spark handles trips as they arrive.

[Watch the walkthrough](https://youtu.be/Cb2BpFoL30g) · [Explore the dashboard](https://lookerstudio.google.com/reporting/9d456692-cd86-460e-9bbd-58e1bdc4413b) · [View the screenshots](screenshots/)

![Taxi analytics in Looker Studio](screenshots/looker_dashboard.png)

## Two ways to process trips

```mermaid
flowchart LR
  A[Cloud Storage] --> B[PySpark on Dataproc] --> C[Clean CSV files]
  C -->|Airflow load| D[BigQuery] --> E[Looker Studio]
  F[Kafka] --> G[Spark Structured Streaming] --> H[Local JSON files]
```

| Stage | What to look for |
| --- | --- |
| [Ingestion](week1_ingestion/upload_to_bucket.py) | Upload trip files to Cloud Storage. |
| [Batch processing](week3_spark_dataproc/process_big_data.py) | Lowercase column names and drop rows with missing values. Check how many trips this excludes before interpreting totals. |
| [Airflow](dags/gcs_to_bigquery_dag.py) | List objects and load matching CSV parts into BigQuery. [See the Airflow UI](screenshots/airflowui.png). |
| [Streaming](week5_streaming_kafka/spark_streaming.py) | Subscribe to `taxi_trips` and write local JSON with checkpoints. This example stops before BigQuery. |

## Try the batch transformation locally

With Python, PySpark and a compatible Java runtime installed, run these commands from the repository root in Bash. The script overwrites its output, so this example uses a fresh temporary directory.

```bash
work=$(mktemp -d)
printf 'Zone,Fare\nMidtown,18\nHarlem,\n' > "$work/trips.csv"
spark-submit --master 'local[2]' week3_spark_dataproc/process_big_data.py \
  --input "$work/trips.csv" --output "$work/clean"
cat "$work"/clean/part-*.csv
```

Expect lowercase headers and one complete row, `Midtown,18`. The Harlem trip has no fare.

### Check the output automatically

Run `python tests/check_batch.py` from the repository root with PySpark installed. The [local test](tests/check_batch.py) runs the actual batch job in a temporary directory. It checks that headers become lowercase, incomplete rows disappear and a zero fare survives. No Google Cloud account is needed.

Tested with Python 3.12, PySpark 3.5.5 and OpenJDK 21.

## Before running the full project

Replace the bucket, dataset and table settings in the DAG with your own resources. Check the destination write settings and cloud costs first. For streaming, update the local paths and Kafka address, start the Spark query, then run the [producer](week5_streaming_kafka/producer.py) so the query sees new events.

[Explore Data 2035](https://github.com/Ruthvikyadavm/data-2035) · [Ruthvik on LinkedIn](https://www.linkedin.com/in/ruthvikyadav/)
