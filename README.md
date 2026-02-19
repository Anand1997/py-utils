# Dict to Excel Converter

A Python utility to convert text files containing Python dictionaries into CSV files (Excel compatible).

## Features

-   Parses text files where each line is a valid Python dictionary substring.
-   Uses a custom BNF grammar parser (`bnflib`).
-   **Preserves nested dictionaries** (e.g., `{'a': {'b': 1}}` is kept as object/string in cell).
-   Output is an Excel file (`.xlsx`).

## Installation

Requires `pandas` and `openpyxl`.

```bash
pip install pandas openpyxl
```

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
python dict_to_excel.py data.txt users.xlsx
```

**Output Excel:**
Contains columns `id` and `info`. Column `info` will contain `{'name': 'Alice', 'role': 'Admin'}`.

## Project Structure

-   `dict_to_excel.py`: Main script.
-   `src/bnflib/`: Custom parsing library.
