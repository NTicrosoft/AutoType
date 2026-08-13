import auto_typer
import tkinter as tk

root = tk.Tk()
app = auto_typer.AutoTyperApp(root)
root.update_idletasks()
root.update()
container = root.winfo_children()[0]
print("root", root.winfo_width(), root.winfo_height())
print("container", container.winfo_width(), container.winfo_height())
max_bottom = 0
for index, child in enumerate(container.winfo_children()):
    y = child.winfo_y()
    height = child.winfo_height()
    bottom = y + height
    max_bottom = max(max_bottom, bottom)
    print(index, "y", y, "height", height, "bottom", bottom)
print("max_bottom", max_bottom)
print("text_state", app.text_box.cget("state"))
print("text_height_px", app.text_box.winfo_height())
print("footer_height_px", container.winfo_children()[-1].winfo_height())
app.text_box.delete("1.0", "end")
app.text_box.insert("1.0", "输入测试")
print("content", app.text_box.get("1.0", "end").strip())
root.destroy()
