"""
简单编译器 - 词法分析器模块
作者：[同学A姓名]
"""


class Token:
    """Token类，表示一个词法单元"""

    def __init__(self, type_, value):
        self.type = type_  # token类型，如'INT', 'ID', 'NUMBER'
        self.value = value  # token值，如'int', 'a', 10

    def __str__(self):
        return f'Token({self.type}, {repr(self.value)})'

    def __repr__(self):
        return self.__str__()


class Lexer:
    """词法分析器主类"""

    # 关键字定义
    KEYWORDS = {
        'int': 'INT',
        'float': 'FLOAT',
        'if': 'IF',
        'else': 'ELSE',
        'while': 'WHILE',
        'print': 'PRINT'
    }

    def __init__(self, text):
        self.text = text  # 源代码
        self.pos = 0  # 当前位置
        self.line = 1  # 当前行号
        self.column = 1  # 当前列号
        self.current_char = self.text[0] if text else None

    def error(self, msg):
        """错误处理"""
        raise Exception(f'词法错误 [第{self.line}行, 第{self.column}列]: {msg}')

    def advance(self):
        """移动到下一个字符"""
        if self.current_char == '\n':
            self.line += 1
            self.column = 1
        else:
            self.column += 1

        self.pos += 1
        if self.pos < len(self.text):
            self.current_char = self.text[self.pos]
        else:
            self.current_char = None

    def peek(self):
        """查看下一个字符但不移动位置"""
        peek_pos = self.pos + 1
        if peek_pos < len(self.text):
            return self.text[peek_pos]
        return None

    def skip_whitespace(self):
        """跳过空白字符"""
        while self.current_char is not None and self.current_char.isspace():
            self.advance()

    def skip_comment(self):
        """跳过注释（单行注释）"""
        while self.current_char is not None and self.current_char != '\n':
            self.advance()
        if self.current_char == '\n':
            self.advance()

    def number(self):
        """读取数字"""
        result = ''
        while self.current_char is not None and self.current_char.isdigit():
            result += self.current_char
            self.advance()
        return Token('NUMBER', int(result))

    def identifier(self):
        """读取标识符或关键字"""
        result = ''
        while self.current_char is not None and (self.current_char.isalnum() or self.current_char == '_'):
            result += self.current_char
            self.advance()

        # 检查是否是关键字
        token_type = self.KEYWORDS.get(result, 'ID')
        return Token(token_type, result)

    def get_next_token(self):
        """获取下一个token"""
        while self.current_char is not None:

            # 跳过空白
            if self.current_char.isspace():
                self.skip_whitespace()
                continue

            # 跳过注释
            if self.current_char == '#':
                self.skip_comment()
                continue

            # 数字
            if self.current_char.isdigit():
                return self.number()

            # 标识符或关键字
            if self.current_char.isalpha() or self.current_char == '_':
                return self.identifier()

            # 特殊符号
            if self.current_char == '=':
                self.advance()
                return Token('ASSIGN', '=')

            if self.current_char == '+':
                self.advance()
                return Token('PLUS', '+')

            if self.current_char == '-':
                self.advance()
                return Token('MINUS', '-')

            if self.current_char == '*':
                self.advance()
                return Token('MULTIPLY', '*')

            if self.current_char == '/':
                self.advance()
                return Token('DIVIDE', '/')

            if self.current_char == '(':
                self.advance()
                return Token('LPAREN', '(')

            if self.current_char == ')':
                self.advance()
                return Token('RPAREN', ')')

            if self.current_char == '{':
                self.advance()
                return Token('LBRACE', '{')

            if self.current_char == '}':
                self.advance()
                return Token('RBRACE', '}')

            if self.current_char == ';':
                self.advance()
                return Token('SEMICOLON', ';')

            if self.current_char == ',':
                self.advance()
                return Token('COMMA', ',')

            # 如果都不匹配，报错
            self.error(f'无法识别的字符: {self.current_char}')

        # 文件结束
        return Token('EOF', None)

    def tokenize(self):
        """获取所有token"""
        tokens = []
        while True:
            token = self.get_next_token()
            if token.type == 'EOF':
                break
            tokens.append(token)
        return tokens


def test_lexer():
    """测试词法分析器"""
    print("=" * 50)
    print("词法分析器测试")
    print("=" * 50)

    test_code = """
    # 这是一个测试程序
    int a;
    int b;
    a = 10 + 5;
    print(a);
    """

    print(f"测试代码:\n{test_code}")
    print("-" * 50)

    lexer = Lexer(test_code)
    tokens = lexer.tokenize()

    print("生成的Token列表:")
    for i, token in enumerate(tokens):
        print(f"  [{i:2d}] {token}")


if __name__ == '__main__':
    test_lexer()