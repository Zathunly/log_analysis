# import os
# from datetime import datetime
# from pyspark import SparkContext
# import apache_log_parser

# sc = SparkContext(appName="DailyAccessLogAnalyzer")

# # Log path and output
# log_file_path = "/app/logs/access.log"
# output_dir = "/app/logs_transformed"

# # Apache Combined Log Format parser
# line_parser = apache_log_parser.make_parser(
#     '%h %l %u %t "%r" %>s %b "%{Referer}i" "%{User-Agent}i"'
# )

# def parse_line(line):
#     try:
#         parsed = line_parser(line)
#         dt_str = parsed["time_received_datetimeobj"].strftime("%Y-%m-%d")  # group key
#         return (
#             dt_str,
#             {
#                 "client": parsed["remote_host"],
#                 "userid": parsed["remote_user"] or "-",
#                 "datetime": parsed["time_received"],
#                 "method": parsed["request_method"],
#                 "request": parsed["request_url"],
#                 "status": parsed["status"],
#                 "size": parsed["response_bytes_clf"],
#                 "referer": parsed["request_header_referer"] or "-",
#                 "user_agent": parsed["request_header_user_agent"]
#             }
#         )
#     except:
#         return None

# # Read and parse
# lines = sc.textFile(log_file_path)
# parsed = lines.map(parse_line).filter(lambda x: x is not None)

# # Group by day
# grouped_by_day = parsed.groupByKey().mapValues(list)

# # Save each day's logs with custom name: logs_YYYYMMDD.csv
# def save_logs(data):
#     day, records = data
#     filename = os.path.join(output_dir, f"logs_{day.replace('-', '')}.csv")
#     os.makedirs(output_dir, exist_ok=True)

#     with open(filename, "w") as f:
#         f.write("client,userid,datetime,method,request,status,size,referer,user_agent\n")
#         for r in records:
#             line = ",".join([
#                 r["client"],
#                 r["userid"],
#                 r["datetime"],
#                 r["method"],
#                 r["request"],
#                 r["status"],
#                 r["size"],
#                 r["referer"].replace(',', ' '),
#                 r["user_agent"].replace(',', ' ')
#             ])
#             f.write(line + "\n")
#     print(f"Saved: {filename}")

# grouped_by_day.foreach(save_logs)

# sc.stop()
