import re

KEYWORDS = {"if", "else", "while", "int", "float", "return", "for", "break"}
OPERATORS = {"+", "-", "*", "/", "=", "==", "!=", "<", ">", "<=", ">="}
SEPARATORS = {"(", ")", "{", "}", ";", ",", "[", "]", ":"}

symbol_table = []

def fsa_identifier(text):
    return re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_]*", text) is not None

def fsa_number(text):
    return re.fullmatch(r"[0-9]+(\.[0-9]+)?([eE][+-]?[0-9]+)?", text) is not None

def is_comment(token):
    # نعتمد هنا على أن النمط (pattern) قام بمطابقة التعليق بشكل كامل
    return token.startswith("//") or token.startswith("/*")

def add_to_symbol_table(identifier):
    for entry in symbol_table:
        if entry["name"] == identifier:
            return
    symbol_table.append({"name": identifier, "type": "unknown", "value": None})

def classify_token(token):
    if is_comment(token):
        return "Comment"
    elif token in KEYWORDS:
        return "Keyword"
    elif token in OPERATORS:
        return "Operator"
    elif token in SEPARATORS:
        return "Separator"
    elif fsa_identifier(token):
        add_to_symbol_table(token)
        return "Identifier"
    elif fsa_number(token):
        return "Number"
    elif re.fullmatch(r'"[^"\n]*"', token):
        return "String Literal"
    else:
        return "Unknown token (lexical error)"

def tokenize_input(text):
    global symbol_table
    symbol_table = []

    token_pattern = re.compile(r'''
        (\s+)                        | # Whitespace (must be handled/ignored first)
        (//[^\n]*)                   | # 1. single-line comment
        (/\*.*?\*/)                  | # 2. multi-line comment (matched using DOTALL flag)
        ("[^"\n]*")                  | # 3. String literal
        (==|!=|<=|>=|[+\-*/=<>])     | # 4. Operators
        ([a-zA-Z_][a-zA-Z0-9_]*)     | # 5. Identifiers
        ([0-9]+(\.[0-9]+)?([eE][+-]?[0-9]+)?) | # 6. Numbers
        ([;(){}\[\],.:])             | # 7. Separators
        (\S+)                        | # 8. Unknown (catch-all)
    ''', re.VERBOSE | re.DOTALL) # 👈 تم إضافة re.DOTALL هنا لحل مشكلة التعليقات متعددة الأسطر

    result = []
    for match in token_pattern.finditer(text):
        token = match.group(0)
        
        # تجاهل المسافات البيضاء
        if match.group(1): 
            continue
            
        token_type = classify_token(token)
        result.append((token, token_type))
        
    return result, symbol_table