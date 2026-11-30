# base on python image
FROM python:latest

# Install dependencies from requirements.txt
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Run Atlas Open Magic environment installation
RUN python -c "from atlasopenmagic import install_from_environment; install_from_environment()"

# add our python program
COPY data.py .

# the command to run our program
CMD [ "python", "-u", "./data.py"]
