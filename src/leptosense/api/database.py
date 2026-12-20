import os
import logging

from datetime import datetime, timezone

from sqlalchemy import (
    create_engine,
    Integer,
    String,
    Float,
    DateTime,
    JSON,
    func,
)
from sqlalchemy.orm import (
    declarative_base,
    sessionmaker,
)

logger = logging.getLogger("leptosense.database")

DATABASE_URL = "postgresql+psycopg://"

from sqlalchemy.engine import URL

database_url = URL.create(
    drivername="postgresql+psycopg",
    username=os.environ["DB_USER"],
    password=os.environ["POSTGRES_PASSWORD"],
    host=os.environ["DB_HOST"],
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.environ["DB_NAME"],
)

engine = create_engine(
    database_url,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)

Base = declarative_base()


class PredictionHistory(Base):
    __tablename__ = "prediction_history"

    id = Integer.__class__

    id = __import__("sqlalchemy").Column(
        Integer,
        primary_key=True,
        index=True,
    )

    district = __import__("sqlalchemy").Column(
        String(100),
        nullable=False,
        index=True,
    )

    predicted_cases = __import__("sqlalchemy").Column(
        Float,
        nullable=False,
    )

    risk_level = __import__("sqlalchemy").Column(
        String(30),
        nullable=False,
    )

    thresholds = __import__("sqlalchemy").Column(
        JSON,
        nullable=True,
    )

    prediction_type = __import__("sqlalchemy").Column(
        String(50),
        nullable=False,
    )

    created_at = __import__("sqlalchemy").Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )


def init_db():
    Base.metadata.create_all(bind=engine)
    logger.info("LeptoSense database tables created successfully.")


def save_prediction(
    district,
    predicted_cases,
    risk_level,
    thresholds,
    prediction_type="model_based_estimate",
):
    session = SessionLocal()

    try:
        record = PredictionHistory(
            district=district,
            predicted_cases=predicted_cases,
            risk_level=risk_level,
            thresholds=thresholds,
            prediction_type=prediction_type,
        )

        session.add(record)
        session.commit()
        session.refresh(record)

        logger.info(
            "Prediction saved. ID=%s District=%s",
            record.id,
            district,
        )

        return record.id

    except Exception:
        session.rollback()
        logger.exception("Failed to save prediction.")
        raise

    finally:
        session.close()


def check_database():
    from sqlalchemy import text

    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    return True
