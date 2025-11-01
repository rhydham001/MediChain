#!/usr/bin/env python3
"""
MediChain - Distributed Hospital Record System CLI

A command-line application that simulates a distributed database management
system (DDBMS) for hospital records using multiple SQLite databases.

Features:
- Horizontal fragmentation (patients distributed across hospitals)
- Vertical fragmentation (doctor info split between hospitals and registry)
- Distributed query processing with UNION operations
- Distributed transactions
- Schema integration with distributed joins

Author: MediChain Development Team
Version: 1.0.0
"""

import argparse
import sys
from typing import NoReturn

from config import APP_NAME, APP_VERSION, APP_DESCRIPTION
from db_manager import (
    initialize_databases,
    add_patient,
    add_doctor,
    execute_distributed_query,
    get_doctor_details,
    format_results_table,
    print_doctor_details,
)

# Import advanced ADBMS modules
try:
    from normalization import demonstrate_normalization
    from dblc import DBLCManager
    from schema_integration import demonstrate_schema_integration
    from view_management import ViewManager, demonstrate_view_management
    from query_processing import QueryProcessor, demonstrate_query_processing
    from security import SecurityManager, demonstrate_security
    ADVANCED_MODULES_AVAILABLE = True
except ImportError:
    ADVANCED_MODULES_AVAILABLE = False


def cmd_init(args: argparse.Namespace) -> None:
    """
    Handle the 'init' command to initialize all databases.
    
    Args:
        args: Parsed command-line arguments
    """
    try:
        print(f"\n{'='*60}")
        print(f"{APP_NAME} - Database Initialization")
        print(f"{'='*60}")
        
        initialize_databases()
        
    except Exception as e:
        print(f"\n✗ Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_add_patient(args: argparse.Namespace) -> None:
    """
    Handle the 'add-patient' command to add a new patient record.
    
    Args:
        args: Parsed command-line arguments
    """
    try:
        print(f"\n{'='*60}")
        print(f"{APP_NAME} - Add Patient")
        print(f"{'='*60}")
        
        add_patient(
            name=args.name,
            dob=args.dob,
            hospital_id=args.hospital
        )
        
    except ValueError as e:
        print(f"\n✗ Validation Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_add_doctor(args: argparse.Namespace) -> None:
    """
    Handle the 'add-doctor' command to add a new doctor record.
    
    Args:
        args: Parsed command-line arguments
    """
    try:
        print(f"\n{'='*60}")
        print(f"{APP_NAME} - Add Doctor")
        print(f"{'='*60}")
        
        add_doctor(
            doctor_id=args.id,
            name=args.name,
            specialty=args.specialty,
            license_number=args.license,
            hospital_id=args.hospital,
            validated=True  # Default to validated
        )
        
    except ValueError as e:
        print(f"\n✗ Validation Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_query(args: argparse.Namespace) -> None:
    """
    Handle the 'query' command to execute distributed queries.
    
    Args:
        args: Parsed command-line arguments
    """
    try:
        print(f"\n{'='*60}")
        print(f"{APP_NAME} - Distributed Query")
        print(f"{'='*60}")
        
        results = execute_distributed_query(args.sql)
        
        print(f"\n{'='*60}")
        print("QUERY RESULTS")
        print(f"{'='*60}\n")
        
        if results:
            print(format_results_table(results))
            print(f"\nTotal records: {len(results)}")
        else:
            print("No results found.")
        
    except ValueError as e:
        print(f"\n✗ Query Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_get_doctor_details(args: argparse.Namespace) -> None:
    """
    Handle the 'get-doctor-details' command to fetch integrated doctor info.
    
    Args:
        args: Parsed command-line arguments
    """
    try:
        print(f"\n{'='*60}")
        print(f"{APP_NAME} - Get Doctor Details")
        print(f"{'='*60}")
        
        doctor_info = get_doctor_details(args.id)
        
        if doctor_info:
            print_doctor_details(doctor_info)
        else:
            print(f"\n✗ Doctor with ID '{args.id}' not found.")
            sys.exit(1)
        
    except Exception as e:
        print(f"\n✗ Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_demo_normalization(args: argparse.Namespace) -> None:
    """Handle the 'demo-normalization' command."""
    try:
        demonstrate_normalization()
    except Exception as e:
        print(f"\n✗ Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_show_dblc(args: argparse.Namespace) -> None:
    """Handle the 'show-dblc' command."""
    try:
        manager = DBLCManager()
        manager.print_full_lifecycle()
    except Exception as e:
        print(f"\n✗ Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_demo_schema_integration(args: argparse.Namespace) -> None:
    """Handle the 'demo-schema-integration' command."""
    try:
        demonstrate_schema_integration()
    except Exception as e:
        print(f"\n✗ Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_manage_views(args: argparse.Namespace) -> None:
    """Handle the 'manage-views' command."""
    try:
        if args.action == 'list':
            manager = ViewManager()
            manager.list_views()
        elif args.action == 'demo':
            demonstrate_view_management()
        elif args.action == 'query':
            if not args.view_name:
                print("✗ Error: --view-name required for query action", file=sys.stderr)
                sys.exit(1)
            manager = ViewManager()
            results = manager.query_view(args.view_name, args.where or "")
            print(f"\n{'='*60}")
            print(f"QUERY RESULTS FROM VIEW: {args.view_name}")
            print(f"{'='*60}\n")
            print(format_results_table(results))
            print(f"\nTotal records: {len(results)}")
    except Exception as e:
        print(f"\n✗ Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_analyze_query(args: argparse.Namespace) -> None:
    """Handle the 'analyze-query' command."""
    try:
        processor = QueryProcessor()
        plan = processor.process_query(args.sql)
        processor.print_query_tree(plan.query_tree)
        processor.print_execution_plan(plan)
    except Exception as e:
        print(f"\n✗ Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_demo_query_processing(args: argparse.Namespace) -> None:
    """Handle the 'demo-query-processing' command."""
    try:
        demonstrate_query_processing()
    except Exception as e:
        print(f"\n✗ Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_security(args: argparse.Namespace) -> None:
    """Handle the 'security' command."""
    try:
        if args.action == 'demo':
            demonstrate_security()
        elif args.action == 'list-users':
            security = SecurityManager()
            security.list_users()
        elif args.action == 'show-roles':
            security = SecurityManager()
            security.print_role_permissions()
        elif args.action == 'audit-log':
            security = SecurityManager()
            logs = security.get_audit_logs(
                username=args.username,
                table_name=args.table,
                limit=args.limit or 50
            )
            security.print_audit_logs(logs)
    except Exception as e:
        print(f"\n✗ Error: {e}", file=sys.stderr)
        sys.exit(1)


def create_parser() -> argparse.ArgumentParser:
    """
    Create and configure the argument parser for the CLI.
    
    Returns:
        Configured ArgumentParser instance
    """
    parser = argparse.ArgumentParser(
        prog=APP_NAME.lower(),
        description=APP_DESCRIPTION,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
Examples:
  {APP_NAME.lower()} init
  {APP_NAME.lower()} add-patient --name "John Doe" --dob "1990-05-15" --hospital "A"
  {APP_NAME.lower()} add-doctor --id "DR123" --name "Dr. Smith" --specialty "Cardiology" --license "LIC987" --hospital "B"
  {APP_NAME.lower()} query "SELECT * FROM patients WHERE name = 'John Doe'"
  {APP_NAME.lower()} get-doctor-details --id "DR123"

Version: {APP_VERSION}
        """
    )
    
    # Create subparsers for different commands
    subparsers = parser.add_subparsers(
        dest="command",
        help="Available commands",
        required=True
    )
    
    # Init command
    parser_init = subparsers.add_parser(
        "init",
        help="Initialize/reset all database nodes"
    )
    parser_init.set_defaults(func=cmd_init)
    
    # Add-patient command
    parser_add_patient = subparsers.add_parser(
        "add-patient",
        help="Add a new patient record"
    )
    parser_add_patient.add_argument(
        "--name",
        type=str,
        required=True,
        help="Patient's full name"
    )
    parser_add_patient.add_argument(
        "--dob",
        type=str,
        required=True,
        help="Patient's date of birth (YYYY-MM-DD)"
    )
    parser_add_patient.add_argument(
        "--hospital",
        type=str,
        required=True,
        choices=["A", "B", "a", "b"],
        help="Hospital identifier (A or B)"
    )
    parser_add_patient.set_defaults(func=cmd_add_patient)
    
    # Add-doctor command
    parser_add_doctor = subparsers.add_parser(
        "add-doctor",
        help="Add a new doctor record"
    )
    parser_add_doctor.add_argument(
        "--id",
        type=str,
        required=True,
        help="Unique doctor identifier"
    )
    parser_add_doctor.add_argument(
        "--name",
        type=str,
        required=True,
        help="Doctor's full name"
    )
    parser_add_doctor.add_argument(
        "--specialty",
        type=str,
        required=True,
        help="Medical specialty"
    )
    parser_add_doctor.add_argument(
        "--license",
        type=str,
        required=True,
        help="Medical license number"
    )
    parser_add_doctor.add_argument(
        "--hospital",
        type=str,
        required=True,
        choices=["A", "B", "a", "b"],
        help="Hospital identifier (A or B)"
    )
    parser_add_doctor.set_defaults(func=cmd_add_doctor)
    
    # Query command
    parser_query = subparsers.add_parser(
        "query",
        help="Execute a distributed query across all relevant nodes"
    )
    parser_query.add_argument(
        "sql",
        type=str,
        help="SQL SELECT statement to execute"
    )
    parser_query.set_defaults(func=cmd_query)
    
    # Get-doctor-details command
    parser_get_doctor = subparsers.add_parser(
        "get-doctor-details",
        help="Retrieve complete doctor information using distributed join"
    )
    parser_get_doctor.add_argument(
        "--id",
        type=str,
        required=True,
        help="Doctor ID to retrieve"
    )
    parser_get_doctor.set_defaults(func=cmd_get_doctor_details)
    
    # ADBMS Advanced Features (if modules available)
    if ADVANCED_MODULES_AVAILABLE:
        # Demo normalization
        parser_norm = subparsers.add_parser(
            "demo-normalization",
            help="Demonstrate normalization concepts (1NF, 2NF, 3NF, BCNF)"
        )
        parser_norm.set_defaults(func=cmd_demo_normalization)
        
        # Show DBLC
        parser_dblc = subparsers.add_parser(
            "show-dblc",
            help="Display Database Life Cycle documentation"
        )
        parser_dblc.set_defaults(func=cmd_show_dblc)
        
        # Demo schema integration
        parser_schema = subparsers.add_parser(
            "demo-schema-integration",
            help="Demonstrate bottom-up schema integration"
        )
        parser_schema.set_defaults(func=cmd_demo_schema_integration)
        
        # Manage views
        parser_views = subparsers.add_parser(
            "manage-views",
            help="Manage database views (virtual, materialized, distributed)"
        )
        parser_views.add_argument(
            "action",
            choices=["list", "query", "demo"],
            help="View management action"
        )
        parser_views.add_argument(
            "--view-name",
            type=str,
            help="Name of the view (for query action)"
        )
        parser_views.add_argument(
            "--where",
            type=str,
            help="WHERE clause for view query"
        )
        parser_views.set_defaults(func=cmd_manage_views)
        
        # Analyze query
        parser_analyze = subparsers.add_parser(
            "analyze-query",
            help="Analyze query and show execution plan"
        )
        parser_analyze.add_argument(
            "sql",
            type=str,
            help="SQL query to analyze"
        )
        parser_analyze.set_defaults(func=cmd_analyze_query)
        
        # Demo query processing
        parser_qp = subparsers.add_parser(
            "demo-query-processing",
            help="Demonstrate query processing and optimization"
        )
        parser_qp.set_defaults(func=cmd_demo_query_processing)
        
        # Security management
        parser_security = subparsers.add_parser(
            "security",
            help="Security and access control management"
        )
        parser_security.add_argument(
            "action",
            choices=["demo", "list-users", "show-roles", "audit-log"],
            help="Security action"
        )
        parser_security.add_argument(
            "--username",
            type=str,
            help="Filter audit log by username"
        )
        parser_security.add_argument(
            "--table",
            type=str,
            help="Filter audit log by table"
        )
        parser_security.add_argument(
            "--limit",
            type=int,
            help="Limit number of audit log entries"
        )
        parser_security.set_defaults(func=cmd_security)
    
    return parser


def main() -> NoReturn:
    """
    Main entry point for the MediChain CLI application.
    
    Parses command-line arguments and dispatches to the appropriate
    command handler function.
    """
    parser = create_parser()
    
    # Parse arguments
    args = parser.parse_args()
    
    # Dispatch to the appropriate command handler
    args.func(args)
    
    sys.exit(0)


if __name__ == "__main__":
    main()
    