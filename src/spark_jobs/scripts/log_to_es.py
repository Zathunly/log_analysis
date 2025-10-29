# from pyspark.sql import SparkSession
# import apache_log_parser

# def parse_line(line):
#     try:
#         parser = apache_log_parser.make_parser(
#             '%h %l %u %t "%r" %>s %b "%{Referer}i" "%{User-Agent}i"'
#         )
#         p = parser(line)
#         return {
#             "timestamp": p["time_received"],
#             "datetime": p["time_received_datetimeobj"].isoformat(),
#             "client": p["remote_host"],
#             "user": p["remote_user"] or "-",
#             "method": p["request_method"],
#             "url": p["request_url"],
#             "status": int(p["status"]),
#             "bytes": int(p["response_bytes_clf"] or 0),
#             "referer": p["request_header_referer"] or "-",
#             "user_agent": p["request_header_user_agent"],
#         }
#     except Exception:
#         return None

# def run_spark_job(log_path, es_nodes, es_port, es_index):
#     spark = SparkSession.builder \
#         .appName("NginxAccessLogToES") \
#         .config("spark.driver.memory", "1g") \
#         .config("es.nodes", es_nodes) \
#         .config("es.port", es_port) \
#         .config("es.nodes.wan.only", "true") \
#         .getOrCreate()

#     sc = spark.sparkContext

#     # Prepare configuration map for Hadoop job
#     hadoop_conf = {
#         "es.nodes": es_nodes,
#         "es.port": es_port,
#         "es.resource": es_index,   
#         "es.nodes.wan.only": "true",
#     }

#     log_rdd = sc.textFile(log_path) \
#         .map(parse_line) \
#         .filter(lambda x: x is not None) \
#         .map(lambda x: (None, x))  

#     log_rdd.saveAsNewAPIHadoopFile(
#         path="-",
#         outputFormatClass="org.elasticsearch.hadoop.mr.EsOutputFormat",
#         keyClass="org.apache.hadoop.io.NullWritable",
#         valueClass="org.elasticsearch.hadoop.mr.LinkedMapWritable",
#         conf=hadoop_conf  
#     )

#     spark.stop()

# if __name__ == "__main__":
#     run_spark_job("/logs/access.log", "elasticsearch", "9200", "nginx-logs")

from pyspark.sql import SparkSession
from pyspark.sql.functions import udf, col, to_date
from pyspark.sql.types import StringType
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
        .appName("NginxAccessLogDailyTraffic") \
        .config("spark.driver.memory", "1g") \
        .getOrCreate()

    sc = spark.sparkContext

    parsed_rdd = sc.textFile(log_path) \
        .map(parse_line) \
        .filter(lambda x: x is not None)

    df = spark.createDataFrame(parsed_rdd)

    df = df.withColumn("date", to_date(col("datetime")))

    daily_agg = df.groupBy("date") \
                  .count() \
                  .withColumnRenamed("count", "total_requests")

    daily_agg.write.mode("overwrite").partitionBy("date").json(output_path)

    spark.stop()

if __name__ == "__main__":
    run_spark_job("/logs/access.log", "./output/")
