from sqlalchemy import create_engine, delete 
from sqlalchemy.orm import sessionmaker
import pytest 
from app.models.base import Base 
from app.models.report import Report 
from app.main import app 
from app.database import get_db 


TEST_DATABASE_URL = "postgresql+psycopg://localhost:5432/warsaw_alert_test"
test_engine = create_engine(TEST_DATABASE_URL)

TestingSessionLocal = sessionmaker(bind=test_engine)

"""
scope="session" once for all tests / once per session 
scope="fucntion" once for each test  
autouse=True automaticaly launches 
"""
@pytest.fixture(scope="session", autouse=True) #declares a fixture(provides setup and clean up for tests)
def setup_database():
    assert test_engine.url.database == "warsaw_alert_test" #aditional protection 
    
    Base.metadata.create_all(bind=test_engine) #creates tables 
    
    yield#control to tests 
    
    Base.metadata.drop_all(bind=test_engine) #delets tables 
    """
    Base - declarative base shared by sqlalchemy models
    metadat - info about registered tables , columns , relationships ,  consrtaints 
    drop all - delete
    
    bind - parameter which determines which db receives those commands 
    if bind=engine -> real db 
    """

def override_get_db():
    with TestingSessionLocal() as session:
        yield session 

@pytest.fixture(scope="session", autouse=True)
def override_database(setup_database): #set_db garantees tables are provided before changing 
    app.dependency_overrides[get_db] = override_get_db
    # dependancy_overrides changes the dapendancies
    # [get_db]= override_get_db from original = to the one which changes

    # override_get_db not override_get_db() becasue we pass a reference to the fucntion without executing it
    yield #texts launched pushed 

    app.dependency_overrides.clear()#remove the change after tests 

@pytest.fixture(scope="function", autouse=True)
def clean_database(override_database): #override_database sets the testing enviroment 
    with TestingSessionLocal() as session: 
        session.execute(delete(Report)) #deletes evrything from tables 
        session.commit() # saves changes 

# seeding giving testing data for test

# as default pytest.fixture(scope="function", autouse=False)
@pytest.fixture()
# clean_database garantees the db is clean before upserting the data
def seed_reports(clean_database):
    with TestingSessionLocal() as session: 
        reports = [
            Report(
                title="Car accident", 
                description="Two cars collided", 
                latitude=52.23, 
                longitude=21.01, 
                category="accident", 
                status="approved"
            ), 
            Report(
                title="Fire", 
                description="Fire reported in the building", 
                latitude=52.25, 
                longitude=21.03, 
                category="fire", 
                status="pending"
            )
        ]
        
        session.add_all(reports) #a num of object into session 
        session.commit()
