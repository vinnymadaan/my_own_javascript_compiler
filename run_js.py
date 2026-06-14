import argparse
import subprocess
import sys
import os
from pathlib import Path
from typing import Optional, Tuple
from ai_explainer import explain_error

# Constants for performance tuning
DEFAULT_TIMEOUT = 30  # Default timeout in seconds (30s)
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB threshold for streaming vs loading
CHUNK_SIZE = 8192  # Buffer size for streaming large files
NODE_MEMORY_LIMIT = "4096"  # Max memory for Node.js in MB (4GB)


def validate_node_availability() -> bool:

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

    if args.code is not None:
        return args.code
    

    if args.file is not None:
        path = Path(args.file)
        if not path.exists():
            sys.stderr.write(f"Error: file not found: {path}\n")
            sys.exit(1)
        
        file_size = path.stat().st_size
        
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

            return path.read_text(encoding='utf-8', errors='replace')
    

    return sys.stdin.read()


def execute_javascript(code: str, timeout: int) -> Tuple[int, bytes, bytes]:

    try:

        env = os.environ.copy()
        env['NODE_OPTIONS'] = f"--max-old-space-size={NODE_MEMORY_LIMIT}"
        
        process = subprocess.run(
            ["node", "-"],
            input=code.encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,  
            env=env
        )
        
        return process.returncode, process.stdout, process.stderr
        
    except subprocess.TimeoutExpired as e:

        error_msg = (
            f"Error: JavaScript execution exceeded {timeout}s timeout. "
            f"Possible infinite loop or very expensive computation.\n"
        )
        sys.stderr.write(error_msg)
        return 1, b"", error_msg.encode("utf-8")


def format_error_output(stderr: bytes, return_code: int) -> None:

    if stderr:

        try:
            error_text = stderr.decode("utf-8", errors='replace').strip()
            if error_text:
                sys.stderr.write(f"Runtime Error (code {return_code}):\n")
                sys.stderr.write(error_text)
                sys.stderr.write("\n")
        except Exception as e:
            sys.stderr.write(f"Error decoding stderr: {e}\n")


def main() -> int:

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
    parser.add_argument(
    "--ai-explain",
    action="store_true",
    help="Explain JavaScript runtime errors using Gemini AI."
)
    
    args = parser.parse_args()
    

    if not validate_node_availability():
        sys.stderr.write(
            "Error: Node.js is not installed or not available on PATH.\n"
            "Please install Node.js from https://nodejs.org/\n"
        )
        return 1

    code = read_code_from_source(args)
    if code is None or code.strip() == "":
        sys.stderr.write(
            "Error: no JavaScript code provided.\n"
            "Use --file, --code, or pipe code to stdin.\n"
        )
        return 1

    if args.timeout <= 0:
        sys.stderr.write("Error: timeout must be a positive integer.\n")
        return 1
    
    if args.verbose:
        code_preview = code[:100].replace('\n', ' ')
        if len(code) > 100:
            code_preview += "..."
        sys.stderr.write(f"Executing: {code_preview}\n")
        sys.stderr.write(f"Timeout: {args.timeout}s\n")
    
    try:
        return_code, stdout, stderr = execute_javascript(code, args.timeout)
        
        if stdout:
            sys.stdout.buffer.write(stdout)
        
        if return_code != 0:
            format_error_output(stderr, return_code)
            
            if args.ai_explain:
                try:
                    print("\n=== AI Error Explanation ===\n")

                    explanation = explain_error(
                        code,
                        stderr.decode(
                            "utf-8",
                            errors="replace"
                        )
                    )

                    print(explanation)

                except Exception as e:
                    print(
                        f"\nFailed to get AI explanation: {e}",
                        file=sys.stderr
                    )
            return return_code
        
        return 0
        
    except Exception as e:
        sys.stderr.write(f"Unexpected error: {e}\n")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
