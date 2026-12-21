"""Lịch hẹn khám trong ngày của Vinmec: hai giải pháp cùng giao diện, đổi giải pháp giữa chừng, đo so sánh."""
import random
import timeit


def check_code(code):
    """Có sẵn. Mã hẹn dạng VM và 4 chữ số; trả mã viết hoa."""
    c = code.strip().upper()
    if len(c) != 6 or c[:2] != "VM" or not c[2:].isdigit():
        raise ValueError("Mã hẹn phải có dạng VM và 4 chữ số")
    return c


def check_time(text):
    """Có sẵn. Giờ khám HH:MM từ 07:00 đến 17:00."""
    t = text.strip()
    if not (len(t) == 5 and t[2] == ":" and t[:2].isdigit() and t[3:].isdigit()) or int(t[3:]) > 59 \
            or not "07:00" <= t <= "17:00":
        raise ValueError("Giờ khám phải có dạng HH:MM từ 07:00 đến 17:00")
    return t


class ScheduleV1:
    """Giải pháp 1: thêm vào cuối rồi xếp lại cả lịch. Lỗi: mã sai, mã trùng ("Mã hẹn đã có: <mã>"), giờ sai, lịch trống ("Không còn lịch hẹn")."""

    def __init__(self, items=()):
        self._items = list(items)
        self._used_codes = {code for _, code in self._items}

    def _validate(self, code, time_text):
        code = check_code(code)
        if code in self._used_codes:
            raise ValueError(f"Mã hẹn đã có: {code}")
        try:
            time = check_time(time_text)
        except ValueError:
            raise ValueError("Giờ khám phải có dạng HH:MM từ 07:00 đến 17:00") from None
        return time, code

    def add(self, code, time_text):
        """Thêm lịch hẹn; trả vị trí (đếm từ 1) của lịch hẹn trong lịch đã xếp."""
        item = self._validate(code, time_text)
        self._items.append(item)
        n = len(self._items)
        for i in range(n - 1):
            smallest = i
            for j in range(i + 1, n):
                if self._items[j] < self._items[smallest]:
                    smallest = j
            self._items[i], self._items[smallest] = self._items[smallest], self._items[i]
        self._used_codes.add(item[1])
        return self._items.index(item) + 1

    def pop_next(self):
        """Lấy ra lịch hẹn sớm nhất; trả (giờ, mã)."""
        if not self._items:
            raise ValueError("Không còn lịch hẹn")
        return self._items.pop(0)

    def snapshot(self):
        """List (giờ, mã) theo thứ tự khám (bản chép)."""
        return self._items.copy()


class ScheduleV2(ScheduleV1):
    """Giải pháp 2: cùng giao diện ScheduleV1, nhưng không được xếp lại cả lịch ở mỗi lần thêm."""

    def add(self, code, time_text):
        """Thêm lịch hẹn; trả vị trí (đếm từ 1) của lịch hẹn trong lịch đã xếp."""
        item = self._validate(code, time_text)
        self._items.append(item)
        i = len(self._items) - 1
        while i > 0 and item < self._items[i - 1]:
            self._items[i] = self._items[i - 1]
            i -= 1
        self._items[i] = item
        self._used_codes.add(item[1])
        return i + 1


def switch(schedule, which):
    """Tạo lịch của giải pháp which ("1" hoặc "2") với đúng dữ liệu hiện có."""
    if which not in ("1", "2"):
        raise ValueError("Giải pháp phải là 1 hoặc 2")
    kind = ScheduleV1 if which == "1" else ScheduleV2
    new_schedule = kind(schedule.snapshot())
    new_schedule._used_codes = schedule._used_codes.copy()
    return new_schedule


def make_schedule(kind=ScheduleV2):
    """Có sẵn. Lịch mẫu 4 lịch hẹn."""
    s = kind()
    for code, time in (("VM1001", "08:30"), ("VM1002", "07:45"), ("VM1003", "10:15"), ("VM1004", "08:30")):
        s.add(code, time)
    return s


def benchmark(sizes=(100, 200, 400)):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2): thêm n lịch hẹn ngẫu nhiên (hạt giống 7)."""
    result = []
    for n in sizes:
        rng = random.Random(7)
        data = [
            (f"VM{i:04d}", f"{rng.randint(7, 16):02d}:{rng.randint(0, 59):02d}")
            for i in range(n)
        ]

        def fill(kind):
            schedule = kind()
            for code, time in data:
                schedule.add(code, time)

        v1_ms = timeit.timeit(lambda: fill(ScheduleV1), number=1) * 1000
        v2_ms = timeit.timeit(lambda: fill(ScheduleV2), number=1) * 1000
        result.append((n, v1_ms, v2_ms))
    return result
