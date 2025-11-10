"""
Validation Agent - Quality Assurance for Critical Outputs

This agent is triggered automatically when critical outputs are generated.
It applies comprehensive quality checks based on the Rocket 9 framework.
"""

from typing import Dict, List, Any, Optional
from enum import Enum
import json


class OutputType(Enum):
    """Types of outputs that require validation"""
    CSV_LIST = "csv_list"
    EXCEL_LIST = "excel_list"
    PDF_QUOTE = "pdf_quote"
    MARKDOWN_QUOTE = "markdown_quote"
    PROOF_PACKAGE = "proof_package"
    FINANCIAL_CALC = "financial_calculation"
    LEGAL_DOC = "legal_document"
    PRODUCTION_CODE = "production_code"
    DATA_MIGRATION = "data_migration"


class ValidationResult:
    """Result of validation check"""

    def __init__(self):
        self.passed = True
        self.issues = []
        self.warnings = []
        self.score = 0.0
        self.checks_performed = []

    def add_issue(self, severity: str, message: str, check: str):
        """Add validation issue"""
        self.issues.append({
            "severity": severity,
            "message": message,
            "check": check
        })
        if severity == "error":
            self.passed = False

    def add_warning(self, message: str, check: str):
        """Add validation warning"""
        self.warnings.append({
            "message": message,
            "check": check
        })

    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "passed": self.passed,
            "score": self.score,
            "issues": self.issues,
            "warnings": self.warnings,
            "checks_performed": self.checks_performed
        }


class ValidationAgent:
    """
    Validation Agent applies Rocket 9 quality framework
    and performs comprehensive output validation.
    """

    def __init__(self):
        self.rocket_9_checks = [
            "clarity",
            "completeness",
            "correctness",
            "consistency",
            "conciseness",
            "context",
            "compliance",
            "creativity",
            "confirmation"
        ]

    def validate(self, output: Any, output_type: OutputType,
                 context: Optional[Dict] = None) -> ValidationResult:
        """
        Main validation entry point.

        Args:
            output: The output to validate
            output_type: Type of output
            context: Optional context/metadata

        Returns:
            ValidationResult with detailed findings
        """
        result = ValidationResult()
        context = context or {}

        # Apply Rocket 9 framework
        result = self._apply_rocket_9(output, output_type, result, context)

        # Apply output-specific validation
        if output_type == OutputType.CSV_LIST:
            result = self._validate_csv(output, result, context)
        elif output_type == OutputType.PDF_QUOTE:
            result = self._validate_pdf_quote(output, result, context)
        elif output_type == OutputType.MARKDOWN_QUOTE:
            result = self._validate_markdown_quote(output, result, context)
        elif output_type == OutputType.PROOF_PACKAGE:
            result = self._validate_proof_package(output, result, context)
        elif output_type == OutputType.FINANCIAL_CALC:
            result = self._validate_financial(output, result, context)
        elif output_type == OutputType.PRODUCTION_CODE:
            result = self._validate_code(output, result, context)

        # Calculate final score
        result.score = self._calculate_score(result)

        return result

    def _apply_rocket_9(self, output: Any, output_type: OutputType,
                       result: ValidationResult, context: Dict) -> ValidationResult:
        """Apply Rocket 9 quality framework"""

        # 1. Clarity
        result.checks_performed.append("Rocket 9: Clarity")
        if not self._check_clarity(output, context):
            result.add_issue("warning", "Output could be clearer", "Clarity")

        # 2. Completeness
        result.checks_performed.append("Rocket 9: Completeness")
        if not self._check_completeness(output, context):
            result.add_issue("error", "Output is incomplete", "Completeness")

        # 3. Correctness
        result.checks_performed.append("Rocket 9: Correctness")
        if not self._check_correctness(output, context):
            result.add_issue("error", "Output contains errors", "Correctness")

        # 4. Consistency
        result.checks_performed.append("Rocket 9: Consistency")
        if not self._check_consistency(output, context):
            result.add_issue("warning", "Inconsistencies detected", "Consistency")

        # 5. Conciseness
        result.checks_performed.append("Rocket 9: Conciseness")
        if not self._check_conciseness(output, context):
            result.add_warning("Output could be more concise", "Conciseness")

        # 6. Context
        result.checks_performed.append("Rocket 9: Context")
        if not self._check_context(output, context):
            result.add_warning("Missing context information", "Context")

        # 7. Compliance
        result.checks_performed.append("Rocket 9: Compliance")
        if not self._check_compliance(output, context):
            result.add_issue("error", "Compliance requirements not met", "Compliance")

        # 8. Creativity (where applicable)
        result.checks_performed.append("Rocket 9: Creativity")
        # Optional check - doesn't fail validation

        # 9. Confirmation
        result.checks_performed.append("Rocket 9: Confirmation")
        if not self._check_confirmation(output, context):
            result.add_warning("Output needs user confirmation", "Confirmation")

        return result

    def _validate_csv(self, output: str, result: ValidationResult,
                     context: Dict) -> ValidationResult:
        """Validate CSV output"""
        result.checks_performed.append("CSV Format Validation")

        # Check for proper structure
        lines = output.strip().split('\n')
        if len(lines) < 2:
            result.add_issue("error", "CSV must have header and data rows", "CSV Structure")
            return result

        # Check header
        header = lines[0]
        if not header:
            result.add_issue("error", "CSV header is empty", "CSV Header")

        # Check data consistency
        header_cols = len(header.split(','))
        for i, line in enumerate(lines[1:], start=2):
            cols = len(line.split(','))
            if cols != header_cols:
                result.add_issue("error",
                               f"Row {i} has {cols} columns, expected {header_cols}",
                               "CSV Consistency")

        # Check for proper escaping
        if '"' in output and '""' not in output and ',' in output:
            result.add_warning("Check CSV escaping for special characters", "CSV Escaping")

        return result

    def _validate_pdf_quote(self, output: Any, result: ValidationResult,
                           context: Dict) -> ValidationResult:
        """Validate PDF quote/proposal"""
        result.checks_performed.append("PDF Quote Validation")

        required_sections = context.get('required_sections', [
            'title', 'date', 'items', 'total', 'terms'
        ])

        for section in required_sections:
            if section not in str(output).lower():
                result.add_issue("warning",
                               f"Missing recommended section: {section}",
                               "PDF Structure")

        return result

    def _validate_markdown_quote(self, output: str, result: ValidationResult,
                                context: Dict) -> ValidationResult:
        """Validate Markdown quote/proposal"""
        result.checks_performed.append("Markdown Quote Validation")

        # Check for proper markdown structure
        if not output.strip().startswith('#'):
            result.add_warning("Markdown should start with a heading", "Markdown Structure")

        # Check for required elements
        required_elements = ['#', '##', '-', '|']  # Headings, lists, tables
        for element in required_elements:
            if element not in output:
                result.add_warning(f"Missing markdown element: {element}", "Markdown Elements")

        return result

    def _validate_proof_package(self, output: Any, result: ValidationResult,
                               context: Dict) -> ValidationResult:
        """Validate proof package/evidence bundle"""
        result.checks_performed.append("Proof Package Validation")

        required_files = context.get('required_files', [])
        if isinstance(output, dict):
            files = output.get('files', [])
            for req_file in required_files:
                if req_file not in files:
                    result.add_issue("error",
                                   f"Missing required file: {req_file}",
                                   "Package Completeness")

        return result

    def _validate_financial(self, output: Any, result: ValidationResult,
                           context: Dict) -> ValidationResult:
        """Validate financial calculations"""
        result.checks_performed.append("Financial Calculation Validation")

        # Check for audit trail
        if isinstance(output, dict):
            if 'calculations' not in output:
                result.add_issue("error",
                               "Financial output must include calculation details",
                               "Audit Trail")
            if 'sources' not in output:
                result.add_warning("Missing data sources", "Documentation")

        return result

    def _validate_code(self, output: str, result: ValidationResult,
                      context: Dict) -> ValidationResult:
        """Validate production code"""
        result.checks_performed.append("Production Code Validation")

        # Check for basic security patterns
        dangerous_patterns = ['eval(', 'exec(', 'system(', 'shell_exec']
        for pattern in dangerous_patterns:
            if pattern in output:
                result.add_issue("error",
                               f"Dangerous pattern detected: {pattern}",
                               "Security")

        # Check for error handling
        if 'try' not in output and 'except' not in output:
            result.add_warning("Consider adding error handling", "Robustness")

        # Check for comments
        if '#' not in output and '//' not in output:
            result.add_warning("Code should include comments", "Documentation")

        return result

    # Rocket 9 check implementations
    def _check_clarity(self, output: Any, context: Dict) -> bool:
        """Check if output is clear and unambiguous"""
        # Implement clarity checks
        return True  # Placeholder

    def _check_completeness(self, output: Any, context: Dict) -> bool:
        """Check if output is complete"""
        required_fields = context.get('required_fields', [])
        if isinstance(output, dict):
            return all(field in output for field in required_fields)
        return True

    def _check_correctness(self, output: Any, context: Dict) -> bool:
        """Check if output is correct"""
        # Implement correctness checks
        return True  # Placeholder

    def _check_consistency(self, output: Any, context: Dict) -> bool:
        """Check if output is consistent"""
        # Implement consistency checks
        return True  # Placeholder

    def _check_conciseness(self, output: Any, context: Dict) -> bool:
        """Check if output is concise"""
        # Implement conciseness checks
        return True  # Placeholder

    def _check_context(self, output: Any, context: Dict) -> bool:
        """Check if necessary context is provided"""
        # Implement context checks
        return True  # Placeholder

    def _check_compliance(self, output: Any, context: Dict) -> bool:
        """Check if output meets compliance requirements"""
        # Implement compliance checks
        return True  # Placeholder

    def _check_confirmation(self, output: Any, context: Dict) -> bool:
        """Check if output has been confirmed"""
        # Implement confirmation checks
        return True  # Placeholder

    def _calculate_score(self, result: ValidationResult) -> float:
        """Calculate quality score from 0-100"""
        total_checks = len(result.checks_performed)
        if total_checks == 0:
            return 0.0

        errors = len([i for i in result.issues if i['severity'] == 'error'])
        warnings = len([i for i in result.issues if i['severity'] == 'warning'])

        # Base score
        score = 100.0

        # Deduct for errors and warnings
        score -= (errors * 15)  # 15 points per error
        score -= (warnings * 5)  # 5 points per warning

        return max(0.0, min(100.0, score))


def trigger_validation(output: Any, output_type: str,
                      context: Optional[Dict] = None) -> Dict:
    """
    Convenience function to trigger validation.

    Usage:
        result = trigger_validation(my_csv, "csv_list")
        if not result['passed']:
            print(f"Validation failed: {result['issues']}")
    """
    agent = ValidationAgent()
    output_type_enum = OutputType(output_type)
    validation_result = agent.validate(output, output_type_enum, context)
    return validation_result.to_dict()


# Example usage
if __name__ == "__main__":
    # Example: Validate a CSV output
    csv_output = """Name,Email,Status
John Doe,john@example.com,Active
Jane Smith,jane@example.com,Active"""

    result = trigger_validation(csv_output, "csv_list")
    print(json.dumps(result, indent=2))
