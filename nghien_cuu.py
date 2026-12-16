"""Minh họa rủi ro eval và đo thời gian; chỉ chạy trên công thức benchmark tự tạo."""
import ast
import platform
import sys
import timeit

from may_tinh_gia import calculate


def main():
    # Lệnh vô hại: chỉ đọc và trả về thư mục làm việc hiện tại.
    harmless_code = "__import__('os').getcwd()"
    print("1) Chuỗi mã vô hại:")
    print("eval:", eval(harmless_code))
    try:
        print("calculate:", calculate(harmless_code))
    except Exception as error:
        print(f"calculate từ chối: {type(error).__name__}: {error}")

    print("\n2) Khác biệt kiểu kết quả:")
    print('eval("1000 / 3") =', eval("1000 / 3"), type(eval("1000 / 3")).__name__)
    print('calculate("1000 / 3") =', calculate("1000 / 3"), type(calculate("1000 / 3")).__name__)

    print("\n3) ast.literal_eval:")
    try:
        print(ast.literal_eval("2 * 3"))
    except (ValueError, SyntaxError) as error:
        print(f"{type(error).__name__}: {error}")

    # 1.000 phép cộng, biểu thức này chỉ gồm cú pháp số học được cho phép.
    expression = " + ".join(["1"] * 1001)
    number = 100
    calculate_time = timeit.timeit(lambda: calculate(expression), number=number)
    eval_time = timeit.timeit(lambda: eval(expression), number=number)

    print("\n4) Benchmark công thức 1.000 phép cộng")
    print("Python:", sys.version.replace("\n", " "))
    print("Platform:", platform.platform())
    print(f"Số lần chạy mỗi cách: {number}")
    print(f"calculate: {calculate_time:.6f} giây tổng, {calculate_time / number:.8f} giây/lần")
    print(f"eval:      {eval_time:.6f} giây tổng, {eval_time / number:.8f} giây/lần")
    print("Lưu ý: eval chỉ được dùng trong thí nghiệm với chuỗi benchmark cố định, không phải dữ liệu người dùng.")


if __name__ == "__main__":
    main()
