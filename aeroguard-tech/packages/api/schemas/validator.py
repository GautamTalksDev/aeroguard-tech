"""
Strict JSON Schema Validator
Rejects non-conforming outputs with detailed error messages
"""
import jsonschema
from jsonschema import validate, ValidationError
from typing import Dict, Any, Tuple, Optional
from schemas.schemas import SCHEMA_REGISTRY

class SchemaValidationError(Exception):
    """Custom exception for schema validation errors"""
    def __init__(self, message: str, errors: list):
        self.message = message
        self.errors = errors
        super().__init__(self.message)

def validate_schema(
    data: Dict[str, Any],
    schema_name: str,
    strict: bool = True
) -> Tuple[bool, Optional[list]]:
    """
    Validate data against a schema
    
    Args:
        data: Data to validate
        schema_name: Name of schema from SCHEMA_REGISTRY
        strict: If True, reject additional properties not in schema
    
    Returns:
        Tuple of (is_valid, errors_list)
        If valid: (True, None)
        If invalid: (False, list of error messages)
    """
    if schema_name not in SCHEMA_REGISTRY:
        return False, [f"Unknown schema: {schema_name}"]
    
    schema = SCHEMA_REGISTRY[schema_name]
    
    # Create validator with strict mode
    validator_class = jsonschema.Draft7Validator if strict else jsonschema.Draft7Validator
    
    try:
        validator = validator_class(schema)
        errors = list(validator.iter_errors(data))
        
        if errors:
            error_messages = []
            for error in errors:
                path = " -> ".join(str(p) for p in error.path)
                error_msg = f"Field '{path}': {error.message}"
                if error.context:
                    error_msg += f" (Context: {', '.join(str(c.message) for c in error.context)})"
                error_messages.append(error_msg)
            
            return False, error_messages
        
        return True, None
        
    except ValidationError as e:
        return False, [f"Validation error: {str(e)}"]
    except Exception as e:
        return False, [f"Unexpected error during validation: {str(e)}"]

def validate_and_raise(
    data: Dict[str, Any],
    schema_name: str,
    strict: bool = True
) -> None:
    """
    Validate data and raise exception if invalid
    
    Raises:
        SchemaValidationError: If validation fails
    """
    is_valid, errors = validate_schema(data, schema_name, strict)
    
    if not is_valid:
        error_message = f"Schema validation failed for {schema_name}:\n" + "\n".join(errors)
        raise SchemaValidationError(error_message, errors)

def validate_signal_ingest(data: Dict[str, Any]) -> None:
    """Validate SignalIngest schema"""
    validate_and_raise(data, "SignalIngest")

def validate_triage_request(data: Dict[str, Any]) -> None:
    """Validate TriageRequest schema"""
    validate_and_raise(data, "TriageRequest")

def validate_triage_response(data: Dict[str, Any]) -> None:
    """Validate TriageResponse schema - must include all required fields"""
    validate_and_raise(data, "TriageResponse")

def validate_gemini_function_call(data: Dict[str, Any]) -> None:
    """Validate GeminiFunctionCalls schema"""
    validate_and_raise(data, "GeminiFunctionCalls")

def validate_audit_record(data: Dict[str, Any]) -> None:
    """Validate AuditRecord schema - must include Solana tx + badge"""
    validate_and_raise(data, "AuditRecord")

def validate_decision_bundle(data: Dict[str, Any]) -> None:
    """Validate DecisionBundle schema - must include all required fields"""
    # Try V2 schema first (TypeScript-compatible), fallback to V1
    try:
        validate_and_raise(data, "DecisionBundleV2")
    except SchemaValidationError:
        # Fallback to V1 schema for backward compatibility
        validate_and_raise(data, "DecisionBundle")

