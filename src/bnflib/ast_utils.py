from lark import Tree, Token
from typing import Union, List, Dict

def simplify_tree(node: Union[Tree, Token, str]) -> Union[Dict, str, List]:
    """
    Recursively converts a Lark Tree/Token structure into a simple dictionary/list representation.
    
    Format:
    - Tree -> {"type": rule_name, "children": [...]}
    - Token -> {"type": token_type, "value": string_value} make it simple string if it's a literal terminal? 
      Actually, the user asked for a "python dict system".
      Let's keep it structured.
    """
    if isinstance(node, Tree):
        return {
            "type": node.data,
            "children": [simplify_tree(child) for child in node.children]
        }
    elif isinstance(node, Token):
        # We can return just the string value if it's a simple token, 
        # or a dict if we want to preserve the token type (which is usually UPPERCASE terminal name)
        # For BNF/Lark, terminals might be anonymous strings.
        # Let's return the simplified value for now.
        return node.value
    else:
        # Fallback for strings
        return str(node)
