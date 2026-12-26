"""Optional Kafka producer, requires kafka-python and a broker."""
import os,json,time,uuid,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine import synthetic
from kafka import KafkaProducer
producer=KafkaProducer(bootstrap_servers=os.getenv('KAFKA_BOOTSTRAP','localhost:9092'),value_serializer=lambda e:json.dumps(e).encode())
for e in synthetic(int(os.getenv('EVENT_COUNT','10000')),start=int(time.time()),prefix=uuid.uuid4().hex):
    producer.send(os.getenv('KAFKA_TOPIC','portfolio-events'),value=e)
producer.flush();producer.close()
