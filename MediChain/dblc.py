"""
Database Life Cycle (DBLC) Module for MediChain ADBMS.

This module documents and implements the complete Database Life Cycle phases:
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
"""

from typing import Dict, List, Any
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum


class DBLCPhase(Enum):
    """Enumeration of DBLC phases"""
    PLANNING = "Database Planning"
    DEFINITION = "System Definition"
    REQUIREMENTS = "Requirements Analysis"
    DESIGN = "Database Design"
    SELECTION = "DBMS Selection"
    APP_DESIGN = "Application Design"
    IMPLEMENTATION = "Implementation"
    TESTING = "Testing and Evaluation"
    OPERATION = "Operation"
    MAINTENANCE = "Maintenance and Evolution"


@dataclass
class PhaseDocumentation:
    """Documentation for a DBLC phase"""
    phase: DBLCPhase
    objectives: List[str]
    activities: List[str]
    deliverables: List[str]
    stakeholders: List[str]
    completed: bool = False
    completion_date: str = ""
    notes: List[str] = field(default_factory=list)


class DBLCManager:
    """
    Manages the Database Life Cycle for MediChain project.
    Provides documentation and tracking for all DBLC phases.
    """
    
    def __init__(self):
        self.phases: Dict[DBLCPhase, PhaseDocumentation] = {}
        self._initialize_phases()
    
    def _initialize_phases(self) -> None:
        """Initialize all DBLC phases with their documentation."""
        
        # Phase 1: Database Planning
        self.phases[DBLCPhase.PLANNING] = PhaseDocumentation(
            phase=DBLCPhase.PLANNING,
            objectives=[
                "Establish the mission and objectives of the database system",
                "Define the scope and boundaries",
                "Identify resource requirements",
                "Develop project plan and timeline"
            ],
            activities=[
                "Conduct feasibility study",
                "Define mission statement",
                "Identify stakeholders",
                "Estimate costs and benefits",
                "Create project charter"
            ],
            deliverables=[
                "Mission statement",
                "Feasibility report",
                "Project plan",
                "Resource allocation document"
            ],
            stakeholders=["Management", "Database Administrators", "Project Managers"],
            completed=True,
            completion_date="Project Initiation",
            notes=[
                "Mission: Create a distributed hospital record system",
                "Scope: Multi-hospital patient and doctor management",
                "Technology: Python + SQLite for DDBMS simulation"
            ]
        )
        
        # Phase 2: System Definition
        self.phases[DBLCPhase.DEFINITION] = PhaseDocumentation(
            phase=DBLCPhase.DEFINITION,
            objectives=[
                "Define system scope and boundaries",
                "Identify major user views",
                "Define system interfaces",
                "Establish performance criteria"
            ],
            activities=[
                "Interview stakeholders",
                "Document business processes",
                "Identify system boundaries",
                "Define user views (Hospital A, Hospital B, Registry)"
            ],
            deliverables=[
                "System definition document",
                "User view specifications",
                "Interface requirements",
                "Performance requirements"
            ],
            stakeholders=["End Users", "System Analysts", "Domain Experts"],
            completed=True,
            completion_date="Design Phase",
            notes=[
                "Three major user views: Hospital A, Hospital B, Central Registry",
                "System boundaries: Patient records, Doctor credentials, Appointments",
                "Performance: Support concurrent operations across distributed nodes"
            ]
        )
        
        # Phase 3: Requirements Analysis
        self.phases[DBLCPhase.REQUIREMENTS] = PhaseDocumentation(
            phase=DBLCPhase.REQUIREMENTS,
            objectives=[
                "Gather detailed user requirements",
                "Identify data requirements",
                "Define functional requirements",
                "Specify non-functional requirements"
            ],
            activities=[
                "Conduct user interviews",
                "Analyze existing systems",
                "Document data requirements",
                "Define business rules and constraints"
            ],
            deliverables=[
                "Requirements specification document",
                "Data dictionary",
                "Business rules document",
                "Use case diagrams"
            ],
            stakeholders=["End Users", "Business Analysts", "Database Designers"],
            completed=True,
            completion_date="Analysis Phase",
            notes=[
                "Data Requirements: Patients, Doctors, Credentials, Appointments",
                "Functional: CRUD operations, distributed queries, transaction management",
                "Non-functional: Security, consistency, availability"
            ]
        )
        
        # Phase 4: Database Design
        self.phases[DBLCPhase.DESIGN] = PhaseDocumentation(
            phase=DBLCPhase.DESIGN,
            objectives=[
                "Create conceptual database design (ER model)",
                "Develop logical database design (relational schema)",
                "Design physical database (storage structures)",
                "Apply normalization principles"
            ],
            activities=[
                "Create ER diagrams",
                "Map ER to relational schema",
                "Apply normalization (1NF, 2NF, 3NF, BCNF)",
                "Design fragmentation strategy",
                "Plan data distribution and allocation"
            ],
            deliverables=[
                "ER diagram",
                "Normalized relational schema",
                "Fragmentation schema",
                "Data dictionary",
                "Physical design specifications"
            ],
            stakeholders=["Database Designers", "Database Administrators"],
            completed=True,
            completion_date="Design Phase",
            notes=[
                "Fragmentation: Horizontal (patients), Vertical (doctors)",
                "Normalization: All tables in BCNF",
                "Distribution: 3 nodes (Hospital A, Hospital B, Registry)"
            ]
        )
        
        # Phase 5: DBMS Selection
        self.phases[DBLCPhase.SELECTION] = PhaseDocumentation(
            phase=DBLCPhase.SELECTION,
            objectives=[
                "Evaluate available DBMS options",
                "Select appropriate DBMS",
                "Justify selection decision"
            ],
            activities=[
                "Define selection criteria",
                "Evaluate DBMS options",
                "Conduct cost-benefit analysis",
                "Make selection decision"
            ],
            deliverables=[
                "DBMS evaluation matrix",
                "Selection justification document",
                "Procurement plan"
            ],
            stakeholders=["Technical Team", "Management", "Procurement"],
            completed=True,
            completion_date="Technology Selection",
            notes=[
                "Selected: SQLite3 for each node",
                "Rationale: Lightweight, serverless, supports ACID transactions",
                "Benefits: No external dependencies, easy deployment, Python integration"
            ]
        )
        
        # Phase 6: Application Design
        self.phases[DBLCPhase.APP_DESIGN] = PhaseDocumentation(
            phase=DBLCPhase.APP_DESIGN,
            objectives=[
                "Design user interface",
                "Design application architecture",
                "Define transaction boundaries",
                "Plan security mechanisms"
            ],
            activities=[
                "Design CLI interface",
                "Design module structure",
                "Define API specifications",
                "Plan error handling strategy"
            ],
            deliverables=[
                "Application architecture document",
                "Interface specifications",
                "Transaction design",
                "Security plan"
            ],
            stakeholders=["Application Developers", "UI/UX Designers"],
            completed=True,
            completion_date="Implementation Phase",
            notes=[
                "CLI-based interface using argparse",
                "Modular architecture: main.py, db_manager.py, config.py",
                "Transaction management with context managers"
            ]
        )
        
        # Phase 7: Implementation
        self.phases[DBLCPhase.IMPLEMENTATION] = PhaseDocumentation(
            phase=DBLCPhase.IMPLEMENTATION,
            objectives=[
                "Create database structures",
                "Develop application code",
                "Implement security measures",
                "Load initial data"
            ],
            activities=[
                "Execute DDL scripts",
                "Develop application modules",
                "Implement DDBMS logic",
                "Create test data"
            ],
            deliverables=[
                "Database instances",
                "Application code",
                "Documentation",
                "Installation scripts"
            ],
            stakeholders=["Developers", "Database Administrators"],
            completed=True,
            completion_date="Current Phase",
            notes=[
                "All core modules implemented",
                "Database schemas created",
                "DDBMS logic operational"
            ]
        )
        
        # Phase 8: Testing and Evaluation
        self.phases[DBLCPhase.TESTING] = PhaseDocumentation(
            phase=DBLCPhase.TESTING,
            objectives=[
                "Verify functionality",
                "Validate performance",
                "Test security measures",
                "Evaluate against requirements"
            ],
            activities=[
                "Unit testing",
                "Integration testing",
                "Performance testing",
                "Security testing",
                "User acceptance testing"
            ],
            deliverables=[
                "Test cases and results",
                "Performance reports",
                "Bug reports",
                "Acceptance sign-off"
            ],
            stakeholders=["QA Team", "End Users", "Developers"],
            completed=False,
            notes=["In progress: Testing distributed operations"]
        )
        
        # Phase 9: Operation
        self.phases[DBLCPhase.OPERATION] = PhaseDocumentation(
            phase=DBLCPhase.OPERATION,
            objectives=[
                "Deploy system to production",
                "Monitor system performance",
                "Provide user support",
                "Manage backups and recovery"
            ],
            activities=[
                "Production deployment",
                "User training",
                "Performance monitoring",
                "Incident management",
                "Backup scheduling"
            ],
            deliverables=[
                "Deployment report",
                "Training materials",
                "Operation manual",
                "Monitoring reports"
            ],
            stakeholders=["Operations Team", "End Users", "Support Team"],
            completed=False,
            notes=["Pending: System deployment"]
        )
        
        # Phase 10: Maintenance and Evolution
        self.phases[DBLCPhase.MAINTENANCE] = PhaseDocumentation(
            phase=DBLCPhase.MAINTENANCE,
            objectives=[
                "Address system defects",
                "Implement enhancements",
                "Optimize performance",
                "Adapt to changing requirements"
            ],
            activities=[
                "Bug fixing",
                "Performance tuning",
                "Schema evolution",
                "Feature additions",
                "Security updates"
            ],
            deliverables=[
                "Maintenance reports",
                "Change requests",
                "Update documentation",
                "Performance improvement reports"
            ],
            stakeholders=["Maintenance Team", "Users", "Management"],
            completed=False,
            notes=["Ongoing: Continuous improvement"]
        )
    
    def get_phase_status(self, phase: DBLCPhase) -> PhaseDocumentation:
        """Get status and documentation for a specific phase."""
        return self.phases[phase]
    
    def mark_phase_complete(self, phase: DBLCPhase, notes: str = "") -> None:
        """Mark a phase as completed."""
        phase_doc = self.phases[phase]
        phase_doc.completed = True
        phase_doc.completion_date = datetime.now().strftime("%Y-%m-%d")
        if notes:
            phase_doc.notes.append(notes)
    
    def get_project_progress(self) -> Dict[str, Any]:
        """Calculate overall project progress."""
        total_phases = len(self.phases)
        completed_phases = sum(1 for p in self.phases.values() if p.completed)
        progress_percentage = (completed_phases / total_phases) * 100
        
        return {
            'total_phases': total_phases,
            'completed_phases': completed_phases,
            'progress_percentage': progress_percentage,
            'current_phase': self._get_current_phase()
        }
    
    def _get_current_phase(self) -> str:
        """Determine the current active phase."""
        for phase in DBLCPhase:
            if not self.phases[phase].completed:
                return phase.value
        return "Project Complete"
    
    def print_phase_details(self, phase: DBLCPhase) -> None:
        """Print detailed information about a specific phase."""
        doc = self.phases[phase]
        
        print("\n" + "="*70)
        print(f"DBLC PHASE: {doc.phase.value}")
        print("="*70)
        print(f"Status: {'✓ Completed' if doc.completed else '⏳ In Progress'}")
        if doc.completed and doc.completion_date:
            print(f"Completed: {doc.completion_date}")
        
        print(f"\n📋 Objectives:")
        for obj in doc.objectives:
            print(f"  • {obj}")
        
        print(f"\n🔧 Activities:")
        for act in doc.activities:
            print(f"  • {act}")
        
        print(f"\n📦 Deliverables:")
        for deliv in doc.deliverables:
            print(f"  • {deliv}")
        
        print(f"\n👥 Stakeholders:")
        for stakeholder in doc.stakeholders:
            print(f"  • {stakeholder}")
        
        if doc.notes:
            print(f"\n📝 Notes:")
            for note in doc.notes:
                print(f"  • {note}")
        
        print("="*70)
    
    def print_full_lifecycle(self) -> None:
        """Print documentation for all DBLC phases."""
        print("\n" + "="*70)
        print("DATABASE LIFE CYCLE (DBLC) - COMPLETE DOCUMENTATION")
        print("MediChain Distributed Hospital Record System")
        print("="*70)
        
        progress = self.get_project_progress()
        print(f"\n📊 Project Progress: {progress['progress_percentage']:.1f}%")
        print(f"   Completed Phases: {progress['completed_phases']}/{progress['total_phases']}")
        print(f"   Current Phase: {progress['current_phase']}")
        
        for phase in DBLCPhase:
            self.print_phase_details(phase)
        
        print("\n" + "="*70)
        print("✅ DBLC Documentation Complete")
        print("="*70)
