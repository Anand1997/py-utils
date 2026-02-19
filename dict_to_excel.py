
import sys
import csv
import re

# Add src to path to import bnflib
sys.path.append('src')
try:
    from bnflib.api import BNFParser
except ImportError:
    print("Error: Could not import bnflib. Make sure you are running this from the project root and 'src' directory exists.")
    sys.exit(1)

def flatten_dict(d, parent_key='', sep='.'):
    """
    Flatten a nested dictionary.
    Keys are concatenated with 'sep'.
    """
    items = []
    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        if isinstance(v, dict):
            items.extend(flatten_dict(v, new_key, sep=sep).items())
        else:
            items.append((new_key, v))
    return dict(items)

def clean_parsed_value(val):
    """
    Clean up the parsed value from BNFParser.
    The parser might return tokens or strings with quotes.
    """
    if isinstance(val, str):
        # Remove surrounding quotes if present
        if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
            return val[1:-1]
    return val

def main():
    if len(sys.argv) < 3:
        print("Usage: python dict_to_excel.py <input_file> <output_csv>")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]

    # Define BNF Grammar for a simplified Python Dictionary
    # We use regex for strings and numbers to utilize Lark's capabilities
    # Note: bnflib converts <rule> to rule and ::= to :
    bnf_grammar = r"""
    <start> ::= <dict>
    <dict> ::= "{" <members> "}" | "{}"
    <members> ::= <pair> | <pair> "," <members>
    <pair> ::= <string> ":" <value>
    <value> ::= <string> | <number> | <dict> | <list>
    <list> ::= "[" <elements> "]" | "[]"
    <elements> ::= <value> | <value> "," <elements>
    <string> ::= /"[^"]*"/ | /'[^']*'/
    <number> ::= /-?\d+(\.\d+)?/
    """
    
    # Initialize Parser
    try:
        parser = BNFParser(bnf_grammar)
    except Exception as e:
        print(f"Error initializing parser: {e}")
        sys.exit(1)

    parsed_data = []

    try:
        with open(input_file, 'r') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                
                try:
                    # Parse the line
                    parsed_tree = parser.parse(line)
                    
                    # unique logic to convert the simplified tree back to a python dict
                    # The simplify_tree from bnflib returns a dict with "type" and "children"
                    # We need to interpret this structure.
                    
                    def interpret(node):
                        if isinstance(node, dict) and "type" in node:
                            node_type = node["type"]
                            children = node["children"]
                            
                            if node_type == "dict":
                                # dict -> "{" members "}"
                                # members is the second child (index 1) if we count tokens? 
                                # Wait, simplify_tree might filter out punctuation if they are not in the tree?
                                # Let's inspect the children.
                                # Actually, simplify_tree keeps all nodes.
                                # Based on grammar: <dict> ::= "{" <members> "}"
                                # children: matches for "{", members, "}"
                                for child in children:
                                    if isinstance(child, dict) and child.get("type") == "members":
                                        return interpret(child)
                                return {} # Empty dict
                                
                            elif node_type == "members":
                                # members ::= pair | pair "," members | ""
                                d = {}
                                for child in children:
                                    if isinstance(child, dict) and child.get("type") == "pair":
                                        d.update(interpret(child))
                                    elif isinstance(child, dict) and child.get("type") == "members":
                                        d.update(interpret(child))
                                return d

                            elif node_type == "pair":
                                # pair ::= string ":" value
                                key = None
                                value = None
                                for child in children:
                                    if isinstance(child, dict) and child.get("type") == "string":
                                        key = interpret(child)
                                    elif isinstance(child, dict) and child.get("type") == "value":
                                        value = interpret(child)
                                return {key: value}

                            elif node_type == "value":
                                # value ::= string | number | dict | list
                                return interpret(children[0])

                            elif node_type == "list":
                                # list ::= "[" elements "]"
                                for child in children:
                                    if isinstance(child, dict) and child.get("type") == "elements":
                                        return interpret(child)
                                return []

                            elif node_type == "elements":
                                # elements ::= value | value "," elements | ""
                                l = []
                                for child in children:
                                    if isinstance(child, dict) and child.get("type") == "value":
                                        l.append(interpret(child))
                                    elif isinstance(child, dict) and child.get("type") == "elements":
                                        l.extend(interpret(child))
                                return l

                            elif node_type == "string":
                                # string ::= ...
                                val = children[0]
                                return clean_parsed_value(val)
                                
                            elif node_type == "number":
                                return float(children[0]) if '.' in children[0] else int(children[0])
                                
                            elif node_type == "start":
                                return interpret(children[0])
                                
                        elif isinstance(node, str):
                            return node
                        
                        return node

                    result_dict = interpret(parsed_tree)
                    
                    if not isinstance(result_dict, dict):
                         print(f"Warning: Line {line_num} did not parse into a dictionary. Skipping.")
                         continue
                         
                    parsed_data.append(flatten_dict(result_dict))

                except Exception as e:
                    print(f"Error parsing line {line_num}: {e}")
                    # print(f"Line content: {line}")
                    continue

    except FileNotFoundError:
        print(f"Error: Input file '{input_file}' not found.")
        sys.exit(1)

    if not parsed_data:
        print("No valid data found to write.")
        sys.exit(0)

    # Collect all unique keys for CSV header
    fieldnames = set()
    for d in parsed_data:
        fieldnames.update(d.keys())
    
    fieldnames = sorted(list(fieldnames))

    # Write to CSV
    try:
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(parsed_data)
        print(f"Successfully wrote {len(parsed_data)} rows to {output_file}")
    except Exception as e:
        print(f"Error writing to CSV: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
