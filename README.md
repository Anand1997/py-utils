# Dict to Excel Converter

A Python utility to convert text files containing Python dictionaries into CSV files (Excel compatible).

## Features

-   Parses text files where each line is a valid Python dictionary substring.
-   Uses a custom BNF grammar parser (`bnflib`).
-   **Flattens nested dictionaries** automatically (e.g., `{'a': {'b': 1}}` -> column `a.b`).
-   Output is a standard CSV file that can be opened in Excel, Google Sheets, etc.

## Installation

No external dependencies are required for running the script if you have the `src` folder (bnflib) present.

## Usage

1.  Prepare your input file (e.g., `data.txt`) with one dictionary per line.
2.  Run the script:

```bash
python dict_to_excel.py <input_file> <output_file>
```

### Example

**Input:**
```python
{'id': 1, 'info': {'name': 'Alice', 'role': 'Admin'}}
```

**Command:**
```bash
python dict_to_excel.py data.txt users.csv
```

**Output CSV:**
```csv
id,info.name,info.role
1,Alice,Admin
```

## Project Structure

-   `dict_to_excel.py`: Main script.
-   `src/bnflib/`: Custom parsing library.
