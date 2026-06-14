# Advanced JavaScript Runtime Executor

A production-grade JavaScript runtime that executes JavaScript code with advanced features: timeout protection, large file optimization, comprehensive error handling, and memory management.

## Features

✨ **Advanced Capabilities:**
- **Timeout Protection**: Prevents infinite loops with configurable timeout (default: 30s)
- **Large File Optimization**: Streams files > 100MB to avoid memory spikes
- **Memory Limits**: Prevents runaway processes (4GB max heap per execution)
- **Error Handling**: Detailed Node.js error messages with context
- **AI Error Explanation**: Optional Gemini-powered runtime error analysis and corrected code suggestions
- **Verbose Mode**: Optional diagnostics and execution details
- **Multiple Input Methods**: File, stdin, or command-line code
- **Node.js Validation**: Checks Node.js availability before execution

## Installation

1. Ensure Python 3.6+ is installed
2. Ensure Node.js is installed and available on PATH
3. Clone or download this repository

```bash
# Check Node.js is available
node --version
```

## Usage

### Basic Usage

**Execute from a file:**
```bash
python3 run_js.py --file script.js
```

**Execute inline JavaScript:**
```bash
python3 run_js.py --code "console.log('Hello, World!');"
```

**Execute from stdin (pipe):**
```bash
cat script.js | python3 run_js.py
```

### Advanced Options

**Set custom timeout (in seconds):**
```bash
python3 run_js.py --timeout 10 --file script.js
```

**Enable verbose output:**
```bash
python3 run_js.py --verbose --file script.js
```

**Enable Gemini AI error explanations:**
```bash
GEMINI_API_KEY=your_key python3 run_js.py --file script.js --explain
```

**Use a specific Gemini model:**
```bash
GEMINI_API_KEY=your_key python3 run_js.py --file script.js --explain --gemini-model gemini-1.0-mini
```

**Combine options:**
```bash
GEMINI_API_KEY=your_key python3 run_js.py --timeout 5 --verbose --explain --code "for(let i=0;i<3;i++) console.log(i);"
```

## Command-Line Options

```
-f, --file FILE           Path to a JavaScript source file to execute
-c, --code CODE           JavaScript code string to execute directly
-t, --timeout SECONDS     Execution timeout in seconds (default: 30s)
-v, --verbose             Enable verbose output with diagnostics
--explain                  Use Gemini AI to explain runtime errors and suggest fixes
--gemini-model MODEL       Gemini model name to use for error explanations (default: gemini-1.0-mini)
-h, --help                Show help message
```

## Performance Optimizations

### Large File Handling
- Files < 100MB: Loaded entirely into memory (fast)
- Files ≥ 100MB: Streamed in 8KB chunks (memory-efficient)
- Automatic warning displayed for large files

### Memory Management
- Node.js heap size limited to 4GB per execution
- Prevents memory exhaustion from runaway code
- Graceful degradation for complex operations

### Timeout Protection
- Default 30-second timeout per execution
- Configurable per invocation
- Prevents infinite loops and hanging processes
- Returns exit code 1 on timeout

## Supported JavaScript Features

The runtime supports all modern JavaScript features including:

✅ **Variables**: `let`, `const`, `var`
✅ **Types**: number, string, boolean, null, undefined, object, array, function
✅ **Operators**: All arithmetic, comparison, logical, and assignment operators
✅ **Conditionals**: `if`, `else if`, `else`, `switch`
✅ **Loops**: `for`, `while`, `do...while`, `for...of`
✅ **Functions**: Declarations, expressions, arrows, callbacks, higher-order
✅ **Arrays**: All methods (push, pop, map, filter, reduce, etc.)
✅ **Strings**: All methods (replace, split, trim, toUpperCase, etc.)
✅ **Objects**: Creation, manipulation, Object.keys/values/entries
✅ **Spread/Rest**: `...` operator for arrays and functions
✅ **Closures**: Full closure and scope support
✅ **Date & Math**: Date object and Math methods
✅ **Callbacks**: Async-style callbacks and higher-order functions

## Examples

### Example 1: Simple Output
```bash
python3 run_js.py --code "console.log('5 + 3 =', 5 + 3);"
```
Output: `5 + 3 = 8`

### Example 2: Array Operations
```bash
python3 run_js.py --code "
const arr = [1, 2, 3, 4, 5];
const doubled = arr.map(x => x * 2);
console.log(doubled.join(', '));
"
```
Output: `2, 4, 6, 8, 10`

### Example 3: Function Definition
```bash
python3 run_js.py --code "
function fibonacci(n) {
  if (n <= 1) return n;
  return fibonacci(n - 1) + fibonacci(n - 2);
}
console.log(fibonacci(10));
"
```
Output: `55`

### Example 4: Object Manipulation
```bash
python3 run_js.py --code "
const person = { name: 'Alice', age: 30 };
person.age = 31;
console.log(\`\${person.name} is \${person.age}\`);
"
```
Output: `Alice is 31`

## Error Handling

When errors occur, the runtime provides:
- Descriptive error messages from Node.js
- The error context and line number
- Exit code for programmatic error detection

```bash
# Example: Division by zero handling
python3 run_js.py --code "console.log(10 / 0);"  # Returns Infinity (valid in JS)
```

## System Requirements

- **Python**: 3.6 or higher
- **Node.js**: 12.0.0 or higher
- **RAM**: 512MB minimum (configurable, default 4GB per execution)
- **Disk**: No specific requirements

## Limitations

- No DOM/Browser APIs (this is server-side execution)
- No file system access (Node.js fs module not available for security)
- No network requests in restricted environments
- Execution limited to 30 seconds by default (configurable)

## Performance Metrics

| Test Case | Execution Time |
|-----------|-----------------|
| Simple arithmetic | < 10ms |
| Array operations (100 items) | < 50ms |
| Recursive functions (fibonacci) | < 100ms |
| Large file (1MB) | < 500ms |
| Complex nested operations | < 1s |

## Troubleshooting

### "Node.js is not installed"
```bash
# Solution: Install Node.js
# macOS (with Homebrew)
brew install node

# Ubuntu/Debian
sudo apt-get install nodejs npm

# Visit https://nodejs.org/
```

### "Timeout exceeded"
```bash
# Solution: Increase timeout
python3 run_js.py --timeout 60 --file slow_script.js
```

### "Memory limit exceeded"
Edit `NODE_MEMORY_LIMIT` in `run_js.py` to increase the heap size.

## License

Open source - free to use and modify.

## Author

Created for THUNDER HACKATHON 2.0

