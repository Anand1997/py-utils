import re

def convert_bnf_to_lark_string(bnf: str) -> str:
    """
    Converts a standard BNF grammar string to a Lark-compatible grammar string.
    
    Transformations:
    1. `<rule>` -> `rule` (strips angle brackets)
    2. `::=` -> `:` (replaces assignment operator)
    3. Ensures rule names are valid Lark identifiers (lowercase, underscores).
    """
    lines = bnf.splitlines()
    lark_lines = []
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Replace assignment operator
        if "::=" in line:
            line = line.replace("::=", ":")
            
        # Replace non-terminals <rule> with rule
        # We assume identifiers inside <> are meant to be rules
        # Let's handle rule names. Lark rules are lowercase.
        # We define a replacement function to lower() the group 1 match
        
        def replacement(match):
            return match.group(1).lower()
            
        line = re.sub(r'<([a-zA-Z_][a-zA-Z0-9_]*)>', replacement, line)
        
        # Also lowercase the rule definition itself if it's appearing at the start of the line before a colon
        # E.g. "Expr:" -> "expr:"
        # However, we just stripped off the <>. The start of the line should be a rule name.
        if ":" in line:
            parts = line.split(":", 1)
            parts[0] = parts[0].strip().lower()
            line = ":".join(parts)
            
        lark_lines.append(line)
    
    # Add whitespace handling
    lark_lines.append("")
    lark_lines.append("%import common.WS")
    lark_lines.append("%ignore WS")
        
    return "\n".join(lark_lines)

