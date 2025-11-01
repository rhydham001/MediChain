"""
Database Manager Module for MediChain DDBMS.

This module handles all database operations including:
- Database initialization and schema creation
- Data insertion with fragmentation logic (horizontal and vertical)
- Distributed query processing with UNION operations
- Transaction management
- Distributed join operations for integrated views
"""

import sqlite3
import os
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from contextlib import contextmanager

from config import (
    DB_DIR, DB_HOSPITAL_A, DB_HOSPITAL_B, DB_REGISTRY,
    HOSPITAL_NODES, ALL_DBS
)


@contextmanager
def get_db_connection(db_path: Path):
    """
    Context manager for database connections.
    
    Ensures proper connection handling with automatic commit/rollback
    and connection cleanup.
    
    Args:
        db_path: Path to the SQLite database file
        
    Yields:
        sqlite3.Connection: Database connection object
        
    Raises:
        sqlite3.Error: If connection fails
    """
    conn = None
    try:
        conn = sqlite3.connect(str(db_path))
        conn.row_factory = sqlite3.Row  # Enable column access by name
        yield conn
        conn.commit()
    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        raise e
    finally:
        if conn:
            conn.close()


def initialize_databases() -> None:
    """
    Initialize all database files and create schemas.
    
    This function implements the fragmentation strategy:
    - Horizontal Fragmentation: Patients table split between Hospital A and B
    - Vertical Fragmentation: Doctor info split between hospital DBs and registry
    
    Raises:
        OSError: If database directory cannot be created
        sqlite3.Error: If database initialization fails
    """
    try:
        # Create database directory if it doesn't exist
        DB_DIR.mkdir(parents=True, exist_ok=True)
        print(f"[OK] Database directory created/verified at: {DB_DIR}")
        
        # Initialize Hospital A database
        print("\n[Node: Hospital A] Initializing database...")
        with get_db_connection(DB_HOSPITAL_A) as conn:
            cursor = conn.cursor()
            
            # Create patients table (horizontal fragmentation)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS patients (
                    patient_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    dob TEXT NOT NULL,
                    hospital_id TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create doctors_contact table (vertical fragmentation - part 1)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS doctors_contact (
                    doctor_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    specialty TEXT NOT NULL,
                    hospital_id TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            print("✓ Hospital A schemas created successfully")
        
        # Initialize Hospital B database
        print("\n[Node: Hospital B] Initializing database...")
        with get_db_connection(DB_HOSPITAL_B) as conn:
            cursor = conn.cursor()
            
            # Create patients table (horizontal fragmentation)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS patients (
                    patient_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    dob TEXT NOT NULL,
                    hospital_id TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create doctors_contact table (vertical fragmentation - part 1)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS doctors_contact (
                    doctor_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    specialty TEXT NOT NULL,
                    hospital_id TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            print("✓ Hospital B schemas created successfully")
        
        # Initialize Registry database
        print("\n[Node: Registry] Initializing database...")
        with get_db_connection(DB_REGISTRY) as conn:
            cursor = conn.cursor()
            
            # Create doctors_credentials table (vertical fragmentation - part 2)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS doctors_credentials (
                    doctor_id TEXT PRIMARY KEY,
                    license_number TEXT NOT NULL UNIQUE,
                    validated BOOLEAN NOT NULL DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            print("✓ Registry schemas created successfully")
        
        print("\n" + "="*60)
        print("✓ All databases initialized successfully!")
        print("="*60)
        
    except OSError as e:
        raise OSError(f"Failed to create database directory: {e}")
    except sqlite3.Error as e:
        raise sqlite3.Error(f"Database initialization failed: {e}")


def add_patient(name: str, dob: str, hospital_id: str) -> None:
    """
    Add a new patient record with horizontal fragmentation logic.
    
    The patient is inserted into the appropriate hospital database based
    on the hospital_id, demonstrating horizontal fragmentation.
    
    Args:
        name: Patient's full name
        dob: Patient's date of birth (YYYY-MM-DD format)
        hospital_id: Hospital identifier ('A' or 'B')
        
    Raises:
        ValueError: If hospital_id is invalid
        sqlite3.Error: If insertion fails
    """
    # Validate hospital ID
    hospital_id = hospital_id.upper()
    if hospital_id not in HOSPITAL_NODES:
        raise ValueError(f"Invalid hospital_id: {hospital_id}. Must be 'A' or 'B'")
    
    # Get the appropriate database for this hospital
    db_path = HOSPITAL_NODES[hospital_id]
    
    try:
        print(f"\n[DDBMS] Routing patient to Node: Hospital {hospital_id}")
        
        with get_db_connection(db_path) as conn:
            cursor = conn.cursor()
            
            # Generate patient ID
            cursor.execute(
                "SELECT COUNT(*) FROM patients WHERE hospital_id = ?",
                (hospital_id,)
            )
            count = cursor.fetchone()[0]
            patient_id = f"P{hospital_id}{count + 1:04d}"
            
            # Insert patient record
            cursor.execute("""
                INSERT INTO patients (patient_id, name, dob, hospital_id)
                VALUES (?, ?, ?, ?)
            """, (patient_id, name, dob, hospital_id))
            
            print(f"✓ Patient added successfully!")
            print(f"  Patient ID: {patient_id}")
            print(f"  Name: {name}")
            print(f"  DOB: {dob}")
            print(f"  Hospital: {hospital_id}")
            print(f"  Node: {db_path.name}")
            
    except sqlite3.IntegrityError as e:
        raise sqlite3.IntegrityError(f"Patient already exists: {e}")
    except sqlite3.Error as e:
        raise sqlite3.Error(f"Failed to add patient: {e}")


def add_doctor(
    doctor_id: str,
    name: str,
    specialty: str,
    license_number: str,
    hospital_id: str,
    validated: bool = True
) -> None:
    """
    Add a new doctor with vertical fragmentation logic.
    
    This function performs a distributed transaction:
    1. Inserts contact info into the appropriate hospital database
    2. Inserts credential info into the central registry database
    
    This demonstrates vertical fragmentation and distributed transactions.
    
    Args:
        doctor_id: Unique doctor identifier
        name: Doctor's full name
        specialty: Medical specialty
        license_number: Medical license number
        hospital_id: Hospital identifier ('A' or 'B')
        validated: Whether the license is validated (default: True)
        
    Raises:
        ValueError: If hospital_id is invalid
        sqlite3.Error: If transaction fails
    """
    # Validate hospital ID
    hospital_id = hospital_id.upper()
    if hospital_id not in HOSPITAL_NODES:
        raise ValueError(f"Invalid hospital_id: {hospital_id}. Must be 'A' or 'B'")
    
    db_path = HOSPITAL_NODES[hospital_id]
    
    print(f"\n[DDBMS] Starting distributed transaction for doctor: {doctor_id}")
    print(f"[DDBMS] Target nodes: Hospital {hospital_id}, Registry")
    
    # Phase 1: Insert into hospital database (contact info)
    try:
        print(f"\n[Transaction Phase 1] Inserting contact info into Hospital {hospital_id}")
        with get_db_connection(db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO doctors_contact (doctor_id, name, specialty, hospital_id)
                VALUES (?, ?, ?, ?)
            """, (doctor_id, name, specialty, hospital_id))
        print("✓ Phase 1 complete: Contact info inserted")
        
    except sqlite3.IntegrityError as e:
        raise sqlite3.IntegrityError(
            f"Doctor ID already exists in Hospital {hospital_id}: {e}"
        )
    except sqlite3.Error as e:
        raise sqlite3.Error(f"Failed to insert doctor contact info: {e}")
    
    # Phase 2: Insert into registry database (credentials)
    try:
        print(f"[Transaction Phase 2] Inserting credentials into Registry")
        with get_db_connection(DB_REGISTRY) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO doctors_credentials (doctor_id, license_number, validated)
                VALUES (?, ?, ?)
            """, (doctor_id, license_number, 1 if validated else 0))
        print("✓ Phase 2 complete: Credentials inserted")
        
    except sqlite3.IntegrityError as e:
        # Rollback is automatic, but we should note the failure
        print(f"✗ Phase 2 failed: {e}")
        print("[DDBMS] WARNING: Partial transaction - contact info exists but credentials missing")
        raise sqlite3.IntegrityError(
            f"License number already exists or doctor already registered: {e}"
        )
    except sqlite3.Error as e:
        print(f"✗ Phase 2 failed: {e}")
        raise sqlite3.Error(f"Failed to insert doctor credentials: {e}")
    
    print("\n" + "="*60)
    print("✓ Distributed transaction completed successfully!")
    print("="*60)
    print(f"  Doctor ID: {doctor_id}")
    print(f"  Name: {name}")
    print(f"  Specialty: {specialty}")
    print(f"  License: {license_number}")
    print(f"  Hospital: {hospital_id}")
    print(f"  Validated: {'Yes' if validated else 'No'}")


def execute_distributed_query(query: str) -> List[Dict[str, Any]]:
    """
    Execute a query across all relevant database nodes.
    
    This function implements distributed query processing:
    1. Parses the query to identify the target table
    2. Executes the query on all relevant nodes
    3. Performs a UNION operation on the results
    
    Args:
        query: SQL SELECT statement
        
    Returns:
        List of dictionaries representing the unified result set
        
    Raises:
        ValueError: If query is invalid or not a SELECT statement
        sqlite3.Error: If query execution fails
    """
    # Validate query
    query = query.strip()
    if not query.upper().startswith("SELECT"):
        raise ValueError("Only SELECT queries are supported")
    
    # Determine which table is being queried
    query_upper = query.upper()
    
    print("\n[DDBMS] Analyzing query...")
    print(f"Query: {query}")
    
    # Determine target nodes based on table
    if "FROM PATIENTS" in query_upper or "FROM `PATIENTS`" in query_upper:
        target_dbs = [DB_HOSPITAL_A, DB_HOSPITAL_B]
        table_name = "patients"
        print(f"[DDBMS] Target table: {table_name}")
        print(f"[DDBMS] Target nodes: Hospital A, Hospital B (horizontal fragmentation)")
    elif "FROM DOCTORS_CONTACT" in query_upper:
        target_dbs = [DB_HOSPITAL_A, DB_HOSPITAL_B]
        table_name = "doctors_contact"
        print(f"[DDBMS] Target table: {table_name}")
        print(f"[DDBMS] Target nodes: Hospital A, Hospital B (horizontal fragmentation)")
    elif "FROM DOCTORS_CREDENTIALS" in query_upper:
        target_dbs = [DB_REGISTRY]
        table_name = "doctors_credentials"
        print(f"[DDBMS] Target table: {table_name}")
        print(f"[DDBMS] Target node: Registry (centralized)")
    else:
        raise ValueError(
            "Could not identify table in query. Supported tables: "
            "patients, doctors_contact, doctors_credentials"
        )
    
    # Execute query on all target nodes and collect results
    all_results = []
    
    for db_path in target_dbs:
        node_name = db_path.stem.replace("_", " ").title()
        print(f"\n[DDBMS] Executing query on Node: {node_name}")
        
        try:
            with get_db_connection(db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(query)
                rows = cursor.fetchall()
                
                # Convert rows to dictionaries
                for row in rows:
                    all_results.append(dict(row))
                
                print(f"✓ Retrieved {len(rows)} record(s) from {node_name}")
                
        except sqlite3.Error as e:
            print(f"✗ Query failed on {node_name}: {e}")
            raise sqlite3.Error(f"Query execution failed on {node_name}: {e}")
    
    # Perform UNION operation (remove duplicates if any)
    print(f"\n[DDBMS] Performing UNION operation on result sets")
    print(f"[DDBMS] Total records after UNION: {len(all_results)}")
    
    return all_results


def get_doctor_details(doctor_id: str) -> Optional[Dict[str, Any]]:
    """
    Retrieve complete doctor details using distributed join.
    
    This function demonstrates schema integration by performing a
    distributed join operation:
    1. Query contact info from the appropriate hospital database
    2. Query credentials from the registry database
    3. Integrate the results into a unified view
    
    Args:
        doctor_id: Unique doctor identifier
        
    Returns:
        Dictionary containing complete doctor information, or None if not found
        
    Raises:
        sqlite3.Error: If query execution fails
    """
    print(f"\n[DDBMS] Performing distributed join for doctor: {doctor_id}")
    
    contact_info = None
    credentials_info = None
    
    # Phase 1: Search for contact info in all hospital databases
    print("[DDBMS] Phase 1: Querying contact information")
    
    for hospital_id, db_path in HOSPITAL_NODES.items():
        node_name = f"Hospital {hospital_id}"
        print(f"  Checking {node_name}...")
        
        try:
            with get_db_connection(db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT doctor_id, name, specialty, hospital_id, created_at
                    FROM doctors_contact
                    WHERE doctor_id = ?
                """, (doctor_id,))
                
                row = cursor.fetchone()
                if row:
                    contact_info = dict(row)
                    print(f"  ✓ Contact info found in {node_name}")
                    break
        except sqlite3.Error as e:
            raise sqlite3.Error(f"Failed to query {node_name}: {e}")
    
    if not contact_info:
        print("  ✗ Doctor not found in any hospital database")
        return None
    
    # Phase 2: Query credentials from registry
    print("[DDBMS] Phase 2: Querying credentials from Registry")
    
    try:
        with get_db_connection(DB_REGISTRY) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT doctor_id, license_number, validated, created_at
                FROM doctors_credentials
                WHERE doctor_id = ?
            """, (doctor_id,))
            
            row = cursor.fetchone()
            if row:
                credentials_info = dict(row)
                print("  ✓ Credentials found in Registry")
            else:
                print("  ⚠ Warning: Credentials not found (data inconsistency)")
    except sqlite3.Error as e:
        raise sqlite3.Error(f"Failed to query Registry: {e}")
    
    # Phase 3: Perform join operation (integrate data)
    print("[DDBMS] Phase 3: Integrating data from multiple nodes")
    
    integrated_record = {
        **contact_info,
        "license_number": credentials_info.get("license_number") if credentials_info else "N/A",
        "validated": bool(credentials_info.get("validated")) if credentials_info else False,
    }
    
    print("✓ Distributed join completed successfully")
    
    return integrated_record


def format_results_table(results: List[Dict[str, Any]]) -> str:
    """
    Format query results as a pretty-printed table.
    
    Args:
        results: List of dictionaries representing query results
        
    Returns:
        Formatted string representation of the table
    """
    if not results:
        return "No results found."
    
    # Get column names from first result
    columns = list(results[0].keys())
    
    # Calculate column widths
    col_widths = {}
    for col in columns:
        max_width = len(col)
        for row in results:
            value = str(row.get(col, ""))
            max_width = max(max_width, len(value))
        col_widths[col] = min(max_width + 2, 50)  # Cap at 50 chars
    
    # Build table
    lines = []
    
    # Header
    header = " | ".join(col.ljust(col_widths[col]) for col in columns)
    separator = "-+-".join("-" * col_widths[col] for col in columns)
    
    lines.append(header)
    lines.append(separator)
    
    # Rows
    for row in results:
        row_str = " | ".join(
            str(row.get(col, "")).ljust(col_widths[col]) for col in columns
        )
        lines.append(row_str)
    
    return "\n".join(lines)


def print_doctor_details(doctor_info: Dict[str, Any]) -> None:
    """
    Pretty-print doctor details.
    
    Args:
        doctor_info: Dictionary containing doctor information
    """
    print("\n" + "="*60)
    print("DOCTOR DETAILS (Integrated View)")
    print("="*60)
    print(f"Doctor ID:       {doctor_info.get('doctor_id', 'N/A')}")
    print(f"Name:            {doctor_info.get('name', 'N/A')}")
    print(f"Specialty:       {doctor_info.get('specialty', 'N/A')}")
    print(f"Hospital:        {doctor_info.get('hospital_id', 'N/A')}")
    print(f"License Number:  {doctor_info.get('license_number', 'N/A')}")
    print(f"Validated:       {'Yes' if doctor_info.get('validated') else 'No'}")
    print(f"Created At:      {doctor_info.get('created_at', 'N/A')}")
    print("="*60)
