"""
简单编译器 - 语法分析器模块
作者：[同学B姓名]
"""

# 导入词法分析器
from src.lexer import Lexer, Token


# 定义AST节点类
class ASTNode:
    """所有AST节点的基类"""

    def __init__(self):
        self.children = []

    def add_child(self, node):
        self.children.append(node)


class Program(ASTNode):
    """程序节点"""

    def __init__(self):
        super().__init__()
        self.statements = []

    def __str__(self):
        return f"Program({len(self.statements)} statements)"

    def add_statement(self, stmt):
        self.statements.append(stmt)
        self.add_child(stmt)


class DeclareStmt(ASTNode):
    """声明语句节点"""

    def __init__(self, var_type, var_name):
        super().__init__()
        self.var_type = var_type
        self.var_name = var_name

    def __str__(self):
        return f"Declare({self.var_type} {self.var_name})"


class AssignStmt(ASTNode):
    """赋值语句节点"""

    def __init__(self, var_name, expr):
        super().__init__()
        self.var_name = var_name
        self.expr = expr
        self.add_child(expr)

    def __str__(self):
        return f"Assign({self.var_name} = ...)"


class PrintStmt(ASTNode):
    """打印语句节点"""

    def __init__(self, expr):
        super().__init__()
        self.expr = expr
        self.add_child(expr)

    def __str__(self):
        return f"Print(...)"


class BinOpNode(ASTNode):
    """二元运算节点"""

    def __init__(self, left, op, right):
        super().__init__()
        self.left = left
        self.op = op
        self.right = right
        self.add_child(left)
        self.add_child(right)

    def __str__(self):
        return f"BinOp({self.op})"


class VarNode(ASTNode):
    """变量节点"""

    def __init__(self, name):
        super().__init__()
        self.name = name

    def __str__(self):
        return f"Var({self.name})"


class NumNode(ASTNode):
    """数字节点"""

    def __init__(self, value):
        super().__init__()
        self.value = value

    def __str__(self):
        return f"Num({self.value})"


class Parser:
    """语法分析器主类（递归下降分析）"""

    def __init__(self, lexer):
        self.lexer = lexer
        self.current_token = self.lexer.get_next_token()

    def error(self, expected=None):
        """语法错误处理"""
        if expected:
            msg = f"语法错误 [第{self.lexer.line}行, 第{self.lexer.column}列]: 期望 {expected}, 但得到 {self.current_token.type}"
        else:
            msg = f"语法错误 [第{self.lexer.line}行, 第{self.lexer.column}列]: 意外的 {self.current_token.type}"
        raise Exception(msg)

    def eat(self, token_type):
        """消费当前token，并获取下一个token"""
        if self.current_token.type == token_type:
            self.current_token = self.lexer.get_next_token()
        else:
            self.error(expected=token_type)

    def factor(self):
        """因子：数字 | 变量 | (表达式)"""
        token = self.current_token

        if token.type == 'NUMBER':
            self.eat('NUMBER')
            return NumNode(token.value)

        elif token.type == 'ID':
            var_name = token.value
            self.eat('ID')
            return VarNode(var_name)

        elif token.type == 'LPAREN':
            self.eat('LPAREN')
            node = self.expr()
            self.eat('RPAREN')
            return node

        else:
            self.error()

    def term(self):
        """项：因子 ((* | /) 因子)*"""
        node = self.factor()

        while self.current_token.type in ('MULTIPLY', 'DIVIDE'):
            token = self.current_token
            if token.type == 'MULTIPLY':
                self.eat('MULTIPLY')
            else:
                self.eat('DIVIDE')

            node = BinOpNode(node, token.value, self.factor())

        return node

    def expr(self):
        """表达式：项 ((+ | -) 项)*"""
        node = self.term()

        while self.current_token.type in ('PLUS', 'MINUS'):
            token = self.current_token
            if token.type == 'PLUS':
                self.eat('PLUS')
            else:
                self.eat('MINUS')

            node = BinOpNode(node, token.value, self.term())

        return node

    def statement(self):
        """语句：声明语句 | 赋值语句 | 打印语句"""
        token = self.current_token

        # 声明语句: int a;
        if token.type == 'INT':
            self.eat('INT')
            var_token = self.current_token

            if var_token.type != 'ID':
                self.error(expected='ID')

            var_name = var_token.value
            self.eat('ID')
            self.eat('SEMICOLON')

            return DeclareStmt('int', var_name)

        # 赋值语句: a = 表达式;
        elif token.type == 'ID':
            var_name = token.value
            self.eat('ID')
            self.eat('ASSIGN')
            expr_node = self.expr()
            self.eat('SEMICOLON')

            return AssignStmt(var_name, expr_node)

        # 打印语句: print(表达式);
        elif token.type == 'PRINT':
            self.eat('PRINT')
            self.eat('LPAREN')
            expr_node = self.expr()
            self.eat('RPAREN')
            self.eat('SEMICOLON')

            return PrintStmt(expr_node)

        else:
            self.error()

    def program(self):
        """程序：语句+"""
        program_node = Program()

        while self.current_token.type != 'EOF':
            stmt = self.statement()
            program_node.add_statement(stmt)

        return program_node

    def parse(self):
        """开始语法分析"""
        return self.program()


def print_ast(node, indent=0):
    """打印AST树形结构"""
    spaces = '  ' * indent

    # 打印当前节点
    print(f"{spaces}{node}")

    # 递归打印子节点
    for child in node.children:
        print_ast(child, indent + 1)


def test_parser():
    """测试语法分析器"""
    print("=" * 50)
    print("语法分析器测试")
    print("=" * 50)

    test_code = """
    int a;
    int b;
    a = 10 + 5 * 2;
    b = a - 3;
    print(b);
    """

    print(f"测试代码:\n{test_code}")
    print("-" * 50)

    # 词法分析
    lexer = Lexer(test_code)

    # 语法分析
    parser = Parser(lexer)

    try:
        ast = parser.parse()
        print("生成的AST树:")
        print_ast(ast)
        print("✓ 语法分析成功!")
    except Exception as e:
        print(f"✗ 语法分析失败: {e}")


if __name__ == '__main__':
    test_parser()