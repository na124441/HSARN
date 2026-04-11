# ingestion/hsarn/cli/exceptions.py

class CLIError(Exception):
    """Base class for CLI-specific exceptions."""
    exit_code = 1

class ConfigError(CLIError):
    """Configuration-related error."""
    exit_code = 2

class ValidationError(CLIError):
    """Input validation error."""
    exit_code = 3

class ResourceError(CLIError):
    """Resource access error (file, network, etc.)."""
    exit_code = 4

class PipelineError(CLIError):
    """Pipeline execution error."""
    exit_code = 5
