"""
简单编译器 - 主程序
作者：[所有成员姓名]
"""

import sys
import os

# 添加当前目录到Python路径，以便导入模块
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.lexer import Lexer
from src.parser import Parser
from src.semantic import SemanticAnalyzer


class SimpleCompiler:
    """简单编译器主类"""

    def __init__(self):
        self.source_code = ""
        self.tokens = []
        self.ast = None
        self.quads = []
        self.errors = []

    def compile(self, source_code):
        """编译源代码"""
        self.source_code = source_code

        print("=" * 70)
        print("简单编译器 - 开始编译")
        print("=" * 70)

        try:
            # 阶段1: 词法分析
            print("\n[阶段1] 词法分析")
            print("-" * 40)
            lexer = Lexer(source_code)
            self.tokens = lexer.tokenize()

            print(f"成功识别 {len(self.tokens)} 个Token:")
            for i, token in enumerate(self.tokens):
                print(f"  [{i:2d}] {token}")

            # 阶段2: 语法分析
            print("\n[阶段2] 语法分析")
            print("-" * 40)
            lexer = Lexer(source_code)  # 重新初始化lexer
            parser = Parser(lexer)
            self.ast = parser.parse()
            print("✓ 语法分析成功，已生成AST")

            # 阶段3: 语义分析和中间代码生成
            print("\n[阶段3] 语义分析和中间代码生成")
            print("-" * 40)
            analyzer = SemanticAnalyzer()
            analyzer.analyze(self.ast)

            if analyzer.has_errors():
                self.errors = analyzer.get_errors()
                print("✗ 语义分析发现错误:")
                for error in self.errors:
                    print(f"  ⚠ {error}")
                return False

            self.quads = analyzer.get_quads()

            print("✓ 语义分析成功")
            print("\n生成的中间代码（四元式）:")
            print("-" * 40)
            print("序号 | 操作符      | 操作数1 | 操作数2 | 结果")
            print("-" * 40)

            for i, quad in enumerate(self.quads):
                print(f"{i:3d} | {quad}")

            # 打印符号表
            print("\n符号表:")
            print("-" * 40)
            symbol_table = analyzer.get_symbol_table()
            for name, symbol in symbol_table.items():
                if not name.startswith('t'):  # 不显示临时变量
                    print(f"  {name}: {symbol}")

            print("\n" + "=" * 70)
            print("✓ 编译成功完成!")
            print("=" * 70)

            return True

        except Exception as e:
            print(f"\n✗ 编译过程中出现错误: {e}")
            return False

    def save_results(self, output_dir="output"):
        """保存编译结果"""
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        # 保存Token列表
        with open(os.path.join(output_dir, "tokens.txt"), "w", encoding="utf-8") as f:
            f.write("Token列表:\n")
            f.write("=" * 50 + "\n")
            for i, token in enumerate(self.tokens):
                f.write(f"[{i:2d}] {token}\n")

        # 保存四元式
        with open(os.path.join(output_dir, "quads.txt"), "w", encoding="utf-8") as f:
            f.write("四元式中间代码:\n")
            f.write("=" * 50 + "\n")
            f.write("序号 | 操作符      | 操作数1 | 操作数2 | 结果\n")
            f.write("-" * 50 + "\n")
            for i, quad in enumerate(self.quads):
                f.write(f"{i:3d} | {quad}\n")

        print(f"\n编译结果已保存到 {output_dir}/ 目录")


def read_source_code(filename):
    """从文件读取源代码"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print(f"错误: 找不到文件 {filename}")
        return None


def main():
    """主函数"""

    # 创建编译器实例
    compiler = SimpleCompiler()

    # 检查命令行参数
    if len(sys.argv) > 1:
        # 从命令行参数读取文件名
        input_file = sys.argv[1]
        source_code = read_source_code(input_file)
        if source_code is None:
            return
    else:
        # 使用默认测试代码
        source_code = """
        # 简单编译器测试程序
        int a;
        int b;
        a = 10 + 5 * 2;
        b = a - 3;
        print(b);
        """

    # 编译源代码
    success = compiler.compile(source_code)

    # 保存结果
    if success:
        compiler.save_results()

    # 显示使用说明
    print("\n" + "=" * 70)
    print("使用说明:")
    print("  python src/main.py                     # 运行示例程序")
    print("  python src/main.py tests/test_code.txt # 编译指定文件")
    print("=" * 70)


if __name__ == '__main__':
    main()