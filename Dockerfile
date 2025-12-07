FROM osgeo/gdal:ubuntu-small-3.7.0

RUN apt-get update &&     apt-get install -y python3 python3-pip &&     pip3 install --upgrade pip

WORKDIR /app

COPY requirements.txt /app/
RUN pip3 install -r requirements.txt

COPY main.py /app/

EXPOSE 5000

CMD ["python3", "main.py"]
