FROM apache/spark:4.0.0

USER root

RUN apt-get update && apt-get install -y \
    curl \
    build-essential \
    python3-dev \
    python3-pip \
 && rm -rf /var/lib/apt/lists/*

COPY ./src/spark_jobs/scripts/ /scripts/
COPY ./src/spark_jobs/requirements.txt /scripts/

WORKDIR /scripts

RUN pip3 install --prefer-binary -r requirements.txt

RUN curl -L -o $SPARK_HOME/jars/spark-sql-kafka-0-10_2.13-4.0.0.jar \
    https://repo1.maven.org/maven2/org/apache/spark/spark-sql-kafka-0-10_2.13/4.0.0/spark-sql-kafka-0-10_2.13-4.0.0.jar && \
    curl -L -o $SPARK_HOME/jars/kafka-clients-3.4.0.jar \
    https://repo1.maven.org/maven2/org/apache/kafka/kafka-clients/3.4.0/kafka-clients-3.4.0.jar && \
    curl -L -o $SPARK_HOME/jars/commons-pool2-2.11.1.jar \
    https://repo1.maven.org/maven2/org/apache/commons/commons-pool2/2.11.1/commons-pool2-2.11.1.jar


COPY images/spark/entrypoint.sh /opt/entrypoint.sh
RUN chmod +x /opt/entrypoint.sh

USER 185

ENTRYPOINT ["/opt/entrypoint.sh"]
