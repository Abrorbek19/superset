FROM python:3.11-slim
WORKDIR /app
COPY predictor/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY predictor/ .
COPY data/ data/
RUN python train.py
CMD ["python", "predict.py"]