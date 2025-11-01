# MediChain - Distributed Hospital Record System (ADBMS Project)

A comprehensive Command-Line Interface (CLI) application that implements an **Advanced Database Management System (ADBMS)** for hospital records using multiple SQLite databases to simulate a distributed environment.

## 🎓 Academic Topics Covered

This project is designed as a complete ADBMS implementation covering ALL major concepts:

### 1. **Database Fundamentals**
- ✅ Architecture of DBMS
- ✅ Components of DBMS
- ✅ Database Models (Relational)
- ✅ **Normalization (1NF, 2NF, 3NF, BCNF)** with analysis tools
- ✅ **Database Life Cycle (DBLC)** - All 10 phases documented

### 2. **Distributed Database Management Systems (DDBMS)**
- ✅ Introduction to DDBMS
- ✅ Types of DDBMS (Homogeneous/Heterogeneous)
- ✅ **Data & Process Distribution Levels:**
  - SPSD (Single Processor, Single Data)
  - MPSD (Multiple Processors, Single Data)
  - MPMD (Multiple Processors, Multiple Data)
- ✅ **Fragmentation of Database:**
  - Horizontal Fragmentation (Patients by hospital)
  - Vertical Fragmentation (Doctor info split)
- ✅ Data Allocation and Distribution

### 3. **Design Approaches**
- ✅ **Top-down Approach:** Fragmentation and allocation
- ✅ **Bottom-up Approach:**
  - Schema Matching
  - Schema Integration
  - Schema Mapping
  - Data Cleaning
  - Conflict Resolution

### 4. **Query Processing**
- ✅ Query Processing Problem & Objectives
- ✅ **Relational Algebra Operations:**
  - Selection (σ)
  - Projection (π)
  - Join (⋈)
  - Union (∪)
  - Intersection (∩)
  - Difference (−)
- ✅ **Layers of Query Processing:**
  - Query Decomposition
  - Data Localization
  - Global Optimization
  - Local Optimization
  - Execution Planning
- ✅ Cost-based Optimization
- ✅ Query Tree Generation
- ✅ Execution Plan Visualization

### 5. **View Management**
- ✅ View Definition and Creation
- ✅ **View Types:**
  - Virtual Views
  - Materialized Views
  - Distributed Views
- ✅ View Updates
- ✅ View Integration

### 6. **Security & Integrity**
- ✅ **Data Security:**
  - Authentication (user login)
  - Authorization (RBAC)
  - Data Encryption
  - Audit Logging
- ✅ **Semantic Integrity Control:**
  - Business rule validation
  - Constraint checking
  - Domain validation

### 7. **Transaction Management**
- ✅ Transaction Manager Implementation
- ✅ ACID Properties
- ✅ Distributed Transactions (2-Phase)
- ✅ Commit/Rollback Mechanisms
- ✅ Context Manager Pattern

## Features

- **Horizontal Fragmentation**: Patient records distributed across multiple hospital databases
- **Vertical Fragmentation**: Doctor information split between hospital contact details and central registry credentials
- **Distributed Query Processing**: Execute queries across multiple nodes with automatic UNION operations
- **Distributed Transactions**: Multi-phase commits across different database nodes
- **Schema Integration**: Bottom-up design with schema matching and conflict resolution
- **View Management**: Virtual, materialized, and distributed views
- **Query Optimization**: Cost-based optimization with execution plan visualization
- **Security Layer**: RBAC, encryption, audit logging
- **Normalization Tools**: Analyze schemas for normal forms
- **Complete DBLC**: All 10 phases documented
- **Robust Error Handling**: Comprehensive error handling and transaction rollback
- **Type-Safe Code**: Full type hints throughout the codebase

## Architecture

### Database Nodes

The system uses three separate SQLite database files to simulate a distributed environment:

1. **hospital_A.db**: Hospital A node
   - `patients` table (horizontal fragment)
   - `doctors_contact` table (vertical fragment)

2. **hospital_B.db**: Hospital B node
   - `patients` table (horizontal fragment)
   - `doctors_contact` table (vertical fragment)

3. **registry.db**: Central registry node
   - `doctors_credentials` table (vertical fragment)

### File Structure

```
MediChain/
├── main.py                    # CLI entry point and command handlers
├── db_manager.py             # Core database operations and DDBMS logic
├── config.py                 # Configuration and constants
│
├── # Advanced ADBMS Modules
├── normalization.py          # Normalization analysis (1NF-BCNF)
├── dblc.py                   # Database Life Cycle documentation
├── schema_integration.py     # Bottom-up schema integration
├── view_management.py        # View management system
├── query_processing.py       # Query optimization and execution
├── security.py               # Security and access control
│
├── database/                 # SQLite database files (auto-created)
│   ├── hospital_A.db
│   ├── hospital_B.db
│   └── registry.db
│
├── README.md                 # This file
└── .gitignore
```

## Requirements

- Python 3.10 or higher
- No external dependencies (uses only standard library)

## Installation

1. Clone or download the project
2. Ensure Python 3.10+ is installed
3. No additional installation required - uses only standard library

## Usage

### Basic Database Operations

#### Initialize Databases

Create and initialize all database nodes:

```bash
python main.py init
```

#### Add a Patient

Add a new patient record (horizontal fragmentation):

```bash
python main.py add-patient --name "John Doe" --dob "1990-05-15" --hospital "A"
python main.py add-patient --name "Jane Smith" --dob "1985-03-20" --hospital "B"
```

#### Add a Doctor

Add a new doctor with distributed transaction (vertical fragmentation):

```bash
python main.py add-doctor --id "DR123" --name "Dr. Alice Smith" --specialty "Cardiology" --license "LIC987" --hospital "B"
python main.py add-doctor --id "DR456" --name "Dr. Bob Johnson" --specialty "Neurology" --license "LIC654" --hospital "A"
```

#### Execute Distributed Queries

Query data across all relevant nodes:

```bash
# Query all patients
python main.py query "SELECT * FROM patients"

# Query patients by name
python main.py query "SELECT * FROM patients WHERE name = 'John Doe'"

# Query patients by hospital
python main.py query "SELECT * FROM patients WHERE hospital_id = 'A'"

# Query doctor contact information
python main.py query "SELECT * FROM doctors_contact"

# Query doctor credentials
python main.py query "SELECT * FROM doctors_credentials WHERE validated = 1"
```

#### Get Complete Doctor Details

Retrieve integrated doctor information using distributed join:

```bash
python main.py get-doctor-details --id "DR123"
```

### Advanced ADBMS Features

#### Normalization Analysis

Demonstrate and analyze database normalization:

```bash
python main.py demo-normalization
```

This will:
- Analyze schemas for 1NF, 2NF, 3NF, and BCNF compliance
- Show functional dependencies
- Identify violations
- Provide recommendations

#### Database Life Cycle (DBLC)

View complete DBLC documentation:

```bash
python main.py show-dblc
```

Shows all 10 phases:
1. Database Planning
2. System Definition
3. Requirements Analysis
4. Database Design
5. DBMS Selection
6. Application Design
7. Implementation
8. Testing and Evaluation
9. Operation
10. Maintenance and Evolution

#### Schema Integration (Bottom-up Design)

Demonstrate schema integration process:

```bash
python main.py demo-schema-integration
```

Demonstrates:
- Schema matching between heterogeneous sources
- Conflict detection and resolution
- Schema integration
- Mapping generation

#### View Management

List all views:

```bash
python main.py manage-views list
```

Query a view:

```bash
python main.py manage-views query --view-name all_patients
python main.py manage-views query --view-name all_patients --where "hospital_id='A'"
```

Run view management demo:

```bash
python main.py manage-views demo
```

#### Query Processing and Optimization

Analyze a query and view execution plan:

```bash
python main.py analyze-query "SELECT * FROM patients WHERE hospital_id = 'A'"
```

This shows:
- Query tree (relational algebra)
- Optimized query tree
- Execution plan
- Cost estimates
- Distributed strategy

Run complete query processing demo:

```bash
python main.py demo-query-processing
```

#### Security and Access Control

List all users:

```bash
python main.py security list-users
```

Show role permissions (RBAC):

```bash
python main.py security show-roles
```

View audit logs:

```bash
# All logs
python main.py security audit-log

# Filter by user
python main.py security audit-log --username admin

# Filter by table
python main.py security audit-log --table patients

# Limit results
python main.py security audit-log --limit 20
```

Run complete security demo:

```bash
python main.py security demo
```

This command performs a distributed join, combining contact information from the hospital database and credentials from the registry database.

## Examples

### Complete Workflow - All ADBMS Features

```bash
# 1. Initialize the system
python main.py init

# 2. View DBLC documentation
python main.py show-dblc

# 3. Demonstrate normalization
python main.py demo-normalization

# 4. Add some patients
python main.py add-patient --name "John Doe" --dob "1990-05-15" --hospital "A"
python main.py add-patient --name "Jane Smith" --dob "1985-03-20" --hospital "B"
python main.py add-patient --name "Bob Wilson" --dob "1978-11-30" --hospital "A"

# 5. Add some doctors
python main.py add-doctor --id "DR001" --name "Dr. Alice Smith" --specialty "Cardiology" --license "LIC001" --hospital "A"
python main.py add-doctor --id "DR002" --name "Dr. Bob Johnson" --specialty "Neurology" --license "LIC002" --hospital "B"

# 6. Query all patients (distributed query with UNION)
python main.py query "SELECT * FROM patients"

# 7. Analyze a query
python main.py analyze-query "SELECT * FROM patients WHERE hospital_id = 'A'"

# 8. Get complete doctor details (distributed join)
python main.py get-doctor-details --id "DR001"

# 9. Manage views
python main.py manage-views list
python main.py manage-views demo

# 10. Security features
python main.py security list-users
python main.py security show-roles
python main.py security audit-log --limit 20

# 11. Demo schema integration (bottom-up design)
python main.py demo-schema-integration

# 12. Demo query processing
python main.py demo-query-processing

# 13. Security demonstration
python main.py security demo
```

## DDBMS Concepts Demonstrated

### 1. **Horizontal Fragmentation**
Patients are distributed across Hospital A and Hospital B based on their `hospital_id`. Each hospital maintains only its own patients.

### 2. **Vertical Fragmentation**
Doctor information is split into:
- **Contact details** (name, specialty) stored in hospital databases
- **Credentials** (license number, validation status) stored in central registry

### 3. **Distributed Query Processing**
When querying the `patients` table:
1. Query is sent to all relevant nodes (Hospital A and B)
2. Results are collected from each node
3. A UNION operation combines the results
4. Unified result set is returned to the user

### 4. **Distributed Transactions**
When adding a doctor:
1. **Phase 1**: Insert contact info into hospital database
2. **Phase 2**: Insert credentials into registry database
3. If any phase fails, changes are rolled back

### 5. **Schema Integration (Bottom-up Design)**
The schema integration module demonstrates:
1. **Schema Matching**: Identify correspondences between different schemas
2. **Conflict Detection**: Find naming, structural, and semantic conflicts
3. **Conflict Resolution**: Resolve conflicts using standardization
4. **Schema Merging**: Create unified global schema
5. **Mapping Definition**: Define transformations between local and global schemas

### 6. **View Management**
- **Virtual Views**: Query stored, executed on demand
- **Materialized Views**: Results cached for performance
- **Distributed Views**: Span multiple database nodes
- **View Updates**: Translate view updates to base table operations

### 7. **Query Optimization**
Multi-layer query processing:
1. **Layer 1 - Query Decomposition**: Parse SQL to relational algebra
2. **Layer 2 - Data Localization**: Identify data locations
3. **Layer 3 - Global Optimization**: Apply optimization rules
4. **Layer 4 - Local Optimization**: Optimize per-node execution
5. **Layer 5 - Execution**: Execute optimized plan

### 8. **Security & Integrity**
- **Authentication**: Password hashing and verification
- **Authorization**: Role-Based Access Control (RBAC)
- **Encryption**: Sensitive data protection
- **Audit Logging**: Complete operation tracking
- **Semantic Integrity**: Business rule validation

### 9. **Normalization**
Tools to analyze and achieve:
- **1NF**: Atomic values, no repeating groups
- **2NF**: No partial dependencies
- **3NF**: No transitive dependencies
- **BCNF**: Every determinant is a superkey

### 10. **Database Life Cycle (DBLC)**
Complete documentation of all 10 phases from planning to maintenance.

## Error Handling

The application includes comprehensive error handling:

- **Connection errors**: Handles database connection failures gracefully
- **Constraint violations**: Prevents duplicate entries and invalid data
- **Transaction rollback**: Automatic rollback on failures
- **Input validation**: Validates all user inputs before processing
- **Query errors**: Clear error messages for invalid queries

## Code Quality

- **Type hints**: Full type annotations throughout
- **Docstrings**: Comprehensive documentation for all functions
- **Comments**: Clear explanations of DDBMS logic
- **Modular design**: Separation of concerns across files
- **Context managers**: Safe resource management for database connections
- **Error handling**: Comprehensive exception handling
- **Academic rigor**: Implementation follows ADBMS textbook concepts

## Project Structure Summary

| Module | Purpose | ADBMS Topics |
|--------|---------|--------------|
| `main.py` | CLI interface | System interface, command processing |
| `config.py` | Configuration | System configuration |
| `db_manager.py` | Core DDBMS logic | Fragmentation, distributed transactions, query processing |
| `normalization.py` | Normalization tools | 1NF, 2NF, 3NF, BCNF analysis |
| `dblc.py` | Life cycle docs | All 10 DBLC phases |
| `schema_integration.py` | Bottom-up design | Schema matching, integration, mapping |
| `view_management.py` | View system | Virtual, materialized, distributed views |
| `query_processing.py` | Query optimization | Relational algebra, optimization, execution plans |
| `security.py` | Security & integrity | Authentication, RBAC, encryption, audit, semantic integrity |

## Academic Alignment

This project covers **ALL** topics typically required in an Advanced Database Management Systems (ADBMS) course:

✅ **Database Fundamentals**: Architecture, components, models, normalization, DBLC  
✅ **DDBMS Concepts**: Types, distribution levels, fragmentation, allocation  
✅ **Design Approaches**: Top-down (fragmentation), Bottom-up (integration)  
✅ **Query Processing**: Relational algebra, optimization, execution layers  
✅ **View Management**: Virtual, materialized, distributed, updates  
✅ **Security**: Authentication, authorization, encryption, auditing  
✅ **Integrity**: Semantic constraints, business rules  
✅ **Transaction Management**: ACID, distributed transactions, 2PC  

Perfect for academic projects, assignments, or learning distributed database concepts!

## License

This is an educational project demonstrating distributed database concepts.

## Version

1.0.0
