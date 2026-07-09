import pytest  # Imports the core pytest testing framework to organize and execute our test runners
from fastapi.testclient import TestClient  # Imports FastAPI's native HTTP testing client to simulate live web server requests
from sqlmodel import create_engine, SQLModel, Session  # Imports database infrastructure utilities from SQLModel to build a localized testing sandbox
from sqlalchemy.pool import StaticPool  # New Import: Forces SQLite to maintain a single, persistent in-memory connection across the test lifecycle
from main import app, get_session  # Imports your actual live FastAPI application instance and session generator from main.py
# Updated Import: Explicitly pulls all data schemas to ensure the test engine registers every table constraint cleanly
from models import Account, Category, Transaction, InvestmentPosition 

# --- SETUP THE Bulletproof TESTING SANDBOX ---

# Configures the engine using a StaticPool to maintain the exact same in-memory database instance alive across all operations
test_engine = create_engine(
    "sqlite://", 
    connect_args={"check_same_thread": False}, 
    poolclass=StaticPool  # Fixes the 'OperationalError' by keeping the shared connection alive in memory
)  # Concludes the robust SQLite testing engine configuration setup

@pytest.fixture(name="session")  # Configures a pytest fixture to automatically manage clean database states before and after each test block
def session_fixture():  # Defines the initialization worker function for building the isolated test database session
    SQLModel.metadata.create_all(test_engine)  # Generates all database tables fresh inside the persistent SQLite memory workspace
    with Session(test_engine) as session:  # Opens an isolated database transaction boundary session block
        yield session  # Delivers the active isolated test session directly into the executing test functions
    SQLModel.metadata.drop_all(test_engine)  # Wipes out all temporary SQLite memory tables completely once the test function finishes executing


@pytest.fixture(name="client")  # Configures a pytest fixture to safely abstract and construct the mock internet communication layer
def client_fixture(session: Session):  # Defines the environment worker function requiring our active isolated database session reference
    def get_session_override():  # Declares a temporary nested function designed to hijack the standard runtime database pipeline
        return session  # Forces the system to return our isolated test memory session instead of the production cloud connection
        
    app.dependency_overrides[get_session] = get_session_override  # Injects the override mapping into FastAPI, hot-swapping production DB routing for testing routing
    
    with TestClient(app) as client:  # Instantiates the virtual web server testing client environment wrapper
        yield client  # Provides the ready web testing client directly to the asserting unit test functions
        
    app.dependency_overrides.clear()  # Wipes out all dependency overrides on environment exit to restore main application defaults


# --- THE AUTOMATED TESTS ---

def test_create_account_endpoint(client: TestClient):  # Defines the automated unit test to verify our bank account creation api endpoint works
    payload = {  # Structures a mock input JSON dictionary mimicking a real user payload message
        "name": "Test Debit Account",  # Sets a mock account identifier string parameter
        "type": "DEPOSITORY",  # Maps out a valid financial repository category string value
        "balance": 10000,  # Sets an initial opening balance value matching exactly $100.00 represented as integer cents
        "currency": "MXN"  # Specifies the underlying testing base currency ISO string code format
    }  # Concludes the JSON dictionary data design block configuration
    
    response = client.post("/accounts/", json=payload)  # Commands the test client to fire a virtual HTTP POST request directly at the accounts endpoint
    
    assert response.status_code == 200  # Asserts that the server returns a successful HTTP 200 status confirmation check line
    data = response.json()  # Converts the string HTTP text response payload back into an operational Python dictionary
    assert data["name"] == "Test Debit Account"  # Validates that the returned account name matches our input text parameter exactly
    assert data["currency"] == "MXN"  # Verifies that the currency property was successfully recorded as Mexican Pesos inside the database
    assert "id" in data  # Enforces that the database successfully auto-generated a unique universal primary key tracking UUID


def test_transaction_business_logic(client: TestClient):  # Defines a complex business logic integration test to verify transaction calculations
    account_response = client.post("/accounts/", json={  # Fires an initialization request to establish a test checking account row item
        "name": "Mifel Cash",  # Identifies the test asset account record row parameter matching previous examples
        "type": "DEPOSITORY",  # Labels the record asset class tracking code value parameters cleanly
        "balance": 5000,  # Starts the account with exactly $50.00 USD/MXN represented cleanly as 5000 cents
        "currency": "MXN"  # Establishes Mexican Pesos as the baseline transaction balancing tracking currency
    })  # Finishes the mock base account instantiation request block structure
    account_id = account_response.json()["id"]  # Extracts the auto-generated test primary tracking UUID string from the server JSON response
    
    category_response = client.post("/categories/", json={  # Fires an initialization request to establish a baseline expense categorization tracking row
        "name": "Coffee",  # Titles the target test budget category classification string label
        "type": "EXPENSE"  # Restricts the category properties block behavior ruleset cleanly to tracking outward expenditure flows
    })  # Finishes the mock categorization record creation endpoint request parameters
    category_id = category_response.json()["id"]  # Pulls the freshly generated category unique universal sequence key from the return metadata
    
    transaction_payload = {  # Assembles the logical test parameters mapping out a real financial expense event line item
        "amount": -1500,  # Sets an expense amount of exactly -$15.00 represented dynamically as -1500 integer cents
        "date": "2026-07-08",  # Logs the event timeline using our current absolute global operational standard date ISO stamp
        "description": "Starbucks run",  # Attaches a readable descriptive reference annotation text field variable string
        "account_id": account_id,  # Passes the relational foreign tracking key linking directly back to our active test account record
        "category_id": category_id  # Passes the relational classification foreign key tying the event row to our mock category item
    }  # Concludes the ledger entry testing body declaration format layout
    
    tx_response = client.post("/transactions/", json=transaction_payload)  # Executes a mock HTTP POST action routing the transaction to our active calculations backend code
    
    assert tx_response.status_code == 200  # Verifies the system accepts the payloads cleanly returning a valid structural response confirmation
    
    get_accounts_response = client.get("/accounts/")  # Directs the client to execute a GET operation retrieving all current bank accounts in memory
    updated_account = get_accounts_response.json()[0]  # Extracts the first record in the returned list array representing our test cash account
    
    assert updated_account["balance"] == 3500  # Executes the ultimate assertion: verifies that $50.00 minus $15.00 mathematically updates the account to exactly $35.00 (3500 cents)