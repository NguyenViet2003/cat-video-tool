import tkinter as tk
from tkinter import filedialog, messagebox
import subprocess
import os
import glob

# ================= CORE =================

def run(cmd):
    subprocess.run(cmd, shell=True)

def cut_video():
    if not video_path.get() or not output_dir.get():
        messagebox.showerror("Lỗi", "Chưa chọn video hoặc thư mục lưu")
        return

    os.makedirs(output_dir.get(), exist_ok=True)
    sec = int(segment_time.get())

    cmd = (
        f'ffmpeg -y -i "{video_path.get()}" '
        f'-c copy -map 0 -segment_time {sec} '
        f'-f segment "{output_dir.get()}/part_%03d.mp4"'
    )
    run(cmd)
    messagebox.showinfo("Xong", "Đã cắt video thành các đoạn")

# ================= SCENE SCORING =================

def score_segment(video):
    cmd = (
        f'ffmpeg -i "{video}" '
        f'-vf "select=gt(scene\\,0.3),metadata=print" '
        f'-an -f null -'
    )
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return p.stderr.count("scene_score")

def select_good_segments():
    parts = glob.glob(f"{output_dir.get()}/part_*.mp4")
    if not parts:
        return []

    scores = []
    for p in parts:
        s = score_segment(p)
        scores.append((p, s))

    avg_score = sum(s for _, s in scores) / len(scores)

    # Chọn các đoạn >= điểm trung bình
    selected = [p for p, s in scores if s >= avg_score and s > 0]
    return selected

# ================= MERGE =================

def merge_good_segments():
    if not output_dir.get():
        return

    good_parts = select_good_segments()

    if not good_parts:
        messagebox.showerror("Lỗi", "Không có đoạn nào đủ chất lượng để gộp")
        return

    list_file = os.path.join(output_dir.get(), "good_list.txt")
    with open(list_file, "w", encoding="utf-8") as f:
        for p in good_parts:
            f.write(f"file '{p}'\n")

    out = os.path.join(output_dir.get(), "highlight_video.mp4")
    cmd = f'ffmpeg -y -f concat -safe 0 -i "{list_file}" -c copy "{out}"'
    run(cmd)

    messagebox.showinfo(
        "Xong",
        f"Đã gộp {len(good_parts)} đoạn hay thành video hoàn chỉnh"
    )

# ================= THUMBNAIL =================

def extract_thumbnail():
    if not video_path.get() or not output_dir.get():
        return

    thumb = os.path.join(output_dir.get(), "thumbnail.jpg")
    cmd = (
        f'ffmpeg -y -i "{video_path.get()}" '
        f'-vf "select=gt(scene\\,0.4)" -frames:v 1 "{thumb}"'
    )
    run(cmd)
    messagebox.showinfo("Xong", "Đã tạo thumbnail đẹp")

# ================= UI =================

root = tk.Tk()
root.title("YouTube Highlight Tool")
root.geometry("450x380")
root.resizable(False, False)

video_path = tk.StringVar()
output_dir = tk.StringVar()
segment_time = tk.StringVar(value="60")

def choose_video():
    video_path.set(filedialog.askopenfilename(
        filetypes=[("Video", "*.mp4 *.mkv *.mov")]
    ))

def choose_output():
    output_dir.set(filedialog.askdirectory())

tk.Label(root, text="YouTube Highlight Tool",
         font=("Arial", 16, "bold")).pack(pady=10)

tk.Button(root, text="Chọn video", width=32,
          command=choose_video).pack()
tk.Label(root, textvariable=video_path,
         wraplength=420).pack(pady=4)

tk.Button(root, text="Chọn thư mục lưu", width=32,
          command=choose_output).pack()
tk.Label(root, textvariable=output_dir).pack(pady=4)

tk.Label(root, text="Thời lượng mỗi đoạn (giây)").pack()
tk.Entry(root, textvariable=segment_time,
         width=10, justify="center").pack(pady=4)

tk.Button(root, text="1️⃣ Cắt video thành đoạn",
          width=38, command=cut_video).pack(pady=6)

tk.Button(root, text="2️⃣ Gộp các đoạn hay nhất (tự chọn)",
          width=38, command=merge_good_segments).pack(pady=6)

tk.Button(root, text="3️⃣ Tạo Thumbnail đẹp",
          width=38, command=extract_thumbnail).pack(pady=6)

root.mainloop()
