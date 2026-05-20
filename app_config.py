class AppConfig():
    def __init__(self) -> None:
        self.__data_acquisition_interval = 60
        pass

    def set_data_acquisition_interval(self,x:int)->None:
        self.__data_acquisition_interval = x

    def get_data_acquisition_interval(self)->int:
        return self.__data_acquisition_interval