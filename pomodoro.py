#!/usr/bin/env python3
"""ポモドーロタイマー — ターミナルで動くシンプルな集中/休憩タイマー"""

import time
import sys
import os
import subprocess
from datetime import datetime

# ─── 設定 ───────────────────────────────────────────────
WORK_MINUTES = 25
SHORT_BREAK_MINUTES = 5
LONG_BREAK_MINUTES = 15
LONG_BREAK_AFTER = 4  # ポモドーロ何回ごとに長い休憩を入れるか

# ─── カラー定義 ─────────────────────────────────────────
RED    = "\033[91m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
BLUE   = "\033[94m"
CYAN   = "\033[96m"
BOLD   = "\033[1m"
DIM    = "\033[2m"
RESET  = "\033[0m"

def clear():
    os.system("clear")

def beep(times=1):
    for _ in range(times):
        subprocess.run(["osascript", "-e", 'beep'], capture_output=True)
        time.sleep(0.3)

def notify(title, message):
    subprocess.run([
        "osascript", "-e",
        f'display notification "{message}" with title "{title}" sound name "Glass"'
    ], capture_output=True)

def progress_bar(elapsed, total, width=40):
    pct = elapsed / total
    filled = int(width * pct)
    bar = "█" * filled + "░" * (width - filled)
    return bar, pct

def format_time(seconds):
    m, s = divmod(int(seconds), 60)
    return f"{m:02d}:{s:02d}"

def countdown(duration_seconds, label, color, session_num, total_sessions):
    start = time.time()
    end = start + duration_seconds

    while True:
        now = time.time()
        remaining = end - now
        if remaining <= 0:
            remaining = 0

        elapsed = duration_seconds - remaining
        bar, pct = progress_bar(elapsed, duration_seconds)

        clear()
        print(f"\n  {BOLD}{color}{'🍅 ポモドーロタイマー'}{RESET}")
        print(f"  {DIM}{'─' * 50}{RESET}\n")
        print(f"  セッション {BOLD}{session_num}{RESET} / {total_sessions}")
        print(f"  フェーズ  {BOLD}{color}{label}{RESET}\n")
        print(f"  {color}{bar}{RESET}  {int(pct*100):3d}%")
        print(f"\n  残り時間  {BOLD}{color}{format_time(remaining)}{RESET}")
        print(f"\n  {DIM}Ctrl+C で中断{RESET}")

        if remaining <= 0:
            break

        time.sleep(0.5)

    clear()
    print(f"\n  {BOLD}{GREEN}✓ {label} 完了！{RESET}\n")
    beep(2)
    notify("ポモドーロタイマー", f"{label} 完了！")

def show_summary(completed, skipped):
    clear()
    print(f"\n  {BOLD}{'🍅 ポモドーロタイマー — セッション終了'}{RESET}")
    print(f"  {'─' * 50}\n")
    print(f"  完了したポモドーロ: {BOLD}{GREEN}{completed}{RESET} 個")
    if skipped:
        print(f"  スキップ:          {DIM}{skipped} 個{RESET}")
    total_work = completed * WORK_MINUTES
    print(f"  合計集中時間:      {BOLD}{CYAN}{total_work} 分{RESET}")
    print(f"\n  お疲れさまでした！ 🎉\n")

def ask_continue(prompt):
    print(f"  {YELLOW}{prompt}{RESET}")
    print(f"  {DIM}[Enter] 続ける  /  [s] スキップ  /  [q] 終了{RESET}  ", end="", flush=True)
    try:
        ans = input().strip().lower()
        return ans
    except (EOFError, KeyboardInterrupt):
        return "q"

def main():
    clear()
    print(f"\n  {BOLD}🍅 ポモドーロタイマー{RESET}")
    print(f"  {DIM}集中 {WORK_MINUTES}分 → 休憩 {SHORT_BREAK_MINUTES}分 ({LONG_BREAK_AFTER}回ごとに長め休憩 {LONG_BREAK_MINUTES}分){RESET}\n")

    print(f"  何ポモドーロ分やりますか？ (デフォルト: 4):  ", end="", flush=True)
    try:
        raw = input().strip()
        target = int(raw) if raw else 4
        target = max(1, min(target, 20))
    except (ValueError, KeyboardInterrupt):
        target = 4

    completed = 0
    skipped = 0

    try:
        for i in range(1, target + 1):
            # ── 集中フェーズ ──────────────────────────────
            clear()
            print(f"\n  {BOLD}🍅 ポモドーロ {i}/{target} を開始します{RESET}\n")
            ans = ask_continue("準備はいいですか？")
            if ans == "q":
                break
            if ans == "s":
                skipped += 1
                continue

            countdown(WORK_MINUTES * 60, f"🍅 集中  ({i}/{target})", RED, i, target)
            completed += 1

            if i == target:
                break

            # ── 休憩フェーズ ──────────────────────────────
            if i % LONG_BREAK_AFTER == 0:
                ans = ask_continue(f"長め休憩 ({LONG_BREAK_MINUTES}分) を始めますか？")
                if ans == "q":
                    break
                if ans != "s":
                    countdown(LONG_BREAK_MINUTES * 60, f"☕ 長め休憩", BLUE, i, target)
            else:
                ans = ask_continue(f"短い休憩 ({SHORT_BREAK_MINUTES}分) を始めますか？")
                if ans == "q":
                    break
                if ans != "s":
                    countdown(SHORT_BREAK_MINUTES * 60, f"🌿 休憩", GREEN, i, target)

    except KeyboardInterrupt:
        pass

    show_summary(completed, skipped)

if __name__ == "__main__":
    main()
