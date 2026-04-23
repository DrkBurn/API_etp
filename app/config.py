import os


class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/athena_api")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    API_KEY = os.getenv("API_KEY", "change-me")
    API_SECRET = os.getenv("API_SECRET", "change-me-secret")
    ATHENA_REGION = os.getenv("AWS_REGION", "us-east-1")
    ATHENA_OUTPUT_LOCATION = os.getenv("ATHENA_OUTPUT_LOCATION")
