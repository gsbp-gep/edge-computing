from datetime import datetime
import time
import logging
from app_config import AppConfig
from classes.services.database_config import *
from classes.services.device_service import DeviceManager
from classes.utils.datetime_formatter import DatetimeFormatter
from config.config import Config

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

def get_data(device_manager: DeviceManager):
    logger.info("start data scrapping")
    interval = appConfig.get_data_acquisition_interval()
    logger.info(f"data acquisition interval: {interval}s")
    
    while True:
        current_time = datetime.now()
        formatted_time=DatetimeFormatter().format(current_time)

        for device in device_manager.devices:
            try:
                data = device.get_variables_values_all(current_time=formatted_time)
                time.sleep(2)
                #for d in data:
                #    print(d)
            except Exception as e:
                logger.error(f"Error getting data from device: {e}")
            finally:
                time.sleep(1)  # small delay to avoid collision
        time.sleep(appConfig.get_data_acquisition_interval())


if (__name__=='__main__'): 
    logger.info("start initializing...")
    appConfig = AppConfig()
    #appConfig.set_data_acquisition_interval(60)
    config=Config()
    device_manager=DeviceManager(devices_json_path="test\device_list.json")
    try:
        get_data(device_manager=device_manager)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        logger.error("programme exiting")

    
    
    
    
