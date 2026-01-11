from sqlalchemy import create_engine, text, Column, Integer, String, DATETIME, Float, UUID, Boolean, ARRAY, Tuple
from sqlalchemy.orm import declarative_base
from clickhouse_sqlalchemy import make_session
from clickhouse_sqlalchemy.exceptions import DatabaseException
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import BaseModel


class CHResponse(BaseModel):
    status: int
    message: str


Base = declarative_base()


class Event(Base):
    __tablename__ = "emdyn.event"
    edID = Column(UUID, primary_key=True, index=True)
    title = Column(String, nullable=True)
    type = Column(String, nullable=True)
    subType = Column(String, nullable=True)
    fatalities = Column(String, nullable=False)
    dangerScore = Column(Integer, nullable=False)
    event_metadata = Column('metadata', String, nullable=True)
    description = Column(String, nullable=True)
    location = Column(String, nullable=True)
    urls = Column(String, nullable=True)
    tags = Column(String, nullable=True)
    actors = Column(String, nullable=True)
    s2CellID = Column(Integer, nullable=False)
    longitude = Column(Float, nullable=False)
    latitude = Column(Float, nullable=False)
    timestamp = Column(DATETIME, nullable=False)
    countryCode = Column(String, nullable=False)
    geometry = Column(String, nullable=True)
    dataSet = Column(Integer, nullable=False)


class Radio(Base):
    __tablename__ = "emdyn.radio_signals"
    edID = Column(UUID, primary_key=True, index=True)
    s2CellID = Column(Integer, nullable=False)
    longitude = Column(Float, nullable=False)
    latitude = Column(Float, nullable=False)
    timestamp = Column(DATETIME, nullable=False)
    dataSet = Column(Integer, nullable=False)
    frequency = Column(Integer, nullable=False)
    countryCode = Column(String, nullable=False)
    frequencyBand = Column(String, nullable=False)
    radio_metadata = Column('metadata', String, nullable=False)


class Mobility(Base):
    __tablename__ = "emdyn.signals_v6"
    edID = Column(UUID, primary_key=True, index=True)
    s2CellID = Column(Integer, nullable=False)
    sdID = Column(UUID, nullable=False)
    longitude = Column(Float, nullable=False)
    latitude = Column(Float, nullable=False)
    timestamp = Column(DATETIME, nullable=False)
    ipAddress = Column(String, nullable=True)
    ipAddressV6 = Column(String, nullable=True)
    ha = Column(Float, nullable=True)
    countryCode = Column(String, nullable=False)
    cityHASC = Column(String, nullable=True)
    forensicFlag = Column(Integer, nullable=False)
    carrier = Column(String, nullable=True)
    dataSet = Column(Integer, nullable=False)


class Vessel(Base):
    __tablename__ = "emdyn.vessel_signals_v3_2"
    edID = Column(UUID, primary_key=True, index=True)
    mmsi = Column(String, nullable=False)
    imo = Column(String, nullable=False)
    timestamp = Column(DATETIME, nullable=False)
    positionalAccuracy = Column(Integer, nullable=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    dataSet = Column(Integer, nullable=False)
    trueHeading = Column(Integer, nullable=True)
    etaMonth = Column(Integer, nullable=True)
    etaDay = Column(Integer, nullable=True)
    etaHour = Column(Integer, nullable=True)
    etaMinute = Column(Integer, nullable=True)
    destination = Column(String, nullable=True)
    s2CellID = Column(Integer, nullable=False)
    countryCode = Column(String, nullable=False)
    isSanctioned = Column(Boolean, nullable=True)
    eez = Column(Integer, nullable=True)


class Polygon(Base):
    __tablename__ = "emdyn.polygon_location"
    edID = Column(UUID, primary_key=True, index=True)
    locID = Column(UUID, nullable=False)
    slocID = Column(String, nullable=True)
    polygon_metadata = Column('metadata', String, nullable=True)
    locName = Column(String, nullable=True)
    countryCode = Column(String, nullable=False)
    locType = Column(String, nullable=False)
    locSubType = Column(String, nullable=True)
    locOperator = Column(String, nullable=True)
    locWeb = Column(String, nullable=True)
    locPhone = Column(String, nullable=True)
    locAddrs = Column(String, nullable=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    locSurf = Column(Float, nullable=False)
    locPol = Column(ARRAY(Float), nullable=False)
    timestamp = Column(DATETIME, nullable=False)
    dataSet = Column(Integer, nullable=False)


class CellTower(Base):
    __tablename__ = "emdyn.cell_towers_signals_v2"
    edID = Column(UUID, primary_key=True, index=True)
    tedID = Column(UUID, nullable=False)
    s2CellID = Column(Integer, nullable=False)
    longitude = Column(Float, nullable=False)
    latitude = Column(Float, nullable=False)
    timestamp = Column(DATETIME, nullable=False)
    radio = Column(String, nullable=False)
    mcc = Column(Integer, nullable=False)
    net = Column(Integer, nullable=False)
    cell = Column(Integer, nullable=False)
    range = Column(Integer, nullable=False)
    countryCode = Column(String, nullable=False)
    operator = Column(String, nullable=True)
    dataSet = Column(Integer, nullable=False)


class DatabaseSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix='')

    CH_SERVER: str = ""
    CH_PORT: int = 0
    CH_PASSWORD: str = ""
    CH_DATABASE_NAME: str = ""
    CH_USER_NAME: str = ""
    CH_DATABASE_DRIVER: str = ""


connection = DatabaseSettings()


def get_connection_string() -> str:
    """Returns the connection string for the ClickHouse database."""
    return (f'{connection.CH_DATABASE_DRIVER}://{connection.CH_USER_NAME}:{connection.CH_PASSWORD}@'
            f'{connection.CH_SERVER}:{connection.CH_PORT}/{connection.CH_DATABASE_NAME}')


engine = create_engine(
    get_connection_string(),
    connect_args={"settings": {"log_tracebacks": False}},
)
session = make_session(engine)


def run_query(query_text: str, params: dict | None = None) -> tuple[list, CHResponse]:
    """
    Executes a database query using the provided query text and returns the result along with a response
    object indicating the status of the operation. Handles database exceptions and ensures that the
    response object contains appropriate status and error message in case of an exception.

    Arguments:
        query_text: str
            The SQL query string to be executed.

    Returns:
        tuple[list, CHResponse]
            A tuple containing the query result as a list and the response object indicating
            the status of the operation.
    """
    query = text(query_text)
    data = []
    response = CHResponse(status=200, message="OK")

    try:
        with engine.connect() as conn:
            result = conn.execute(query, params or {})
            if result:
                data.extend(result.fetchall())

    except DatabaseException as e:
        response = CHResponse(status=500, message=str(e))
        return data, response

    return data, response
