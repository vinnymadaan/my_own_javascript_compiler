# JavaScript Runner

A simple wrapper that executes JavaScript code using Node.js and prints the exact stdout output.

## Usage

Run JavaScript from a file:

```bash
python3 run_js.py --file example.js
```

Run inline JavaScript:

```bash
python3 run_js.py --code "console.log('hello');"
```

Run JavaScript from stdin:

```bash
cat example.js | python3 run_js.py
```

## Notes

- This script requires `node` to be installed and available on `PATH`.
- It preserves stdout output exactly as Node.js emits it.
