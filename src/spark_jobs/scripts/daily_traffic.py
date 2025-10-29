from pyspark.sql import SparkSession
from pyspark.sql.functions import to_date, col
import apache_log_parser

def parse_line(line):
    try:
        parser = apache_log_parser.make_parser(
            '%h %l %u %t "%r" %>s %b "%{Referer}i" "%{User-Agent}i"'
        )
        p = parser(line)
        return {
            "timestamp": p["time_received"],
            "datetime": p["time_received_datetimeobj"].isoformat(),
            "client": p["remote_host"],
            "user": p["remote_user"] or "-",
            "method": p["request_method"],
            "url": p["request_url"],
            "status": int(p["status"]),
            "bytes": int(p["response_bytes_clf"] or 0),
            "referer": p["request_header_referer"] or "-",
            "user_agent": p["request_header_user_agent"],
        }
    except Exception:
        return None

def run_spark_job(log_path, output_path):
    spark = SparkSession.builder \
        .appName("NginxAccessLogBatchByDay") \
        .getOrCreate()

    sc = spark.sparkContext

    lines = sc.textFile(log_path)

    parsed_rdd = lines.map(parse_line).filter(lambda x: x is not None)

    df = spark.createDataFrame(parsed_rdd)

    df = df.withColumn("date", to_date(col("datetime")))

    df.write.mode("overwrite").partitionBy("date").json(output_path)

    spark.stop()

if __name__ == "__main__":
    input_log_path = "/logs/access.log"
    output_dir = "./output"

    run_spark_job(input_log_path, output_dir)
