class Parser:
    def __init__(self, tokens):
        # نخلي الليست فيها التوكنات فقط (مش النوع)
        self.tokens = [t for t, _ in tokens]
        self.pos = 0
        self.tree = []

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def consume(self, expected=None):
        token = self.peek()
        if expected and token != expected:
            raise SyntaxError(f"Expected '{expected}' but got '{token}'")
        self.pos += 1
        return token

    # Grammar:
    # Assign -> Identifier = Expr
    # Expr   -> Term ((+|-) Term)*
    # Term   -> Factor ((*|/) Factor)*
    # Factor -> Identifier | Number | (Expr)

    def parse(self):
        node = self.parse_assign()
        if self.peek() is not None:
            raise SyntaxError(f"Unexpected token: {self.peek()}")
        return node

    def parse_assign(self):
        ident = self.consume()
        eq = self.consume("=")
        expr = self.parse_expr()
        return ("Assign", ident, expr)

    def parse_expr(self):
        node = self.parse_term()
        while self.peek() in ("+", "-"):
            op = self.consume()
            right = self.parse_term()
            node = ("BinOp", op, node, right)
        return node

    def parse_term(self):
        node = self.parse_factor()
        while self.peek() in ("*", "/"):
            op = self.consume()
            right = self.parse_factor()
            node = ("BinOp", op, node, right)
        return node

    def parse_factor(self):
        token = self.peek()
        if token is None:
            raise SyntaxError("Unexpected end of input")
        if token.isidentifier():
            return ("Identifier", self.consume())
        elif token.replace(".", "", 1).isdigit():
            return ("Number", self.consume())
        elif token == "(":
            self.consume("(")
            node = self.parse_expr()
            self.consume(")")
            return node
        else:
            raise SyntaxError(f"Unexpected token in factor: {token}")

def run_parser(tokens):
    try:
        parser = Parser(tokens)
        tree = parser.parse()
        return "✅ ACCEPT", tree
    except SyntaxError as e:
        return f"❌ REJECT: {e}", None
