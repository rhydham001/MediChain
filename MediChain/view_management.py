"""
View Management Module for MediChain ADBMS.

This module implements comprehensive view management for distributed databases:
1. View Definition and Creation
2. Materialized Views
3. View Updates and Maintenance
4. View Integration across distributed nodes
5. View Security and Access Control
"""

import sqlite3
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

from config import DB_HOSPITAL_A, DB_HOSPITAL_B, DB_REGISTRY
from db_manager import get_db_connection


class ViewType(Enum):
    """Types of database views"""
    VIRTUAL = "Virtual View"
    MATERIALIZED = "Materialized View"
    DISTRIBUTED = "Distributed View"


@dataclass
class ViewDefinition:
    """Definition of a database view"""
    view_name: str
    view_type: ViewType
    query: str
    base_tables: List[str]
    nodes: List[str]
    description: str
    created_at: str = ""
    last_refreshed: str = ""
    is_updatable: bool = False


class ViewManager:
    """
    Manages views in the distributed database system.
    
    Supports:
    - Virtual views (query stored, executed on demand)
    - Materialized views (results stored, periodically refreshed)
    - Distributed views (spanning multiple nodes)
    - View updates with integrity constraints
    """
    
    def __init__(self):
        self.views: Dict[str, ViewDefinition] = {}
        self._initialize_system_views()
    
    def _initialize_system_views(self) -> None:
        """Initialize predefined system views."""
        
        # View 1: All Patients (Distributed View)
        self.views['all_patients'] = ViewDefinition(
            view_name='all_patients',
            view_type=ViewType.DISTRIBUTED,
            query="SELECT * FROM patients",
            base_tables=['patients'],
            nodes=['Hospital_A', 'Hospital_B'],
            description="Unified view of all patients across all hospitals"
        )
        
        # View 2: Complete Doctor Info (Distributed Join View)
        self.views['complete_doctors'] = ViewDefinition(
            view_name='complete_doctors',
            view_type=ViewType.DISTRIBUTED,
            query="""
                SELECT 
                    dc.doctor_id, 
                    dc.name, 
                    dc.specialty, 
                    dc.hospital_id,
                    cr.license_number,
                    cr.validated
                FROM doctors_contact dc
                LEFT JOIN doctors_credentials cr ON dc.doctor_id = cr.doctor_id
            """,
            base_tables=['doctors_contact', 'doctors_credentials'],
            nodes=['Hospital_A', 'Hospital_B', 'Registry'],
            description="Integrated view of doctor contact and credential information",
            is_updatable=False
        )
        
        # View 3: Hospital Statistics (Aggregate View)
        self.views['hospital_stats'] = ViewDefinition(
            view_name='hospital_stats',
            view_type=ViewType.VIRTUAL,
            query="""
                SELECT 
                    hospital_id,
                    COUNT(*) as patient_count
                FROM patients
                GROUP BY hospital_id
            """,
            base_tables=['patients'],
            nodes=['Hospital_A', 'Hospital_B'],
            description="Patient count per hospital"
        )
    
    def create_view(
        self,
        view_name: str,
        view_type: ViewType,
        query: str,
        base_tables: List[str],
        nodes: List[str],
        description: str = ""
    ) -> ViewDefinition:
        """
        Create a new view in the system.
        
        Args:
            view_name: Name of the view
            view_type: Type of view (virtual/materialized/distributed)
            query: SQL query defining the view
            base_tables: List of base tables used
            nodes: List of database nodes involved
            description: Description of the view
            
        Returns:
            Created view definition
        """
        view_def = ViewDefinition(
            view_name=view_name,
            view_type=view_type,
            query=query,
            base_tables=base_tables,
            nodes=nodes,
            description=description,
            created_at=datetime.now().isoformat()
        )
        
        self.views[view_name] = view_def
        
        # If materialized, create physical storage
        if view_type == ViewType.MATERIALIZED:
            self._materialize_view(view_def)
        
        print(f"✓ View '{view_name}' created successfully ({view_type.value})")
        return view_def
    
    def _materialize_view(self, view_def: ViewDefinition) -> None:
        """
        Create materialized view by storing query results.
        
        Materialized views store precomputed results for faster access.
        """
        print(f"\n[View Manager] Materializing view: {view_def.view_name}")
        
        # For this implementation, we'll store materialized views in Hospital A
        # In production, you might use a dedicated node
        with get_db_connection(DB_HOSPITAL_A) as conn:
            cursor = conn.cursor()
            
            # Drop existing materialized table if exists
            cursor.execute(f"DROP TABLE IF EXISTS mv_{view_def.view_name}")
            
            # Create materialized table
            create_query = f"CREATE TABLE mv_{view_def.view_name} AS {view_def.query}"
            
            try:
                cursor.execute(create_query)
                view_def.last_refreshed = datetime.now().isoformat()
                print(f"✓ Materialized view stored in Hospital_A database")
            except sqlite3.Error as e:
                print(f"✗ Materialization failed: {e}")
                raise
    
    def refresh_materialized_view(self, view_name: str) -> None:
        """
        Refresh a materialized view with current data.
        
        Args:
            view_name: Name of the materialized view to refresh
        """
        view_def = self.views.get(view_name)
        
        if not view_def:
            raise ValueError(f"View '{view_name}' not found")
        
        if view_def.view_type != ViewType.MATERIALIZED:
            raise ValueError(f"View '{view_name}' is not materialized")
        
        print(f"\n[View Manager] Refreshing materialized view: {view_name}")
        self._materialize_view(view_def)
        print(f"✓ View refreshed at {view_def.last_refreshed}")
    
    def query_view(self, view_name: str, where_clause: str = "") -> List[Dict[str, Any]]:
        """
        Query a view (virtual or materialized).
        
        Args:
            view_name: Name of the view to query
            where_clause: Optional WHERE clause
            
        Returns:
            Query results as list of dictionaries
        """
        view_def = self.views.get(view_name)
        
        if not view_def:
            raise ValueError(f"View '{view_name}' not found")
        
        print(f"\n[View Manager] Querying view: {view_name} ({view_def.view_type.value})")
        
        if view_def.view_type == ViewType.MATERIALIZED:
            # Query materialized table
            with get_db_connection(DB_HOSPITAL_A) as conn:
                cursor = conn.cursor()
                query = f"SELECT * FROM mv_{view_name}"
                if where_clause:
                    query += f" WHERE {where_clause}"
                
                cursor.execute(query)
                rows = cursor.fetchall()
                return [dict(row) for row in rows]
        
        elif view_def.view_type == ViewType.DISTRIBUTED:
            # Execute distributed query
            results = []
            
            # Determine which nodes to query
            node_dbs = []
            if 'Hospital_A' in view_def.nodes:
                node_dbs.append(('Hospital_A', DB_HOSPITAL_A))
            if 'Hospital_B' in view_def.nodes:
                node_dbs.append(('Hospital_B', DB_HOSPITAL_B))
            if 'Registry' in view_def.nodes:
                node_dbs.append(('Registry', DB_REGISTRY))
            
            # Execute on each node
            for node_name, db_path in node_dbs:
                print(f"  Querying node: {node_name}")
                try:
                    with get_db_connection(db_path) as conn:
                        cursor = conn.cursor()
                        query = view_def.query
                        if where_clause:
                            # Simple WHERE clause addition
                            if 'WHERE' in query.upper():
                                query += f" AND {where_clause}"
                            else:
                                query += f" WHERE {where_clause}"
                        
                        cursor.execute(query)
                        rows = cursor.fetchall()
                        results.extend([dict(row) for row in rows])
                except sqlite3.Error as e:
                    # Node might not have this table, skip
                    print(f"  (Skipped: {e})")
            
            return results
        
        else:  # VIRTUAL
            # Execute query on appropriate nodes
            return self.query_view(view_name, where_clause)
    
    def update_view(
        self,
        view_name: str,
        updates: Dict[str, Any],
        where_clause: str
    ) -> int:
        """
        Update a view (if updatable).
        
        View updates are translated to updates on base tables.
        
        Args:
            view_name: Name of the view
            updates: Dictionary of column: new_value
            where_clause: WHERE condition for update
            
        Returns:
            Number of rows affected
        """
        view_def = self.views.get(view_name)
        
        if not view_def:
            raise ValueError(f"View '{view_name}' not found")
        
        if not view_def.is_updatable:
            raise ValueError(f"View '{view_name}' is not updatable")
        
        print(f"\n[View Manager] Updating view: {view_name}")
        print(f"  Updates: {updates}")
        print(f"  Condition: {where_clause}")
        
        # For simple views, translate to base table update
        # This is a simplified implementation
        base_table = view_def.base_tables[0]
        
        set_clause = ", ".join(f"{col} = ?" for col in updates.keys())
        values = list(updates.values())
        
        total_affected = 0
        
        # Update on all relevant nodes
        for node_db in [DB_HOSPITAL_A, DB_HOSPITAL_B]:
            try:
                with get_db_connection(node_db) as conn:
                    cursor = conn.cursor()
                    query = f"UPDATE {base_table} SET {set_clause} WHERE {where_clause}"
                    cursor.execute(query, values)
                    affected = cursor.rowcount
                    total_affected += affected
                    if affected > 0:
                        print(f"  Updated {affected} row(s) in {node_db.stem}")
            except sqlite3.Error as e:
                print(f"  Error updating {node_db.stem}: {e}")
        
        # Refresh materialized views if needed
        for vname, vdef in self.views.items():
            if vdef.view_type == ViewType.MATERIALIZED and base_table in vdef.base_tables:
                print(f"  Refreshing dependent materialized view: {vname}")
                self.refresh_materialized_view(vname)
        
        return total_affected
    
    def drop_view(self, view_name: str) -> None:
        """
        Drop a view from the system.
        
        Args:
            view_name: Name of the view to drop
        """
        view_def = self.views.get(view_name)
        
        if not view_def:
            raise ValueError(f"View '{view_name}' not found")
        
        # If materialized, drop physical table
        if view_def.view_type == ViewType.MATERIALIZED:
            with get_db_connection(DB_HOSPITAL_A) as conn:
                cursor = conn.cursor()
                cursor.execute(f"DROP TABLE IF EXISTS mv_{view_name}")
        
        del self.views[view_name]
        print(f"✓ View '{view_name}' dropped successfully")
    
    def list_views(self) -> None:
        """List all views in the system."""
        print("\n" + "="*70)
        print("REGISTERED VIEWS")
        print("="*70)
        
        if not self.views:
            print("No views registered.")
            return
        
        for view_name, view_def in self.views.items():
            print(f"\n📊 View: {view_name}")
            print(f"   Type: {view_def.view_type.value}")
            print(f"   Description: {view_def.description}")
            print(f"   Base Tables: {', '.join(view_def.base_tables)}")
            print(f"   Nodes: {', '.join(view_def.nodes)}")
            print(f"   Updatable: {'Yes' if view_def.is_updatable else 'No'}")
            if view_def.created_at:
                print(f"   Created: {view_def.created_at}")
            if view_def.last_refreshed:
                print(f"   Last Refreshed: {view_def.last_refreshed}")
        
        print("="*70)
    
    def get_view_definition(self, view_name: str) -> ViewDefinition:
        """Get the definition of a specific view."""
        view_def = self.views.get(view_name)
        
        if not view_def:
            raise ValueError(f"View '{view_name}' not found")
        
        return view_def
    
    def print_view_details(self, view_name: str) -> None:
        """Print detailed information about a view."""
        view_def = self.get_view_definition(view_name)
        
        print("\n" + "="*70)
        print(f"VIEW DETAILS: {view_name}")
        print("="*70)
        print(f"Type: {view_def.view_type.value}")
        print(f"Description: {view_def.description}")
        print(f"\nBase Tables:")
        for table in view_def.base_tables:
            print(f"  • {table}")
        print(f"\nNodes Involved:")
        for node in view_def.nodes:
            print(f"  • {node}")
        print(f"\nQuery Definition:")
        print(view_def.query)
        print(f"\nUpdatable: {'Yes' if view_def.is_updatable else 'No'}")
        if view_def.created_at:
            print(f"Created: {view_def.created_at}")
        if view_def.last_refreshed:
            print(f"Last Refreshed: {view_def.last_refreshed}")
        print("="*70)


def demonstrate_view_management() -> None:
    """Demonstrate view management capabilities."""
    
    print("\n" + "="*70)
    print("VIEW MANAGEMENT DEMONSTRATION")
    print("="*70)
    
    manager = ViewManager()
    
    # List predefined views
    manager.list_views()
    
    # Create a custom materialized view
    print("\n\n📌 Creating Materialized View: patient_summary")
    manager.create_view(
        view_name='patient_summary',
        view_type=ViewType.MATERIALIZED,
        query="SELECT patient_id, name, hospital_id FROM patients",
        base_tables=['patients'],
        nodes=['Hospital_A', 'Hospital_B'],
        description="Summary view of patient basic information"
    )
    
    # Query a distributed view
    print("\n\n📌 Querying Distributed View: all_patients")
    try:
        results = manager.query_view('all_patients')
        print(f"Retrieved {len(results)} patient records from distributed view")
    except Exception as e:
        print(f"Query result: {e}")
    
    # Show view details
    print("\n\n📌 View Details")
    manager.print_view_details('complete_doctors')
    
    print("\n✅ View management demonstration complete!")
