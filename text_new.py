import json
import sys
from datetime import datetime
from pathlib import Path


# 确保控制台输出中文时尽量使用 UTF-8，减少乱码概率。
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


DATA_PATH = Path(__file__).resolve().parent / "tasks_2.json"
DEFAULT_NOTE = "无备注"
VALID_TYPES = ("收入", "支出")
VALID_CATEGORIES = ("餐饮", "交通", "购物", "工资", "其他")
TIME_FORMAT = "%Y-%m-%d %H:%M:%s"


def load_bills():
    """读取账单文件；文件不存在或 JSON 损坏时返回空列表。"""
    try:
        with open(DATA_PATH, "r", encoding="utf-8") as file:
            bills = json.loads(file.read().strip() or "[]")
    except (FileNotFoundError, json.JSONDecodeError):
        bills = []

    # 数据文件必须是列表；如果被误改成其他类型，就重置为空列表。
    if not isinstance(bills, list):
        bills = []

    save_bills(bills)
    return bills


def save_bills(bills):
    """把账单列表保存到 JSON 文件。"""
    with open(DATA_PATH, "w", encoding="utf-8") as file:
        json.dump(bills, file, ensure_ascii=False, indent=4)


def get_next_id(bills):
    """根据当前最大 id 生成下一个账单 id。"""
    if not bills:
        return 1

    return max(int(bill.get("id", 0)) for bill in bills) + 1


def find_bill(bills, bill_id):
    """按 id 查找账单，找不到时返回 None。"""
    for bill in bills:
        if bill.get("id") == bill_id:
            return bill

    return None


def input_bill_id(prompt):
    """读取账单 ID，并统一处理非数字输入。"""
    try:
        return int(input(prompt).strip())
    except ValueError:
        print("账单 ID 必须是数字。")
        return None


def input_bill_type(prompt, old_value=None):
    """读取收入/支出类型；编辑时允许直接回车保留原值。"""
    value = input(prompt).strip()
    if not value and old_value is not None:
        return old_value

    if value not in VALID_TYPES:
        print("账单类型只能填写：收入 或 支出。")
        return None

    return value


def input_amount(prompt, old_value=None):
    """读取金额；支持小数，编辑时允许直接回车保留原值。"""
    value = input(prompt).strip()
    if not value and old_value is not None:
        return old_value

    try:
        amount = float(value)
    except ValueError:
        print("金额必须是数字。")
        return None

    if amount <= 0:
        print("金额必须大于 0。")
        return None

    # 输入 12 时保存为整数 12，输入 12.5 时保存为小数 12.5。
    return int(amount) if amount.is_integer() else amount


def input_required_text(prompt, field_name, old_value=None):
    """读取必填文本；编辑时直接回车表示保留原值。"""
    value = input(prompt).strip()
    if not value and old_value is not None:
        return old_value

    if not value:
        print(f"{field_name}不能为空。")
        return None

    return value


def input_category(prompt, old_value=None):
    """读取账单类别，并限制在固定的几个常用类别内。"""
    value = input(prompt).strip()
    if not value and old_value is not None:
        return old_value

    if value not in VALID_CATEGORIES:
        print(f"类别只能填写：{'、'.join(VALID_CATEGORIES)}。")
        return None

    return value


def input_note(prompt, old_value=None):
    """备注为空时统一保存为“无备注”；编辑时回车表示保留原备注。"""
    note = input(prompt).strip()
    if not note and old_value is not None:
        return old_value

    return note or DEFAULT_NOTE


def format_amount(amount):
    """展示金额时去掉无意义的 .0。"""
    if isinstance(amount, float) and amount.is_integer():
        return int(amount)
    return amount


def print_bill(bill):
    """统一账单展示格式，避免多个函数里重复拼接字符串。"""
    print(
        f"[{bill['id']}] "
        f"{bill['type']}  "
        f"{format_amount(bill['amount'])}  "
        f"{bill['category']}  "
        f"{bill.get('note') or DEFAULT_NOTE}  "
        f"{bill['created_at']}"
    )


def show_menu():
    print()
    print("===== 个人记账本 =====")
    print("1. 添加账单")
    print("2. 查看所有账单")
    print("3. 查看收入")
    print("4. 查看支出")
    print("5. 按收入/支出查看")
    print("6. 修改账单")
    print("7. 删除账单")
    print("8. 退出")


def add_bill(bills):
    bill_type = input_bill_type("请输入账单类型（收入/支出）：")
    if bill_type is None:
        return

    amount = input_amount("请输入账单金额：")
    if amount is None:
        return

    category = input_category(f"请输入此账单的类别（{'、'.join(VALID_CATEGORIES)}）：")
    if category is None:
        return

    note = input_note("请输入备注（不填默认为无备注）：")

    bill = {
        "id": get_next_id(bills),
        "type": bill_type,
        "amount": amount,
        "category": category,
        "note": note,
        "created_at": datetime.now().strftime(TIME_FORMAT),
    }

    bills.append(bill)
    save_bills(bills)
    print(f"账单已添加，ID 为：{bill['id']}")


def show_all_bills(bills):
    if not bills:
        print("当前没有账单。")
        return

    for bill in bills:
        print_bill(bill)


def show_income(bills):
    total = sum(bill["amount"] for bill in bills if bill.get("type") == "收入")
    print(f"您的总收入为：{format_amount(total)}")


def show_expend(bills):
    total = sum(bill["amount"] for bill in bills if bill.get("type") == "支出")
    print(f"您的总支出为：{format_amount(total)}")


def show_bills_by_type(bills):
    bill_type = input("请输入账单类型（收入/支出）：").strip()
    if bill_type not in VALID_TYPES:
        print("账单类型只能填写：收入 或 支出。")
        return

    matched_bills = [bill for bill in bills if bill.get("type") == bill_type]
    if not matched_bills:
        print("没有找到这个类型的账单。")
        return

    for bill in matched_bills:
        print_bill(bill)


def edit_bill(bills):
    bill_id = input_bill_id("请输入要修改的账单 ID：")
    if bill_id is None:
        return

    bill = find_bill(bills, bill_id)
    if bill is None:
        print("没有找到这个账单。")
        return

    print("当前账单：")
    print_bill(bill)
    print("开始修改：除 id 和时间外均可更改；直接回车表示保留原值。")

    new_type = input_bill_type(f"新类型（收入/支出，当前：{bill['type']}）：", bill["type"])
    if new_type is None:
        return

    new_amount = input_amount(f"新金额（当前：{format_amount(bill['amount'])}）：", bill["amount"])
    if new_amount is None:
        return

    new_category = input_category(
        f"新类别（当前：{bill['category']}，可选：{'、'.join(VALID_CATEGORIES)}）：",
        bill["category"],
    )
    if new_category is None:
        return

    new_note = input_note(f"新备注（当前：{bill.get('note') or DEFAULT_NOTE}）：", bill.get("note") or DEFAULT_NOTE)

    new_values = {
        "type": new_type,
        "amount": new_amount,
        "category": new_category,
        "note": new_note,
    }

    old_values = {
        "type": bill.get("type"),
        "amount": bill.get("amount"),
        "category": bill.get("category"),
        "note": bill.get("note") or DEFAULT_NOTE,
    }

    # 只有账单内容发生变化时，才把时间更新为本次修改时间。
    if new_values == old_values:
        print("没有修改任何数据。")
        return

    bill.update(new_values)
    bill["created_at"] = datetime.now().strftime(TIME_FORMAT)

    save_bills(bills)
    print("账单已修改。")


def delete_bill(bills):
    bill_id = input_bill_id("请输入要删除的账单 ID：")
    if bill_id is None:
        return

    bill = find_bill(bills, bill_id)
    if bill is None:
        print("没有找到这个账单。")
        return

    confirm = input(f"确定删除账单「{bill['id']}」吗？（y/n）：").strip().lower()
    if confirm != "y":
        print("已取消删除。")
        return

    bills.remove(bill)
    save_bills(bills)
    print("账单已删除。")


def main():
    bills = load_bills()
    show_menu()

    while True:
        choice = input("请选择你的操作：").strip()

        match choice:
            case "1":
                add_bill(bills)
            case "2":
                show_all_bills(bills)
            case "3":
                show_income(bills)
            case "4":
                show_expend(bills)
            case "5":
                show_bills_by_type(bills)
            case "6":
                edit_bill(bills)
            case "7":
                delete_bill(bills)
            case "8":
                print("程序已退出！")
                break
            case _:
                print("无效输入，请重新输入。")


if __name__ == "__main__":
    main()
