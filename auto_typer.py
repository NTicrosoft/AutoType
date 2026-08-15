# AutoType - Auto Typer
#
# Original code (C)  NTicrosoft
# Modifications and extensions (C)  ChysnTech
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

import threading
import time
import tkinter as tk
from tkinter import messagebox

try:
    import pyautogui
except ImportError:
    pyautogui = None

try:
    import pyperclip
except ImportError:
    pyperclip = None


class AutoTyperApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("自动打字机")
        self.root.geometry("820x1180")
        self.root.minsize(820, 1180)
        self.root.configure(bg="#17191d")

        self.running = False
        self.stop_event = threading.Event()
        self.worker = None
        self.sent_count = 0

        self.text_value = tk.StringVar(value="请输入文本")
        self.mode_value = tk.StringVar(value="infinite")
        self.count_value = tk.StringVar(value="5")
        self.interval_value = tk.StringVar(value="1.0")
        self.press_enter_value = tk.BooleanVar(value=True)
        self.instant_value = tk.BooleanVar(value=False)
        self.delay_value = tk.StringVar(value="3")
        self.status_value = tk.StringVar(value="未开始")

        self._build_ui()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def _build_ui(self) -> None:
        title_font = ("Microsoft YaHei UI", 19, "bold")
        section_font = ("Microsoft YaHei UI", 12, "bold")
        body_font = ("Microsoft YaHei UI", 11)
        text_font = ("Microsoft YaHei UI", 14)
        status_font = ("Microsoft YaHei UI", 17, "bold")
        hint_font = ("Microsoft YaHei UI", 9)

        bg = "#0f1217"
        panel = "#151a22"
        panel_alt = "#1b212b"
        field = "#202632"
        border = "#334050"
        text_fg = "#f5f7fb"
        muted = "#aab6c7"
        accent = "#6aa8ff"

        self.root.configure(bg=bg)
        container = tk.Frame(self.root, bg=bg, padx=16, pady=16)
        container.pack(fill="both", expand=True)

        def fixed_panel(parent, height, bg_color=panel, padx=18, pady=12):
            frame = tk.Frame(parent, bg=bg_color, padx=padx, pady=pady, height=height)
            frame.pack(fill="x", pady=(0, 8))
            frame.pack_propagate(False)
            return frame

        header = fixed_panel(container, 134)
        tk.Label(header, text="自动打字机", font=title_font, fg=text_fg, bg=panel, anchor="w").pack(fill="x")
        tk.Label(header, text="自动输入 / 剪贴板粘贴 / 回车发送", font=("Microsoft YaHei UI", 10), fg=muted, bg=panel, anchor="w").pack(fill="x", pady=(7, 0))

        input_panel = fixed_panel(container, 330)
        tk.Label(input_panel, text="要输入的文字", font=section_font, fg="#dfe8f6", bg=panel, anchor="w").pack(fill="x", pady=(0, 8))
        text_frame = tk.Frame(input_panel, bg=border, padx=1, pady=1)
        text_frame.pack(fill="both", expand=True)
        self.text_box = tk.Text(
            text_frame,
            height=8,
            font=text_font,
            bg=field,
            fg=text_fg,
            insertbackground="#ffffff",
            relief="flat",
            bd=0,
            padx=12,
            pady=10,
            wrap="word",
            undo=True,
        )
        self.text_box.pack(fill="both", expand=True)
        self.text_box.insert("1.0", self.text_value.get())

        mode_frame = fixed_panel(container, 122)
        tk.Label(mode_frame, text="执行方式", font=section_font, fg="#dfe8f6", bg=panel, anchor="w").pack(fill="x", pady=(0, 8))
        mode_inner = tk.Frame(mode_frame, bg=panel, height=46)
        mode_inner.pack(fill="x")
        mode_inner.pack_propagate(False)
        radio_style = {"font": body_font, "fg": text_fg, "bg": panel, "selectcolor": panel, "activebackground": panel, "activeforeground": text_fg, "highlightthickness": 0}
        self.mode_infinite_radio = tk.Radiobutton(mode_inner, text="无限重复", variable=self.mode_value, value="infinite", command=self._toggle_count_state, **radio_style)
        self.mode_infinite_radio.pack(side="left", pady=8)
        self.mode_count_radio = tk.Radiobutton(mode_inner, text="执行几次", variable=self.mode_value, value="count", command=self._toggle_count_state, **radio_style)
        self.mode_count_radio.pack(side="left", padx=(22, 10), pady=8)
        self.count_spin = tk.Spinbox(mode_inner, from_=1, to=999999, textvariable=self.count_value, width=7, font=body_font, bg=field, fg=text_fg, buttonbackground="#3d4653", insertbackground="#ffffff", relief="flat", bd=0, highlightthickness=1, highlightbackground=border, highlightcolor=accent)
        self.count_spin.pack(side="left", pady=7)

        config_frame = fixed_panel(container, 66)
        label_style = {"font": body_font, "fg": "#dfe8f6", "bg": panel}
        entry_style = {"font": body_font, "bg": field, "fg": text_fg, "insertbackground": "#ffffff", "relief": "flat", "bd": 0, "highlightthickness": 1, "highlightbackground": border, "highlightcolor": accent}
        tk.Label(config_frame, text="间隔(秒)：", **label_style).pack(side="left")
        self.interval_entry = tk.Entry(config_frame, textvariable=self.interval_value, width=10, **entry_style)
        self.interval_entry.pack(side="left", padx=(8, 24), ipady=5)
        self.press_enter_check = tk.Checkbutton(config_frame, text="每次输入后按回车", variable=self.press_enter_value, font=body_font, fg=text_fg, bg=panel, selectcolor=panel, activebackground=panel, activeforeground=text_fg, highlightthickness=0)
        self.press_enter_check.pack(side="left")

        options_frame = tk.Frame(container, bg=bg, height=36)
        options_frame.pack(fill="x", pady=(0, 8))
        options_frame.pack_propagate(False)
        self.instant_check = tk.Checkbutton(options_frame, text="毫秒模式（将间隔按毫秒解释）", variable=self.instant_value, font=body_font, fg=text_fg, bg=bg, selectcolor=bg, activebackground=bg, activeforeground=text_fg, highlightthickness=0)
        self.instant_check.pack(side="left", anchor="center")

        delay_frame = fixed_panel(container, 66)
        tk.Label(delay_frame, text="开始前倒计时(秒)：", **label_style).pack(side="left")
        self.delay_entry = tk.Entry(delay_frame, textvariable=self.delay_value, width=10, **entry_style)
        self.delay_entry.pack(side="left", padx=(8, 0), ipady=5)

        buttons_row = tk.Frame(container, bg=bg, height=60)
        buttons_row.pack(fill="x", pady=(0, 8))
        buttons_row.pack_propagate(False)
        self.focus_button = tk.Button(buttons_row, text="提示 / 说明", font=("Microsoft YaHei UI", 12, "bold"), bg="#343d4a", fg=text_fg, activebackground="#414c5c", activeforeground="#ffffff", relief="flat", bd=0, command=self.show_usage_help)
        self.focus_button.pack(side="left", fill="both", expand=True)
        self.symbol_button = tk.Button(buttons_row, text="特殊符号", font=("Microsoft YaHei UI", 12, "bold"), bg="#3b4654", fg=text_fg, activebackground="#485566", activeforeground="#ffffff", relief="flat", bd=0, command=self.open_symbol_picker)
        self.symbol_button.pack(side="left", fill="both", expand=True, padx=(12, 0))

        action_row = tk.Frame(container, bg=bg, height=68)
        action_row.pack(fill="x", pady=(0, 8))
        action_row.pack_propagate(False)
        self.start_button = tk.Button(action_row, text="开始", font=("Microsoft YaHei UI", 15, "bold"), bg="#119034", fg="#ffffff", activebackground="#18aa42", activeforeground="#ffffff", relief="flat", bd=0, command=self.start)
        self.start_button.pack(side="left", fill="both", expand=True)
        self.stop_button = tk.Button(action_row, text="停止", font=("Microsoft YaHei UI", 15, "bold"), bg="#9d3030", fg="#ffffff", activebackground="#b83b3b", activeforeground="#ffffff", relief="flat", bd=0, command=self.stop, state="disabled")
        self.stop_button.pack(side="left", fill="both", expand=True, padx=(12, 0))

        status_panel = fixed_panel(container, 62, bg_color=panel_alt)
        self.status_label = tk.Label(status_panel, textvariable=self.status_value, font=status_font, fg="#43e36f", bg=panel_alt, anchor="w")
        self.status_label.pack(fill="both", expand=True)

        tip = "点击开始后，在倒计时内切换到目标窗口并点入输入框。程序会使用剪贴板粘贴文本，可用于聊天软件、浏览器、记事本、表单等支持输入的场景。"
        footer = tk.Frame(container, bg=panel, padx=18, pady=10, height=96)
        footer.pack(fill="x")
        footer.pack_propagate(False)
        tk.Label(footer, text=tip, font=hint_font, fg=muted, bg=panel, justify="left", wraplength=760, anchor="w").pack(fill="both", expand=True)

        self._toggle_count_state()

    def _toggle_count_state(self) -> None:
        if self.running:
            self.count_spin.config(state="disabled")
            return

        if self.mode_value.get() == "count":
            self.count_spin.config(state="normal")
        else:
            self.count_spin.config(state="disabled")

    def _set_inputs_locked(self, locked: bool) -> None:
        text_state = "disabled" if locked else "normal"
        entry_state = "disabled" if locked else "normal"
        button_state = "disabled" if locked else "normal"

        self.text_box.config(state=text_state)
        self.mode_infinite_radio.config(state=button_state)
        self.mode_count_radio.config(state=button_state)
        self.interval_entry.config(state=entry_state)
        self.press_enter_check.config(state=button_state)
        self.instant_check.config(state=button_state)
        self.delay_entry.config(state=entry_state)
        self.focus_button.config(state=button_state)
        self.symbol_button.config(state=button_state)

        if locked:
            self.count_spin.config(state="disabled")
        else:
            self._toggle_count_state()

    def show_usage_help(self) -> None:
        messagebox.showinfo(
            "提示 / 说明",
            "使用方法：\n"
            "1. 在上方输入要重复发送的文字。\n"
            "2. 选择无限重复，或指定发送次数。\n"
            "3. 设置发送间隔；填 0 表示不额外等待，以当前电脑和目标应用允许的最快速度发送。\n"
            "4. 点击开始，在倒计时结束前切换到目标应用，并点击它的输入框。\n"
            "5. 程序会把文字粘贴到当前输入框，可用于 QQ、微信、浏览器、记事本、办公软件等。\n"
            "6. 需要特殊符号时，点击“特殊符号”按钮插入即可。\n\n"
            "注意：目标窗口必须允许键盘输入；发送期间请使用停止按钮，或将鼠标移到屏幕左上角触发保护。"
        )

    def _insert_text_at_cursor(self, text: str) -> None:
        self.text_box.insert(tk.INSERT, text)
        self.text_box.focus_set()

    def open_symbol_picker(self) -> None:
        if self.running:
            return

        picker = tk.Toplevel(self.root)
        picker.title("特殊符号")
        picker.configure(bg="#17191d")
        picker.geometry("760x520")
        picker.resizable(False, False)
        picker.transient(self.root)
        picker.grab_set()

        sections = [
            ("常用", [
                "★", "☆", "●", "○", "◆", "◇", "■", "□", "▲", "△",
                "▶", "◀", "※", "￥", "♂", "♀", "♪", "♬", "∞", "‰",
                "✓", "✔", "✦", "✧", "☀", "☁", "☂", "✿", "❀", "❄",
                "⚑", "⚡", "☘", "☾", "☕", "☯", "♠", "♣", "♥", "♦",
            ]),
            ("标点", [
                "“", "”", "‘", "’", "—", "…", "·", "•", "《", "》",
                "【", "】", "『", "』", "（", "）", "〔", "〕", "〈", "〉",
                "！", "？", "，", "。", "；", "：", "、", "～", "·", "—",
            ]),
            ("数学", [
                "±", "×", "÷", "≠", "≈", "≤", "≥", "∞", "∑", "∏",
                "∫", "√", "∶", "∵", "∴", "∈", "∩", "∪", "⊕", "⊙",
                "∠", "⊥", "∂", "∇", "∴", "∽", "∝", "∅", "∃", "∀",
            ]),
            ("箭头", [
                "←", "↑", "→", "↓", "↔", "↕", "⇐", "⇑", "⇒", "⇓",
                "↗", "↘", "↖", "↙", "➜", "➤", "➔", "➝", "➞", "➟",
                "➠", "➡", "➢", "➣", "➤", "➥", "➦", "➧", "➨", "➩",
            ]),
            ("货币", [
                "￥", "$", "€", "£", "₽", "₩", "₺", "₹", "₫", "₴",
                "¢", "₱", "₲", "₵", "฿", "₦", "₪", "₡", "₭", "₮",
            ]),
        ]

        body = tk.Frame(picker, bg="#17191d", padx=14, pady=14)
        body.pack(fill="both", expand=True)

        tk.Label(body, text="点击符号后会插入到文本框光标处", font=("Microsoft YaHei UI", 10), fg="#d7dde6", bg="#17191d").pack(anchor="w", pady=(0, 10))

        canvas = tk.Canvas(body, bg="#17191d", highlightthickness=0)
        scrollbar = tk.Scrollbar(body, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg="#17191d")
        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        canvas.bind("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))

        cols = 8
        for sec_index, (section_name, symbols) in enumerate(sections):
            tk.Label(scroll_frame, text=section_name, font=("Microsoft YaHei UI", 11, "bold"), fg="#9fb2c7", bg="#17191d").grid(row=sec_index * 2, column=0, columnspan=cols, sticky="w", pady=(8, 6))
            grid = tk.Frame(scroll_frame, bg="#17191d")
            grid.grid(row=sec_index * 2 + 1, column=0, columnspan=cols, sticky="ew")
            for index, symbol in enumerate(symbols):
                row = index // cols
                col = index % cols
                btn = tk.Button(
                    grid,
                    text=symbol,
                    font=("Microsoft YaHei UI", 13, "bold"),
                    width=4,
                    height=2,
                    bg="#2a2f36",
                    fg="#ffffff",
                    activebackground="#3d4653",
                    activeforeground="#ffffff",
                    relief="flat",
                    bd=0,
                    command=lambda s=symbol: self._insert_text_at_cursor(s),
                )
                btn.grid(row=row, column=col, padx=4, pady=4, sticky="nsew")
                grid.grid_columnconfigure(col, weight=1)

        close_row = tk.Frame(body, bg="#17191d")
        close_row.pack(fill="x", pady=(10, 0))
        tk.Button(
            close_row,
            text="关闭",
            font=("Microsoft YaHei UI", 10, "bold"),
            bg="#303640",
            fg="#f7f7f7",
            activebackground="#3d4653",
            activeforeground="#ffffff",
            relief="flat",
            bd=0,
            command=picker.destroy,
            padx=12,
            pady=8,
        ).pack(side="right")

    def start(self) -> None:
        if pyautogui is None or pyperclip is None:
            messagebox.showerror("缺少依赖", "请先执行: pip install -r requirements.txt")
            return

        if self.running:
            return

        text = self.text_box.get("1.0", "end").strip()
        if not text:
            messagebox.showwarning("提示", "请输入要发送的文字。")
            return

        try:
            interval = float(self.interval_value.get())
            delay = int(float(self.delay_value.get()))
            if interval < 0 or delay < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("参数错误", "间隔和倒计时必须是非负数字。")
            return

        total_count = None
        if self.mode_value.get() == "count":
            try:
                total_count = int(self.count_value.get())
                if total_count <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("参数错误", "执行次数必须是正整数。")
                return

        self.running = True
        self.stop_event.clear()
        self.sent_count = 0
        self._set_inputs_locked(True)
        self.start_button.config(state="disabled")
        self.stop_button.config(state="normal")
        self.status_value.set("准备开始...")

        self.worker = threading.Thread(
            target=self._run_sender,
            args=(text, interval, delay, total_count, self.press_enter_value.get(), self.instant_value.get()),
            daemon=True,
        )
        self.worker.start()

    def stop(self) -> None:
        self.stop_event.set()
        self.status_value.set(f"已停止，累计发送 {self.sent_count} 次")

    def _run_sender(self, text: str, interval: float, delay: int, total_count, press_enter: bool, instant_mode: bool) -> None:
        try:
            for remaining in range(delay, 0, -1):
                if self.stop_event.is_set():
                    self.root.after(0, self._finish_run)
                    return
                self.root.after(0, lambda r=remaining: self.status_value.set(f"{r} 秒后开始，请切换到目标输入框"))
                time.sleep(1)

            pause = interval / 1000.0 if instant_mode else interval
            sent = 0

            while not self.stop_event.is_set():
                pyperclip.copy(text)
                pyautogui.hotkey("ctrl", "v")
                if press_enter:
                    pyautogui.press("enter")
                sent += 1
                self.sent_count = sent

                if total_count is None:
                    status = f"已输入 {sent} 次（无限进行中）"
                else:
                    status = f"已输入 {sent}/{total_count} 次"
                self.root.after(0, lambda s=status: self.status_value.set(s))

                if total_count is not None and sent >= total_count:
                    break

                if pause <= 0:
                    continue

                slept = 0.0
                while slept < pause and not self.stop_event.is_set():
                    chunk = min(0.05, pause - slept)
                    time.sleep(chunk)
                    slept += chunk

            if self.stop_event.is_set():
                self.root.after(0, lambda: self.status_value.set(f"已停止，累计发送 {self.sent_count} 次"))
            else:
                self.root.after(0, lambda: self.status_value.set(f"任务完成，共发送 {self.sent_count} 次"))
        except pyautogui.FailSafeException:
            self.root.after(0, lambda: messagebox.showwarning("已触发保护", "检测到鼠标移到左上角，任务已停止。"))
            self.root.after(0, lambda: self.status_value.set(f"已停止，累计发送 {self.sent_count} 次"))
        except Exception as exc:
            self.root.after(0, lambda: messagebox.showerror("运行失败", str(exc)))
            self.root.after(0, lambda: self.status_value.set("运行失败"))
        finally:
            self.root.after(0, self._finish_run)

    def _finish_run(self) -> None:
        self.running = False
        self.stop_event.set()
        self._set_inputs_locked(False)
        self.start_button.config(state="normal")
        self.stop_button.config(state="disabled")

    def on_close(self) -> None:
        self.stop_event.set()
        self.root.destroy()


if __name__ == "__main__":
    app_root = tk.Tk()
    AutoTyperApp(app_root)
    app_root.mainloop()
