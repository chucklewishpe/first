import re
from typing import List, Optional

# Token specification
TOKEN_SPEC = [
    ("NUMBER",   r'\d+'),
    ("ASSIGN",   r':='),
    ("SEMICOLON",r';'),
    ("LPAREN",   r'\('),
    ("RPAREN",   r'\)'),
    ("PLUS",     r'\+'),
    ("MINUS",    r'-'),
    ("TIMES",    r'\*'),
    ("DIVIDE",   r'/'),
    ("BEGIN",    r'begin'),
    ("END",      r'end'),
    ("PROGRAM",  r'program'),
    ("DOT",      r'\.'),
    ("COLON",    r':'),
    ("ID",       r'[a-zA-Z_][a-zA-Z0-9_]*'),
    ("WS",       r'[ \t\r\n]+'),
    ("UNKNOWN",  r'.') # Must be last
]

TOKEN_REGEX = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in TOKEN_SPEC)

# Token class
class Token:
    def __init__(self, type_, value, pos):
        self.type = type_
        self.value = value
        self.pos = pos
    def __repr__(self):
        return f"Token({self.type}, {self.value!r}, {self.pos})"

def tokenize(code: str) -> List[Token]:
    tokens = []
    for m in re.finditer(TOKEN_REGEX, code):
        kind = m.lastgroup
        value = m.group()
        pos = m.start()
        if kind == 'WS':
            continue
        if kind == "UNKNOWN":
            raise SyntaxError(f"Unknown token at {pos}: {value!r}")
        tokens.append(Token(kind, value, pos))
    return tokens

# AST Nodes
class ASTNode: pass

class Program(ASTNode):
    def __init__(self, name, block): self.name, self.block = name, block
    def debug(self, level=0):
        indent = '  ' * level
        print(f"{indent}Program: {self.name}")
        self.block.debug(level + 1)

class Block(ASTNode):
    def __init__(self, statements): self.statements = statements
    def debug(self, level=0):
        indent = '  ' * level
        print(f"{indent}Block:")
        for stmt in self.statements:
            stmt.debug(level + 1)

class Assign(ASTNode):
    def __init__(self, var, expr): self.var, self.expr = var, expr
    def debug(self, level=0):
        indent = '  ' * level
        print(f"{indent}Assign:")
        self.var.debug(level + 1)
        self.expr.debug(level + 1)

class BinOp(ASTNode):
    def __init__(self, left, op, right): self.left, self.op, self.right = left, op, right
    def debug(self, level=0):
        indent = '  ' * level
        print(f"{indent}BinOp: {self.op}")
        self.left.debug(level + 1)
        self.right.debug(level + 1)

class Num(ASTNode):
    def __init__(self, value): self.value = int(value)
    def debug(self, level=0):
        indent = '  ' * level
        print(f"{indent}Num: {self.value}")

class Var(ASTNode):
    def __init__(self, name): self.name = name
    def debug(self, level=0):
        indent = '  ' * level
        print(f"{indent}Var: {self.name}")

# Parser
class Parser:
    def __init__(self, tokens, trace: bool = False):
        self.tokens = tokens
        self.pos = 0
        self.trace_enabled = trace
        self._depth = 0

    def _indent(self):
        return '  ' * self._depth

    def _log(self, msg: str):
        if self.trace_enabled:
            print(f"{self._indent()}{msg}")

    def peek(self, typ) -> bool:
        return self.pos < len(self.tokens) and self.tokens[self.pos].type == typ

    def consume(self, typ) -> Token:
        if not self.peek(typ):
            expected = typ
            actual = self.tokens[self.pos].type if self.pos < len(self.tokens) else 'EOF'
            value = self.tokens[self.pos].value if self.pos < len(self.tokens) else ''
            raise SyntaxError(f"Expected {expected} but got {actual} ({value!r})")
        tok = self.tokens[self.pos]
        self.pos += 1
        self._log(f"consume {tok.type} value={tok.value!r} next={self.tokens[self.pos].type if self.pos < len(self.tokens) else 'EOF'} pos={self.pos}")
        return tok

    def parse(self) -> Program:
        self._log("enter parse")
        self._depth += 1
        self.consume('PROGRAM')
        prog_name = self.consume('ID').value
        self.consume('SEMICOLON')
        block = self.parse_block()
        self.consume('DOT')
        result = Program(prog_name, block)
        self._depth -= 1
        self._log("exit parse")
        return result

    def parse_block(self) -> Block:
        self._log("enter parse_block")
        self._depth += 1
        self.consume('BEGIN')
        stmts = self.parse_statement_list()
        self.consume('END')
        #self.consume('SEMICOLON')
        result = Block(stmts)
        self._depth -= 1
        self._log("exit parse_block")
        return result

    def parse_statement_list(self) -> List[ASTNode]:
        self._log("enter parse_statement_list")
        self._depth += 1
        stmts = [self.parse_statement()]
        while self.peek('SEMICOLON'):
            self.consume('SEMICOLON')
            if not self.peek('END'):
                stmts.append(self.parse_statement())
        self._depth -= 1
        self._log(f"exit parse_statement_list count={len(stmts)}")
        return stmts

    def parse_statement(self) -> ASTNode:
        self._log("enter parse_statement")
        self._depth += 1
        if self.peek('ID'):
            result = self.parse_assignment()
            self._depth -= 1
            self._log("exit parse_statement assignment")
            return result
        else:
            self._depth -= 1
            self._log("exit parse_statement error")
            raise SyntaxError("Only assignment statements are supported in this subset.")

    def parse_assignment(self) -> Assign:
        self._log("enter parse_assignment")
        self._depth += 1
        var = self.consume('ID').value
        self.consume('ASSIGN')
        expr = self.parse_expr()
        result = Assign(Var(var), expr)
        self._depth -= 1
        self._log("exit parse_assignment")
        return result

    # Recursive descent for expressions
    def parse_expr(self) -> ASTNode:
        self._log("enter parse_expr")
        self._depth += 1
        node = self.parse_term()
        while self.peek('PLUS') or self.peek('MINUS'):
            if self.peek('PLUS'):
                op = self.consume('PLUS').type
            else:
                op = self.consume('MINUS').type
            right = self.parse_term()
            node = BinOp(node, op, right)
        self._depth -= 1
        self._log("exit parse_expr")
        return node

    def parse_term(self) -> ASTNode:
        self._log("enter parse_term")
        self._depth += 1
        node = self.parse_factor()
        while self.peek('TIMES') or self.peek('DIVIDE'):
            if self.peek('TIMES'):
                op = self.consume('TIMES').type
            else:
                op = self.consume('DIVIDE').type
            right = self.parse_factor()
            node = BinOp(node, op, right)
        self._depth -= 1
        self._log("exit parse_term")
        return node

    def parse_factor(self) -> ASTNode:
        self._log("enter parse_factor")
        self._depth += 1
        if self.peek('NUMBER'):
            result = Num(self.consume('NUMBER').value)
            self._depth -= 1
            self._log("exit parse_factor number")
            return result
        elif self.peek('ID'):
            result = Var(self.consume('ID').value)
            self._depth -= 1
            self._log("exit parse_factor id")
            return result
        elif self.peek('LPAREN'):
            self.consume('LPAREN')
            expr = self.parse_expr()
            self.consume('RPAREN')
            self._depth -= 1
            self._log("exit parse_factor group")
            return expr
        else:
            self._depth -= 1
            self._log("exit parse_factor error")
            raise SyntaxError("Expected number, identifier, or parenthesized expression.")

if __name__ == "__main__":
    code = '''
    program Demo;
    begin
      x := 2 + 3 * (4 - 1);
      y := x - 7;
    end.
    '''
    tokens = tokenize(code)
    print(tokens)
    parser = Parser(tokens, trace=True)
    ast = parser.parse()
    print()
    ast.debug()

