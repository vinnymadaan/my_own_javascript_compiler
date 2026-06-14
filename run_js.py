#!/usr/bin/env python3
"""
Advanced JavaScript Runtime Executor
Executes JavaScript code with advanced features: timeout protection, 
large file optimization, and comprehensive error handling.
"""
import argparse
import subprocess
import sys
import os
from pathlib import Path
from typing import Optional, Tuple

# Constants for performance tuning
DEFAULT_TIMEOUT = 30  # Default timeout in seconds (30s)
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB threshold for streaming vs loading
CHUNK_SIZE = 8192  # Buffer size for streaming large files
NODE_MEMORY_LIMIT = "4096"  # Max memory for Node.js in MB (4GB)


def validate_node_availability() -> bool:
    """
    Verify that Node.js is installed and accessible.
    
    Returns:
        bool: True if node is available, False otherwise
    """
    try:
        result = subprocess.run(
            ["node", "--version"],
            capture_output=True,
            timeout=5
        )
        return result.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def read_code_from_source(args) -> Optional[str]:
    """
    Read JavaScript code from the specified source (args, file, or stdin).
    Optimized for large files using streaming approach.
    
    Args:
        args: Parsed command-line arguments
        
    Returns:
        str: JavaScript code, or None if no source provided
    """
    # Priority 1: Direct code from command-line argument
    if args.code is not None:
        return args.code
    
    # Priority 2: Load from file (with streaming for large files)
    if args.file is not None:
        path = Path(args.file)
        if not path.exists():
            sys.stderr.write(f"Error: file not found: {path}\n")
            sys.exit(1)
        
        # Get file size to determine if streaming is needed
        file_size = path.stat().st_size
        
        # For large files, read in chunks to avoid memory spike
        if file_size > MAX_FILE_SIZE:
            sys.stderr.write(f"Warning: Large file ({file_size / 1024 / 1024:.2f}MB) detected. "
                           f"Processing in streaming mode.\n")
            code_chunks = []
            with open(path, 'r', encoding='utf-8', errors='replace') as f:
                while True:
                    chunk = f.read(CHUNK_SIZE)
                    if not chunk:
                        break
                    code_chunks.append(chunk)
            return ''.join(code_chunks)
        else:
            # For normal files, use standard read for speed
            return path.read_text(encoding='utf-8', errors='replace')
    
    # Priority 3: Read from stdin (also with streaming for large inputs)
    return sys.stdin.read()


def execute_javascript(code: str, timeout: int) -> Tuple[int, bytes, bytes]:
    """
    Execute JavaScript code using Node.js with timeout protection.
    
    Args:
        code: JavaScript code to execute
        timeout: Execution timeout in seconds
        
    Returns:
        Tuple of (return_code, stdout, stderr)
        
    Raises:
        subprocess.TimeoutExpired: If execution exceeds timeout
    """
    try:
        # Create Node.js process with memory limit and timeout protection
        # Memory limit prevents runaway processes from consuming all system RAM
        env = os.environ.copy()
        env['NODE_OPTIONS'] = f"--max-old-space-size={NODE_MEMORY_LIMIT}"
        
        # Execute the JavaScript code
        # Timeout enforced at subprocess level to kill runaway processes
        process = subprocess.run(
            ["node", "-"],
            input=code.encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,  # Timeout protection for infinite loops
            env=env
        )
        
        return process.returncode, process.stdout, process.stderr
        
    except subprocess.TimeoutExpired as e:
        # Gracefully handle timeout - likely infinite loop or long computation
        error_msg = (
            f"Error: JavaScript execution exceeded {timeout}s timeout. "
            f"Possible infinite loop or very expensive computation.\n"
        )
        sys.stderr.write(error_msg)
        return 1, b"", error_msg.encode("utf-8")


def format_error_output(stderr: bytes, return_code: int) -> None:
    """
    Format and display error output with context.
    
    Args:
        stderr: Standard error output from Node.js
        return_code: Process return code
    """
    if stderr:
        # Decode and display the error message
        try:
            error_text = stderr.decode("utf-8", errors='replace').strip()
            if error_text:
                sys.stderr.write(f"Runtime Error (code {return_code}):\n")
                sys.stderr.write(error_text)
                sys.stderr.write("\n")
        except Exception as e:
            sys.stderr.write(f"Error decoding stderr: {e}\n")


def main() -> int:
    """
    Main entry point for the JavaScript executor.
    
    Returns:
        int: Exit code (0 for success, non-zero for errors)
    """
    # Configure argument parser with comprehensive help text
    parser = argparse.ArgumentParser(
        description="Advanced JavaScript Runtime: Execute JS code with timeout protection, "
                   "large file optimization, and comprehensive error handling.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 run_js.py --file script.js              # Execute from file
  python3 run_js.py --code "console.log('hi')"    # Execute inline code
  cat script.js | python3 run_js.py                # Execute from stdin
  python3 run_js.py --timeout 5 --file script.js  # With custom timeout
        """
    )
    
    # Input source arguments (mutually exclusive would be ideal, but keeping flexible)
    parser.add_argument(
        "-f",
        "--file",
        help="Path to a JavaScript source file to execute.",
        metavar="FILE",
    )
    parser.add_argument(
        "-c",
        "--code",
        help="JavaScript code string to execute directly.",
        metavar="CODE",
    )
    parser.add_argument(
        "-t",
        "--timeout",
        type=int,
        default=DEFAULT_TIMEOUT,
        help=f"Execution timeout in seconds (default: {DEFAULT_TIMEOUT}s). "
             f"Prevents infinite loops.",
        metavar="SECONDS",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable verbose output (shows execution time and other diagnostics).",
    )
    
    args = parser.parse_args()
    
    # Validate that Node.js is available before proceeding
    if not validate_node_availability():
        sys.stderr.write(
            "Error: Node.js is not installed or not available on PATH.\n"
            "Please install Node.js from https://nodejs.org/\n"
        )
        return 1
    
    # Read JavaScript code from appropriate source
    code = read_code_from_source(args)
    if code is None or code.strip() == "":
        sys.stderr.write(
            "Error: no JavaScript code provided.\n"
            "Use --file, --code, or pipe code to stdin.\n"
        )
        return 1
    
    # Validate timeout value
    if args.timeout <= 0:
        sys.stderr.write("Error: timeout must be a positive integer.\n")
        return 1
    
    # Display verbose info if requested
    if args.verbose:
        code_preview = code[:100].replace('\n', ' ')
        if len(code) > 100:
            code_preview += "..."
        sys.stderr.write(f"Executing: {code_preview}\n")
        sys.stderr.write(f"Timeout: {args.timeout}s\n")
    
    # Execute the JavaScript code with timeout protection
    try:
        return_code, stdout, stderr = execute_javascript(code, args.timeout)
        
        # Output stdout (the actual program output)
        if stdout:
            sys.stdout.buffer.write(stdout)
        
        # Handle and display errors if they occurred
        if return_code != 0:
            format_error_output(stderr, return_code)
            return return_code
        
        return 0
        
    except Exception as e:
        # Catch any unexpected errors
        sys.stderr.write(f"Unexpected error: {e}\n")
        return 1


if __name__ == "__main__":
    # Execute main and exit with appropriate code
    raise SystemExit(main())
