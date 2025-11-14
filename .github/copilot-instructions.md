## AI Coding Agent Guidelines for `first` Repository

### Project Overview
This repo contains a minimal recursive descent parser for a tiny Pascal‑like subset. Current implementation lives in `.vscode/pascal_parser.py` and handles: program header, a single `begin ... end;` block, assignment statements, and arithmetic expressions with precedence (+,-,*,/, parentheses). Goal: evolve toward a modular parser (separate lexer, AST, parser, tests).

### Core Files (Current vs Target)
Current: `.vscode/pascal_parser.py` (tokens + AST + parser + demo in one file). Empty placeholder: `.github/copilot-instructions.md` (now this doc).
Target modular layout (when scaffolding):
```
src/tokens.py     # Token types + regex specs
src/lexer.py      # Tokenize source -> Token sequence
src/ast.py        # AST node classes (Program, Block, Assign, BinOp, Num, Var)
src/parser.py     # Parser class: entry `parse_program()` and helpers
src/errors.py     # Custom SyntaxError subclass(es)
tests/test_parser.py  # Pytest: tokenizing & parsing sample programs
```

### Parsing Architecture (Current Implementation)
Single `Parser` class maintains `tokens` list and `pos` index. Methods are top‑down:
`parse()` -> program header -> `parse_block()` -> `parse_statement_list()` -> `parse_statement()` -> assignment -> expression (`parse_expr` -> `parse_term` -> `parse_factor`). Operator precedence achieved by layered methods. Lookahead uses `peek(type)`; consumption via `consume(type)` with focused error reporting.

### Tokenization Conventions
`TOKEN_SPEC` ordered to prioritize multi‑character sequences (`:=`) before single (`:`). Whitespace (`WS`) is skipped entirely. Reserved words (`begin`, `end`, `program`) have their own token types; identifiers are matched by `ID` pattern and must not be mistaken for keywords (order ensures keyword regex comes before generic `ID` match). Unknown characters raise immediately—no recovery implemented yet.

### AST Node Patterns
Lightweight classes with simple field storage; no visitors yet. Numeric literals stored as `int` eagerly in `Num`. Binary operations store raw operator token `type` string (e.g., `PLUS`). Assign node wraps variable name in `Var` node uniformly.

### Error Handling
Parsing errors raised via `SyntaxError` with expected vs actual token type. Strategy is fail‑fast: no synchronization points. When extending grammar, keep errors terse and include position (`tok.pos`) for better diagnostics.

### Extending Grammar (Preferred Pattern)
1. Add new token patterns (place longer/more specific patterns earlier).
2. Create new AST node classes in `ast.py` (keep data containers simple).
3. Add dedicated parse method per nonterminal (e.g., `parse_if_statement`) and dispatch inside `parse_statement` via leading token(s).
4. Maintain operator precedence by introducing a new layer (e.g., `parse_relational`) rather than complicating existing ones.

### Recommended Development Workflow
1. Modify tokens -> adjust lexer test.
2. Add parse method -> add targeted unit test focusing on smallest valid snippet.
3. Round‑trip demo program from README.
4. Keep demo/quick manual test in `if __name__ == "__main__":` block of `parser.py` or a separate `examples/` script.

### Example Minimal Program
```
program Demo;
begin
	x := 2 + 3 * (4 - 1);
	y := x - 7;
end;
```
Parsed root: `Program(name='Demo', block=Block(statements=[Assign(...), Assign(...)]))`.

### Agent Implementation Tips
- Reuse existing token regex patterns when modularizing—avoid silent divergence.
- Keep `peek` and `consume` semantics identical; downstream tests rely on strict expectation strings.
- Do not introduce global state; pass token list explicitly.
- When adding features, start with tokens + AST node + isolated parse method + unit test before integrating into `parse_statement_list`.
- Preserve fail‑fast error style unless explicit recovery strategy is added and documented here.

### Testing Strategy (To Add)
Use `pytest`. Individual tests: tokenize input, assert token sequence types, then parse and snapshot key AST shapes (e.g., operator nesting). Avoid printing entire AST in tests—target critical nodes.

### Pending Enhancements (Not Yet Implemented)
- Additional statement types (`if`, `while`, compound declarations).
- Visitor pattern / evaluation.
- Position-aware error messages across all parse methods.
Document new conventions here as they land; keep this file concise.


