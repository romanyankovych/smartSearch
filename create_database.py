"""
SQLite Database Setup for Government Intelligence System
Creates tables and populates with sample data for:
- Events, Radio logs, Vessels, WiFi, Mobility, CellTower, and Location data
"""

import sqlite3
import json
from pathlib import Path

# Database file path
DB_PATH = "intelligence.db"


def create_connection():
    """Create a database connection to SQLite database"""
    conn = sqlite3.connect(DB_PATH)
    return conn


def create_tables(conn):
    """Create all tables with proper schema"""
    cursor = conn.cursor()
    
    # Event Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS events (
        edID TEXT PRIMARY KEY,
        title TEXT,
        type TEXT,
        subType TEXT,
        fatalities INTEGER,
        dangerScore REAL,
        metadata TEXT,
        description TEXT,
        location TEXT,
        urls TEXT,
        tags TEXT,
        actors TEXT,
        s2CellID TEXT,
        longitude REAL,
        latitude REAL,
        timestamp DATETIME,
        countryCode TEXT,
        dataset TEXT
    )
    """)
    
    # Radio Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS radio (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        s2CellID TEXT,
        longitude REAL,
        latitude REAL,
        edID TEXT,
        timestamp DATETIME,
        dataSet TEXT,
        frequency INTEGER,
        countryCode TEXT,
        frequencyBand TEXT,
        metadata TEXT
    )
    """)
    
    # Vessels Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS vessels (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        vesselID TEXT,
        mmsi INTEGER,
        timestamp DATETIME,
        positionAccuracy INTEGER,
        longitude REAL,
        latitude REAL,
        trueHeading INTEGER,
        imo INTEGER,
        callSign TEXT,
        name TEXT,
        shipType TEXT,
        dimension TEXT,
        etaMonth INTEGER,
        etaDay INTEGER,
        etaHour INTEGER,
        etaMinute INTEGER,
        destination TEXT,
        vendor TEXT,
        s2CellID TEXT,
        countryCode TEXT,
        dataset TEXT
    )
    """)
    
    # WiFi Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS wifi (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        s2CellID TEXT,
        ssID TEXT,
        bssid TEXT,
        longitude REAL,
        latitude REAL,
        countryCode TEXT,
        isMobile INTEGER,
        status INTEGER
    )
    """)
    
    # Mobility Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS mobility (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        edID TEXT,
        s2CellID TEXT,
        sdID TEXT,
        longitude REAL,
        latitude REAL,
        timestamp DATETIME,
        ipAddress TEXT,
        ipAddressV6 TEXT,
        ha REAL,
        countryCode TEXT,
        cityHASC TEXT,
        carrier TEXT,
        dataSet TEXT
    )
    """)
    
    # CellTower Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS celltower (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        edID TEXT,
        tedID TEXT,
        s2CellID TEXT,
        longitude REAL,
        latitude REAL,
        timestamp DATETIME,
        radio TEXT,
        mcc INTEGER,
        net INTEGER,
        cell INTEGER,
        range INTEGER,
        countryCode TEXT,
        operator TEXT,
        dataSet TEXT
    )
    """)
    
    # Location Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS location (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        edID TEXT,
        locID TEXT,
        slocID TEXT,
        metadata TEXT,
        locName TEXT,
        countryCode TEXT,
        locType TEXT,
        locSubType TEXT,
        locOperator TEXT,
        locWeb TEXT,
        locPhone TEXT,
        locAddrs TEXT,
        latitude REAL,
        longitude REAL,
        locSurf REAL,
        locPol TEXT,
        timestamp DATETIME,
        dataset TEXT
    )
    """)
    
    print("[OK] All tables created successfully")
    conn.commit()


def create_indexes(conn):
    """Create indexes for common query patterns"""
    cursor = conn.cursor()
    
    # Event indexes
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_events_timestamp ON events(timestamp)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_events_country ON events(countryCode)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_events_type ON events(type)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_events_location ON events(latitude, longitude)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_events_s2cell ON events(s2CellID)")
    
    # Radio indexes
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_radio_timestamp ON radio(timestamp)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_radio_frequency ON radio(frequency)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_radio_country ON radio(countryCode)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_radio_s2cell ON radio(s2CellID)")
    
    # Vessels indexes
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_vessels_timestamp ON vessels(timestamp)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_vessels_mmsi ON vessels(mmsi)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_vessels_country ON vessels(countryCode)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_vessels_s2cell ON vessels(s2CellID)")
    
    # WiFi indexes
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_wifi_country ON wifi(countryCode)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_wifi_s2cell ON wifi(s2CellID)")
    
    # Mobility indexes
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_mobility_timestamp ON mobility(timestamp)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_mobility_country ON mobility(countryCode)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_mobility_s2cell ON mobility(s2CellID)")
    
    # CellTower indexes
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_celltower_timestamp ON celltower(timestamp)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_celltower_country ON celltower(countryCode)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_celltower_s2cell ON celltower(s2CellID)")
    
    # Location indexes
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_location_country ON location(countryCode)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_location_type ON location(locType)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_location_name ON location(locName)")
    
    print("[OK] All indexes created successfully")
    conn.commit()


def insert_sample_data(conn):
    """Insert sample data into all tables"""
    cursor = conn.cursor()
    
    # Insert Events
    events_data = [
        ('bb5ac659-7478-5b40-a53a-cb049dc18344', 'Vehicle destroyed by fire in the area of Uiverstraat, Badhoevedorp', 'Hazard', 'Fire', 0, 0.0, '{"notes":"Minimal injuries or health effects. Financial loss more than $1,000 USD but less than $5,000 USD. Limited business interruption, less than 1 lost time workday. Limited negative reputational exposure. Mostly reversible impacts.","location":"Netherlands","members":"[]","tags":"[\'vehicle\']"}', 'Minimal injuries or health effects. Financial loss more than $1,000 USD but less than $5,000 USD. Limited business interruption, less than 1 lost time workday. Limited negative reputational exposure. Mostly reversible impacts.', 'Netherlands', "['https://www.hardnieuws.nl/noord-holland/badhoevedorp/canta-brandt-volledig-uit-op-parkeerterrein-uiverstraat-badhoevedorp-56037.html']", "['vehicle']", '[]', '5171787610771251573', 4.794224, 52.334873, '2024-09-20 22:15:10', 'NLD', '20240920'),
        ('c14631ff-e0e9-5616-8c42-0108540b0171', 'Car torched on Jan van Gentstraat, Badhoevedorp', 'Criminality', 'Arson', 0, 0.0, '{"notes":"Minimal injuries or health effects. Financial loss more than $1,000 USD but less than $5,000 USD. Limited business interruption, less than 1 lost time workday. Limited negative reputational exposure. Mostly reversible impacts.","location":"Europe/Paris, Netherlands","members":"[]","tags":"[\'vehicle\', \'carburnings\']"}', 'Minimal injuries or health effects. Financial loss more than $1,000 USD but less than $5,000 USD. Limited business interruption, less than 1 lost time workday. Limited negative reputational exposure. Mostly reversible impacts.', 'Europe/Paris, Netherlands', "['https://www.politie.nl/nieuws/2022/mei/2/04-getuigen-gezocht-van-autobrand-in-badhoevedorp.html']", "['vehicle', 'carburnings']", '[]', '5171787616696268967', 4.793907, 52.33738, '2022-05-02 00:50:53', 'NLD', '20220501'),
        ('b24f3366-6424-5728-ac4c-14264aa617e9', 'Extinction Rebellion activists vandalised The International golf course in Badhoevedorp', 'Criminality', 'Vandalism', 0, 0.0, '{"notes":"Minimal injuries or health effects. Financial loss more than $1,000 USD but less than $5,000 USD. Limited business interruption, less than 1 lost time workday. Limited negative reputational exposure. Mostly reversible impacts.","location":"Netherlands","members":"[\'Extinction Rebellion\']","tags":"[\'environmental\', \'directaction\']"}', 'Minimal injuries or health effects. Financial loss more than $1,000 USD but less than $5,000 USD. Limited business interruption, less than 1 lost time workday. Limited negative reputational exposure. Mostly reversible impacts.', 'Netherlands', "['https://x.com/NLRebellion/status/1801336963959562504']", "['environmental', 'directaction']", "['Extinction Rebellion']", '5171787638502685821', 4.80283, 52.328205, '2024-06-12 20:00:00', 'NLD', '20240612'),
        ('6d13815d-7b69-52f5-b6d5-b044950710b6', 'Extinction Rebellion block KLM sponsored Open Golf Tournament at KLM Open, Amsterdam', 'Protest', 'Demonstration', 0, 0.0, '{"members":"[\'Extinction Rebellion\', \'KLM Royal Dutch Airlines\', \'Tata Group\']","tags":"[\'environmental\']","notes":"Minimal injuries or health effects. Financial loss more than $1,000 USD but less than $5,000 USD. Limited business interruption, less than 1 lost time workday. Limited negative reputational exposure. Mostly reversible impacts.","location":"Netherlands"}', 'Minimal injuries or health effects. Financial loss more than $1,000 USD but less than $5,000 USD. Limited business interruption, less than 1 lost time workday. Limited negative reputational exposure. Mostly reversible impacts.', 'Netherlands', "['https://x.com/nlrebellion/status/1804746179835535382?s=46']", "['environmental']", "['Extinction Rebellion', 'KLM Royal Dutch Airlines', 'Tata Group']", '5171787638823709481', 4.803245, 52.328236, '2024-06-23 05:15:15', 'NLD', '20240623'),
        ('bf093451-b1ed-5438-b008-35f7b1340875', '2 suspects arrested after attempted burglary at Nieuwemeerdijk, Badhoevedorp', 'Criminality', 'Burglary/Theft', 0, 0.0, '{"notes":"No injuries or health effects. Financial loss less than $1,000 USD. No lost time workdays. No impact on reputation. Fully reversible impacts.","location":"Netherlands","members":"[]","tags":"[]"}', 'No injuries or health effects. Financial loss less than $1,000 USD. No lost time workdays. No impact on reputation. Fully reversible impacts.', 'Netherlands', "['https://www.politie.nl/nieuws/2023/juli/26/04-twee-mannen-aangehouden-na-poging-inbraak.html']", '[]', '[]', '5171787642884226899', 4.806551, 52.331284, '2023-07-25 23:00:00', 'NLD', '20230725'),
        ('4e6c5620-0662-55bf-ba29-389cd8bf6caa', 'Man robbed at gunpoint and assaulted on Laan van Vlaanderen, Amsterdam', 'Criminality', 'Armed Robbery', 1, 1.0, '{"notes":"Minimal injuries or health effects. Financial loss more than $1,000 USD but less than $5,000 USD. Limited business interruption, less than 1 lost time workday. Limited negative reputational exposure. Mostly reversible impacts.","location":"Europe/Paris, Netherlands","members":"[]","tags":"[\'mugging\', \'firearm\']"}', 'Minimal injuries or health effects. Financial loss more than $1,000 USD but less than $5,000 USD. Limited business interruption, less than 1 lost time workday. Limited negative reputational exposure. Mostly reversible impacts.', 'Europe/Paris, Netherlands', "['https://www.politie.nl/nieuws/2022/februari/9/05-man-beroofd-van-horloge-politie-zoekt-getuigen.html']", "['mugging', 'firearm']", '[]', '5171787680035947009', 4.805869, 52.346462, '2022-02-08 22:03:00', 'NLD', '20220208'),
        ('f2510d16-8ce2-56c0-8e64-aa247d521109', 'Explosive device thrown at house on Bastenakenstraat, Amsterdam', 'Bombing', 'Improvised Incendiary Device', 0, 0.0, '{"notes":"Minimal injuries or health effects. Financial loss more than $1,000 USD but less than $5,000 USD. Limited business interruption, less than 1 lost time workday. Limited negative reputational exposure. Mostly reversible impacts.","location":"Netherlands","members":"[]","tags":"[\'residential\']"}', 'Minimal injuries or health effects. Financial loss more than $1,000 USD but less than $5,000 USD. Limited business interruption, less than 1 lost time workday. Limited negative reputational exposure. Mostly reversible impacts.', 'Netherlands', "['https://www.crimesite.nl/woning-in-amsterdam-west-al-vier-keer-doelwit-aanslag/']", "['residential']", '[]', '5171787703518350649', 4.81498, 52.343, '2024-07-06 04:00:00', 'NLD', '20240706'),
        ('62d73e09-c088-549e-80d0-e3009841de70', '7 arrested, 2 kg of cocaine seized on A4 Motorway in Amsterdam', 'Criminality', 'Drug Possession', 0, 0.0, '{"members":"[]","tags":"[\'cocaine\']","notes":"No injuries or health effects. Financial loss less than $1,000 USD. No lost time workdays. No impact on reputation. Fully reversible impacts.","location":"Europe/Paris, Netherlands"}', 'No injuries or health effects. Financial loss less than $1,000 USD. No lost time workdays. No impact on reputation. Fully reversible impacts.', 'Europe/Paris, Netherlands', "['https://www.politie.nl/nieuws/2022/mei/16/11-zeven-aanhoudingen-na-aantreffen-verdovende-middelen-en-wapens.html']", "['cocaine']", '[]', '5171787709781576497', 4.822047, 52.338287, '2022-05-09 22:00:00', 'NLD', '20220508'),
        ('a95109d4-61f1-551c-b998-7a9d016247e0', 'Explosives found in a seized vehicle at the police station on Johan Huizingalaan, Amsterdam', 'Bombing', 'IED Find', 0, 0.0, '{"notes":"Minimal injuries or health effects. Financial loss more than $1,000 USD but less than $5,000 USD. Limited business interruption, less than 1 lost time workday. Limited negative reputational exposure. Mostly reversible impacts.","location":"Europe/Paris, Netherlands","members":"[]","tags":"[]"}', 'Minimal injuries or health effects. Financial loss more than $1,000 USD but less than $5,000 USD. Limited business interruption, less than 1 lost time workday. Limited negative reputational exposure. Mostly reversible impacts.', 'Europe/Paris, Netherlands', "['https://crime-nieuws.nl/explosieven-gevonden-in-auto-op-politieterrein-met-in-beslag-genomen-voertuigen-in-amsterdam/']", '[]', '[]', '5171787722597589735', 4.827917, 52.346596, '2022-04-06 22:00:00', 'NLD', '20220405'),
        ('e8cfa7d3-6104-52cb-a4ab-4242dc69d85f', 'Body of a dead man found in Nieuwe Meer, Amsterdamse Bos, Amsterdam', 'Other', 'Other', 1, 1.0, '{"members":"[]","tags":"[]","notes":"Fatalities, multiple permanent disabilities or hospitalisation. Significant financial loss, more than $50,000. Significant business interruption, more than 6 lost time workdays. Major negative reputational exposure. Outside assistance required to contain risk. Significant irreversible impacts.","location":"Netherlands"}', 'Fatalities, multiple permanent disabilities or hospitalisation. Significant financial loss, more than $50,000. Significant business interruption, more than 6 lost time workdays. Major negative reputational exposure. Outside assistance required to contain risk. Significant irreversible impacts.', 'Netherlands', "['https://www.hardnieuws.nl/noord-holland/amsterdam/lichaam-dode-man-aangetroffen-in-nieuwe-meer-koenenkade-amsterdam-39434.html']", '[]', '[]', '5171787787710056701', 4.822995, 52.329826, '2023-03-06 23:00:00', 'NLD', '20230306'),
    ]
    
    cursor.executemany("""
        INSERT INTO events (edID, title, type, subType, fatalities, dangerScore, metadata, 
                          description, location, urls, tags, actors, s2CellID, longitude, 
                          latitude, timestamp, countryCode, dataset)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, events_data)
    print(f"[OK] Inserted {len(events_data)} events")
    
    # Insert Radio data
    radio_data = [
        ('4565743370359767575', 62.440933, 39.348602, '425424cf-c065-5170-a497-17873cac0275', '2023-02-02 23:03:22', '20230825', 156500000, 'TKM', 'Very high frequency', '{"errorEllipses": {"w1": {"major": 24.1981430956141, "minor": 4.228801331167, "rotation": 38.2181120561}, "w5": {"major": 24.1981430956141, "minor": 4.228801331167, "rotation": 38.2181120561}, "w25": {"major": 24.1981430956141, "minor": 4.228801331167, "rotation": 38.2181120561}}, "EarthCenteredEarthFixed": {"x": 2287.98211281399, "y": 1875.93483265202, "z": 5631.408146126169}}'),
        ('4565745666535516815', 62.40045, 39.207264, 'ba571f7f-abbd-5c0d-a721-32f27b8313c9', '2023-02-02 23:03:26', '20230825', 156500000, 'TKM', 'Very high frequency', '{"errorEllipses": {"w1": {"major": 22.6268210083948, "minor": 3.7770449535445, "rotation": 36.3940169498}, "w5": {"major": 22.6268210083948, "minor": 3.7770449535445, "rotation": 36.3940169498}, "w25": {"major": 22.6268210083948, "minor": 3.7770449535445, "rotation": 36.3940169498}}, "EarthCenteredEarthFixed": {"x": 2295.70600221418, "y": 1872.81683551015, "z": 5629.33009780234}}'),
        ('4566286328554965789', 62.811333, 40.73619, '6f2048d4-913d-5adc-87cc-ef37233b8d4d', '2023-02-02 23:03:25', '20230825', 156500000, 'UZB', 'Very high frequency', '{"errorEllipses": {"w1": {"major": 20.790934094120598, "minor": 4.112645225121301, "rotation": 41.1298803173}, "w5": {"major": 20.790934094120598, "minor": 4.112645225121301, "rotation": 41.1298803173}, "w25": {"major": 20.790934094120598, "minor": 4.112645225121301, "rotation": 41.1298803173}}, "EarthCenteredEarthFixed": {"x": 2214.1123250373603, "y": 1906.8715414735, "z": 5650.4065028759505}}'),
        ('4593609353668092275', 50.44848, 32.58505, 'dfa3ea0d-6d73-5bba-8dd3-937b69ff3148', '2023-02-02 23:02:04', '20230825', 156550000, 'IRN', 'Very high frequency', '{"errorEllipses": {"w1": {"major": 7.368138993939501, "minor": 2.7983722315692, "rotation": 22.137899984}, "w5": {"major": 7.368138993939501, "minor": 2.7983722315692, "rotation": 22.137899984}, "w25": {"major": 7.368138993939501, "minor": 2.7983722315692, "rotation": 22.137899984}}, "EarthCenteredEarthFixed": {"x": 3428.94955032893, "y": 2191.64433670974, "z": 4894.70095656554}}'),
        ('4603403817259447233', 45.277615, 32.75249, 'efea20d5-5cac-523b-9920-94831351399d', '2023-02-02 23:01:45', '20230825', 156800000, 'IRQ', 'Very high frequency', '{"errorEllipses": {"w1": {"major": 10.6711312919522, "minor": 3.5096544611016998, "rotation": 32.4832451078}, "w5": {"major": 10.6711312919522, "minor": 3.5096544611016998, "rotation": 32.4832451078}, "w25": {"major": 10.6711312919522, "minor": 3.5096544611016998, "rotation": 32.4832451078}}, "EarthCenteredEarthFixed": {"x": 3780.98560648656, "y": 2432.24393998981, "z": 4509.12773212015}}'),
        ('4607192406105790593', 47.507717, 34.293533, 'c07a6f7e-7f46-5eeb-8834-f9a113f0a1c1', '2023-02-02 23:02:47', '20230825', 156825000, 'IRN', 'Very high frequency', '{"errorEllipses": {"w1": {"major": 12.4487744290119, "minor": 2.6934770775825, "rotation": 45.9510746465}, "w5": {"major": 12.4487744290119, "minor": 2.6934770775825, "rotation": 45.9510746465}, "w25": {"major": 12.4487744290119, "minor": 2.6934770775825, "rotation": 45.9510746465}}, "EarthCenteredEarthFixed": {"x": 3565.92051741877, "y": 2431.91626890068, "z": 4680.09205226841}}'),
        ('4607285130239331407', 47.78083, 34.666904, '9067b9dc-2b96-53a9-9452-cdd80eab8eef', '2023-02-02 23:02:47', '20230825', 156800000, 'IRN', 'Very high frequency', '{"errorEllipses": {"w1": {"major": 11.6677118082795, "minor": 2.4803460913079003, "rotation": 45.5872175876}, "w5": {"major": 11.6677118082795, "minor": 2.4803460913079003, "rotation": 45.5872175876}, "w25": {"major": 11.6677118082795, "minor": 2.4803460913079003, "rotation": 45.5872175876}}, "EarthCenteredEarthFixed": {"x": 3531.53466310513, "y": 2442.3337425660998, "z": 4700.541255536429}}'),
        ('4607297965878555357', 47.70805, 34.568176, 'ff99f47c-679c-5a61-b415-ad614605255e', '2023-02-02 23:02:47', '20230825', 156775000, 'IRN', 'Very high frequency', '{"errorEllipses": {"w1": {"major": 11.8998561328092, "minor": 2.5609221322946, "rotation": 45.6033159584}, "w5": {"major": 11.8998561328092, "minor": 2.5609221322946, "rotation": 45.6033159584}, "w25": {"major": 11.8998561328092, "minor": 2.5609221322946, "rotation": 45.6033159584}}, "EarthCenteredEarthFixed": {"x": 3540.6775301757903, "y": 2439.6485902648697, "z": 4695.110454252021}}'),
        ('4609518913608453277', 47.011402, 35.64924, '862844b7-5bdb-546b-8090-8c477dd1a06e', '2023-02-02 23:02:08', '20230825', 156800000, 'IRN', 'Very high frequency', '{"errorEllipses": {"w1": {"major": 8.6422562220937, "minor": 2.5912075707647, "rotation": 33.9498368903}, "w5": {"major": 8.6422562220937, "minor": 2.5912075707647, "rotation": 33.9498368903}, "w25": {"major": 8.6422562220937, "minor": 2.5912075707647, "rotation": 33.9498368903}}, "EarthCenteredEarthFixed": {"x": 3540.3212047034704, "y": 2539.22570922187, "z": 4642.65107571924}}'),
    ]
    
    cursor.executemany("""
        INSERT INTO radio (s2CellID, longitude, latitude, edID, timestamp, dataSet, 
                          frequency, countryCode, frequencyBand, metadata)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, radio_data)
    print(f"[OK] Inserted {len(radio_data)} radio logs")
    
    # Insert Vessels data
    vessels_data = [
        ('b2b67690-7d9f-5c1e-9bef-cd2cd66057be', 312754000, '2022-04-23 11:09:38', 1, 27.899763, 43.196514, None, 9938468, 'V3YV7', 'EXPERT-3', '', '', 1, 1, None, None, 'VARNA', '', '4657939806597204201', 'BLZ', '20220423'),
        ('b2b67690-7d9f-5c1e-9bef-cd2cd66057be', 312754000, '2022-04-23 11:11:08', 1, 27.899763, 43.196514, None, 9938468, 'V3YV7', 'EXPERT-3', '', '', 1, 1, None, None, 'VARNA', '', '4657939806597204201', 'BLZ', '20220423'),
        ('b2b67690-7d9f-5c1e-9bef-cd2cd66057be', 312754000, '2022-04-23 11:21:13', 1, 27.899769, 43.196518, 6, 9938468, 'V3YV7', 'EXPERT-3', '', '', 1, 1, None, None, 'VARNA', '', '4657939806597227607', 'BLZ', '20220423'),
        ('b2b67690-7d9f-5c1e-9bef-cd2cd66057be', 312754000, '2022-04-23 11:30:36', 1, 27.899778, 43.196526, None, 9938468, 'V3YV7', 'EXPERT-3', '', '', 1, 1, None, None, 'VARNA', '', '4657939806597410631', 'BLZ', '20220423'),
        ('b2b67690-7d9f-5c1e-9bef-cd2cd66057be', 312754000, '2022-04-23 11:31:21', 1, 27.899778, 43.196526, None, 9938468, 'V3YV7', 'EXPERT-3', '', '', 1, 1, None, None, 'VARNA', '', '4657939806597410631', 'BLZ', '20220423'),
        ('b2b67690-7d9f-5c1e-9bef-cd2cd66057be', 312754000, '2022-04-23 11:41:39', 1, 27.899782, 43.19653, 6, 9938468, 'V3YV7', 'EXPERT-3', '', '', 1, 1, None, None, 'VARNA', '', '4657939806597388055', 'BLZ', '20220423'),
        ('b2b67690-7d9f-5c1e-9bef-cd2cd66057be', 312754000, '2022-04-23 11:51:38', 0, 27.899788, 43.196533, 6, 9938468, 'V3YV7', 'EXPERT-3', '', '', 1, 1, None, None, 'VARNA', '', '4657939806597354203', 'BLZ', '20220423'),
        ('b2b67690-7d9f-5c1e-9bef-cd2cd66057be', 312754000, '2022-04-23 11:51:50', 0, 27.899788, 43.196533, 6, 9938468, 'V3YV7', 'EXPERT-3', '', '', 1, 1, None, None, 'VARNA', '', '4657939806597354203', 'BLZ', '20220423'),
        ('b2b67690-7d9f-5c1e-9bef-cd2cd66057be', 312754000, '2022-04-23 12:01:58', 1, 27.899788, 43.196533, 6, 9938468, 'V3YV7', 'EXPERT-3', '', '', 1, 1, None, None, 'VARNA', '', '4657939806597354203', 'BLZ', '20220423'),
        ('b2b67690-7d9f-5c1e-9bef-cd2cd66057be', 312754000, '2022-04-23 12:11:59', 1, 27.899788, 43.196533, 6, 9938468, 'V3YV7', 'EXPERT-3', '', '', 1, 1, None, None, 'VARNA', '', '4657939806597354203', 'BLZ', '20220423'),
        ('b2b67690-7d9f-5c1e-9bef-cd2cd66057be', 312754000, '2022-04-23 12:14:12', 1, 27.89979, 43.196537, None, 9938468, 'V3YV7', 'EXPERT-3', '', '', 1, 1, None, None, 'VARNA', '', '4657939806597367989', 'BLZ', '20220423'),
        ('b2b67690-7d9f-5c1e-9bef-cd2cd66057be', 312754000, '2022-04-23 12:22:08', 0, 27.89979, 43.196537, 6, 9938468, 'V3YV7', 'EXPERT-3', '', '', 1, 1, None, None, 'VARNA', '', '4657939806597367989', 'BLZ', '20220423'),
        ('b2b67690-7d9f-5c1e-9bef-cd2cd66057be', 312754000, '2022-04-23 12:32:20', 1, 27.89979, 43.196533, 6, 9938468, 'V3YV7', 'EXPERT-3', '', '', 1, 1, None, None, 'VARNA', '', '4657939806597353799', 'BLZ', '20220423'),
    ]
    
    cursor.executemany("""
        INSERT INTO vessels (vesselID, mmsi, timestamp, positionAccuracy, longitude, latitude, 
                           trueHeading, imo, callSign, name, shipType, dimension, etaMonth, 
                           etaDay, etaHour, etaMinute, destination, vendor, s2CellID, 
                           countryCode, dataset)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, vessels_data)
    print(f"[OK] Inserted {len(vessels_data)} vessel records")
    
    # Insert WiFi data
    wifi_data = [
        ('4579601241871833853', 'sara98', '41256038580163105', 51.488728, 35.738026, 'IRN', 0, 0),
        ('4579601241908510451', 'postal', '110884593877395', 51.488617, 35.738323, 'IRN', 0, 0),
        ('4579601241908510451', 'postal', '76711026074547093', 51.488617, 35.738323, 'IRN', 0, 0),
        ('4579601241929544403', 'ML141_44B4', '74774232936115', 51.48828, 35.738346, 'IRN', 0, 0),
        ('4579601241932606501', 'Galaxy A03s8aa3', '103970374144937', 51.48824, 35.738224, 'IRN', 0, 0),
        ('4579601241933761177', 'Honor 8X', '207680547255785', 51.48833, 35.738274, 'IRN', 0, 0),
        ('4579601241933761177', 'Honor 8X', '146199884790585221', 51.48833, 35.738274, 'IRN', 0, 0),
    ]
    
    cursor.executemany("""
        INSERT INTO wifi (s2CellID, ssID, bssid, longitude, latitude, countryCode, isMobile, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, wifi_data)
    print(f"[OK] Inserted {len(wifi_data)} WiFi records")
    
    # Insert Mobility data
    mobility_data = [
        ('f68415a3-8c0c-5103-8000-00ade3362185', '10782512983816874685', 'fec43abc-a80a-543d-940f-c52179dbe71d', -58.26811, -34.73081, '2022-10-20 22:14:30', '', '/2800:810:4f6:0:0:0:0:0', 9.0, 'ARG', 'ARG.BA.QU', '', '20221028'),
        ('75264652-2639-511d-8000-01679a8361fa', '10844113818093405393', 'b7cb834b-1d7d-525d-8cca-491d97eff5b4', -68.8929, -32.85858, '2022-10-23 17:22:53', '/201.254.94.0', '', 9.8, 'ARG', 'ARG.MZ.LH', 'Telefonica de Argentina', '20221028'),
        ('75264652-2639-511d-8000-01679a8361fa', '10844113818093420525', 'b7cb834b-1d7d-525d-8cca-491d97eff5b4', -68.89289, -32.858578, '2022-10-23 17:22:53', '/201.254.94.0', '', 9.8, 'ARG', 'ARG.MZ.LH', 'Telefonica de Argentina', '20221028'),
        ('09fc9a6c-5d4a-553a-8000-030ea1f41fe9', '10789714518224637277', '1e09f4a1-2fba-54d1-bb0f-95d81cb71e29', -58.61046, -34.73312, '2022-10-17 00:36:35', '', '/2800:810:441:0:0:0:0:0', 6.0, 'ARG', 'ARG.BA.LM', '', '20221028'),
        ('09fc9a6c-5d4a-553a-8000-030ea1f41fe9', '10789717129058237485', '1e09f4a1-2fba-54d1-bb0f-95d81cb71e29', -58.61165, -34.71324, '2022-10-22 18:51:45', '', '/2800:810:441:0:0:0:0:0', 12.0, 'ARG', 'ARG.BA.LM', '', '20221028'),
        ('5ab0d4f4-960c-5b4f-8000-0377bde53ef5', '10671071247218223251', '5b48e088-1027-53f7-9600-e3baff761adf', -64.12635, -25.11356, '2022-10-17 02:05:58', '/179.62.114.128', '', 19.0, 'ARG', 'ARG.SA.AN', 'Red Intercable Digital S.A.', '20221028'),
        ('5ab0d4f4-960c-5b4f-8000-0377bde53ef5', '10671087009612638635', '5b48e088-1027-53f7-9600-e3baff761adf', -64.2167, -24.93329, '2022-10-22 00:42:47', '/190.103.234.138', '', 35.0, 'ARG', 'ARG.SA.AN', 'Red Intercable Digital S.A.', '20221028'),
        ('5ab0d4f4-960c-5b4f-8000-0377bde53ef5', '10671087009609897995', '5b48e088-1027-53f7-9600-e3baff761adf', -64.21669, -24.93327, '2022-10-22 01:24:22', '/190.103.234.138', '', 10.0, 'ARG', 'ARG.SA.AN', 'Red Intercable Digital S.A.', '20221028'),
        ('cdd06d17-2558-5bbd-8000-03d3336d7c3b', '10681223129520141343', '8a3317ff-5a3a-5788-a38d-fa275d9a3d04', -64.24408, -27.74285, '2022-10-17 13:28:35', '/181.199.153.0', '', 11.0, 'ARG', 'ARG.SE.BA', 'Teledifusora S.A.', '20221028'),
    ]
    
    cursor.executemany("""
        INSERT INTO mobility (edID, s2CellID, sdID, longitude, latitude, timestamp, 
                            ipAddress, ipAddressV6, ha, countryCode, cityHASC, carrier, dataSet)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, mobility_data)
    print(f"[OK] Inserted {len(mobility_data)} mobility records")
    
    # Insert CellTower data
    celltower_data = [
        ('211f968d-32e9-581b-a553-7008a1882eff', '205147ad-da16-500a-b1cf-8726b213d150', '3848548475138955237', 128.71423, 35.305252, '2019-05-19 08:28:15', 'UMTS', 450, 8, 85983972, 158, '', 'KT', '20240605'),
        ('e3ce6db4-d367-58cd-920a-f6d2c7843a6a', 'c08a806c-9411-5c9d-8535-41095a4f0a28', '3848548475193058743', 128.71397, 35.305103, '2019-05-31 09:04:31', 'UMTS', 450, 8, 85983973, 137, '', 'KT', '20240605'),
        ('ffe98a9d-8059-5be5-87ae-a61767ffcfb5', '6b1af909-a759-558a-bdc4-ac990a7208e7', '3848548475505958521', 128.71524, 35.30478, '2020-01-10 00:38:31', 'LTE', 450, 6, 38632192, 548, '', 'LG Telecom', '20240605'),
        ('6d9c40af-465c-5723-b859-25ff48ab6c61', '43ddef51-9e0f-5fb7-9766-9c76a547e9cd', '3848548475898826353', 128.7149, 35.30589, '2020-01-29 12:20:49', 'LTE', 450, 5, 8947971, 452, '', 'SK Telecom', '20240605'),
        ('cece66bf-dcca-574d-a9e9-cb2e28e21541', '65021ec8-f2d6-59e5-b5f0-6e915f4bc4ba', '3848548476269088739', 128.71474, 35.30645, '2020-01-20 05:44:17', 'LTE', 450, 8, 44268812, 450, '', 'KT', '20240605'),
        ('c3a79599-9904-5185-ada3-2d77f737df9a', '624af810-ed03-5384-aeab-08c1ba8b36fc', '3848548478874228245', 128.71341, 35.309208, '2020-06-15 18:22:09', 'LTE', 450, 5, 8932875, 1116, '', 'SK Telecom', '20240605'),
        ('02f0db7b-4a95-567b-a90e-fbbbc7c0dc70', 'e902e1f9-9dd3-56cd-92e8-a144b9da02a9', '3848548478898028281', 128.7135, 35.309258, '2018-02-03 09:23:50', 'LTE', 450, 5, 9179659, 1043, '', 'SK Telecom', '20240605'),
        ('810a34d8-81e4-50a3-bba2-f78b16da8d9c', 'c30ff964-0b39-5e42-8130-aca61da801d6', '3848548484588282895', 128.7158, 35.31041, '2017-02-22 14:02:36', 'LTE', 450, 5, 15656707, 1019, '', 'SK Telecom', '20240605'),
        ('6f2084b5-f846-5b3d-8671-c9d1a288c263', '7b472ae9-0741-582d-8238-ac9c564102fb', '3848548490625894219', 128.7081, 35.31557, '2016-07-09 02:46:48', 'LTE', 450, 8, 40933379, 935, '', 'KT', '20240605'),
        ('291436f0-e75c-5fe0-8ad6-5a52a02d838b', '4dcd2569-5c18-585a-89c5-17b189133fbc', '3848548493215143823', 128.70885, 35.311886, '2020-01-10 00:38:31', 'LTE', 450, 6, 37548306, 327, '', 'LG Telecom', '20240605'),
        ('fc8c8981-ea83-5e84-89b0-b3c590fb4eff', '62c20ae4-a024-5c37-ab3a-fb909ce15a0c', '3848548493948616121', 128.70865, 35.31335, '2020-01-29 12:20:49', 'LTE', 450, 5, 15625499, 458, '', 'SK Telecom', '20240605'),
    ]
    
    cursor.executemany("""
        INSERT INTO celltower (edID, tedID, s2CellID, longitude, latitude, timestamp, 
                              radio, mcc, net, cell, range, countryCode, operator, dataSet)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, celltower_data)
    print(f"[OK] Inserted {len(celltower_data)} cell tower records")
    
    # Insert Location data (first 3 entries)
    location_data = [
        ('f80b68b8-be3b-511c-8000-4cf86a0c8506', 'd5355892-f164-54e3-b88b-8984078c8631', '347008', '{"comments":"","polygon_ty":"off-the-shelf","loc_code":"","loc_surf":"154","gis_unique":"1699","status":"Completed"}', 'Elmhurst Memorial Hospital Heliport', 'USA', 'heliport', 'Private', 'Elmhurst Memorial Hospital', '', '', '155 E Brush Hill Rd, Elmhurst, IL 60126, United States', 41.864635, -87.93701, 153.5608, '[[[[41.8646600837736,-87.9371132609532],[41.8646875356876,-87.937100056235],[41.8647017828835,-87.937075036769],[41.8647101227055,-87.9370500173031],[41.8647101227055,-87.9370145730596],[41.8647007404058,-87.9369860786678],[41.8646857982247,-87.9369624491722],[41.8646621687291,-87.9369478544837],[41.8646270719782,-87.9369516769022],[41.86460309499,-87.9369673140684],[41.8645874578238,-87.9369937235047],[41.8645843303905,-87.9370149205522],[41.8645850253757,-87.9370340326443],[41.8645867628386,-87.9370486273328],[41.8645881528089,-87.9370632220212],[41.864594755168,-87.9370764267394],[41.864607264901,-87.9370979712795],[41.8646301994114,-87.9371118709828],[41.8646600837736,-87.9371132609532]]]]', '2022-01-29 21:53:00', '20240717'),
        ('65273094-39a3-54d0-8003-fe2815e558a4', '88c7ed70-84c9-5e6c-abf4-d1a99d2fc3b8', '26052', '{"comments":"","polygon_ty":"off-the-shelf","iata":"EKN","icao":"KEKN","loc_code":"","loc_surf":"TURF","gis_unique":"Air12946","status":"Completed"}', 'Fairview Airport', 'USA', 'small_airport', 'Private', '', '', '', 'Leadsville District, WV, United States', 38.9562, -79.7887, 41033.18, '[[[[38.9600538928543,-79.7891162337652],[38.9602619829504,-79.7891983745926],[38.9604919772672,-79.7892421830339],[38.9607110194737,-79.7891819464271],[38.9608314926873,-79.7890943295446],[38.9608807771837,-79.7889190957794],[38.9608753011286,-79.7886726732971],[38.9608095884666,-79.7884426789803],[38.9607274476392,-79.7883605381528],[38.9605576899292,-79.7883222057667],[38.9602893632262,-79.7884043465941],[38.9601743660678,-79.788535771918],[38.9597472337652,-79.7887164817384],[38.9593885521521,-79.7887876704555],[38.959081893063,-79.788804098621],[38.9588354705807,-79.78877124229],[38.9586108145079,-79.7885907334659],[38.9535442322804,-79.7887438620142],[38.9529966267642,-79.7892038506478],[38.953226621081,-79.7893106337234],[38.9532991788119,-79.7892846224614],[38.9555799557869,-79.7893037886545],[38.9558564965725,-79.7894352139784],[38.9565355274126,-79.7894516421439],[38.9573391385077,-79.7891230788342],[38.9597622929169,-79.7890053436482],[38.9600538928543,-79.7891162337652]]]]', '2022-01-25 18:56:00', '20240717'),
        ('ebf91e8b-9137-5a24-8009-1ea8e169981b', '5279dd27-2d9b-5897-83d1-bd776ae2342f', '318197', '{"polygon_ty":"off-the-shelf","loc_code":"","loc_surf":"58764","gis_unique":"Air1014","status":"Completed","comments":""}', 'Pratt Landing Airport', 'USA', 'small_airport', 'Private', 'Claude Pratt', '', '', 'Houston County School District, AL, United States', 31.064693, -85.43898, 58396.594, '[[[[31.0646211862042,-85.4437306545506],[31.0651510371504,-85.4436380592396],[31.0650815906672,-85.4434091430541],[31.0648372419298,-85.4380771963957],[31.0647240698831,-85.4349855418452],[31.0647174406588,-85.4340421278344],[31.0648383289815,-85.4340369836505],[31.0648606655663,-85.4333980899965],[31.0646193399381,-85.433434892563],[31.064359533735,-85.4335059595879],[31.0640812468057,-85.4336150982333],[31.0634561853047,-85.433895559171],[31.0636437912547,-85.4348929465342],[31.0641479212813,-85.4349238116378],[31.0643125351675,-85.4350318395007],[31.0643434002712,-85.4372695595165],[31.0645183025253,-85.4403972233546],[31.0646211862042,-85.4437306545506]]]]', '2022-01-08 04:37:00', '20240717'),
    ]
    
    cursor.executemany("""
        INSERT INTO location (edID, locID, slocID, metadata, locName, countryCode, 
                            locType, locSubType, locOperator, locWeb, locPhone, locAddrs, 
                            latitude, longitude, locSurf, locPol, timestamp, dataset)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, location_data)
    print(f"[OK] Inserted {len(location_data)} location records")
    
    conn.commit()


def print_database_stats(conn):
    """Print statistics about the database"""
    cursor = conn.cursor()
    
    print("\n" + "="*60)
    print("DATABASE STATISTICS")
    print("="*60)
    
    tables = ['events', 'radio', 'vessels', 'wifi', 'mobility', 'celltower', 'location']
    
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        print(f"{table.upper():15} : {count:6} records")
    
    print("="*60)


def main():
    """Main execution function"""
    print("\n>>> Starting Database Setup for Intelligence System")
    print("="*60)
    
    # Remove existing database if present
    if Path(DB_PATH).exists():
        Path(DB_PATH).unlink()
        print(f"[OK] Removed existing database: {DB_PATH}")
    
    # Create connection
    conn = create_connection()
    print(f"[OK] Created new database: {DB_PATH}")
    
    # Create tables
    create_tables(conn)
    
    # Create indexes for performance
    create_indexes(conn)
    
    # Insert sample data
    print("\n>>> Inserting sample data...")
    insert_sample_data(conn)
    
    # Print statistics
    print_database_stats(conn)
    
    # Close connection
    conn.close()
    
    print(f"\n>>> Database setup complete!")
    print(f">>> Database file: {Path(DB_PATH).absolute()}")
    print("\nThe database is now ready for LLM-to-SQL queries via Ollama.")


if __name__ == "__main__":
    main()
