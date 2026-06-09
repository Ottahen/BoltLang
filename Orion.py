import re
import sys
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum, auto


# ============================================================================
# TOKEN DEFINITIONS
# ============================================================================

class TokenType(Enum):
    """All token types supported by BoltLang"""
    # Literals
    STRING = auto()
    NUMBER = auto()
    BOOLEAN = auto()
    
    # Identifiers & Keywords
    IDENTIFIER = auto()
    PAGE = auto()
    STYLE = auto()
    SCRIPT = auto()
    ROUTE = auto()
    FUNCTION = auto()
    VAR = auto()
    CONST = auto()
    IF = auto()
    ELSE = auto()
    WHILE = auto()
    FOR = auto()
    RETURN = auto()
    PRINT = auto()
    
    # Operators
    ASSIGN = auto()
    PLUS = auto()
    MINUS = auto()
    MULTIPLY = auto()
    DIVIDE = auto()
    EQUALS = auto()
    NOT_EQUALS = auto()
    LESS_THAN = auto()
    GREATER_THAN = auto()
    
    # Delimiters
    LBRACE = auto()
    RBRACE = auto()
    LPAREN = auto()
    RPAREN = auto()
    LBRACKET = auto()
    RBRACKET = auto()
    SEMICOLON = auto()
    COLON = auto()
    COMMA = auto()
    DOT = auto()
    ARROW = auto()
    
    # Special
    NEWLINE = auto()
    EOF = auto()
    UNKNOWN = auto()
    @dataclass
class Token:
    """Represents a single token in the source code"""
    type: TokenType
    value: Any
    line: int
    column: int


# ============================================================================
# LEXER (TOKENIZER)
# ============================================================================

class Lexer:
    """
    Lexical analyzer for BoltLang
    Converts source code text into a stream of tokens
    """
    
    def __init__(self, source: str):
        self.source = source
        self.position = 0
        self.line = 1
        self.column = 1
        self.tokens: List[Token] = []
        
        # Keyword mapping
        self.keywords = {
            'page': TokenType.PAGE,
            'style': TokenType.STYLE,
            'script': TokenType.SCRIPT,
            'route': TokenType.ROUTE,
            'function': TokenType.FUNCTION,
            'var': TokenType.VAR,
            'const': TokenType.CONST,
            'if': TokenType.IF,
            'else': TokenType.ELSE,
            'while': TokenType.WHILE,
            'for': TokenType.FOR,
            'return': TokenType.RETURN,
            'print': TokenType.PRINT,
            'true': TokenType.BOOLEAN,
            'false': TokenType.BOOLEAN,
        }
    
    def current_char(self) -> Optional[str]:
        """Get current character without advancing"""
        if self.position >= len(self.source):
            return None
        return self.source[self.position]
    
    def peek_char(self, offset: int = 1) -> Optional[str]:
        """Peek ahead at future characters"""
        pos = self.position + offset
        if pos >= len(self.source):
            return None
        return self.source[pos]
    
    def advance(self) -> Optional[str]:
        """Move to next character and return current"""
        char = self.current_char()
        if char == '\n':
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        self.position += 1
        return char
    
    def skip_whitespace(self):
        """Skip spaces and tabs (not newlines)"""
        while self.current_char() in ' \t\r':
            self.advance()
    
    def skip_comment(self):
        """Skip single-line comments starting with //"""
        if self.current_char() == '/' and self.peek_char() == '/':
            while self.current_char() and self.current_char() != '\n':
                self.advance()
    
    def read_string(self) -> str:
        """Read string literal enclosed in quotes"""
        quote_char = self.advance()  # Skip opening quote
        result = ""
        
        while self.current_char() and self.current_char() != quote_char:
            if self.current_char() == '\\':
                self.advance()
                # Handle escape sequences
                escape_char = self.current_char()
                if escape_char == 'n':
                    result += '\n'
                elif escape_char == 't':
                    result += '\t'
                elif escape_char == '\\':
                    result += '\\'
                elif escape_char == quote_char:
                    result += quote_char
                else:
                    result += escape_char
                self.advance()
            else:
                result += self.current_char()
                self.advance()
        
        self.advance()  # Skip closing quote
        return result
    
    def read_number(self) -> float:
        """Read numeric literal (int or float)"""
        result = ""
        has_dot = False
        
        while self.current_char() and (self.current_char().isdigit() or self.current_char() == '.'):
            if self.current_char() == '.':
                if has_dot:
                    break
                has_dot = True
            result += self.current_char()
            self.advance()
        
        return float(result) if has_dot else int(result)
    
    def read_identifier(self) -> str:
        """Read identifier or keyword"""
        result = ""
        
        while self.current_char() and (self.current_char().isalnum() or self.current_char() == '_'):
            result += self.current_char()
            self.advance()
        
        return result
    
    def tokenize(self) -> List[Token]:
        """Main tokenization method - converts source to token stream"""
        
        while self.position < len(self.source):
            self.skip_whitespace()
            
            if not self.current_char():
                break
            
            # Skip comments
            if self.current_char() == '/' and self.peek_char() == '/':
                self.skip_comment()
                continue
            
            char = self.current_char()
            line, column = self.line, self.column
            
            # String literals
            if char in '"\'':
                value = self.read_string()
                self.tokens.append(Token(TokenType.STRING, value, line, column))
              # Numbers
            elif char.isdigit():
                value = self.read_number()
                self.tokens.append(Token(TokenType.NUMBER, value, line, column))
            
            # Identifiers and keywords
            elif char.isalpha() or char == '_':
                identifier = self.read_identifier()
                token_type = self.keywords.get(identifier, TokenType.IDENTIFIER)
                value = identifier if token_type == TokenType.IDENTIFIER else identifier
                if token_type == TokenType.BOOLEAN:
                    value = identifier == 'true'
                self.tokens.append(Token(token_type, value, line, column))
            
            # Operators and delimiters
            elif char == '=':
                self.advance()
                if self.current_char() == '=':
                    self.advance()
                    self.tokens.append(Token(TokenType.EQUALS, '==', line, column))
                elif self.current_char() == '>':
                    self.advance()
                    self.tokens.append(Token(TokenType.ARROW, '=>', line, column))
                else:
                    self.tokens.append(Token(TokenType.ASSIGN, '=', line, column))
            
            elif char == '!':
                self.advance()
                if self.current_char() == '=':
                    self.advance()
                    self.tokens.append(Token(TokenType.NOT_EQUALS, '!=', line, column))
            
            elif char == '<':
                self.advance()
                self.tokens.append(Token(TokenType.LESS_THAN, '<', line, column))
            
            elif char == '>':
                self.advance()
                self.tokens.append(Token(TokenType.GREATER_THAN, '>', line, column))
            
            elif char == '+':
                self.advance()
                self.tokens.append(Token(TokenType.PLUS, '+', line, column))
            
            elif char == '-':
                self.advance()
                self.tokens.append(Token(TokenType.MINUS, '-', line, column))
            
            elif char == '*':
                self.advance()
                self.tokens.append(Token(TokenType.MULTIPLY, '*', line, column))
            
            elif char == '/':
                self.advance()
                self.tokens.append(Token(TokenType.DIVIDE, '/', line, column))
            
            elif char == '{':
                self.advance()
                self.tokens.append(Token(TokenType.LBRACE, '{', line, column))
            
            elif char == '}':
                self.advance()
                self.tokens.append(Token(TokenType.RBRACE, '}', line, column))
            
            elif char == '(':
                self.advance()
                self.tokens.append(Token(TokenType.LPAREN, '(', line, column))
            
            elif char == ')':
                self.advance()
                self.tokens.append(Token(TokenType.RPAREN, ')', line, column))
            
            elif char == '[':
                self.advance()
                self.tokens.append(Token(TokenType.LBRACKET, '[', line, column))
            
            elif char == ']':
                self.advance()
                self.tokens.append(Token(TokenType.RBRACKET, ']', line, column))
            
            elif char == ';':
                self.advance()
                self.tokens.append(Token(TokenType.SEMICOLON, ';', line, column))
            
            elif char == ':':
                self.advance()
                self.tokens.append(Token(TokenType.COLON, ':', line, column))
            
            elif char == ',':
                self.advance()
                self.tokens.append(Token(TokenType.COMMA, ',', line, column))
            
            elif char == '.':
                self.advance()
                self.tokens.append(Token(TokenType.DOT, '.', line, column))
            
            elif char == '\n':
                self.advance()
                self.tokens.append(Token(TokenType.NEWLINE, '\\n', line, column))
            
            else:
                self.advance()
                self.tokens.append(Token(TokenType.UNKNOWN, char, line, column))
        
        self.tokens.append(Token(TokenType.EOF, None, self.line, self.column))
        return self.tokens


# ============================================================================
# ABSTRACT SYNTAX TREE (AST) NODES
# ============================================================================

@dataclass
class ASTNode:
    """Base class for all AST nodes"""
    pass


@dataclass
class ProgramNode(ASTNode):
    """Root node containing all statements"""
    statements: List[ASTNode]


@dataclass
class PageNode(ASTNode):
    """Represents a page block"""
    name: str
    content: List[ASTNode]


@dataclass
class StyleNode(ASTNode):
    """Represents a style block"""
    properties: Dict[str, Any]
    :@dataclass
class ScriptNode(ASTNode):
    """Represents a script block"""
    statements: List[ASTNode]


@dataclass
class RouteNode(ASTNode):
    """Represents a route definition"""
    path: str
    handler: List[ASTNode]


@dataclass
class VarDeclarationNode(ASTNode):
    """Variable declaration"""
    name: str
    value: ASTNode
    is_const: bool = False


@dataclass
class AssignmentNode(ASTNode):
    """Variable assignment"""
    name: str
    value: ASTNode


@dataclass
class PrintNode(ASTNode):
    """Print statement"""
    expression: ASTNode


@dataclass
class BinaryOpNode(ASTNode):
    """Binary operation (e.g., a + b)"""
    left: ASTNode
    operator: str
    right: ASTNode


@dataclass
class LiteralNode(ASTNode):
    """Literal value (string, number, boolean)"""
    value: Any


@dataclass
class IdentifierNode(ASTNode):
    """Variable reference"""
    name: str


@dataclass
class FunctionNode(ASTNode):
    """Function definition"""
    name: str
    params: List[str]
    body: List[ASTNode]


@dataclass
class FunctionCallNode(ASTNode):
    """Function call"""
    name: str
    arguments: List[ASTNode]


@dataclass
class IfNode(ASTNode):
    """If statement"""
    condition: ASTNode
    then_branch: List[ASTNode]
    else_branch: Optional[List[ASTNode]] = None


@dataclass
class WhileNode(ASTNode):
    """While loop"""
    condition: ASTNode
    body: List[ASTNode]


@dataclass
class ReturnNode(ASTNode):
    """Return statement"""
    value: Optional[ASTNode] = None


# ============================================================================
# PARSER
# ============================================================================

class Parser:
    """
    Syntax analyzer for BoltLang
    Converts token stream into Abstract Syntax Tree (AST)
    """
    
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.position = 0
    
    def current_token(self) -> Token:
        """Get current token"""
        if self.position >= len(self.tokens):
            return self.tokens[-1]  # Return EOF
        return self.tokens[self.position]
    
    def peek_token(self, offset: int = 1) -> Token:
        """Peek ahead at future tokens"""
        pos = self.position + offset
        if pos >= len(self.tokens):
            return self.tokens[-1]
        return self.tokens[pos]
    
    def advance(self) -> Token:
        """Move to next token and return current"""
        token = self.current_token()
        if self.position < len(self.tokens) - 1:
            self.position += 1
        return token
    
    def expect(self, token_type: TokenType) -> Token:
        """Consume token of expected type or raise error"""
        token = self.current_token()
        if token.type != token_type:
            raise SyntaxError(
                f"Expected {token_type.name}, got {token.type.name} "
                f"at line {token.line}, column {token.column}"
            )
        return self.advance()
    
    def skip_newlines(self):
        """Skip any newline tokens"""
        while self.current_token().type == TokenType.NEWLINE:
            self.advance()
    
    def parse(self) -> ProgramNode:
        """Main parsing method - builds complete AST"""
        statements = []
        
        while self.current_token().type != TokenType.EOF:
            self.skip_newlines()
            if self.current_token().type == TokenType.EOF:
                break
            
            stmt = self.parse_statement()
            if stmt:
                statements.append(stmt)
            self.skip_newlines()
        
        return ProgramNode(statements)
    
    def parse_statement(self) -> Optional[ASTNode]:
        """Parse a single statement"""
        token = self.current_token()
        
        if token.type == TokenType.PAGE:
            return self.parse_page()
        elif token.type == TokenType.STYLE:
            return self.parse_style()
        elif token.type == TokenType.SCRIPT:
            return self.parse_script()
        elif token.type == TokenType.ROUTE:
            return self.parse_route()
        elif token.type == TokenType.VAR or token.type == TokenType.CONST:
            return self.parse_var_declaration()
        elif token.type == TokenType.PRINT:
            return self.parse_print()
        elif token.type == TokenType.FUNCTION:
            return self.parse_function()
        elif token.type == TokenType.IF:
            return self.parse_if()
        elif token.type == TokenType.WHILE:
            return self.parse_while()
        elif token.type == TokenType.RETURN:
            return self.parse_return()
        elif token.type == TokenType.IDENTIFIER:
            # Could be assignment or function call
            if self.peek_token().type == TokenType.ASSIGN:
                return self.parse_assignment()
            elif self.peek_token().type == TokenType.LPAREN:
                return self.parse_function_call()
        
        # Skip unknown tokens
        self.advance()
        return None
        def parse_page(self) -> PageNode:
        """Parse page block"""
        self.expect(TokenType.PAGE)
        name = self.expect(TokenType.IDENTIFIER).value
        self.expect(TokenType.LBRACE)
        self.skip_newlines()
        
        content = []
        while self.current_token().type != TokenType.RBRACE:
            self.skip_newlines()
            if self.current_token().type == TokenType.RBRACE:
                break
            stmt = self.parse_statement()
            if stmt:
                content.append(stmt)
        
        self.expect(TokenType.RBRACE)
        return PageNode(name, content)
    
    def parse_style(self) -> StyleNode:
        """Parse style block"""
        self.expect(TokenType.STYLE)
        self.expect(TokenType.LBRACE)
        self.skip_newlines()
        
        properties = {}
        while self.current_token().type != TokenType.RBRACE:
            self.skip_newlines()
            if self.current_token().type == TokenType.RBRACE:
                break
            
            # Read property name
            if self.current_token().type == TokenType.IDENTIFIER:
                prop_name = self.advance().value
                self.expect(TokenType.COLON)
                
                # Read property value (simplified - just grab next token value)
                value = self.current_token().value
                self.advance()
                properties[prop_name] = value
                
                # Optional semicolon
                if self.current_token().type == TokenType.SEMICOLON:
                    self.advance()
        
        self.expect(TokenType.RBRACE)
        return StyleNode(properties)
    
    def parse_script(self) -> ScriptNode:
        """Parse script block"""
        self.expect(TokenType.SCRIPT)
        self.expect(TokenType.LBRACE)
        self.skip_newlines()
        
        statements = []
        while self.current_token().type != TokenType.RBRACE:
            self.skip_newlines()
            if self.current_token().type == TokenType.RBRACE:
                break
            stmt = self.parse_statement()
            if stmt:
                statements.append(stmt)
        
        self.expect(TokenType.RBRACE)
        return ScriptNode(statements)
    
    def parse_route(self) -> RouteNode:
        """Parse route definition"""
        self.expect(TokenType.ROUTE)
        path = self.expect(TokenType.STRING).value
        self.expect(TokenType.LBRACE)
        self.skip_newlines()
        
        handler = []
        while self.current_token().type != TokenType.RBRACE:
            self.skip_newlines()
            if self.current_token().type == TokenType.RBRACE:
                break
            stmt = self.parse_statement()
            if stmt:
                handler.append(stmt)
        
        self.expect(TokenType.RBRACE)
        return RouteNode(path, handler)
    
    def parse_var_declaration(self) -> VarDeclarationNode:
        """Parse variable declaration"""
        is_const = self.current_token().type == TokenType.CONST
        self.advance()
        
        name = self.expect(TokenType.IDENTIFIER).value
        self.expect(TokenType.ASSIGN)
        value = self.parse_expression()
        
        if self.current_token().type == TokenType.SEMICOLON:
            self.advance()
        
        return VarDeclarationNode(name, value, is_const)
    
    def parse_assignment(self) -> AssignmentNode:
        """Parse variable assignment"""
        name = self.expect(TokenType.IDENTIFIER).value
        self.expect(TokenType.ASSIGN)
        value = self.parse_expression()
        
        if self.current_token().type == TokenType.SEMICOLON:
            self.advance()
        
        return AssignmentNode(name, value)
    
    def parse_print(self) -> PrintNode:
        """Parse print statement"""
        self.expect(TokenType.PRINT)
        self.expect(TokenType.LPAREN)
        expression = self.parse_expression()
        self.expect(TokenType.RPAREN)
        
        if self.current_token().type == TokenType.SEMICOLON:
            self.advance()
        
        return PrintNode(expression)
    
    def parse_function(self) -> FunctionNode:
        """Parse function definition"""
        self.expect(TokenType.FUNCTION)
        name = self.expect(TokenType.IDENTIFIER).value
        
        self.expect(TokenType.LPAREN)
        params = []
        
        while self.current_token().type != TokenType.RPAREN:
            params.append(self.expect(TokenType.IDENTIFIER).value)
            if self.current_token().type == TokenType.COMMA:
                self.advance()
        
        self.expect(TokenType.RPAREN)
        self.expect(TokenType.LBRACE)
        self.skip_newlines()
        
        body = []
        while self.current_token().type != TokenType.RBRACE:
            self.skip_newlines()
            if self.current_token().type == TokenType.RBRACE:
                break
            stmt = self.parse_statement()
            if stmt:
                body.append(stmt)
        
        self.expect(TokenType.RBRACE)
        return FunctionNode(name, params, body)
    
    def parse_function_call(self) -> FunctionCallNode:
        """Parse function call"""
        name = self.expect(TokenType.IDENTIFIER).value
        self.expect(TokenType.LPAREN)
        
        arguments = []
        while self.current_token().type != TokenType.RPAREN:
            arguments.append(self.parse_expression())
            if self.current_token().type == TokenType.COMMA:
                self.advance()
        
        self.expect(TokenType.RPAREN)
        
        if self.current_token().type == TokenType.SEMICOLON:
            self.advance()
        
        return FunctionCallNode(name, arguments)
    
    def parse_if(self) -> IfNode:
        """Parse if statement"""
        self.expect(TokenType.IF)
        self.expect(TokenType.LPAREN)
        condition = self.parse_expression()
        self.expect(TokenType.RPAREN)
        self.expect(TokenType.LBRACE)
        self.skip_newlines()
        
        then_branch = []
        while self.current_token().type != TokenType.RBRACE:
            self.skip_newlines()
            if self.current_token().type == TokenType.RBRACE:
                break
            stmt = self.parse_statement()
            if stmt:
                then_branch.append(stmt)
        
        self.expect(TokenType.RBRACE)
        
        else_branch = None
        if self.current_token().type == TokenType.ELSE:
            self.advance()
            self.expect(TokenType.LBRACE)
            self.skip_newlines()
            
            else_branch = []
            while self.current_token().type != TokenType.RBRACE:
                self.skip_newlines()
                if self.current_token().type == TokenType.RBRACE:
                    break
                stmt = self.parse_statement()
                if stmt:
                    else_branch.append(stmt)
            
            self.expect(TokenType.RBRACE)
        
        return IfNode(condition, then_branch, else_branch)
    
    def parse_while(self) -> WhileNode:
        """Parse while loop"""
        self.expect(TokenType.WHILE)
        self.expect(TokenType.LPAREN)
        condition = self.parse_expression()
        self.expect(TokenType.RPAREN)
        self.expect(TokenType.LBRACE)
        self.skip_newlines()
        
        body = []
        while self.current_token().type != TokenType.RBRACE:
            self.skip_newlines()
            if self.current_token().type == TokenType.RBRACE:
                break
            stmt = self.parse_statement()
            if stmt:
                body.append(stmt)
        
        self.expect(TokenType.RBRACE)
        return WhileNode(condition, body)
    
    def parse_return(self) -> ReturnNode:
        """Parse return statement"""
        self.expect(TokenType.RETURN)
        
        value = None
        if self.current_token().type not in [TokenType.SEMICOLON, TokenType.NEWLINE, TokenType.RBRACE]:
            value = self.parse_expression()
        
        if self.current_token().type == TokenType.SEMICOLON:
            self.advance()
        
        return ReturnNode(value)
        :def parse_expression(self) -> ASTNode:
        """Parse expression (with operator precedence)"""
        return self.parse_comparison()
    
    def parse_comparison(self) -> ASTNode:
        """Parse comparison operations"""
        left = self.parse_additive()
        
        while self.current_token().type in [TokenType.EQUALS, TokenType.NOT_EQUALS, 
                                              TokenType.LESS_THAN, TokenType.GREATER_THAN]:
            operator = self.advance().value
            right = self.parse_additive()
            left = BinaryOpNode(left, operator, right)
        
        return left
    
    def parse_additive(self) -> ASTNode:
        """Parse addition and subtraction"""
        left = self.parse_multiplicative()
        
        while self.current_token().type in [TokenType.PLUS, TokenType.MINUS]:
            operator = self.advance().value
            right = self.parse_multiplicative()
            left = BinaryOpNode(left, operator, right)
        
        return left
    
    def parse_multiplicative(self) -> ASTNode:
        """Parse multiplication and division"""
        left = self.parse_primary()
        
        while self.current_token().type in [TokenType.MULTIPLY, TokenType.DIVIDE]:
            operator = self.advance().value
            right = self.parse_primary()
            left = BinaryOpNode(left, operator, right)
        
        return left
    
    def parse_primary(self) -> ASTNode:
        """Parse primary expressions (literals, identifiers, parenthesized expressions)"""
        token = self.current_token()
        
        if token.type == TokenType.NUMBER:
            self.advance()
            return LiteralNode(token.value)
        
        elif token.type == TokenType.STRING:
            self.advance()
            return LiteralNode(token.value)
        
        elif token.type == TokenType.BOOLEAN:
            self.advance()
            return LiteralNode(token.value)
        
        elif token.type == TokenType.IDENTIFIER:
            name = self.advance().value
            
            # Check if it's a function call
            if self.current_token().type == TokenType.LPAREN:
                self.expect(TokenType.LPAREN)
                arguments = []
                
                while self.current_token().type != TokenType.RPAREN:
                    arguments.append(self.parse_expression())
                    if self.current_token().type == TokenType.COMMA:
                        self.advance()
                
                self.expect(TokenType.RPAREN)
                return FunctionCallNode(name, arguments)
            
            return IdentifierNode(name)
        
        elif token.type == TokenType.LPAREN:
            self.advance()
            expr = self.parse_expression()
            self.expect(TokenType.RPAREN)
            return expr
        
        raise SyntaxError(f"Unexpected token {token.type.name} at line {token.line}")


# ============================================================================
# INTERPRETER / RUNTIME
# ============================================================================

class ReturnException(Exception):
    """Exception used to handle return statements"""
    def __init__(self, value):
        self.value = value


class Interpreter:
    """
    Runtime interpreter for BoltLang
    Executes the AST and manages program state
    """
    
    def __init__(self):
        self.global_scope: Dict[str, Any] = {}
        self.function_scope: Dict[str, FunctionNode] = {}
        self.local_scope: List[Dict[str, Any]] = []
        self.output_buffer: List[str] = []
    
    def get_variable(self, name: str) -> Any:
        """Get variable value from scope chain"""
        # Check local scopes (stack)
        for scope in reversed(self.local_scope):
            if name in scope:
                return scope[name]
        
        # Check global scope
        if name in self.global_scope:
            return self.global_scope[name]
        
        raise NameError(f"Variable '{name}' is not defined")
    
    def set_variable(self, name: str, value: Any, is_const: bool = False):
        """Set variable in current scope"""
        if self.local_scope:
            self.local_scope[-1][name] = value
        else:
            self.global_scope[name] = value
    
    def push_scope(self):
        """Create new local scope"""
        self.local_scope.append({})
    
    def pop_scope(self):
        """Remove current local scope"""
        if self.local_scope:
            self.local_scope.pop()
    
    def interpret(self, node: ASTNode) -> Any:
        """Main interpretation dispatcher"""
        
        if isinstance(node, ProgramNode):
            result = None
            for statement in node.statements:
                result = self.interpret(statement)
            return result
        
        elif isinstance(node, PageNode):
            self.output_buffer.append(f"\n=== PAGE: {node.name} ===")
            for stmt in node.content:
                self.interpret(stmt)
            return None
        
        elif isinstance(node, StyleNode):
            self.output_buffer.append(f"\n=== STYLE ===")
            for prop, value in node.properties.items():
                self.output_buffer.append(f"  {prop}: {value}")
            return None
        
        elif isinstance(node, ScriptNode):
            for stmt in node.statements:
                self.interpret(stmt)
            return None
        
        elif isinstance(node, RouteNode):
            self.output_buffer.append(f"\n=== ROUTE: {node.path} ===")
            for stmt in node.handler:
                self.interpret(stmt)
            return None
        
        elif isinstance(node, VarDeclarationNode):
            value = self.interpret(node.value)
            self.set_variable(node.name, value, node.is_const)
            return None
        
        elif isinstance(node, AssignmentNode):
            value = self.interpret(node.value)
            self.set_variable(node.name, value)
            return