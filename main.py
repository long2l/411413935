from __future__ import annotations

from datetime import datetime, timedelta

from parking import SmartParkingLot


def parse_simulated_exit_time(prompt_text: str) -> datetime | None:
    """讀取模擬經過分鐘數；直接按 Enter 則使用系統現在時間。"""
    raw = input(prompt_text).strip()
    if not raw:
        return None
    try:
        minutes = int(raw)
    except ValueError:
        print("輸入非整數，改用目前系統時間。")
        return None
    return datetime.now() + timedelta(minutes=minutes)


def print_menu() -> None:
    print("\n=== 智慧停車場系統（鍵盤模擬 Webcam）===")
    print("1. 偵測車牌入場")
    print("2. 偵測車牌出場並結算")
    print("3. 查看目前在場車輛")
    print("4. 查看歷史結算紀錄")
    print("5. 匯出歷史紀錄為 CSV")
    print("0. 離開系統")


def main() -> None:
    lot = SmartParkingLot(free_minutes=15, rate_per_hour=40, daily_max=240)

    while True:
        print_menu()
        choice = input("請選擇功能：").strip()

        if choice == "1":
            plate = input("請輸入車牌（模擬 Webcam）：")
            _, message = lot.enter_car(plate)
            print(message)

        elif choice == "2":
            plate = input("請輸入出場車牌（模擬 Webcam）：")
            simulated_exit = parse_simulated_exit_time(
                "模擬幾分鐘後出場（直接 Enter 用現在時間）："
            )
            _, message = lot.exit_car(plate, exit_time=simulated_exit)
            print(message)

        elif choice == "3":
            if not lot.active_cars:
                print("目前場內無車輛。")
            else:
                print(f"在場車輛數：{len(lot.active_cars)}")
                for plate, entry_time in lot.active_cars.items():
                    print(f"  - {plate}｜入場：{entry_time}")

        elif choice == "4":
            if not lot.history:
                print("尚無歷史結算紀錄。")
            else:
                total_fee = sum(int(item.get("fee", 0)) for item in lot.history)
                for item in lot.history:
                    print(
                        f"  - {item['plate']}｜{item['entry_time']} ~ {item['exit_time']}"
                        f"｜{item['minutes']} 分｜${item['fee']}"
                    )
                print(f"累計營收：${total_fee}")

        elif choice == "5":
            output_path = lot.export_history_csv()
            print(f"已匯出至：{output_path}")

        elif choice == "0":
            print("系統結束。")
            break

        else:
            print("無效選項，請重新輸入。")


if __name__ == "__main__":
    main()
