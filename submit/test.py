import subprocess
import time
import random
import os

# ================= CẤU HÌNH HỆ THỐNG CHẤM =================
CPP_FILE = "25120405.cpp"  # Tên file mã nguồn C++ của bạn
EXE_FILE = "./25120405"
INPUT_FILE = "input.txt"
OUTPUT_FILE = "output.txt"
TIME_LIMIT = 2.0  # Giới hạn thời gian mỗi test (giây)
P = 30.0  # Điểm suy yếu sau mỗi trận thắng
# ==========================================================

GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
MAGENTA = "\033[95m"
CYAN = "\033[96m"
BOLD = "\033[1m"
RESET = "\033[0m"


# ==================== BỘ GIẢI CHUẨN (ORACLE) ====================
class Soldier:
    def __init__(
        self, code: str, attack: float, defense: float, equipped: bool, strength: int
    ):
        self.code = code
        self.attack = float(attack)
        self.defense = float(defense)
        self.equipped = equipped
        self.strength = int(strength)

    def type_code(self) -> str:
        raise NotImplementedError

    def attack_factor(self) -> float:
        return 1.0

    def defense_factor(self) -> float:
        return 1.0

    def apply_general(self, h: float):
        atk_f = self.attack_factor() if self.equipped else 1.0
        def_f = self.defense_factor() if self.equipped else 1.0
        self.attack *= atk_f * h
        self.defense *= def_f * h

    def beats(self, other: "Soldier") -> bool:
        return self.defense > other.attack and self.attack >= other.defense

    def weaken(self, p: float):
        self.attack = max(0.0, self.attack - p)
        self.defense = max(0.0, self.defense - p)

    def to_string(self) -> str:
        return f"{self.type_code()} {self.code} {self.attack:.2f} {self.defense:.2f} {'YES' if self.equipped else 'NO'} {self.strength}"


class Valiant(Soldier):
    def type_code(self) -> str:
        return "V"

    def defense_factor(self) -> float:
        return 2.0


class Archer(Soldier):
    def type_code(self) -> str:
        return "A"

    def attack_factor(self) -> float:
        return 1.5


class Knight(Soldier):
    def type_code(self) -> str:
        return "K"

    def attack_factor(self) -> float:
        return 3.0

    def defense_factor(self) -> float:
        return 3.0


class General(Soldier):
    def __init__(
        self,
        code: str,
        attack: float,
        defense: float,
        equipped: bool,
        strength: int,
        experience: float,
    ):
        super().__init__(code, attack, defense, equipped, strength)
        self.experience = float(experience)

    def type_code(self) -> str:
        return "AG"

    def army_factor(self) -> float:
        if self.experience == 0:
            return 0.5
        elif 0 < self.experience <= 2:
            return 1.0
        elif 2 < self.experience <= 5:
            return 1.5
        elif self.experience > 5:
            return 2.0
        return 0.0

    def to_string(self) -> str:
        return f"{super().to_string()} {self.experience:.2f}"


class Army:
    def __init__(self, name: str, general: General, soldiers: list[Soldier]):
        self.name = name
        self.general = general
        self.soldiers = soldiers
        h = self.general.army_factor()
        for s in self.soldiers:
            s.apply_general(h)

    def size(self) -> int:
        return len(self.soldiers) + 1

    def print_lines(self) -> list[str]:
        return [f"{self.name} {self.size()}", self.general.to_string()] + [
            s.to_string() for s in self.soldiers
        ]


def solve_oracle(first: Army, second: Army) -> list[str]:
    out = first.print_lines() + second.print_lines() + ["BATTLE"]
    n1, n2 = first.size(), second.size()
    idx1, idx2 = 0, 0
    duel = 1

    while True:
        if n1 == 0 and n2 == 0:
            out.extend(["RESULT", "DRAW"])
            break
        elif n1 > 0 and n2 == 0:
            out.extend(["RESULT", f"{first.name} Win", first.general.to_string()])
            for j in range(idx1, len(first.soldiers)):
                out.append(first.soldiers[j].to_string())
            break
        elif n1 == 0 and n2 > 0:
            out.extend(["RESULT", f"{second.name} Win", second.general.to_string()])
            for j in range(idx2, len(second.soldiers)):
                out.append(second.soldiers[j].to_string())
            break

        t1 = first.soldiers[idx1] if idx1 < len(first.soldiers) else first.general
        t2 = second.soldiers[idx2] if idx2 < len(second.soldiers) else second.general

        prefix = f"DUEL {duel} {t1.code} {t2.code} "
        if t1.beats(t2):
            n2 -= 1
            idx2 += 1
            t1.weaken(P)
            out.append(f"{prefix}A {t1.attack:.2f} {t1.defense:.2f}")
        elif t2.beats(t1):
            n1 -= 1
            idx1 += 1
            t2.weaken(P)
            out.append(f"{prefix}B {t2.attack:.2f} {t2.defense:.2f}")
        elif t1.strength > t2.strength:
            n2 -= 1
            idx2 += 1
            t1.weaken(P)
            out.append(f"{prefix}A {t1.attack:.2f} {t1.defense:.2f}")
        elif t1.strength < t2.strength:
            n1 -= 1
            idx1 += 1
            t2.weaken(P)
            out.append(f"{prefix}B {t2.attack:.2f} {t2.defense:.2f}")
        else:
            n1 -= 1
            n2 -= 1
            idx1 += 1
            idx2 += 1
            out.append(f"{prefix}NONE")
        duel += 1

    return out


# ==================== BỘ SINH 100 TEST CASES (N <= 1000) ====================
def build_army(name: str, gen_tuple: tuple, sol_tuples: list[tuple]):
    n = len(sol_tuples) + 1
    g_code, g_atk, g_def, g_eq, g_str, g_exp = gen_tuple
    general = General(g_code, g_atk, g_def, g_eq, g_str, g_exp)
    lines = [
        f"{name} {n}",
        f"AG {g_code} {g_atk} {g_def} {'YES' if g_eq else 'NO'} {g_str} {g_exp}",
    ]

    soldiers = []
    for s_type, s_code, s_atk, s_def, s_eq, s_str in sol_tuples:
        if s_type == "V":
            soldiers.append(Valiant(s_code, s_atk, s_def, s_eq, s_str))
        elif s_type == "A":
            soldiers.append(Archer(s_code, s_atk, s_def, s_eq, s_str))
        elif s_type == "K":
            soldiers.append(Knight(s_code, s_atk, s_def, s_eq, s_str))
        lines.append(
            f"{s_type} {s_code} {s_atk} {s_def} {'YES' if s_eq else 'NO'} {s_str}"
        )

    return lines, Army(name, general, soldiers)


def gen_soldiers(
    rng: random.Random,
    prefix: str,
    count: int,
    types=("V", "A", "K"),
    atk_r=(10, 200),
    def_r=(10, 200),
    str_r=(10, 100),
    eq_prob=0.5,
    is_float=False,
):
    res = []
    for i in range(1, count + 1):
        t = rng.choice(types)
        if is_float:
            atk = round(rng.uniform(*atk_r), 2)
            df = round(rng.uniform(*def_r), 2)
        else:
            atk = rng.randint(*atk_r)
            df = rng.randint(*def_r)
        eq = rng.random() < eq_prob
        st = rng.randint(*str_r)
        res.append((t, f"{prefix}{i}", atk, df, eq, st))
    return res


def generate_100_tests() -> list[tuple[str, int, list[str], list[str]]]:
    fixed_rng = random.Random(2026)  # Cố định cho 40 test bẫy biên
    live_rng = random.Random()  # Ngẫu nhiên mới mỗi lần chạy cho 60 test sau
    tests = []

    def add_test(desc: str, a_data: tuple, b_data: tuple):
        lines_a, army_a = a_data
        lines_b, army_b = b_data
        n_max = max(army_a.size(), army_b.size())
        tests.append((desc, n_max, lines_a + lines_b, solve_oracle(army_a, army_b)))

    # --- NHÓM 1 (Test 01-05): Đề mẫu & Quy mô biên cơ bản ---
    add_test(
        "De mau (DRAW)",
        build_army(
            "Lien Minh",
            ("LM", 90, 0, True, 40, 0),
            [("K", "L1", 50, 50, True, 30), ("A", "L2", 1000, 0, False, 25)],
        ),
        build_army(
            "Dong Minh",
            ("DM", 90, 0, False, 40, 6),
            [("V", "M1", 5, 5, False, 10), ("K", "M2", 70, 70, True, 25)],
        ),
    )

    add_test(
        "N=1 vs N=1 (2 Tuong solo)",
        build_army("Alpha", ("AG", 100, 100, True, 50, 10), []),
        build_army("Beta", ("BG", 80, 90, False, 99, 0), []),
    )

    add_test(
        "N=1 vs N=1 (2 Tuong hoa DRAW)",
        build_army("Same A", ("AG", 75, 75, True, 40, 3), []),
        build_army("Same B", ("BG", 75, 75, False, 40, 3), []),
    )

    add_test(
        "N=1 vs N=1000 (1 Tuong chap 1000)",
        build_army("God General", ("GG", 20000, 20000, True, 999, 10), []),
        build_army(
            "Thousand",
            ("TG", 10, 10, False, 5, 0),
            gen_soldiers(fixed_rng, "T", 999, atk_r=(1, 15), def_r=(1, 15)),
        ),
    )

    add_test(
        "Ten doi dai nhieu tu",
        build_army(
            "Dai Quan Doan Anh Sang Toi Cao",
            ("LG", 150, 150, True, 80, 6),
            gen_soldiers(fixed_rng, "L", 10),
        ),
        build_army(
            "Binh Doan Bong Toi Vinh Hang",
            ("DG", 100, 100, True, 50, 1),
            gen_soldiers(fixed_rng, "D", 10),
        ),
    )

    # --- NHÓM 2 (Test 06-10): Bẫy dấu > và >= trong hàm beats() ---
    add_test(
        "beats(): def == other.atk (False)",
        build_army(
            "EqDef A", ("AG", 100, 100, False, 50, 1), [("K", "A1", 60, 50, False, 10)]
        ),
        build_army(
            "EqDef B", ("BG", 100, 100, False, 50, 1), [("K", "B1", 50, 50, False, 90)]
        ),
    )

    add_test(
        "beats(): def > atk & atk == def (True)",
        build_army(
            "Strict A", ("AG", 100, 100, False, 50, 1), [("V", "A1", 50, 51, False, 10)]
        ),
        build_army(
            "Strict B", ("BG", 100, 100, False, 50, 1), [("V", "B1", 50, 50, False, 90)]
        ),
    )

    add_test(
        "beats(): Glass cannon (atk cao def 0)",
        build_army(
            "Glass A", ("AG", 100, 100, False, 50, 1), [("A", "A1", 999, 0, False, 20)]
        ),
        build_army(
            "Glass B", ("BG", 100, 100, False, 50, 1), [("A", "B1", 1, 1, False, 30)]
        ),
    )

    add_test(
        "beats(): Turtle (atk 0 def cao)",
        build_army(
            "Turtle A", ("AG", 100, 100, False, 50, 1), [("V", "A1", 0, 999, False, 20)]
        ),
        build_army(
            "Turtle B", ("BG", 100, 100, False, 50, 1), [("V", "B1", 1, 1, False, 30)]
        ),
    )

    add_test(
        "beats(): Hoan doi cong thu sat nut",
        build_army(
            "Swap A",
            ("AG", 50, 50, False, 20, 1),
            [("K", f"A{i}", 40 + i, 41 + i, False, 10) for i in range(1, 20)],
        ),
        build_army(
            "Swap B",
            ("BG", 50, 50, False, 20, 1),
            [("K", f"B{i}", 41 + i, 40 + i, False, 50) for i in range(1, 20)],
        ),
    )

    # --- NHÓM 3 (Test 11-15): Bẫy suy yếu weaken(15) chạm đáy 0.00 ---
    add_test(
        "weaken(): Def ve 0.00 roi thua nguoc",
        build_army(
            "Asym A", ("AG", 50, 50, False, 10, 1), [("A", "A1", 200, 20, False, 50)]
        ),
        build_army(
            "Asym B",
            ("BG", 50, 50, False, 10, 1),
            [
                ("V", "B1", 5, 5, False, 10),
                ("V", "B2", 5, 5, False, 10),
                ("V", "B3", 0, 180, False, 10),
            ],
        ),
    )

    add_test(
        "weaken(): Ca cong & thu cham 0.00",
        build_army(
            "ZeroOut A",
            ("AG", 100, 100, False, 99, 1),
            [("K", "A1", 25, 25, False, 99)],
        ),
        build_army(
            "ZeroOut B",
            ("BG", 100, 100, False, 99, 1),
            [
                ("V", "B1", 10, 10, False, 1),
                ("V", "B2", 10, 10, False, 1),
                ("V", "B3", 0, 0, False, 1),
            ],
        ),
    )

    add_test(
        "weaken(): Giam dan qua 15 hiep",
        build_army(
            "Decay A",
            ("AG", 300, 300, False, 80, 1),
            [("K", "A1", 220, 220, False, 80)],
        ),
        build_army(
            "Decay B",
            ("BG", 300, 300, False, 80, 1),
            [("V", f"B{i}", i * 12, i * 12, False, 40) for i in range(1, 20)],
        ),
    )

    add_test(
        "weaken(): Chi so le 7.50 tru 15 -> 0.00",
        build_army(
            "FracZero A", ("AG", 20, 20, False, 50, 0), [("A", "A1", 3, 3, True, 50)]
        ),
        build_army(
            "FracZero B",
            ("BG", 20, 20, False, 50, 0),
            [("V", "B1", 1, 1, False, 10), ("V", "B2", 0, 0, False, 10)],
        ),
    )

    add_test(
        "weaken(): Ca 2 doi cung ve 0 -> NONE",
        build_army(
            "BothZero A",
            ("AG", 10, 10, False, 30, 1),
            [("K", "A1", 14, 14, False, 50), ("K", "A2", 14, 14, False, 30)],
        ),
        build_army(
            "BothZero B",
            ("BG", 10, 10, False, 30, 1),
            [("K", "B1", 10, 10, False, 10), ("K", "B2", 14, 14, False, 30)],
        ),
    )

    # --- NHÓM 4 (Test 16-20): Raid Boss & Kiệt sức quy mô lớn (N <= 1000) ---
    add_test(
        "Raid Boss: 1 linh can 999 linh",
        build_army(
            "OneMan",
            ("OG", 50000, 50000, True, 999, 10),
            [("K", "O1", 10000, 10000, True, 999)],
        ),
        build_army(
            "Horde",
            ("HG", 5, 5, False, 1, 0),
            [("V", f"H{i}", 1, 1, False, 1) for i in range(1, 1000)],
        ),
    )

    add_test(
        "Raid Boss: Kiet suc o hiep ~495",
        build_army(
            "Exhaust A",
            ("EA", 100, 100, False, 10, 6),
            [("K", "E1", 1500, 1500, True, 50)],
        ),
        build_army(
            "Wave B",
            ("EB", 500, 500, True, 90, 2),
            [("V", f"W{i}", 80, 80, False, 80) for i in range(1, 700)],
        ),
    )

    add_test(
        "Marathon: 1000 vs 1000 toan NONE",
        build_army(
            "Clone A",
            ("CA", 50, 50, False, 42, 1),
            [("K", f"A{i}", 50, 50, False, 42) for i in range(1, 1000)],
        ),
        build_army(
            "Clone B",
            ("CB", 50, 50, False, 42, 1),
            [("K", f"B{i}", 50, 50, False, 42) for i in range(1, 1000)],
        ),
    )

    add_test(
        "Marathon: 1000 vs 999 toan NONE",
        build_army(
            "Clone1000",
            ("CA", 50, 50, False, 42, 1),
            [("A", f"A{i}", 50, 50, False, 42) for i in range(1, 1000)],
        ),
        build_army(
            "Clone999",
            ("CB", 50, 50, False, 42, 1),
            [("A", f"B{i}", 50, 50, False, 42) for i in range(1, 999)],
        ),
    )

    add_test(
        "Marathon: 1999 hiep dan xen 1-1",
        build_army(
            "Alt A",
            ("AA", 500, 500, False, 99, 1),
            [
                ("K", f"A{i}", 100, 100, False, 90 if i % 2 == 1 else 10)
                for i in range(1, 1000)
            ],
        ),
        build_army(
            "Alt B",
            ("AB", 400, 400, False, 10, 1),
            [
                ("K", f"B{i}", 100, 100, False, 10 if i % 2 == 1 else 90)
                for i in range(1, 1000)
            ],
        ),
    )

    # --- NHÓM 5 (Test 21-25): Tướng (AG) trực tiếp chiến đấu & sống sót ---
    add_test(
        "AG solo: Tuong A thang va bi suy yeu",
        build_army(
            "GenWin A", ("GA", 200, 200, True, 90, 8), [("V", "A1", 10, 10, False, 10)]
        ),
        build_army(
            "GenWin B",
            ("GB", 50, 50, True, 20, 8),
            [("V", "B1", 100, 100, True, 80), ("V", "B2", 40, 40, False, 30)],
        ),
    )

    add_test(
        "AG solo: Tuong B can 5 linh cuoi",
        build_army(
            "Rush A",
            ("GA", 20, 20, False, 10, 2),
            [("A", f"A{i}", 30, 30, False, 20) for i in range(1, 6)],
        ),
        build_army(
            "Boss B", ("GB", 300, 300, True, 99, 10), [("V", "B1", 5, 5, False, 5)]
        ),
    )

    add_test(
        "AG solo: Hai Tuong cung cham 0.00 -> DRAW",
        build_army(
            "DualGen A",
            ("GA", 14, 14, False, 50, 5),
            [("K", "A1", 100, 100, False, 90)],
        ),
        build_army(
            "DualGen B",
            ("GB", 14, 14, False, 50, 5),
            [("K", "B1", 50, 50, False, 10), ("K", "B2", 5, 5, False, 10)],
        ),
    )

    add_test(
        "AG solo: Tuong khong nhan he so trang bi",
        build_army("NoBuffGen A", ("GA", 100, 100, True, 50, 10), []),
        build_army("NoBuffGen B", ("GB", 100, 100, False, 50, 0), []),
    )

    add_test(
        "AG solo: Thang sat nut chi con 1 linh + AG",
        build_army(
            "Clutch A",
            ("GA", 150, 150, True, 70, 4),
            [
                ("K", f"A{i}", 40 + i * 5, 40 + i * 5, True, 30 + i)
                for i in range(1, 10)
            ],
        ),
        build_army(
            "Clutch B",
            ("GB", 140, 140, True, 65, 4),
            [
                ("A", f"B{i}", 42 + i * 5, 38 + i * 5, True, 30 + i)
                for i in range(1, 10)
            ],
        ),
    )

    # --- NHÓM 6 (Test 26-40): Biên kinh nghiệm h0 & Làm tròn thập phân ---
    exp_pairs = [
        (0.0, 0.01, "Bien exp 0 vs 0.01"),
        (1.99, 2.0, "Bien exp 1.99 vs 2.0"),
        (2.0, 2.01, "Bien exp 2.0 vs 2.01"),
        (4.99, 5.0, "Bien exp 4.99 vs 5.0"),
        (5.0, 5.01, "Bien exp 5.0 vs 5.01"),
    ]
    for idx_e, (e1, e2, label) in enumerate(exp_pairs, start=1):
        add_test(
            label,
            build_army(
                f"ExpA{idx_e}",
                ("GA", 80, 80, True, 40, e1),
                [("K", "A1", 30, 30, True, 30), ("A", "A2", 30, 30, True, 30)],
            ),
            build_army(
                f"ExpB{idx_e}",
                ("GB", 80, 80, True, 40, e2),
                [("K", "B1", 30, 30, True, 30), ("A", "B2", 30, 30, True, 30)],
            ),
        )

    # 10 test số thực thập phân lẻ (.125, .375, .625, .875)
    for idx_f in range(1, 11):
        add_test(
            f"Lam tron so le #{idx_f:02d}",
            build_army(
                f"FloatA{idx_f}",
                ("GA", 33.33, 17.77, True, 25, 0),
                gen_soldiers(
                    fixed_rng,
                    "FA",
                    15,
                    atk_r=(1, 50),
                    def_r=(1, 50),
                    eq_prob=0.8,
                    is_float=True,
                ),
            ),
            build_army(
                f"FloatB{idx_f}",
                ("GB", 31.11, 19.99, False, 25, 6),
                gen_soldiers(
                    fixed_rng,
                    "FB",
                    15,
                    atk_r=(1, 50),
                    def_r=(1, 50),
                    eq_prob=0.8,
                    is_float=True,
                ),
            ),
        )

    # --- NHÓM 7 (Test 41-100): 60 Test ngẫu nhiên đa dạng (N từ 5 đến 1000) ---
    archetypes = [
        ("Balanced", ("V", "A", "K"), (20, 180), (20, 180), 0.5, False),
        ("ArcherRush", ("A", "A", "K"), (50, 250), (5, 60), 0.7, False),
        ("ValiantWall", ("V", "V", "K"), (5, 60), (50, 250), 0.7, False),
        ("KnightElite", ("K",), (40, 200), (40, 200), 0.9, False),
        ("UnarmedMob", ("V", "A", "K"), (30, 150), (30, 150), 0.0, False),
        ("DecimalChaos", ("V", "A", "K"), (10, 200), (10, 200), 0.6, True),
    ]

    for t_idx in range(41, 101):
        # Phân bổ N trải đều từ nhỏ tới max 1000
        if t_idx <= 55:
            n_a = live_rng.randint(5, 50)
            n_b = live_rng.randint(5, 50)
        elif t_idx <= 75:
            n_a = live_rng.randint(51, 300)
            n_b = live_rng.randint(51, 300)
        elif t_idx <= 90:
            n_a = live_rng.randint(301, 800)
            n_b = live_rng.randint(301, 800)
        else:
            n_a = 1000
            n_b = 1000

        arch_a = live_rng.choice(archetypes)
        arch_b = live_rng.choice(archetypes)

        g_a = (
            "GA",
            live_rng.randint(50, 400),
            live_rng.randint(50, 400),
            live_rng.choice([True, False]),
            live_rng.randint(10, 150),
            live_rng.choice([0, 0.5, 1.5, 2, 3.5, 5, 6, 9]),
        )
        g_b = (
            "GB",
            live_rng.randint(50, 400),
            live_rng.randint(50, 400),
            live_rng.choice([True, False]),
            live_rng.randint(10, 150),
            live_rng.choice([0, 0.5, 1.5, 2, 3.5, 5, 6, 9]),
        )

        sols_a = gen_soldiers(
            live_rng,
            "L",
            n_a - 1,
            arch_a[1],
            arch_a[2],
            arch_a[3],
            (1, 120),
            arch_a[4],
            arch_a[5],
        )
        sols_b = gen_soldiers(
            live_rng,
            "M",
            n_b - 1,
            arch_b[1],
            arch_b[2],
            arch_b[3],
            (1, 120),
            arch_b[4],
            arch_b[5],
        )

        add_test(
            f"Mix {arch_a[0]} vs {arch_b[0]}",
            build_army("Lien Minh", g_a, sols_a),
            build_army("Dong Minh", g_b, sols_b),
        )

    assert len(tests) == 100, f"Expected 100 tests, got {len(tests)}"
    return tests


# ==================== TRÌNH CHẠY VÀ CHẤM ĐIỂM ====================
def main():
    print(
        f"{BOLD}{CYAN}=== HỆ THỐNG CHẤM TEST TỰ ĐỘNG (100 TEST CASES | N <= 1000) ==={RESET}"
    )
    print(f"Đang biên dịch {CPP_FILE}...")

    compile_proc = subprocess.run(
        ["g++", "-O2", "-std=c++17", CPP_FILE, "-o", EXE_FILE],
        capture_output=True,
        text=True,
    )
    if compile_proc.returncode != 0:
        print(f"{BOLD}{RED}[CE] LỖI BIÊN DỊCH (Compilation Error):{RESET}")
        print(compile_proc.stderr)
        return

    print(f"{GREEN}Biên dịch thành công! Đang sinh 100 bộ test...{RESET}\n")
    tests = generate_100_tests()

    print(
        f"{'TEST':<9} | {'N':>5} | {'MÔ TẢ KỊCH BẢN':<36} | {'TRẠNG THÁI':<10} | {'THỜI GIAN':>10}"
    )
    print("-" * 83)

    passed = 0
    times_ms = []
    first_fail_info = None

    for idx, (desc, n_val, in_lines, exp_lines) in enumerate(tests, start=1):
        with open(INPUT_FILE, "w", encoding="utf-8") as f:
            f.write("\n".join(in_lines) + "\n")

        if os.path.exists(OUTPUT_FILE):
            os.remove(OUTPUT_FILE)

        start_t = time.perf_counter()
        try:
            proc = subprocess.run(
                [EXE_FILE], timeout=TIME_LIMIT, capture_output=True, text=True
            )
            elapsed_ms = (time.perf_counter() - start_t) * 1000.0
            times_ms.append(elapsed_ms)

            if proc.returncode != 0:
                verdict = f"{MAGENTA}RE ({proc.returncode}){RESET}"
                if not first_fail_info:
                    first_fail_info = (
                        idx,
                        desc,
                        f"Runtime Error (Exit code {proc.returncode})",
                        in_lines,
                        [],
                        exp_lines,
                    )
            elif not os.path.exists(OUTPUT_FILE):
                verdict = f"{RED}NO OUT{RESET}"
                if not first_fail_info:
                    first_fail_info = (
                        idx,
                        desc,
                        f"Không tìm thấy file {OUTPUT_FILE}",
                        in_lines,
                        [],
                        exp_lines,
                    )
            else:
                with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
                    actual_lines = [line.rstrip("\r\n") for line in f.readlines()]
                while actual_lines and actual_lines[-1] == "":
                    actual_lines.pop()

                if actual_lines == exp_lines:
                    verdict = f"{GREEN}{BOLD}AC{RESET}"
                    passed += 1
                else:
                    verdict = f"{RED}{BOLD}WA{RESET}"
                    if not first_fail_info:
                        diff_msg = f"Số dòng lệch: của bạn {len(actual_lines)} dòng vs đáp án {len(exp_lines)} dòng"
                        for line_no in range(min(len(actual_lines), len(exp_lines))):
                            if actual_lines[line_no] != exp_lines[line_no]:
                                diff_msg = (
                                    f"Sai tại dòng {line_no + 1}:\n"
                                    f"  - Của bạn : {actual_lines[line_no]}\n"
                                    f"  + Đáp án  : {exp_lines[line_no]}"
                                )
                                break
                        first_fail_info = (
                            idx,
                            desc,
                            diff_msg,
                            in_lines,
                            actual_lines,
                            exp_lines,
                        )

        except subprocess.TimeoutExpired:
            elapsed_ms = TIME_LIMIT * 1000.0
            times_ms.append(elapsed_ms)
            verdict = f"{YELLOW}{BOLD}TLE{RESET}"
            if not first_fail_info:
                first_fail_info = (
                    idx,
                    desc,
                    f"Chạy quá {TIME_LIMIT}s (Time Limit Exceeded)",
                    in_lines,
                    [],
                    exp_lines,
                )

        print(
            f"Test #{idx:03d} | {n_val:>5} | {desc:<36} | {verdict:<19} | {elapsed_ms:>7.2f} ms"
        )

    avg_time = sum(times_ms) / len(times_ms) if times_ms else 0.0
    min_time = min(times_ms) if times_ms else 0.0
    max_time = max(times_ms) if times_ms else 0.0
    total_time = sum(times_ms)

    print("-" * 83)
    color_score = GREEN if passed == len(tests) else RED
    print(
        f"{BOLD}KẾT QUẢ CHUNG CUỘC :{RESET} {color_score}{BOLD}{passed}/{len(tests)} AC{RESET}"
    )
    print(f"{BOLD}Thời gian trung bình:{RESET} {CYAN}{avg_time:.2f} ms{RESET} / test")
    print(
        f"{BOLD}Nhanh nhất / Lâu nhất:{RESET} {min_time:.2f} ms / {max_time:.2f} ms (Tổng 100 test: {total_time:.2f} ms)"
    )

    if first_fail_info:
        f_idx, f_desc, f_msg, f_in, f_act, f_exp = first_fail_info
        with open("failed_input.txt", "w", encoding="utf-8") as f:
            f.write("\n".join(f_in) + "\n")
        with open("failed_expected.txt", "w", encoding="utf-8") as f:
            f.write("\n".join(f_exp) + "\n")
        print(
            f"\n{RED}{BOLD}>>> CHI TIẾT LỖI ĐẦU TIÊN (Test #{f_idx:03d} - {f_desc}):{RESET}"
        )
        print(f_msg)
        print(
            f"{YELLOW}Đã xuất bộ test lỗi ra 'failed_input.txt' và 'failed_expected.txt' để bạn debug.{RESET}"
        )


if __name__ == "__main__":
    main()
