# MediChain ADBMS - Quick Reference Guide

## Command Quick Reference

### Basic Operations
```bash
# Initialize databases
python main.py init

# Add patient (horizontal fragmentation)
python main.py add-patient --name "NAME" --dob "YYYY-MM-DD" --hospital "A|B"

# Add doctor (vertical fragmentation + distributed transaction)
python main.py add-doctor --id "DRID" --name "NAME" --specialty "SPECIALTY" --license "LICENSE" --hospital "A|B"

# Query (distributed with UNION)
python main.py query "SELECT * FROM patients"

# Distributed join
python main.py get-doctor-details --id "DOCTOR_ID"
```

### Advanced ADBMS Features

#### Normalization
```bash
python main.py demo-normalization
```
**Topics:** 1NF, 2NF, 3NF, BCNF, Functional Dependencies

#### Database Life Cycle
```bash
python main.py show-dblc
```
**Topics:** All 10 DBLC phases from planning to maintenance

#### Schema Integration (Bottom-up Design)
```bash
python main.py demo-schema-integration
```
**Topics:** Schema matching, conflict detection, integration, mapping

#### View Management
```bash
# List all views
python main.py manage-views list

# Query a view
python main.py manage-views query --view-name VIEW_NAME

# Demo view features
python main.py manage-views demo
```
**Topics:** Virtual views, materialized views, distributed views

#### Query Processing & Optimization
```bash
# Analyze a query
python main.py analyze-query "SELECT * FROM patients WHERE hospital_id = 'A'"

# Full demo
python main.py demo-query-processing
```
**Topics:** Relational algebra, query trees, optimization, execution plans

#### Security & Access Control
```bash
# List users
python main.py security list-users

# Show role permissions (RBAC)
python main.py security show-roles

# View audit log
python main.py security audit-log --limit 20

# Full demo
python main.py security demo
```
**Topics:** Authentication, authorization, RBAC, encryption, audit logging

## ADBMS Concepts Mapping

| Command | ADBMS Concept | Description |
|---------|---------------|-------------|
| `init` | DBLC Phase 7 | Database implementation |
| `add-patient` | Horizontal Fragmentation | Data distributed by hospital_id |
| `add-doctor` | Vertical Fragmentation + 2PC | Data split across nodes |
| `query` | Distributed Query + UNION | Relational algebra across nodes |
| `get-doctor-details` | Distributed Join | Schema integration |
| `demo-normalization` | Normalization Theory | 1NF through BCNF |
| `show-dblc` | DBLC Documentation | All 10 phases |
| `demo-schema-integration` | Bottom-up Design | Schema matching & integration |
| `manage-views` | View Management | Virtual, materialized, distributed |
| `analyze-query` | Query Optimization | Multi-layer processing |
| `security` | Access Control | RBAC, audit, encryption |

## File Organization

```
MediChain/
├── main.py                   # CLI interface
├── config.py                 # Configuration
├── db_manager.py            # Core DDBMS logic
├── normalization.py         # Normalization tools
├── dblc.py                  # DBLC documentation
├── schema_integration.py    # Bottom-up design
├── view_management.py       # View system
├── query_processing.py      # Query optimization
├── security.py              # Security & integrity
├── test_suite.py            # Comprehensive tests
└── database/                # SQLite files
    ├── hospital_A.db
    ├── hospital_B.db
    └── registry.db
```

## Testing

Run comprehensive test suite:
```bash
python test_suite.py
```

Tests all major ADBMS concepts and features.

## Example Workflow

```bash
# 1. Setup
python main.py init
python main.py show-dblc

# 2. Add data
python main.py add-patient --name "John Doe" --dob "1990-05-15" --hospital "A"
python main.py add-patient --name "Jane Smith" --dob "1985-03-20" --hospital "B"
python main.py add-doctor --id "DR001" --name "Dr. Alice" --specialty "Cardiology" --license "LIC001" --hospital "A"

# 3. Query
python main.py query "SELECT * FROM patients"
python main.py get-doctor-details --id "DR001"

# 4. Demonstrate advanced features
python main.py demo-normalization
python main.py demo-schema-integration
python main.py manage-views demo
python main.py demo-query-processing
python main.py security demo

# 5. Analyze
python main.py analyze-query "SELECT * FROM patients WHERE hospital_id = 'A'"
python main.py security audit-log
```

## Key Concepts Implementation

### Fragmentation
- **Horizontal**: Patients table split by `hospital_id`
- **Vertical**: Doctors split into `doctors_contact` and `doctors_credentials`

### Distribution Levels
- **MPMD**: Multiple Processors (3 nodes), Multiple Data (distributed tables)

### Relational Algebra
- Selection (σ): WHERE clauses
- Projection (π): SELECT columns
- Join (⋈): Distributed joins
- Union (∪): Combining results from multiple nodes

### Transaction Management
- Two-phase commits for doctor insertion
- Automatic rollback on failures
- ACID properties maintained

### Security
- **Authentication**: Password hashing
- **Authorization**: Role-based (Admin, Doctor, Nurse, etc.)
- **Encryption**: Sensitive data protection
- **Auditing**: Complete operation logging

### Query Processing Layers
1. Query Decomposition (SQL → Relational Algebra)
2. Data Localization (Find data nodes)
3. Global Optimization (Apply optimization rules)
4. Local Optimization (Per-node optimization)
5. Execution (Run the plan)

## Tips

- Use `--help` on any command for details
- All operations are logged in audit trail
- Queries automatically distributed to relevant nodes
- Views are refreshed automatically when base tables change
- Security checks apply to all operations

## Troubleshooting

**Import errors**: Ensure all `.py` files are in the same directory

**Database errors**: Run `python main.py init` to reset

**Unicode errors**: Some emojis may not display on Windows terminals

**Permission errors**: Run as administrator if needed
