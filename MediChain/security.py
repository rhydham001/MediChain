"""
Security and Access Control Module for MediChain ADBMS.

This module implements comprehensive security features:
1. Authentication - User identity verification
2. Authorization - Access control and permissions
3. Data Encryption - Sensitive data protection
4. Audit Logging - Track all database operations
5. Role-Based Access Control (RBAC)
6. Semantic Integrity Control
"""

import sqlite3
import hashlib
import secrets
from typing import List, Dict, Any, Optional, Set, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path

from config import DB_HOSPITAL_A, DB_HOSPITAL_B, DB_REGISTRY


class Role(Enum):
    """User roles in the system"""
    ADMIN = "Administrator"
    DOCTOR = "Doctor"
    NURSE = "Nurse"
    RECEPTIONIST = "Receptionist"
    AUDITOR = "Auditor"
    READONLY = "Read-Only User"


class Permission(Enum):
    """Permissions for database operations"""
    SELECT = "SELECT"
    INSERT = "INSERT"
    UPDATE = "UPDATE"
    DELETE = "DELETE"
    CREATE = "CREATE"
    DROP = "DROP"
    GRANT = "GRANT"


@dataclass
class User:
    """User account"""
    username: str
    password_hash: str
    role: Role
    hospital_id: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    last_login: Optional[str] = None
    is_active: bool = True


@dataclass
class AuditLog:
    """Audit log entry"""
    timestamp: str
    username: str
    operation: str
    table_name: str
    record_id: Optional[str]
    old_value: Optional[str]
    new_value: Optional[str]
    status: str  # SUCCESS or FAILED
    ip_address: str = "localhost"


class SecurityManager:
    """
    Manages security and access control for the distributed database.
    
    Features:
    - User authentication
    - Role-based access control
    - Permission checking
    - Audit logging
    - Data encryption
    """
    
    def __init__(self):
        self.users: Dict[str, User] = {}
        self.audit_logs: List[AuditLog] = []
        self.role_permissions: Dict[Role, Set[Permission]] = {}
        self._initialize_roles()
        self._create_default_users()
    
    def _initialize_roles(self) -> None:
        """Define permissions for each role."""
        
        self.role_permissions = {
            Role.ADMIN: {
                Permission.SELECT, Permission.INSERT, Permission.UPDATE,
                Permission.DELETE, Permission.CREATE, Permission.DROP, Permission.GRANT
            },
            Role.DOCTOR: {
                Permission.SELECT, Permission.INSERT, Permission.UPDATE
            },
            Role.NURSE: {
                Permission.SELECT, Permission.INSERT, Permission.UPDATE
            },
            Role.RECEPTIONIST: {
                Permission.SELECT, Permission.INSERT
            },
            Role.AUDITOR: {
                Permission.SELECT
            },
            Role.READONLY: {
                Permission.SELECT
            }
        }
    
    def _create_default_users(self) -> None:
        """Create default system users."""
        
        # Admin user
        self.create_user(
            username="admin",
            password="admin123",
            role=Role.ADMIN
        )
        
        # Sample doctor user
        self.create_user(
            username="dr.smith",
            password="doctor123",
            role=Role.DOCTOR,
            hospital_id="A"
        )
        
        # Sample auditor
        self.create_user(
            username="auditor",
            password="audit123",
            role=Role.AUDITOR
        )
    
    def hash_password(self, password: str, salt: Optional[str] = None) -> Tuple[str, str]:
        """
        Hash a password using SHA-256 with salt.
        
        Args:
            password: Plain text password
            salt: Optional salt (generated if not provided)
            
        Returns:
            Tuple of (password_hash, salt)
        """
        if salt is None:
            salt = secrets.token_hex(16)
        
        password_hash = hashlib.sha256((password + salt).encode()).hexdigest()
        return password_hash, salt
    
    def create_user(
        self,
        username: str,
        password: str,
        role: Role,
        hospital_id: Optional[str] = None
    ) -> User:
        """
        Create a new user account.
        
        Args:
            username: Unique username
            password: Plain text password (will be hashed)
            role: User role
            hospital_id: Associated hospital (if applicable)
            
        Returns:
            Created user object
        """
        if username in self.users:
            raise ValueError(f"User '{username}' already exists")
        
        password_hash, salt = self.hash_password(password)
        password_hash = f"{password_hash}:{salt}"
        
        user = User(
            username=username,
            password_hash=password_hash,
            role=role,
            hospital_id=hospital_id
        )
        
        self.users[username] = user
        
        # Log user creation
        self.log_operation(
            username="SYSTEM",
            operation="CREATE_USER",
            table_name="users",
            record_id=username,
            status="SUCCESS"
        )
        
        print(f"✓ User '{username}' created with role: {role.value}")
        return user
    
    def authenticate(self, username: str, password: str) -> bool:
        """
        Authenticate a user.
        
        Args:
            username: Username
            password: Password to verify
            
        Returns:
            True if authentication successful
        """
        user = self.users.get(username)
        
        if not user or not user.is_active:
            self.log_operation(
                username=username,
                operation="LOGIN",
                table_name="users",
                record_id=username,
                status="FAILED"
            )
            return False
        
        # Extract salt from stored hash
        stored_hash, salt = user.password_hash.split(':')
        computed_hash, _ = self.hash_password(password, salt)
        
        if computed_hash == stored_hash:
            user.last_login = datetime.now().isoformat()
            self.log_operation(
                username=username,
                operation="LOGIN",
                table_name="users",
                record_id=username,
                status="SUCCESS"
            )
            return True
        else:
            self.log_operation(
                username=username,
                operation="LOGIN",
                table_name="users",
                record_id=username,
                status="FAILED"
            )
            return False
    
    def authorize(self, username: str, permission: Permission, table_name: str = "") -> bool:
        """
        Check if user is authorized for an operation.
        
        Args:
            username: Username
            permission: Required permission
            table_name: Table being accessed (for additional checks)
            
        Returns:
            True if authorized
        """
        user = self.users.get(username)
        
        if not user or not user.is_active:
            return False
        
        # Check role permissions
        if permission in self.role_permissions.get(user.role, set()):
            # Additional check: Hospital-specific access
            if user.hospital_id and table_name == "patients":
                # User can only access their hospital's patients
                # (This would be enforced in the query with WHERE clause)
                pass
            
            return True
        
        # Log unauthorized access attempt
        self.log_operation(
            username=username,
            operation=f"UNAUTHORIZED_{permission.value}",
            table_name=table_name,
            status="FAILED"
        )
        
        return False
    
    def encrypt_data(self, data: str, key: str = "medichain_key") -> str:
        """
        Simple encryption for sensitive data.
        
        In production, use proper encryption libraries like cryptography.
        
        Args:
            data: Data to encrypt
            key: Encryption key
            
        Returns:
            Encrypted data (hex string)
        """
        # Simple XOR encryption (for demonstration only!)
        key_bytes = key.encode()
        data_bytes = data.encode()
        
        encrypted = bytearray()
        for i, byte in enumerate(data_bytes):
            encrypted.append(byte ^ key_bytes[i % len(key_bytes)])
        
        return encrypted.hex()
    
    def decrypt_data(self, encrypted_hex: str, key: str = "medichain_key") -> str:
        """
        Decrypt data encrypted with encrypt_data.
        
        Args:
            encrypted_hex: Encrypted data in hex format
            key: Decryption key
            
        Returns:
            Decrypted data
        """
        key_bytes = key.encode()
        encrypted = bytes.fromhex(encrypted_hex)
        
        decrypted = bytearray()
        for i, byte in enumerate(encrypted):
            decrypted.append(byte ^ key_bytes[i % len(key_bytes)])
        
        return decrypted.decode()
    
    def log_operation(
        self,
        username: str,
        operation: str,
        table_name: str,
        record_id: Optional[str] = None,
        old_value: Optional[str] = None,
        new_value: Optional[str] = None,
        status: str = "SUCCESS"
    ) -> None:
        """
        Log a database operation for audit trail.
        
        Args:
            username: User performing operation
            operation: Type of operation
            table_name: Table affected
            record_id: Record identifier
            old_value: Previous value (for updates)
            new_value: New value (for updates)
            status: Operation status
        """
        log_entry = AuditLog(
            timestamp=datetime.now().isoformat(),
            username=username,
            operation=operation,
            table_name=table_name,
            record_id=record_id,
            old_value=old_value,
            new_value=new_value,
            status=status
        )
        
        self.audit_logs.append(log_entry)
    
    def get_audit_logs(
        self,
        username: Optional[str] = None,
        table_name: Optional[str] = None,
        limit: int = 50
    ) -> List[AuditLog]:
        """
        Retrieve audit logs with optional filters.
        
        Args:
            username: Filter by username
            table_name: Filter by table
            limit: Maximum number of logs to return
            
        Returns:
            List of audit log entries
        """
        logs = self.audit_logs
        
        if username:
            logs = [log for log in logs if log.username == username]
        
        if table_name:
            logs = [log for log in logs if log.table_name == table_name]
        
        # Return most recent logs
        return sorted(logs, key=lambda x: x.timestamp, reverse=True)[:limit]
    
    def print_audit_logs(self, logs: List[AuditLog]) -> None:
        """Print formatted audit logs."""
        print("\n" + "="*70)
        print("AUDIT LOG")
        print("="*70)
        
        if not logs:
            print("No logs found.")
            return
        
        for log in logs:
            print(f"\n[{log.timestamp}] {log.status}")
            print(f"  User: {log.username}")
            print(f"  Operation: {log.operation}")
            print(f"  Table: {log.table_name}")
            if log.record_id:
                print(f"  Record ID: {log.record_id}")
            if log.old_value:
                print(f"  Old Value: {log.old_value}")
            if log.new_value:
                print(f"  New Value: {log.new_value}")
        
        print("="*70)
    
    def semantic_integrity_check(
        self,
        table_name: str,
        data: Dict[str, Any]
    ) -> Tuple[bool, List[str]]:
        """
        Perform semantic integrity checks on data.
        
        Semantic integrity ensures data makes sense in the business context.
        
        Args:
            table_name: Table being modified
            data: Data to check
            
        Returns:
            Tuple of (is_valid, list of violations)
        """
        violations = []
        
        if table_name == "patients":
            # Check date of birth is reasonable
            if 'dob' in data:
                try:
                    dob = datetime.fromisoformat(data['dob'])
                    if dob > datetime.now():
                        violations.append("Date of birth cannot be in the future")
                    if (datetime.now() - dob).days > 365 * 150:
                        violations.append("Date of birth indicates age > 150 years")
                except ValueError:
                    violations.append("Invalid date format for date of birth")
            
            # Check hospital ID is valid
            if 'hospital_id' in data:
                if data['hospital_id'] not in ['A', 'B']:
                    violations.append("Invalid hospital ID (must be A or B)")
        
        elif table_name == "doctors_contact":
            # Check specialty is not empty
            if 'specialty' in data:
                if not data['specialty'] or len(data['specialty']) < 3:
                    violations.append("Specialty must be at least 3 characters")
        
        elif table_name == "doctors_credentials":
            # Check license number format
            if 'license_number' in data:
                if not data['license_number'] or len(data['license_number']) < 5:
                    violations.append("License number must be at least 5 characters")
        
        return len(violations) == 0, violations
    
    def list_users(self) -> None:
        """List all users in the system."""
        print("\n" + "="*70)
        print("SYSTEM USERS")
        print("="*70)
        
        for username, user in self.users.items():
            status = "✓ Active" if user.is_active else "✗ Inactive"
            print(f"\n👤 {username} ({status})")
            print(f"   Role: {user.role.value}")
            if user.hospital_id:
                print(f"   Hospital: {user.hospital_id}")
            print(f"   Created: {user.created_at}")
            if user.last_login:
                print(f"   Last Login: {user.last_login}")
        
        print("="*70)
    
    def print_role_permissions(self) -> None:
        """Print permissions for each role."""
        print("\n" + "="*70)
        print("ROLE-BASED ACCESS CONTROL (RBAC)")
        print("="*70)
        
        for role, permissions in self.role_permissions.items():
            print(f"\n🔐 {role.value}")
            print(f"   Permissions:")
            for perm in sorted(permissions, key=lambda x: x.value):
                print(f"     • {perm.value}")
        
        print("="*70)


def demonstrate_security() -> None:
    """Demonstrate security features."""
    
    print("\n" + "="*70)
    print("SECURITY AND ACCESS CONTROL DEMONSTRATION")
    print("="*70)
    
    security = SecurityManager()
    
    # Show users
    security.list_users()
    
    # Show role permissions
    security.print_role_permissions()
    
    # Test authentication
    print("\n\n📌 Testing Authentication")
    print("Authenticating admin...")
    if security.authenticate("admin", "admin123"):
        print("✓ Authentication successful")
    else:
        print("✗ Authentication failed")
    
    print("\nAttempting wrong password...")
    if security.authenticate("admin", "wrong"):
        print("✓ Authentication successful")
    else:
        print("✗ Authentication failed (expected)")
    
    # Test authorization
    print("\n\n📌 Testing Authorization")
    print("Can doctor SELECT from patients?")
    if security.authorize("dr.smith", Permission.SELECT, "patients"):
        print("✓ Authorized")
    else:
        print("✗ Not authorized")
    
    print("\nCan doctor DROP table?")
    if security.authorize("dr.smith", Permission.DROP, "patients"):
        print("✓ Authorized")
    else:
        print("✗ Not authorized (expected)")
    
    # Test encryption
    print("\n\n📌 Testing Data Encryption")
    sensitive_data = "Patient SSN: 123-45-6789"
    encrypted = security.encrypt_data(sensitive_data)
    decrypted = security.decrypt_data(encrypted)
    print(f"Original: {sensitive_data}")
    print(f"Encrypted: {encrypted}")
    print(f"Decrypted: {decrypted}")
    
    # Test semantic integrity
    print("\n\n📌 Testing Semantic Integrity Control")
    
    valid_patient = {
        'patient_id': 'P001',
        'name': 'John Doe',
        'dob': '1990-05-15',
        'hospital_id': 'A'
    }
    is_valid, violations = security.semantic_integrity_check('patients', valid_patient)
    print(f"Valid patient data: {'✓ Pass' if is_valid else '✗ Fail'}")
    
    invalid_patient = {
        'patient_id': 'P002',
        'name': 'Jane Doe',
        'dob': '2030-01-01',  # Future date!
        'hospital_id': 'C'  # Invalid hospital!
    }
    is_valid, violations = security.semantic_integrity_check('patients', invalid_patient)
    print(f"\nInvalid patient data: {'✓ Pass' if is_valid else '✗ Fail (expected)'}")
    if violations:
        print("Violations detected:")
        for v in violations:
            print(f"  • {v}")
    
    # Show audit logs
    print("\n\n📌 Audit Logs")
    logs = security.get_audit_logs(limit=10)
    security.print_audit_logs(logs)
    
    print("\n✅ Security demonstration complete!")
