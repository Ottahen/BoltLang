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
            