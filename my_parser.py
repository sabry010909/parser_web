# my_parser.py (الملف الكامل والمصحح)
from scanner_utils import tokenize_input

class ParseError(Exception):
    pass

class Parser:
    def __init__(self, tokens_with_types):
        # tokens_with_types: [(lexeme, kind), ...]
        self.tt = [tok for tok in tokens_with_types]  # keep pairs
        self.pos = 0

    # =========================================================
    # 🌟 Helper methods
    # =========================================================

    def at_end(self):
        return self.pos >= len(self.tt)

    def tok(self, k=0):
        i = self.pos + k
        return self.tt[i][0] if 0 <= i < len(self.tt) else None

    def kind(self, k=0):
        i = self.pos + k
        return self.tt[i][1] if 0 <= i < len(self.tt) else None

    def accept_lex(self, *lexemes):
        if not self.at_end() and self.tok() in lexemes:
            v = self.tok()
            self.pos += 1
            return v
        return None

    def accept_kind(self, *kinds):
        if not self.at_end() and self.kind() in kinds:
            v = self.tok()
            self.pos += 1
            return v
        return None

    def expect_lex(self, *lexemes):
        v = self.accept_lex(*lexemes)
        if v is None:
            expected_str = "' or '".join(lexemes)
            raise ParseError(f"Expected '{expected_str}', found '{self.tok()}' at position {self.pos}")
        return v

    def expect_kind(self, kind):
        v = self.accept_kind(kind)
        if v is None:
            raise ParseError(f"Expected {kind}, found '{self.tok()}' at position {self.pos}")
        return v

    def is_type_specifier(self):
        return self.tok() in ('int', 'float') 

    # =========================================================
    # 🌟 Grammar Rules (Parsing Functions)
    # =========================================================

    # program -> function_definition
    def parse_program(self):
        """ The main entry point for the entire source file. """
        root = self.parse_function_definition()
        if not self.at_end():
            raise ParseError(f"Unexpected token '{self.tok()}' after function definition at position {self.pos}")
        return root

    # function_definition -> type_specifier id '(' ')' block
    def parse_function_definition(self):
        type_name = self.expect_lex('int', 'float')
        func_name = self.expect_kind('Identifier')
        
        # Simple grammar: assumes no arguments in parentheses
        self.expect_lex('(')
        self.expect_lex(')')
        
        body = self.parse_block()
        return ('function', type_name, func_name, body)
        
    # declaration -> type_specifier id (',' id)*
    def parse_declaration(self):
        """ Handles statements like 'int x,y;' """
        type_name = self.expect_lex('int', 'float')
        
        ids = []
        ids.append(self.expect_kind('Identifier'))
        
        while self.accept_lex(','):
            ids.append(self.expect_kind('Identifier'))
            
        return ('declaration', type_name, ids)

    # return_stmt -> 'return' expr
    def parse_return_stmt(self):
        """ Handles statements like 'return 0' """
        self.expect_lex('return')
        expr = self.parse_expr()
        return ('return', expr)

    # block -> '{' stmt_list '}'
    def parse_block(self):
        self.expect_lex('{')
        inner = self.parse_stmt_list()
        self.expect_lex('}')
        return ('block', inner)

    # parse entry (calls the new program entry)
    def parse(self):
        return self.parse_program() 
    
    # stmt_list -> stmt stmt*
    # 🌟 تم تعديلها لتعتمد كلياً على parse_stmt لاستهلاك الفاصلة المنقوطة
    def parse_stmt_list(self):
        stmts = []
        while not self.at_end() and self.tok() != '}': 
            
            stmt = self.parse_stmt()
            stmts.append(stmt)
            
        return ('stmts', stmts)

    # stmt     -> declaration; | return_stmt; | if | while | block | id = expr; | comparison; | expr;
    def parse_stmt(self):
        
        # 1. Block statement (لا تتبعها فاصلة منقوطة)
        if self.tok() == '{':
            return self.parse_block()

        # 2. If statement (لا تتبعها فاصلة منقوطة)
        if self.tok() == 'if':
            self.accept_lex('if')
            self.expect_lex('(')
            cond = self.parse_comparison()
            self.expect_lex(')')
            
            # جسم الـ if/else يمكن أن يكون block أو جملة واحدة
            body = self.parse_stmt() 
            
            else_body = None
            if self.accept_lex('else'):
                else_body = self.parse_stmt()

            return ('if', cond, body, else_body)

        # 3. While statement (لا تتبعها فاصلة منقوطة)
        if self.tok() == 'while':
            self.accept_lex('while')
            self.expect_lex('(')
            cond = self.parse_comparison()
            self.expect_lex(')')
            body = self.parse_stmt()
            return ('while', cond, body)

        
        # -------------------------------------------------------------
        # 🌟 الجمل التي تتطلب فاصلة منقوطة (Semi-Colon Requiring Statements)
        # -------------------------------------------------------------
        
        stmt_node = None

        # Declaration
        if self.is_type_specifier():
            stmt_node = self.parse_declaration()

        # Return statement
        elif self.tok() == 'return':
            stmt_node = self.parse_return_stmt()
            
        # Assignment: id = expr
        elif self.kind() == 'Identifier' and self.tok(1) == '=':
            left = self.accept_kind('Identifier')
            self.expect_lex('=')
            right = self.parse_expr()
            stmt_node = ('assign', left, right)

        # Comparison or Expression (كجملة عادية)
        else:
            left_expr = self.parse_expr()
            if self.tok() in ('==', '!=', '<', '>', '<=', '>='):
                op = self.accept_lex('==', '!=', '<', '>', '<=', '>=')
                right_expr = self.parse_expr()
                stmt_node = ('comparison', op, left_expr, right_expr)
            else:
                stmt_node = left_expr
                
        # يجب أن نتوقع ';' بعد الجملة الفردية
        self.expect_lex(';')
        
        return stmt_node

    def parse_comparison(self):
        left = self.parse_expr()
        if self.tok() in ('==', '!=', '<', '>', '<=', '>='):
            op = self.accept_lex('==', '!=', '<', '>', '<=', '>=')
            right = self.parse_expr()
            return ('comparison', op, left, right)
        else:
            return left

    def parse_expr(self):
        node = self.parse_term()
        while self.tok() in ('+', '-'):
            op = self.accept_lex('+', '-')
            right = self.parse_term()
            node = ('binop', op, node, right)
        return node

    def parse_term(self):
        node = self.parse_factor()
        while self.tok() in ('*', '/'):
            op = self.accept_lex('*', '/')
            right = self.parse_factor()
            node = ('binop', op, node, right)
        return node

    def parse_factor(self):
        if self.accept_lex('('):
            node = self.parse_expr()
            self.expect_lex(')')
            return node
        if self.kind() == 'Identifier':
            idv = self.accept_kind('Identifier')
            return ('id', idv)
        if self.kind() == 'Number':
            nv = self.accept_kind('Number')
            return ('num', nv)
        raise ParseError(f"Unexpected token '{self.tok()}' at position {self.pos}")

# utility: render AST to ASCII tree
def render_tree(node):
    lines = []
    def _render(n, prefix="", is_last=True):
        if isinstance(n, tuple):
            label = str(n[0])
            connector = "└── " if is_last else "├── "
            lines.append(prefix + connector + label)
            
            if is_last:
                new_prefix = prefix + "    "
            else:
                new_prefix = prefix + "│   "

            # --- Node Types Handling ---
            
            if n[0] == 'function':
                type_name = n[1]
                func_name = n[2]
                body = n[3]
                _render(('type', type_name), new_prefix, False)
                _render(('name', func_name), new_prefix, False)
                _render(body, new_prefix, True)
            
            elif n[0] == 'declaration':
                type_name = n[1]
                ids = n[2]
                _render(('type', type_name), new_prefix, False)
                for i, idv in enumerate(ids):
                    _render(('id', idv), new_prefix, i == len(ids) - 1)
            
            elif n[0] == 'return':
                _render(n[1], new_prefix, True)
                
            elif n[0] == 'if':
                cond = n[1]
                body = n[2]
                else_body = n[3]
                
                _render(('cond',), new_prefix, False)
                _render(cond, new_prefix + "│   ", False)
                
                is_last_body = else_body is None
                _render(('then_body',), new_prefix, is_last_body)
                body_prefix = new_prefix + ("    " if is_last_body else "│   ")
                _render(body, body_prefix, True)

                if else_body is not None:
                    _render(('else_body',), new_prefix, True)
                    _render(else_body, new_prefix + "    ", True)
                    
            elif n[0] == 'stmts':
                children = n[1]
                for i, child in enumerate(children):
                    _render(child, new_prefix, i == len(children)-1)
            elif n[0] in ('assign', 'while', 'block', 'comparison'):
                if n[0] == 'assign':
                    left = n[1]
                    right = n[2]
                    _render(('id', left), new_prefix, False)
                    _render(right, new_prefix, True)
                elif n[0] == 'while':
                    cond = n[1]
                    body = n[2]
                    _render(('cond',), new_prefix, False)
                    _render(cond, new_prefix + "│   ", False) 
                    _render(('body',), new_prefix, True)
                    _render(body, new_prefix + "    ", True)
                elif n[0] == 'block':
                    _render(n[1], new_prefix, True)
                elif n[0] == 'comparison':
                    op = n[1]
                    left = n[2]
                    right = n[3]
                    _render(('op', op), new_prefix, False)
                    _render(left, new_prefix, False)
                    _render(right, new_prefix, True)
            elif n[0] == 'binop':
                op = n[1]
                left = n[2]
                right = n[3]
                _render(('op', op), new_prefix, False)
                _render(left, new_prefix, False)
                _render(right, new_prefix, True)
            elif n[0] in ('id','num','op','cond','body','type','name','then_body','else_body'):
                if len(n) > 1:
                    val = n[1]
                    _render((str(val),), new_prefix, True)
            else:
                children = list(n[1:])
                for i, child in enumerate(children):
                    _render(child, new_prefix, i == len(children)-1)
        else:
            connector = "└── "
            lines.append(prefix + connector + str(n))

    _render(node, "", True)
    if lines:
        first = lines[0]
        if first.startswith("└── ") or first.startswith("├── "):
            lines[0] = first.replace("└── ", "", 1).replace("├── ", "", 1)
    return "\n".join(lines)

# public function used by app
# public function used by app
def run_parser(source_code: str):
    tokens, symtab = tokenize_input(source_code)
    
    # filter out comments AND empty tokens
    filtered = [(t, k) for (t, k) in tokens if k != "Comment" and t != '']
    
    parser = Parser(filtered)
    try:
        ast = parser.parse()
        ascii_tree = render_tree(ast)
        # إرجاع 4 قيم
        return "ACCEPT", ascii_tree, tokens, symtab 
    except ParseError as e:
        return f"REJECT: {e}", None, tokens, symtab