
import sys
import pandas as pd

# Add src to path to import bnflib
sys.path.append('src')
try:
    from bnflib.api import BNFParser
except ImportError:
    print("Error: Could not import bnflib. Make sure you are running this from the project root and 'src' directory exists.")
    sys.exit(1)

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
        print("Usage: python dict_to_excel.py <input_file> <output_xlsx>")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]
    
    if not output_file.endswith('.xlsx'):
        output_file += '.xlsx'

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
                    def interpret(node):
                        if isinstance(node, dict) and "type" in node:
                            node_type = node["type"]
                            children = node["children"]
                            
                            if node_type == "dict":
                                for child in children:
                                    if isinstance(child, dict) and child.get("type") == "members":
                                        return interpret(child)
                                return {} # Empty dict
                                
                            elif node_type == "members":
                                d = {}
                                for child in children:
                                    if isinstance(child, dict) and child.get("type") == "pair":
                                        d.update(interpret(child))
                                    elif isinstance(child, dict) and child.get("type") == "members":
                                        d.update(interpret(child))
                                return d

                            elif node_type == "pair":
                                key = None
                                value = None
                                for child in children:
                                    if isinstance(child, dict) and child.get("type") == "string":
                                        key = interpret(child)
                                    elif isinstance(child, dict) and child.get("type") == "value":
                                        value = interpret(child)
                                return {key: value}

                            elif node_type == "value":
                                return interpret(children[0])

                            elif node_type == "list":
                                for child in children:
                                    if isinstance(child, dict) and child.get("type") == "elements":
                                        return interpret(child)
                                return []

                            elif node_type == "elements":
                                l = []
                                for child in children:
                                    if isinstance(child, dict) and child.get("type") == "value":
                                        l.append(interpret(child))
                                    elif isinstance(child, dict) and child.get("type") == "elements":
                                        l.extend(interpret(child))
                                return l

                            elif node_type == "string":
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
                         
                    # Append raw dict, pandas will handle it (nested dicts become objects/strings)
                    parsed_data.append(result_dict)

                except Exception as e:
                    print(f"Error parsing line {line_num}: {e}")
                    continue

    except FileNotFoundError:
        print(f"Error: Input file '{input_file}' not found.")
        sys.exit(1)

    if not parsed_data:
        print("No valid data found to write.")
        sys.exit(0)

    # Convert to DataFrame
    df = pd.DataFrame(parsed_data)

    # Write to Excel
    try:
        df.to_excel(output_file, index=False)
        print(f"Successfully wrote {len(parsed_data)} rows to {output_file}")
    except Exception as e:
        print(f"Error writing to Excel: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
