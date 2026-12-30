import csv
import json
import math
from datetime import datetime, timedelta
from pathlib import Path

TIME_FORMAT = "%Y-%m-%d %H:%M:%S"


class SmartParkingLot:
    """智慧停車場核心邏輯（鍵盤輸入模擬 Webcam 車牌辨識）。"""

    def __init__(
        self,
        free_minutes: int = 15,
        rate_per_hour: int = 40,
        daily_max: int = 240,
        data_file: str = "parking_data.json",
    ) -> None:
        self.free_minutes = free_minutes
        self.rate_per_hour = rate_per_hour
        self.daily_max = daily_max
        self.data_file = Path(data_file)
        self.gate_open = False
        self.active_cars: dict[str, str] = {}
        self.history: list[dict] = []
        self.load_data()

    @staticmethod
    def normalize_plate(raw_plate: str) -> str:
        """正規化車號：去前後空白、轉大寫、移除多餘空白。"""
        return "".join(raw_plate.strip().upper().split())

    def load_data(self) -> None:
        """從 JSON 載入在場車輛與歷史紀錄。"""
        if not self.data_file.exists():
            return
        try:
            raw = self.data_file.read_text(encoding="utf-8")
            data = json.loads(raw)
        except (OSError, json.JSONDecodeError):
            return

        if isinstance(data, dict):
            active = data.get("active_cars", {})
            history = data.get("history", [])
            if isinstance(active, dict):
                self.active_cars = {str(k): str(v) for k, v in active.items()}
            if isinstance(history, list):
                self.history = [item for item in history if isinstance(item, dict)]

    def save_data(self) -> None:
        """將目前狀態寫入 JSON 持久化存檔。"""
        payload = {
            "active_cars": self.active_cars,
            "history": self.history,
        }
        self.data_file.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def _operate_gate(self, label: str) -> None:
        """模擬柵門開關。"""
        self.gate_open = True
        print(f"[柵門] 開啟（{label}）")
        self.gate_open = False
        print("[柵門] 關閉")

    def enter_car(
        self,
        raw_plate: str,
        entry_time: datetime | None = None,
    ) -> tuple[bool, str]:
        """偵測車牌入場並阻擋重複入場。"""
        plate = self.normalize_plate(raw_plate)
        if not plate:
            return False, "【阻擋】車牌不可為空白。"

        if plate in self.active_cars:
            return (
                False,
                f"【阻擋重複入場】車牌 {plate} 已在場內（入場時間：{self.active_cars[plate]}）。",
            )

        now = entry_time or datetime.now()
        entry_str = now.strftime(TIME_FORMAT)
        self.active_cars[plate] = entry_str
        self.save_data()
        self._operate_gate(f"{plate} 進場")
        return True, f"【入場成功】車牌：{plate}｜入場時間：{entry_str}"

    def calculate_fee(self, duration: timedelta) -> tuple[float, int]:
        """依免費緩衝、無條件進位與當日上限計算停車費。"""
        minutes = max(0.0, duration.total_seconds() / 60)
        if minutes <= self.free_minutes:
            return round(minutes, 1), 0
        hours = math.ceil(minutes / 60)
        fee = min(hours * self.rate_per_hour, self.daily_max)
        return round(minutes, 1), fee

    def exit_car(
        self,
        raw_plate: str,
        exit_time: datetime | None = None,
    ) -> tuple[bool, str]:
        """偵測車牌出場、阻擋不在場車輛，並結算時間與金額。"""
        plate = self.normalize_plate(raw_plate)
        if not plate:
            return False, "【阻擋】車牌不可為空白。"

        if plate not in self.active_cars:
            return False, f"【阻擋不在場出場】查無車牌 {plate} 的入場紀錄。"

        entry_str = self.active_cars[plate]
        try:
            entry_dt = datetime.strptime(entry_str, TIME_FORMAT)
        except ValueError:
            return False, f"【資料錯誤】車牌 {plate} 的入場時間格式異常。"

        exit_dt = exit_time or datetime.now()
        if exit_dt < entry_dt:
            return False, "【阻擋時間異常】出場時間早於入場時間，已保留在場紀錄。"

        self.active_cars.pop(plate)
        minutes, fee = self.calculate_fee(exit_dt - entry_dt)
        exit_str = exit_dt.strftime(TIME_FORMAT)

        record = {
            "plate": plate,
            "entry_time": entry_str,
            "exit_time": exit_str,
            "minutes": minutes,
            "fee": fee,
        }
        self.history.append(record)
        self.save_data()
        self._operate_gate(f"{plate} 出場")

        return (
            True,
            f"【出場結算】車牌：{plate}｜進場：{entry_str}｜出場：{exit_str}"
            f"｜停留：{minutes} 分鐘｜應繳金額：${fee}",
        )

    def export_history_csv(self, filename: str = "parking_history.csv") -> str:
        """匯出歷史結算紀錄為 CSV。"""
        path = Path(filename)
        fieldnames = ["plate", "entry_time", "exit_time", "minutes", "fee"]
        with path.open("w", newline="", encoding="utf-8-sig") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            for row in self.history:
                writer.writerow({key: row.get(key, "") for key in fieldnames})
        return str(path.resolve())