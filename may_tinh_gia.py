"""Máy tính công thức giá cho người bán trên Tiki: nhận biểu thức trung tố có ngoặc."""

OPERATORS = {"+": 1, "-": 1, "*": 2, "/": 2}


def tokenize(expr):
    """Tách chuỗi thành số nguyên, toán tử và ngoặc; từ chối ký tự ngoài tập cho phép."""
    if not isinstance(expr, str):
        raise ValueError("Biểu thức sai cú pháp")

    tokens = []
    i = 0
    while i < len(expr):
        ch = expr[i]
        if ch.isspace():
            i += 1
        elif "0" <= ch <= "9":
            j = i + 1
            while j < len(expr) and "0" <= expr[j] <= "9":
                j += 1
            tokens.append(int(expr[i:j]))
            i = j
        elif ch in OPERATORS or ch in "()":
            tokens.append(ch)
            i += 1
        else:
            raise ValueError(f"Ký tự không hợp lệ: {ch}")
    return tokens


def to_postfix(tokens):
    """Chuyển trung tố sang hậu tố, đồng thời kiểm tra cú pháp và ngoặc."""
    output = []
    operators = []
    expect_operand = True

    for tok in tokens:
        if type(tok) is int:
            if not expect_operand:
                raise ValueError("Biểu thức sai cú pháp")
            output.append(tok)
            expect_operand = False

        elif tok == "(":
            if not expect_operand:
                raise ValueError("Biểu thức sai cú pháp")
            operators.append(tok)
            expect_operand = True

        elif tok == ")":
            # Không có ngoặc mở tương ứng là lỗi ngoặc, kể cả khi đang chờ số.
            if "(" not in operators:
                raise ValueError("Ngoặc không khớp")
            if expect_operand:
                raise ValueError("Biểu thức sai cú pháp")
            while operators and operators[-1] != "(":
                output.append(operators.pop())
            operators.pop()  # bỏ dấu "("
            expect_operand = False

        elif tok in OPERATORS:
            if expect_operand:
                raise ValueError("Biểu thức sai cú pháp")
            while (operators and operators[-1] in OPERATORS
                   and OPERATORS[operators[-1]] >= OPERATORS[tok]):
                output.append(operators.pop())
            operators.append(tok)
            expect_operand = True

        else:
            raise ValueError("Biểu thức sai cú pháp")

    # Ngoặc mở còn lại luôn là lỗi ngoặc không khớp.
    if "(" in operators:
        raise ValueError("Ngoặc không khớp")
    if not tokens or expect_operand:
        raise ValueError("Biểu thức sai cú pháp")

    while operators:
        output.append(operators.pop())
    return output


def evaluate_postfix(postfix):
    """Có sẵn. Tính list token hậu tố; "/" là chia lấy phần nguyên; chia cho 0 báo ZeroDivisionError("Chia cho 0")."""
    stack = []
    for tok in postfix:
        if type(tok) is int:
            stack.append(tok)
            continue
        right = stack.pop()
        left = stack.pop()
        if tok == "+":
            stack.append(left + right)
        elif tok == "-":
            stack.append(left - right)
        elif tok == "*":
            stack.append(left * right)
        else:
            if right == 0:
                raise ZeroDivisionError("Chia cho 0")
            stack.append(left // right)
    return stack[0]


def calculate(expr):
    """Tính công thức trung tố expr (chuỗi), trả về số nguyên."""
    return evaluate_postfix(to_postfix(tokenize(expr)))


def price_message(name, expr):
    """Dòng hiển thị cho người bán hoặc thông báo lỗi công thức."""
    try:
        return f"Giá {name}: {calculate(expr)}đ"
    except (ValueError, ZeroDivisionError) as error:
        return f"Lỗi công thức {name}: {error}"


if __name__ == "__main__":
    print(tokenize("(199000 - 20000) * 90 / 100"))
    print(to_postfix(tokenize("(199000 - 20000) * 90 / 100")))
    print(price_message("tai nghe", "(199000 - 20000) * 90 / 100"))
    print(price_message("ốp lưng", "100000 - 20000 - 10000"))
    print(price_message("sạc", "(150000 + 5000"))
    print(price_message("cáp", "50000 * 0,9"))
    print(price_message("pin", "80000 / (2 - 2)"))
    print(price_message("loa", "300000 +"))
