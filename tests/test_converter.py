import pytest
from bnflib.converter import convert_bnf_to_lark_string

def test_simple_conversion():
    bnf = "<expr> ::= <term> | <term> + <expr>"
    expected = "expr: term | term \"+\" expr"
    # Note: The current implementation doesn't magically quote valid operators unless they were quoted in BNF.
    # Standard BNF usually quotes terminals. "term" is a non-terminal here.
    # If the input was: <expr> ::= <term> | <term> "+" <expr>
    
    bnf_input = '<expr> ::= <term> | <term> "+" <expr>'
    # Expected output: expr: term | term "+" expr
    
    lark_output = convert_bnf_to_lark_string(bnf_input)
    expected_output = 'expr: term | term "+" expr\n\n%import common.WS\n%ignore WS'
    assert lark_output == expected_output

def test_multiple_lines():
    bnf = """
    <start> ::= <expr>
    <expr> ::= <term> "+" <expr> | <term>
    <term> ::= "number"
    """
    lark_output = convert_bnf_to_lark_string(bnf)
    expected_lines = [
        "start: expr",
        "expr: term \"+\" expr | term",
        "term: \"number\""
    ]
    # Filter out empty lines from output for comparison
    output_lines = [line for line in lark_output.splitlines() if line.strip()]
    expected_lines.extend(["%import common.WS", "%ignore WS"])
    assert output_lines == expected_lines

def test_mixed_case():
    bnf = "<Expr> ::= <Term>"
    lark_output = convert_bnf_to_lark_string(bnf)
    assert lark_output == "expr: term\n\n%import common.WS\n%ignore WS"
