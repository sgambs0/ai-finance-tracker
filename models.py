import uuid  # Imports Python's built-in module for generating universally unique identifiers (secure, non-sequential IDs)
from typing import Optional, List  # Imports type-hinting helpers to define fields that can be empty (Optional) or collections (List)
from sqlmodel import Field, Relationship, SQLModel  # Imports core SQLModel classes used to map Python code directly to SQL tables

class Account(SQLModel, table=True):  # Defines the 'Account' class and tells SQLModel to map this class as an active SQL table in PostgreSQL
    id: Optional[uuid.UUID] = Field(  # Declares an 'id' property that holds a UUID, marked Optional because the DB generates it
        default_factory=uuid.uuid4,  # Instructs Python to execute the uuid4 function to auto-generate a random ID upon object creation
        primary_key=True,  # Tells PostgreSQL that this column is the primary key, uniquely identifying each row in this table
        index=True  # Creates a database index on this column to optimize search speeds when filtering accounts by their ID
    )  # Closes the configuration settings for the primary key 'id' field
    name: str  # Declares a required text column (VARCHAR) to store the name of the financial account (e.g., 'Nu Bank')
    type: str  # Declares a required text column to store the account class (e.g., 'CREDIT', 'DEPOSITORY', 'INVESTMENT')
    balance: int  # Declares an integer column to store balances in cents, completely neutralizing floating-point rounding errors
    currency: str = Field(default="MXN")  # Stores the base ISO currency code for the account, defaulting to Mexican Pesos ('MXN' or 'USD')
    payment_due_date: Optional[str] = Field(default=None)  # New Column: Stores the specific credit card payment deadline date string (e.g., '2026-07-28')
    minimum_payment: Optional[int] = Field(default=None)  # New Column: Stores the minimum credit card payment constraint value explicitly tracking in secure cents
    
    transactions: List["Transaction"] = Relationship(back_populates="account")  # Sets up a dynamic, virtual collection linking this specific account to all its transaction rows
    investments: List["InvestmentPosition"] = Relationship(back_populates="account")  # Sets up a dynamic relational link connecting this account to its underlying asset investments


class Category(SQLModel, table=True):  # Defines the 'Category' class and registers it as a physical table in our cloud database
    id: Optional[uuid.UUID] = Field(  # Declares the 'id' field with UUID type-hinting, initialized through an explicit configuration block
        default_factory=uuid.uuid4,  # Tells the system to generate a brand new secure UUID automatically when a new category is born
        primary_key=True,  # Establishes this UUID column as the unique identifier constraint for rows in the category table
        index=True  # Instructs PostgreSQL to index this column for high-speed queries when filtering transactions by category
    )  # Closes the primary key configuration block for the Category class
    name: str  # Declares a required text column to hold the human-readable category name (e.g., 'Groceries', 'Salary')
    type: str  # Declares a required text column to restrict behavior based on flow direction (e.g., 'INCOME', 'EXPENSE')
    
    transactions: List["Transaction"] = Relationship(back_populates="category")  # Sets up an abstraction layer that allows Python to fetch all transactions matching this category


class Transaction(SQLModel, table=True):  # Defines the 'Transaction' class, mapping it as the central transactional ledger table in our system
    id: Optional[uuid.UUID] = Field(  # Sets up a secure unique identifier for every transaction line item created
        default_factory=uuid.uuid4,  # Assigns a fresh, random UUID automatically so that we do not have to pass one manually
        primary_key=True,  # Enforces a primary key constraint on this column inside the PostgreSQL database engine
        index=True  # Indexes the transaction ID to ensure lightning-fast read operations during database joins
    )  # Closes the structural field configuration for the Transaction primary key
    amount: int  # Declares an integer column for the transaction value in cents (e.g., a $50 expense is written as -5000)
    date: str  # Declares a text column to log dates strictly using the international standard ISO format (YYYY-MM-DD)
    description: Optional[str] = Field(default=None)  # Declares a text column that defaults to None, making it an optional field for transaction notes
    
    account_id: uuid.UUID = Field(foreign_key="account.id")  # Creates a Foreign Key constraint link, binding this transaction row to a real row in the 'account' table
    category_id: uuid.UUID = Field(foreign_key="category.id")  # Creates a Foreign Key constraint link, binding this transaction row to a real row in the 'category' table
    
    account: Account = Relationship(back_populates="transactions")  # Creates a relational shortcut to load the parent Account object directly from a Transaction object
    category: Category = Relationship(back_populates="transactions")  # Creates a relational shortcut to load the parent Category object directly from a Transaction object


class InvestmentPosition(SQLModel, table=True):  # Defines the table layout used to track investment holdings like ETFs, stocks, and crypto
    id: Optional[uuid.UUID] = Field(  # Configures a unique tracking identifier key field matching standard secure UUID specs
        default_factory=uuid.uuid4,  # Auto-allocates a randomized universal string code whenever a new position asset is registered
        primary_key=True,  # Enforces a unique index primary constraint inside the underlying table structure configuration
        index=True  # Generates an active tracking database performance query layout to search investments rapidly
    )  # Finalizes the structural property settings definitions for the primary key database mapping
    ticker: str  # Declares a required column to hold the official stock market symbol identifier string (e.g., 'VOO' or 'AAPL')
    shares: float  # Declares a required decimal column to allow fractional portfolio holdings (e.g., owning 12.5 shares of an asset)
    average_buy_price: int  # Declares an integer column to log historical cost-basis purchase metrics formatted cleanly in secure cents (always in USD for US assets)
    
    account_id: uuid.UUID = Field(foreign_key="account.id")  # Sets up a strict Foreign Key relationship tying this specific asset to a broker account row
    
    account: Account = Relationship(back_populates="investments")  # Maps a reverse-relationship pointer allowing Python to look up the parent account row instantly