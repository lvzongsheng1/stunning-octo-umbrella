#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
番茄工作法专注计时器
仅使用Python标准库实现
"""

import time
import os
import sys
import threading
import signal


FOCUS_TIME = 25 * 60
SHORT_BREAK = 5 * 60
LONG_BREAK = 15 * 60

exit_flag = False


def clear_terminal():
    """清空终端屏幕"""
    os.system('cls' if os.name == 'nt' else 'clear')


def format_time(seconds):
    """将秒数转换为 MM:SS 格式"""
    mins, secs = divmod(seconds, 60)
    return f"{mins:02d}:{secs:02d}"


def play_beep():
    """播放提示音"""
    print('\a', end='', flush=True)
    time.sleep(0.2)
    print('\a', end='', flush=True)


def input_listener():
    """监听用户输入的线程函数"""
    global exit_flag
    while not exit_flag:
        try:
            user_input = sys.stdin.readline().strip().lower()
            if user_input in ['q', 'quit']:
                exit_flag = True
                break
        except:
            time.sleep(0.5)


def countdown(duration, mode_name):
    """倒计时函数，原地刷新显示剩余时间"""
    global exit_flag
    remaining = duration
    
    while remaining > 0 and not exit_flag:
        print(f"\r{mode_name} | 剩余时间: {format_time(remaining)} | 输入 q 退出", 
              end='', flush=True)
        time.sleep(1)
        remaining -= 1
    
    print()
    return remaining == 0


def run_pomodoro_cycle():
    """运行完整的番茄工作法周期"""
    focus_count = 0
    
    while not exit_flag:
        focus_count += 1
        print(f"\n=== 第 {focus_count} 个专注周期 ===")
        
        if countdown(FOCUS_TIME, "专注模式"):
            play_beep()
            print(f"🎉 专注时间结束！已完成 {focus_count} 个专注周期")
            input("按 Enter 键继续...")
        else:
            focus_count -= 1
            break
        
        if exit_flag:
            break
        
        if focus_count % 4 == 0:
            print(f"\n=== 长休息时间 (已完成4个专注周期) ===")
            if not countdown(LONG_BREAK, "长休息模式"):
                break
            play_beep()
            print("💪 长休息结束！准备开始新的专注周期")
        else:
            print(f"\n=== 短休息时间 ===")
            if not countdown(SHORT_BREAK, "短休息模式"):
                break
            play_beep()
            print("🌱 休息结束！准备下一个专注周期")
        
        if not exit_flag:
            choice = input("按 Enter 键开始下一个周期，或按 q 退出: ").strip().lower()
            if choice in ['q', 'quit']:
                exit_flag = True
    
    return focus_count


def select_mode():
    """让用户选择运行模式"""
    while True:
        clear_terminal()
        print("=" * 40)
        print("🍅 番茄工作法专注计时器")
        print("=" * 40)
        print("\n请选择模式:")
        print("1. 自动循环模式 (推荐)")
        print("2. 单次专注 (25分钟)")
        print("3. 单次短休息 (5分钟)")
        print("4. 单次长休息 (15分钟)")
        print("5. 自定义时长")
        print("q. 退出程序")
        print()
        
        choice = input("请输入选项 (1-5, q): ").strip().lower()
        
        if choice == 'q':
            return None, 0
        elif choice == '1':
            return 'auto', 0
        elif choice == '2':
            return 'single', FOCUS_TIME
        elif choice == '3':
            return 'single', SHORT_BREAK
        elif choice == '4':
            return 'single', LONG_BREAK
        elif choice == '5':
            try:
                mins = int(input("请输入分钟数: "))
                if mins > 0:
                    return 'single', mins * 60
                else:
                    print("请输入正数！")
                    time.sleep(1)
            except ValueError:
                print("请输入有效数字！")
                time.sleep(1)
        else:
            print("无效选项！")
            time.sleep(1)


def signal_handler(sig, frame):
    """处理Ctrl+C信号"""
    global exit_flag
    exit_flag = True
    print("\n\n程序已中断")


def main():
    """主函数"""
    signal.signal(signal.SIGINT, signal_handler)
    
    global exit_flag
    exit_flag = False
    
    input_thread = threading.Thread(target=input_listener, daemon=True)
    input_thread.start()
    
    try:
        mode, duration = select_mode()
        
        if mode is None:
            print("\n感谢使用番茄计时器！")
            return
        
        clear_terminal()
        
        if mode == 'auto':
            print("🍅 开始番茄工作法自动循环")
            print("专注: 25分钟 | 短休息: 5分钟 | 每4周期长休息: 15分钟")
            print("-" * 40)
            input("按 Enter 键开始第一个专注周期...")
            completed = run_pomodoro_cycle()
        else:
            mode_name = "自定义" if duration not in [FOCUS_TIME, SHORT_BREAK, LONG_BREAK] else \
                       "专注" if duration == FOCUS_TIME else \
                       "短休息" if duration == SHORT_BREAK else "长休息"
            countdown(duration, f"{mode_name}模式")
            if not exit_flag:
                play_beep()
                print(f"✅ {mode_name}时间结束！")
            completed = 1 if duration == FOCUS_TIME and not exit_flag else 0
        
        print("\n" + "=" * 40)
        print(f"本次会话完成专注周期数: {completed}")
        print("=" * 40)
        
    except Exception as e:
        print(f"\n发生错误: {e}")
    finally:
        exit_flag = True
        print("\n感谢使用番茄计时器！祝你工作高效！")


if __name__ == "__main__":
    main()
