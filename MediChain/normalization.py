"""
Normalization Module for MediChain ADBMS.

This module demonstrates database normalization techniques and provides
tools to analyze and normalize database schemas.

Normalization Forms Covered:
- 1NF (First Normal Form): Atomic values, no repeating groups
- 2NF (Second Normal Form): 1NF + no partial dependencies
- 3NF (Third Normal Form): 2NF + no transitive dependencies
- BCNF (Boyce-Codd Normal Form): 3NF + every determinant is a candidate key
"""

from typing import List, Dict, Set, Tuple, Any
from dataclasses import dataclass
import sqlite3
from pathlib import Path


@dataclass
class FunctionalDependency:
    """Represents a functional dependency X -> Y"""
    determinant: Set[str]  # Left side (X)
    dependent: Set[str]    # Right side (Y)
    
    def __str__(self) -> str:
        return f"{{{', '.join(sorted(self.determinant))}}} -> {{{', '.join(sorted(self.dependent))}}}"


@dataclass
class NormalizationReport:
    """Report on normalization status of a schema"""
    table_name: str
    is_1nf: bool
    is_2nf: bool
    is_3nf: bool
    is_bcnf: bool
    violations: List[str]
    recommendations: List[str]
    functional_dependencies: List[FunctionalDependency]


class NormalizationAnalyzer:
    """
    Analyzes database schemas for normalization forms.
    Provides recommendations for achieving higher normal forms.
    """
    
    def __init__(self):
        self.schemas: Dict[str, Dict[str, Any]] = {}
    
    def register_schema(
        self,
        table_name: str,
        columns: List[str],
        primary_key: List[str],
        functional_dependencies: List[FunctionalDependency]
    ) -> None:
        """
        Register a table schema for normalization analysis.
        
        Args:
            table_name: Name of the table
            columns: List of column names
            primary_key: List of columns forming the primary key
            functional_dependencies: List of functional dependencies
        """
        self.schemas[table_name] = {
            'columns': set(columns),
            'primary_key': set(primary_key),
            'fds': functional_dependencies
        }
    
    def check_1nf(self, table_name: str) -> Tuple[bool, List[str]]:
        """
        Check if a table is in First Normal Form (1NF).
        
        1NF Requirements:
        - All attributes contain only atomic values
        - No repeating groups
        - Each row is unique (has a primary key)
        
        Args:
            table_name: Name of the table to check
            
        Returns:
            Tuple of (is_1nf, violations)
        """
        violations = []
        schema = self.schemas.get(table_name)
        
        if not schema:
            return False, ["Schema not registered"]
        
        # Check for primary key
        if not schema['primary_key']:
            violations.append("No primary key defined - violates uniqueness requirement")
        
        # Check for multi-valued attributes (we assume properly designed schemas)
        # In real implementation, would analyze actual data
        
        # Note: Our current schemas are in 1NF by design
        return len(violations) == 0, violations
    
    def check_2nf(self, table_name: str) -> Tuple[bool, List[str]]:
        """
        Check if a table is in Second Normal Form (2NF).
        
        2NF Requirements:
        - Must be in 1NF
        - No partial dependencies (non-prime attributes must depend on entire key)
        
        Args:
            table_name: Name of the table to check
            
        Returns:
            Tuple of (is_2nf, violations)
        """
        is_1nf, violations_1nf = self.check_1nf(table_name)
        
        if not is_1nf:
            return False, ["Not in 1NF"] + violations_1nf
        
        violations = []
        schema = self.schemas[table_name]
        primary_key = schema['primary_key']
        
        # If primary key is single attribute, no partial dependencies possible
        if len(primary_key) == 1:
            return True, []
        
        # Check for partial dependencies
        for fd in schema['fds']:
            # If determinant is proper subset of primary key
            if fd.determinant.issubset(primary_key) and fd.determinant != primary_key:
                # And dependent is non-prime attribute
                non_prime = fd.dependent - primary_key
                if non_prime:
                    violations.append(
                        f"Partial dependency: {fd} - "
                        f"{', '.join(non_prime)} depends on part of key"
                    )
        
        return len(violations) == 0, violations
    
    def check_3nf(self, table_name: str) -> Tuple[bool, List[str]]:
        """
        Check if a table is in Third Normal Form (3NF).
        
        3NF Requirements:
        - Must be in 2NF
        - No transitive dependencies (non-prime -> non-prime)
        
        Args:
            table_name: Name of the table to check
            
        Returns:
            Tuple of (is_3nf, violations)
        """
        is_2nf, violations_2nf = self.check_2nf(table_name)
        
        if not is_2nf:
            return False, ["Not in 2NF"] + violations_2nf
        
        violations = []
        schema = self.schemas[table_name]
        primary_key = schema['primary_key']
        
        # Check for transitive dependencies
        for fd in schema['fds']:
            # If determinant is not a superkey and dependent is non-prime
            if not primary_key.issubset(fd.determinant):
                non_prime_det = fd.determinant - primary_key
                non_prime_dep = fd.dependent - primary_key
                
                if non_prime_det and non_prime_dep:
                    violations.append(
                        f"Transitive dependency: {fd} - "
                        f"non-key attribute determines another non-key attribute"
                    )
        
        return len(violations) == 0, violations
    
    def check_bcnf(self, table_name: str) -> Tuple[bool, List[str]]:
        """
        Check if a table is in Boyce-Codd Normal Form (BCNF).
        
        BCNF Requirements:
        - Must be in 3NF
        - For every non-trivial FD X -> Y, X must be a superkey
        
        Args:
            table_name: Name of the table to check
            
        Returns:
            Tuple of (is_bcnf, violations)
        """
        is_3nf, violations_3nf = self.check_3nf(table_name)
        
        if not is_3nf:
            return False, ["Not in 3NF"] + violations_3nf
        
        violations = []
        schema = self.schemas[table_name]
        primary_key = schema['primary_key']
        
        # Check if every determinant is a superkey
        for fd in schema['fds']:
            # Skip trivial dependencies (Y subset of X)
            if fd.dependent.issubset(fd.determinant):
                continue
            
            # Check if determinant is a superkey
            if not primary_key.issubset(fd.determinant):
                violations.append(
                    f"BCNF violation: {fd} - "
                    f"determinant is not a superkey"
                )
        
        return len(violations) == 0, violations
    
    def analyze(self, table_name: str) -> NormalizationReport:
        """
        Perform complete normalization analysis on a table.
        
        Args:
            table_name: Name of the table to analyze
            
        Returns:
            Detailed normalization report
        """
        schema = self.schemas.get(table_name)
        if not schema:
            raise ValueError(f"Schema '{table_name}' not registered")
        
        is_1nf, v1 = self.check_1nf(table_name)
        is_2nf, v2 = self.check_2nf(table_name)
        is_3nf, v3 = self.check_3nf(table_name)
        is_bcnf, vb = self.check_bcnf(table_name)
        
        violations = []
        recommendations = []
        
        if not is_1nf:
            violations.extend(v1)
            recommendations.append(
                "Convert to 1NF: Ensure all attributes are atomic and add primary key"
            )
        elif not is_2nf:
            violations.extend(v2)
            recommendations.append(
                "Convert to 2NF: Remove partial dependencies by creating separate tables"
            )
        elif not is_3nf:
            violations.extend(v3)
            recommendations.append(
                "Convert to 3NF: Remove transitive dependencies by creating separate tables"
            )
        elif not is_bcnf:
            violations.extend(vb)
            recommendations.append(
                "Convert to BCNF: Decompose table so all determinants are superkeys"
            )
        else:
            recommendations.append("Schema is in BCNF - highest normal form achieved!")
        
        return NormalizationReport(
            table_name=table_name,
            is_1nf=is_1nf,
            is_2nf=is_2nf,
            is_3nf=is_3nf,
            is_bcnf=is_bcnf,
            violations=violations,
            recommendations=recommendations,
            functional_dependencies=schema['fds']
        )
    
    def print_report(self, report: NormalizationReport) -> None:
        """Print a formatted normalization report."""
        print("\n" + "="*70)
        print(f"NORMALIZATION ANALYSIS: {report.table_name}")
        print("="*70)
        
        print(f"\n📋 Normal Form Status:")
        print(f"  1NF: {'✓' if report.is_1nf else '✗'}")
        print(f"  2NF: {'✓' if report.is_2nf else '✗'}")
        print(f"  3NF: {'✓' if report.is_3nf else '✗'}")
        print(f"  BCNF: {'✓' if report.is_bcnf else '✗'}")
        
        print(f"\n📊 Functional Dependencies:")
        for fd in report.functional_dependencies:
            print(f"  {fd}")
        
        if report.violations:
            print(f"\n⚠️  Violations Detected:")
            for v in report.violations:
                print(f"  • {v}")
        
        if report.recommendations:
            print(f"\n💡 Recommendations:")
            for r in report.recommendations:
                print(f"  • {r}")
        
        print("="*70)


def demonstrate_normalization() -> None:
    """
    Demonstrate normalization concepts with example schemas.
    """
    analyzer = NormalizationAnalyzer()
    
    print("\n" + "="*70)
    print("NORMALIZATION DEMONSTRATION")
    print("="*70)
    
    # Example 1: Patients table (already in BCNF)
    print("\n\n📌 Example 1: Patients Table (Well-Designed)")
    analyzer.register_schema(
        table_name="patients",
        columns=['patient_id', 'name', 'dob', 'hospital_id'],
        primary_key=['patient_id'],
        functional_dependencies=[
            FunctionalDependency({'patient_id'}, {'name', 'dob', 'hospital_id'})
        ]
    )
    
    report = analyzer.analyze('patients')
    analyzer.print_report(report)
    
    # Example 2: Unnormalized Patient-Appointment table (violates 2NF)
    print("\n\n📌 Example 2: Patient-Appointment Table (Violates 2NF)")
    analyzer.register_schema(
        table_name="patient_appointments",
        columns=['patient_id', 'appointment_id', 'patient_name', 'doctor_name', 'appointment_date'],
        primary_key=['patient_id', 'appointment_id'],
        functional_dependencies=[
            FunctionalDependency({'patient_id', 'appointment_id'}, {'patient_name', 'doctor_name', 'appointment_date'}),
            FunctionalDependency({'patient_id'}, {'patient_name'}),  # Partial dependency!
            FunctionalDependency({'appointment_id'}, {'doctor_name', 'appointment_date'})  # Partial dependency!
        ]
    )
    
    report = analyzer.analyze('patient_appointments')
    analyzer.print_report(report)
    
    # Example 3: Table with transitive dependency (violates 3NF)
    print("\n\n📌 Example 3: Doctor-Hospital Table (Violates 3NF)")
    analyzer.register_schema(
        table_name="doctor_hospital",
        columns=['doctor_id', 'hospital_id', 'hospital_name', 'hospital_city'],
        primary_key=['doctor_id'],
        functional_dependencies=[
            FunctionalDependency({'doctor_id'}, {'hospital_id', 'hospital_name', 'hospital_city'}),
            FunctionalDependency({'hospital_id'}, {'hospital_name', 'hospital_city'})  # Transitive!
        ]
    )
    
    report = analyzer.analyze('doctor_hospital')
    analyzer.print_report(report)
    
    print("\n\n✅ Normalization demonstration complete!")
    print("="*70)
