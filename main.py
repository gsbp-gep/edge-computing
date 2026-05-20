from datetime import datetime
import time
import logging
from app_config import AppConfig
from classes.exceptions.exceptions import DatabaseExeption, DeviceConnextionExeption
from classes.services.database_config import *
from classes.services.cassandra_database_service import CassandraDatabaseService, DatabaseService
from classes.services.device_service import DeviceManager
from classes.services.database_config import DB_TABLE
from classes.utils.datetime_formatter import DatetimeFormatter
from config.config import Config
from queue import Queue
from threading import Thread

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('app.log')
    ]
)
logger = logging.getLogger(__name__)

def get_data(data_queue: Queue, device_manager: DeviceManager):
    logger.info("start data scrapping")
    interval = appConfig.get_data_acquisition_interval()
    logger.info(f"data acquisition interval: {interval}s")
    
    while True:
        current_time = datetime.now()
        formatted_time=DatetimeFormatter().format(current_time)

        for device in device_manager.devices:
            try:
                data = device.get_variables_values_all(current_time=formatted_time)
                for d in data:
                    data_queue.put(d)
            except Exception as e:
                logger.error(f"Error getting data from device: {e}")
            finally:
                time.sleep(1)  # small delay to avoid collision
        time.sleep(appConfig.get_data_acquisition_interval())


def insertToDb(data_queue: Queue, database_service: DatabaseService):
    logger.info("start database service")
    insert_interval = 10  # seconds
    while True:  # keep retrying on failure
        try:
            database_service.connect()
            if database_service.session is not None:
                logger.info("database connected")
                while True:  # if connected, start loop
                    start_time = time.time()

                    items_processed = 0
                    while not data_queue.empty():
                        data = data_queue.get()
                        try:
                            database_service.insert_to_db(data=data, table=DB_TABLE)
                            items_processed += 1
                        except Exception as e:
                            logger.error(f"Failed to insert data: {e}")
                    
                    elapsed = time.time() - start_time
                    sleep_time = insert_interval - elapsed
                    if sleep_time > 0:
                        time.sleep(sleep_time)
                    else:
                        logger.warning(f"Insert loop exceeded interval ({elapsed:.2f}s > {insert_interval}s) — {items_processed} items inserted")
        except DatabaseExeption as dx:
            logger.error(f"Database error: {dx}")
        except Exception as ex:
            logger.error(f"Unexpected error: {ex}")
        time.sleep(60)


def customThread(data_queue:Queue, database_service:DatabaseService):
    thread_l:list[Thread] = list()
    t1 = Thread(target=get_data,args=(data_queue,device_manager))
    t2 = Thread(target=insertToDb, args=(data_queue,database_service,))
    thread_l = [t1,t2]
    for thread in thread_l:
        thread.start()
    for thread in thread_l:
        thread.join()

if (__name__=='__main__'): 
    logger.info("start initializing...")
    appConfig = AppConfig()
    #appConfig.set_data_acquisition_interval(60)
    data_queue = Queue()
    database_service = CassandraDatabaseService(keyspace=DB_KEYSPACE, db_address=DB_ADDRESS, db_port=DB_PORT, db_table=DB_TABLE)
    config=Config()
    device_manager=DeviceManager(devices_json_path="data/device_list.json")
    try:
        database_service.connect()
        customThread(data_queue=data_queue,database_service=database_service)
    except DatabaseExeption as e:
        logger.error(f"Database error: {e}")
        logger.error("programme exiting")
        time.sleep(60)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        logger.error("programme exiting")
        time.sleep(60)

    
    
    
    
