from lark import Lark, Tree
from .converter import convert_bnf_to_lark_string
from .ast_utils import simplify_tree

class BNFParser:
    def __init__(self, bnf_grammar: str):
        self.lark_grammar = convert_bnf_to_lark_string(bnf_grammar)
        
        # Lark defaults start='start', but our BNF might start with anything.
        # We need to find the first rule and use it as standard start rule.
        start_rule = "start"
        for line in self.lark_grammar.splitlines():
            line = line.strip()
            # Valid rule definition is "name: ..."
            if ":" in line and not line.startswith("//") and not line.startswith("#"):
                parts = line.split(":", 1)
                potential_rule = parts[0].strip()
                # Simple check if it looks like a rule name (no quotes)
                if potential_rule.isidentifier():
                    start_rule = potential_rule
                    break

        self.parser = Lark(self.lark_grammar, start=start_rule, keep_all_tokens=True)

    def parse(self, text: str) -> dict:
        tree = self.parser.parse(text)
        return simplify_tree(tree)
