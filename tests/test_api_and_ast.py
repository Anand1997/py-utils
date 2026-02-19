import pytest
from bnflib.api import BNFParser

def test_simple_expression():
    bnf = """
    <expr> ::= <term> "+" <expr> | <term>
    <term> ::= "number"
    """
    parser = BNFParser(bnf)
    
    # Test case 1: simple term
    # input: "number"
    # parse tree: expr -> term -> "number"
    result = parser.parse("number")
    # Expected structure: 
    # {
    #   "type": "start",  <-- wait, Lark adds a start rule implicitly if we force one? 
    #                         But we didn't force one. It picks the first rule "expr".
    #   "children": [
    #     {
    #       "type": "term", 
    #       "children": ["number"]
    #     }
    #   ]
    # }
    # Wait, the rule is `expr: term "+" expr | term`.
    # So for "number", it matches the second alternative `term`.
    
    assert result["type"] == "expr"
    assert len(result["children"]) == 1
    term_node = result["children"][0]
    assert term_node["type"] == "term"
    assert term_node["children"][0] == "number"

def test_addition():
    bnf = """
    <expr> ::= <term> "+" <expr> | <term>
    <term> ::= "1" | "2"
    """
    # Note replaced "number" with specific "1", "2" to make it easier test
    
    parser = BNFParser(bnf)
    result = parser.parse("1 + 2")
    
    # Structure:
    # expr with 3 children: term("1"), "+", expr(term("2"))
    
    assert result["type"] == "expr"
    assert len(result["children"]) == 3
    assert result["children"][0]["type"] == "term"
    assert result["children"][0]["children"][0] == "1"
    assert result["children"][1] == "+"
    assert result["children"][2]["type"] == "expr"
    assert result["children"][2]["children"][0]["type"] == "term"
    assert result["children"][2]["children"][0]["children"][0] == "2"
