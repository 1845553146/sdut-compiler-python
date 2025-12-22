"""
简单编译器 - 语义分析和中间代码生成模块
作者：[同学C姓名]
"""

from src.lexer import Lexer
from src.parser import Parser


class Symbol:
    """符号表项"""

    def __init__(self, name, symbol_type, declared=False, initialized=False):
        self.name = name  # 变量名
        self.symbol_type = symbol_type  # 变量类型
        self.declared = declared  # 是否已声明
        self.initialized = initialized  # 是否已初始化

    def __str__(self):
        status = "已声明" if self.declared else "未声明"
        if self.initialized:
            status += ", 已初始化"
        return f"Symbol({self.name}, {self.symbol_type}, {status})"


class Quadruple:
    """四元式中间代码"""

    def __init__(self, op, arg1, arg2, result):
        self.op = op  # 操作符
        self.arg1 = arg1  # 操作数1
        self.arg2 = arg2  # 操作数2
        self.result = result  # 结果

    def __str__(self):
        # 处理 None 值：将 None 转换为空字符串
        arg1_str = '' if self.arg1 is None else str(self.arg1)
        arg2_str = '' if self.arg2 is None else str(self.arg2)
        result_str = '' if self.result is None else str(self.result)

        return f'({self.op:8s}, {arg1_str:6s}, {arg2_str:6s}, {result_str:6s})'

class SemanticAnalyzer:
    """语义分析器和中间代码生成器"""

    def __init__(self):
        self.symbol_table = {}  # 符号表 {变量名: Symbol对象}
        self.quads = []  # 四元式列表
        self.temp_count = 0  # 临时变量计数器
        self.errors = []  # 错误列表

    def new_temp(self):
        """生成新的临时变量"""
        temp_name = f't{self.temp_count}'
        self.temp_count += 1
        # 在符号表中注册临时变量
        self.symbol_table[temp_name] = Symbol(temp_name, 'temp', True, True)
        return temp_name

    def add_error(self, msg):
        """添加错误信息"""
        self.errors.append(msg)

    def analyze(self, ast_node):
        """遍历AST进行语义分析和中间代码生成"""

        from src.parser import Program, DeclareStmt, AssignStmt, PrintStmt, BinOpNode, VarNode, NumNode

        if isinstance(ast_node, Program):
            # 处理程序中的所有语句
            for stmt in ast_node.statements:
                self.analyze(stmt)

        elif isinstance(ast_node, DeclareStmt):
            # 声明语句语义分析
            var_name = ast_node.var_name

            # 检查变量是否重复声明
            if var_name in self.symbol_table and self.symbol_table[var_name].declared:
                self.add_error(f"语义错误: 变量 '{var_name}' 重复声明")
            else:
                # 添加到符号表
                self.symbol_table[var_name] = Symbol(var_name, ast_node.var_type, True, False)

        elif isinstance(ast_node, AssignStmt):
            # 赋值语句语义分析
            var_name = ast_node.var_name

            # 检查变量是否已声明
            if var_name not in self.symbol_table:
                self.add_error(f"语义错误: 变量 '{var_name}' 未声明")
                return None

            # 分析表达式
            expr_result = self.analyze(ast_node.expr)

            if expr_result:
                # 生成赋值四元式
                self.quads.append(Quadruple('=', expr_result, None, var_name))
                # 标记变量已初始化
                self.symbol_table[var_name].initialized = True

            return var_name

        elif isinstance(ast_node, PrintStmt):
            # 打印语句语义分析
            expr_result = self.analyze(ast_node.expr)

            if expr_result:
                # 生成打印四元式
                self.quads.append(Quadruple('print', expr_result, None, None))

        elif isinstance(ast_node, BinOpNode):
            # 二元运算语义分析
            left_result = self.analyze(ast_node.left)
            right_result = self.analyze(ast_node.right)

            if left_result and right_result:
                # 生成临时变量存放结果
                temp_var = self.new_temp()

                # 生成运算四元式
                if ast_node.op == '+':
                    self.quads.append(Quadruple('+', left_result, right_result, temp_var))
                elif ast_node.op == '-':
                    self.quads.append(Quadruple('-', left_result, right_result, temp_var))
                elif ast_node.op == '*':
                    self.quads.append(Quadruple('*', left_result, right_result, temp_var))
                elif ast_node.op == '/':
                    self.quads.append(Quadruple('/', left_result, right_result, temp_var))

                return temp_var

        elif isinstance(ast_node, VarNode):
            # 变量引用语义分析
            var_name = ast_node.name

            # 检查变量是否已声明
            if var_name not in self.symbol_table:
                self.add_error(f"语义错误: 变量 '{var_name}' 未声明")
                return None

            # 检查变量是否已初始化（简单检查）
            if not self.symbol_table[var_name].initialized:
                self.add_error(f"警告: 变量 '{var_name}' 可能未初始化")

            return var_name

        elif isinstance(ast_node, NumNode):
            # 数字常量
            return str(ast_node.value)

        return None

    def get_quads(self):
        """获取生成的四元式"""
        return self.quads

    def get_symbol_table(self):
        """获取符号表"""
        return self.symbol_table

    def get_errors(self):
        """获取错误列表"""
        return self.errors

    def has_errors(self):
        """检查是否有错误"""
        return len(self.errors) > 0


def test_semantic():
    """测试语义分析和中间代码生成"""
    print("=" * 50)
    print("语义分析和中间代码生成测试")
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
    ast = parser.parse()

    # 语义分析和中间代码生成
    analyzer = SemanticAnalyzer()
    analyzer.analyze(ast)

    # 打印符号表
    print("符号表:")
    print("-" * 50)
    for name, symbol in analyzer.get_symbol_table().items():
        print(f"  {name}: {symbol}")

    print()

    # 打印四元式
    print("生成的中间代码（四元式）:")
    print("-" * 50)
    print("(操作符,   操作数1, 操作数2, 结果)")
    print("-" * 50)

    quads = analyzer.get_quads()
    for i, quad in enumerate(quads):
        print(f"{i:2d}: {quad}")

    print()

    # 打印错误信息
    errors = analyzer.get_errors()
    if errors:
        print("错误信息:")
        for error in errors:
            print(f"  ⚠ {error}")
    else:
        print("✓ 语义分析成功，无错误!")


if __name__ == '__main__':
    test_semantic()