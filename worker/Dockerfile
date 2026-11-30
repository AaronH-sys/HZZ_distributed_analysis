# base on python image
FROM python:latest

# Install dependencies from requirements.txt
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# add our python program
COPY worker.py .

# the command to run our program
CMD [ "python", "-u", "./worker.py"]