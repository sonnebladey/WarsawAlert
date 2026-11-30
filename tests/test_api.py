from fastapi.testclient import TestClient 
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health") #simulates get request 
    
    assert response.status_code == 200
    assert response.json() == {"status":"ok"}

def test_invalid_limit():
    response = client.get("/reports?limit=101")

    assert response.status_code == 422

def test_invalid_offset():
    response = client.get("/reports?offset=-1")
    
    assert response.status_code == 422

def test_invalid_status():
    response = client.get("/reports?status=banana")
    
    assert response.status_code == 422

def test_filter_by_status(seed_reports):
    response = client.get("/reports?status=approved")
    
    assert response.status_code == 200
    
    reports = response.json()
    
    assert len(reports) == 1 
    assert reports[0]["status"] == "approved"
    assert reports[0]["title"] == "Car accident"


def test_pagination(seed_reports):
    response = client.get("/reports?limit=1&offset=0")
    
    assert response.status_code == 200
    reports = response.json()
    assert len(reports) == 1 

def test_create_report():
    # payload is the data inside http body
    payload = {
        "title":"Road accident", 
        "description":"Two cars collided in Warsaw", 
        "latitude":52.23, 
        "longitude":21.01, 
        "category":"accident"
    }
    # json=payload -> TestClient which modifies python dict into json and sends it to the server
    response = client.post("/reports", json=payload)
    assert response.status_code == 201

    report = response.json()

    assert report["title"] == payload["title"]
    assert report["status"] == "pending"
    assert isinstance(report["id"], int)
    # isinstance -> python fucntion tool, which checks the object's type
    # we do not send the status and id the backend must declare them itself and we only check

def test_get_report_by_id():
    payload={
        "title":"Road accident", 
        "description":"Two cars collided in Warsaw", 
        "latitude": 52.23, 
        "longitude":21.01, 
        "category":"accident"
    }

    create_response = client.post("/reports", json=payload)

    assert create_response.status_code == 201
    report_id = create_response.json()["id"] #extrac id 

    response = client.get(f"/reports/{report_id}")
    #f-string iserts the value of a variable into a string 

    assert response.status_code == 200
    assert response.json()["id"] == report_id
    assert response.json()["title"] == payload["title"]

def test_report_not_found():
    response = client.get("/reports/99999")
    
    assert response.status_code == 404 
    #assert checks if the statement is true 


def test_update_report():
    payload={
        "title":"Road accident", 
        "description":"Two cars collided in Warsaw", 
        "latitude":52.23, 
        "longitude":21.01, 
        "category":"accident"
    }
    
    create_response = client.post("/reports", json=payload)
    assert create_response.status_code == 201
    
    report_id = create_response.json()["id"]
    
    response = client.patch(
        f"/reports/{report_id}", 
        json={"status":"approved"}
    )
    
    assert response.status_code == 200
    assert response.json()["status"] == "approved"
    
    get_response = client.get(f"/reports/{report_id}")
    
    assert get_response.status_code == 200 
    assert get_response.json()["status"] == "approved"

def test_delete_report():
    payload = {
        "title": "Road accident",
        "description": "Two cars collided in Warsaw",
        "latitude": 52.23,
        "longitude": 21.01,
        "category": "accident",
    }
    
    create_response = client.post("/reports", json=payload)
    assert create_response.status_code == 201
    
    report_id = create_response.json()["id"]
    
    response = client.delete(f"/reports/{report_id}")
    
    assert response.status_code == 204
    
    get_response = client.get(f"/reports/{report_id}")
    assert get_response.status_code == 404


def test_invalid_payload():
    payload = {
        "title": "A", # in pydantic min leng is 3 
        "description": "Two cars collided in Warsaw",
        "latitude": 52.23,
        "longitude": 21.01,
        "category": "accident",
    }
    
    response = client.post("/reports", json=payload)
    
    assert response.status_code == 422
    
def test_pagination_offset(seed_reports):
    first_response = client.get("/reports?limit=1&offset=0")
    second_response = client.get("/reports?limit=1&offset=1")
    
    assert first_response.status_code == 200
    assert second_response.status_code == 200
    
    first_page = first_response.json()
    second_page = second_response.json()
    
    assert len(first_page) == 1 
    assert len(second_page) == 1 
    
    assert first_page[0]["id"] != second_page[0]["id"]
    
    #limit number of recorts to retunr/ offset number of record to skip 
    
def test_cors_allowed_origin():
    response = client.get(
        "/health", 
        headers={"Origin":"http://localhost:5173"}
    )
        
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"
        
#origin - from what port the request would be sent 
#acces control allow origin - http response header which says to browser which origin is allowed to read the answer 
        
def test_cors_disallowed_origin():
    response = client.get(
        "/health", 
        headers={"Origin":"http://unknown.com"}
    )   
    
    assert "access-control-allow-origin" not in response.headers    