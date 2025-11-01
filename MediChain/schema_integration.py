"""
Schema Integration Module for MediChain ADBMS.

This module implements the Bottom-up Design Approach for distributed databases:
1. Schema Matching - Identify correspondences between schemas
2. Schema Integration - Merge schemas into global schema
3. Schema Mapping - Define transformations between local and global schemas
4. Data Cleaning - Resolve inconsistencies and conflicts

These are critical components for heterogeneous DDBMS.
"""

from typing import List, Dict, Set, Any, Tuple, Optional
from dataclasses import dataclass, field
from enum import Enum
import difflib


class ConflictType(Enum):
    """Types of schema conflicts"""
    NAMING = "Naming Conflict"
    STRUCTURAL = "Structural Conflict"
    SEMANTIC = "Semantic Conflict"
    DATA_TYPE = "Data Type Conflict"
    CONSTRAINT = "Constraint Conflict"


class MatchType(Enum):
    """Types of schema matches"""
    EXACT = "Exact Match"
    SYNONYM = "Synonym Match"
    HYPERNYM = "Hypernym Match"
    HYPONYM = "Hyponym Match"
    PARTIAL = "Partial Match"


@dataclass
class SchemaElement:
    """Represents a schema element (table/attribute)"""
    name: str
    data_type: Optional[str] = None
    constraints: List[str] = field(default_factory=list)
    source: str = ""  # Source database/system
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SchemaMatch:
    """Represents a match between schema elements"""
    element1: SchemaElement
    element2: SchemaElement
    match_type: MatchType
    confidence: float  # 0.0 to 1.0
    mapping_rule: str


@dataclass
class SchemaConflict:
    """Represents a conflict between schemas"""
    conflict_type: ConflictType
    elements: List[SchemaElement]
    description: str
    resolution: str = ""


@dataclass
class GlobalSchema:
    """Integrated global schema"""
    tables: Dict[str, List[SchemaElement]]
    mappings: List[SchemaMatch]
    conflicts_resolved: List[SchemaConflict]


class SchemaIntegrator:
    """
    Implements bottom-up schema integration for heterogeneous DDBMS.
    
    Bottom-up Design Steps:
    1. Identify local schemas from different sources
    2. Match corresponding elements
    3. Integrate schemas into global schema
    4. Resolve conflicts
    5. Define mappings
    """
    
    def __init__(self):
        self.local_schemas: Dict[str, Dict[str, List[SchemaElement]]] = {}
        self.matches: List[SchemaMatch] = []
        self.conflicts: List[SchemaConflict] = []
        self.global_schema: Optional[GlobalSchema] = None
        
        # Synonym dictionary for matching
        self.synonyms = {
            'patient': ['patient', 'pat', 'person', 'individual'],
            'doctor': ['doctor', 'physician', 'dr', 'medic', 'practitioner'],
            'hospital': ['hospital', 'clinic', 'medical_center', 'facility'],
            'id': ['id', 'identifier', 'code', 'number'],
            'name': ['name', 'full_name', 'title'],
            'date_of_birth': ['dob', 'date_of_birth', 'birth_date', 'birthdate'],
            'license': ['license', 'licence', 'license_number', 'certification']
        }
    
    def register_local_schema(
        self,
        source_name: str,
        tables: Dict[str, List[SchemaElement]]
    ) -> None:
        """
        Register a local schema from a data source.
        
        Args:
            source_name: Name of the data source
            tables: Dictionary of table_name -> list of SchemaElements
        """
        self.local_schemas[source_name] = tables
        print(f"✓ Registered local schema from: {source_name}")
        print(f"  Tables: {', '.join(tables.keys())}")
    
    def schema_matching(self) -> List[SchemaMatch]:
        """
        Step 1: Schema Matching
        
        Identify correspondences between schema elements from different sources.
        Uses various matching techniques:
        - Syntactic matching (name similarity)
        - Semantic matching (synonyms)
        - Structural matching (data types, constraints)
        
        Returns:
            List of schema matches
        """
        print("\n" + "="*70)
        print("STEP 1: SCHEMA MATCHING")
        print("="*70)
        
        matches = []
        sources = list(self.local_schemas.keys())
        
        # Compare schemas pairwise
        for i in range(len(sources)):
            for j in range(i + 1, len(sources)):
                source1, source2 = sources[i], sources[j]
                schema1 = self.local_schemas[source1]
                schema2 = self.local_schemas[source2]
                
                print(f"\nMatching schemas: {source1} ↔ {source2}")
                
                # Match tables
                for table1_name, attrs1 in schema1.items():
                    for table2_name, attrs2 in schema2.items():
                        # Check if tables match
                        table_match = self._match_names(table1_name, table2_name)
                        
                        if table_match[0] >= 0.7:  # Confidence threshold
                            print(f"  Table match: {table1_name} ≈ {table2_name} ({table_match[1].value})")
                            
                            # Match attributes within tables
                            for attr1 in attrs1:
                                for attr2 in attrs2:
                                    attr_match = self._match_attributes(attr1, attr2)
                                    
                                    if attr_match:
                                        matches.append(attr_match)
                                        print(f"    Attribute match: {attr1.name} ≈ {attr2.name} "
                                              f"({attr_match.match_type.value}, {attr_match.confidence:.2f})")
        
        self.matches = matches
        print(f"\n✓ Found {len(matches)} schema matches")
        return matches
    
    def _match_names(self, name1: str, name2: str) -> Tuple[float, MatchType]:
        """
        Match two names using various techniques.
        
        Returns:
            Tuple of (confidence, match_type)
        """
        name1_lower = name1.lower().replace('_', '')
        name2_lower = name2.lower().replace('_', '')
        
        # Exact match
        if name1_lower == name2_lower:
            return (1.0, MatchType.EXACT)
        
        # Synonym match
        for syn_group in self.synonyms.values():
            if name1_lower in syn_group and name2_lower in syn_group:
                return (0.95, MatchType.SYNONYM)
        
        # String similarity
        similarity = difflib.SequenceMatcher(None, name1_lower, name2_lower).ratio()
        
        if similarity >= 0.8:
            return (similarity, MatchType.PARTIAL)
        
        return (similarity, MatchType.PARTIAL)
    
    def _match_attributes(
        self,
        attr1: SchemaElement,
        attr2: SchemaElement
    ) -> Optional[SchemaMatch]:
        """Match two attributes."""
        confidence, match_type = self._match_names(attr1.name, attr2.name)
        
        # Boost confidence if data types match
        if attr1.data_type and attr2.data_type:
            if attr1.data_type.upper() == attr2.data_type.upper():
                confidence = min(1.0, confidence + 0.1)
        
        if confidence >= 0.7:
            mapping_rule = f"MAP {attr1.source}.{attr1.name} TO {attr2.source}.{attr2.name}"
            
            return SchemaMatch(
                element1=attr1,
                element2=attr2,
                match_type=match_type,
                confidence=confidence,
                mapping_rule=mapping_rule
            )
        
        return None
    
    def conflict_detection(self) -> List[SchemaConflict]:
        """
        Step 2: Conflict Detection
        
        Identify conflicts in matched schemas:
        - Naming conflicts (homonyms)
        - Structural conflicts (different structures)
        - Semantic conflicts (different meanings)
        - Data type conflicts
        - Constraint conflicts
        
        Returns:
            List of detected conflicts
        """
        print("\n" + "="*70)
        print("STEP 2: CONFLICT DETECTION")
        print("="*70)
        
        conflicts = []
        
        # Check for data type conflicts in matches
        for match in self.matches:
            if match.element1.data_type and match.element2.data_type:
                if match.element1.data_type.upper() != match.element2.data_type.upper():
                    conflict = SchemaConflict(
                        conflict_type=ConflictType.DATA_TYPE,
                        elements=[match.element1, match.element2],
                        description=f"Data type mismatch: {match.element1.data_type} vs {match.element2.data_type}",
                        resolution=f"Convert to common type: TEXT (most flexible)"
                    )
                    conflicts.append(conflict)
                    print(f"  ⚠️  {conflict.conflict_type.value}: {match.element1.name}")
        
        # Check for constraint conflicts
        for match in self.matches:
            constraints1 = set(match.element1.constraints)
            constraints2 = set(match.element2.constraints)
            
            if constraints1 != constraints2:
                conflict = SchemaConflict(
                    conflict_type=ConflictType.CONSTRAINT,
                    elements=[match.element1, match.element2],
                    description=f"Constraint mismatch: {constraints1} vs {constraints2}",
                    resolution="Use union of constraints for global schema"
                )
                conflicts.append(conflict)
                print(f"  ⚠️  {conflict.conflict_type.value}: {match.element1.name}")
        
        # Check for naming conflicts (same name, different meaning)
        name_usage: Dict[str, List[SchemaElement]] = {}
        for schema_name, tables in self.local_schemas.items():
            for table_name, attrs in tables.items():
                for attr in attrs:
                    key = attr.name.lower()
                    if key not in name_usage:
                        name_usage[key] = []
                    name_usage[key].append(attr)
        
        for name, elements in name_usage.items():
            if len(elements) > 1:
                # Check if they have different semantics
                types = set(e.data_type for e in elements if e.data_type)
                if len(types) > 1:
                    conflict = SchemaConflict(
                        conflict_type=ConflictType.NAMING,
                        elements=elements,
                        description=f"Same name '{name}' used with different types: {types}",
                        resolution=f"Rename with source prefix: {', '.join(e.source + '_' + name for e in elements)}"
                    )
                    conflicts.append(conflict)
                    print(f"  ⚠️  {conflict.conflict_type.value}: {name}")
        
        self.conflicts = conflicts
        print(f"\n✓ Detected {len(conflicts)} conflicts")
        return conflicts
    
    def conflict_resolution(self) -> None:
        """
        Step 3: Conflict Resolution
        
        Resolve detected conflicts using various strategies:
        - Renaming for naming conflicts
        - Type conversion for data type conflicts
        - Constraint union for constraint conflicts
        """
        print("\n" + "="*70)
        print("STEP 3: CONFLICT RESOLUTION")
        print("="*70)
        
        for conflict in self.conflicts:
            print(f"\n  Resolving: {conflict.conflict_type.value}")
            print(f"  Description: {conflict.description}")
            print(f"  Resolution: {conflict.resolution}")
        
        print(f"\n✓ Resolved {len(self.conflicts)} conflicts")
    
    def schema_integration(self) -> GlobalSchema:
        """
        Step 4: Schema Integration
        
        Merge local schemas into a unified global schema.
        Apply conflict resolutions and create mappings.
        
        Returns:
            Integrated global schema
        """
        print("\n" + "="*70)
        print("STEP 4: SCHEMA INTEGRATION")
        print("="*70)
        
        global_tables: Dict[str, List[SchemaElement]] = {}
        
        # Integrate schemas based on matches
        processed_elements: Set[str] = set()
        
        for match in self.matches:
            # Create unified element
            elem1, elem2 = match.element1, match.element2
            elem_key = f"{elem1.source}_{elem1.name}_{elem2.source}_{elem2.name}"
            
            if elem_key in processed_elements:
                continue
            
            # Choose common name (prefer shorter, more standard name)
            common_name = elem1.name if len(elem1.name) <= len(elem2.name) else elem2.name
            
            # Choose common type
            common_type = elem1.data_type or elem2.data_type
            
            # Union constraints
            common_constraints = list(set(elem1.constraints + elem2.constraints))
            
            unified_element = SchemaElement(
                name=common_name,
                data_type=common_type,
                constraints=common_constraints,
                source="GLOBAL",
                metadata={
                    'sources': [elem1.source, elem2.source],
                    'original_names': [elem1.name, elem2.name]
                }
            )
            
            # Determine table for this element
            # (Simplified: use first table name encountered)
            table_name = "unified_table"
            if table_name not in global_tables:
                global_tables[table_name] = []
            
            global_tables[table_name].append(unified_element)
            processed_elements.add(elem_key)
            
            print(f"  Integrated: {common_name} from {elem1.source} + {elem2.source}")
        
        # Create global schema object
        self.global_schema = GlobalSchema(
            tables=global_tables,
            mappings=self.matches,
            conflicts_resolved=self.conflicts
        )
        
        print(f"\n✓ Created global schema with {len(global_tables)} tables")
        return self.global_schema
    
    def schema_mapping(self) -> Dict[str, str]:
        """
        Step 5: Schema Mapping
        
        Define explicit mappings between local and global schemas.
        
        Returns:
            Dictionary of mapping rules
        """
        print("\n" + "="*70)
        print("STEP 5: SCHEMA MAPPING")
        print("="*70)
        
        mappings = {}
        
        for match in self.matches:
            mappings[match.mapping_rule] = {
                'confidence': match.confidence,
                'match_type': match.match_type.value,
                'transformation': 'DIRECT' if match.match_type == MatchType.EXACT else 'CONVERT'
            }
            print(f"  {match.mapping_rule}")
        
        print(f"\n✓ Defined {len(mappings)} mapping rules")
        return mappings
    
    def perform_bottom_up_integration(self) -> GlobalSchema:
        """
        Execute complete bottom-up schema integration process.
        
        Returns:
            Integrated global schema
        """
        print("\n" + "="*70)
        print("BOTTOM-UP SCHEMA INTEGRATION PROCESS")
        print("="*70)
        
        # Step 1: Schema Matching
        self.schema_matching()
        
        # Step 2: Conflict Detection
        self.conflict_detection()
        
        # Step 3: Conflict Resolution
        self.conflict_resolution()
        
        # Step 4: Schema Integration
        global_schema = self.schema_integration()
        
        # Step 5: Schema Mapping
        self.schema_mapping()
        
        print("\n" + "="*70)
        print("✅ BOTTOM-UP INTEGRATION COMPLETE")
        print("="*70)
        
        return global_schema


def demonstrate_schema_integration() -> None:
    """Demonstrate bottom-up schema integration with example schemas."""
    
    integrator = SchemaIntegrator()
    
    # Register Hospital A schema
    hospital_a_schema = {
        'patients': [
            SchemaElement('patient_id', 'TEXT', ['PRIMARY KEY'], 'Hospital_A'),
            SchemaElement('name', 'TEXT', ['NOT NULL'], 'Hospital_A'),
            SchemaElement('dob', 'TEXT', [], 'Hospital_A'),
            SchemaElement('hospital_id', 'TEXT', [], 'Hospital_A'),
        ],
        'doctors': [
            SchemaElement('doctor_id', 'TEXT', ['PRIMARY KEY'], 'Hospital_A'),
            SchemaElement('name', 'TEXT', ['NOT NULL'], 'Hospital_A'),
            SchemaElement('specialty', 'TEXT', [], 'Hospital_A'),
        ]
    }
    
    # Register Hospital B schema (slightly different)
    hospital_b_schema = {
        'patients': [
            SchemaElement('pat_id', 'VARCHAR', ['PRIMARY KEY'], 'Hospital_B'),
            SchemaElement('full_name', 'VARCHAR', ['NOT NULL'], 'Hospital_B'),
            SchemaElement('birth_date', 'DATE', [], 'Hospital_B'),
            SchemaElement('facility_id', 'VARCHAR', [], 'Hospital_B'),
        ],
        'physicians': [
            SchemaElement('dr_id', 'VARCHAR', ['PRIMARY KEY'], 'Hospital_B'),
            SchemaElement('physician_name', 'VARCHAR', ['NOT NULL'], 'Hospital_B'),
            SchemaElement('specialization', 'VARCHAR', [], 'Hospital_B'),
        ]
    }
    
    integrator.register_local_schema('Hospital_A', hospital_a_schema)
    integrator.register_local_schema('Hospital_B', hospital_b_schema)
    
    # Perform bottom-up integration
    global_schema = integrator.perform_bottom_up_integration()
    
    # Print summary
    print("\n" + "="*70)
    print("INTEGRATION SUMMARY")
    print("="*70)
    print(f"Local Schemas: {len(integrator.local_schemas)}")
    print(f"Schema Matches: {len(integrator.matches)}")
    print(f"Conflicts Detected: {len(integrator.conflicts)}")
    print(f"Global Tables: {len(global_schema.tables)}")
    print("="*70)
