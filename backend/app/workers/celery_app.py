import os

from celery import Celery

celery_app = Celery("evalx", broker=os.environ["REDIS_URL"])
