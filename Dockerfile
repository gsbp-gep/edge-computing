FROM python:3.8
RUN mkdir /data-service
WORKDIR /data-service
COPY ./requirements.txt /data-service
RUN pip3 install --upgrade pip
RUN pip3 install -r requirements.txt
COPY . /data-service
WORKDIR /data-service