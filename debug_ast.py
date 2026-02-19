import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from bnflib.api import BNFParser
from lark import Lark

def debug():
    # Case 1: Simple Expression
    bnf1 = """
    <expr> ::= <term> "+" <expr> | <term>
    <term> ::= "number"
    """
    print("--- Case 1 ---")
    parser1 = BNFParser(bnf1)
    print("Grammar:")
    print(parser1.lark_grammar)
    
    try:
        res1 = parser1.parse("number")
        print("Result:", res1)
    except Exception as e:
        print("Error:", e)
        
    # Case 2: Addition
    bnf2 = """
    <expr> ::= <term> "+" <expr> | <term>
    <term> ::= "1" | "2"
    """
    print("\n--- Case 2 ---")
    parser2 = BNFParser(bnf2)
    # Testing with NO spaces first
    try:
        res2 = parser2.parse("1+2")
        print("Result (no spaces):", res2)
    except Exception as e:
        print("Error (no spaces):", e)

    # Testing WITH spaces
    try:
        res3 = parser2.parse("1 + 2")
        print("Result (with spaces):", res3)
    except Exception as e:
        print("Error (with spaces):", e)

if __name__ == "__main__":
    debug()
