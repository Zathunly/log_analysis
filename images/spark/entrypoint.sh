#!/bin/bash

set -e  # dừng script nếu có lỗi

if [ "$SPARK_MODE" = "master" ]; then
  echo "Starting Spark Master..."
  exec /opt/spark/bin/spark-class org.apache.spark.deploy.master.Master
elif [ "$SPARK_MODE" = "worker" ]; then
  if [ -z "$SPARK_MASTER_URL" ]; then
    echo "ERROR: SPARK_MASTER_URL is not set for worker mode"
    exit 1
  fi
  echo "Starting Spark Worker connecting to $SPARK_MASTER_URL"
  exec /opt/spark/bin/spark-class org.apache.spark.deploy.worker.Worker "$SPARK_MASTER_URL"
else
  echo "ERROR: SPARK_MODE environment variable must be set to 'master' or 'worker'"
  exit 1
fi
