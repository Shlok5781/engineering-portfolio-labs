"""Optional structured-streaming consumer; supply Spark Kafka connector and PostgreSQL JDBC driver."""
import os
from pyspark.sql import SparkSession,functions as F,types as T
spark=SparkSession.builder.appName('EventFlow').getOrCreate()
topic=os.getenv('KAFKA_TOPIC','portfolio-events')
schema=T.StructType([T.StructField('id',T.StringType()),T.StructField('ts',T.LongType()),T.StructField('category',T.StringType()),T.StructField('value',T.DoubleType())])
events=(spark.readStream.format('kafka').option('kafka.bootstrap.servers',os.getenv('KAFKA_BOOTSTRAP','localhost:9092')).option('subscribe',topic).option('startingOffsets','earliest').load()
        .select(F.from_json(F.col('value').cast('string'),schema).alias('e')).select('e.*').dropna()
        .withColumn('event_time',F.to_timestamp(F.from_unixtime('ts'))).withWatermark('event_time','2 minutes').dropDuplicatesWithinWatermark(['id']))
# Parquet output is checkpointed. JDBC append is deliberately not used here: retries could duplicate rows.
query=(events.writeStream.format('parquet').outputMode('append').option('path',os.getenv('EVENT_PATH','output/events')).option('checkpointLocation',os.getenv('CHECKPOINT_PATH','output/checkpoint')).start())
query.awaitTermination()
