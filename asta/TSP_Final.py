import tkinter as tk
from tkinter import messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import random
import math
import heapq
import time
import networkx as nx  # Import networkx để dùng cho hàm heuristic (MST)


# --- PHẦN 1: LOGIC THUẬT TOÁN A* ---

class TSPSolverAStar:
    def __init__(self, cities):
        self.cities = cities
        self.n = len(cities)
        self.initial_state = 0  # Luôn bắt đầu từ thành phố số 0

    def distance(self, city1, city2):
        x1, y1 = self.cities[city1]
        x2, y2 = self.cities[city2]
        return math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)

    def heuristic(self, current_city, unvisited):
        """
        Hàm Heuristic h(n): Sử dụng trọng số của Cây khung nhỏ nhất (MST)
        của các đỉnh chưa thăm để ước lượng chi phí còn lại.
        """
        if not unvisited:
            return self.distance(current_city, self.initial_state)

        # Tạo đồ thị ảo gồm các đỉnh chưa thăm để tính MST
        G = nx.Graph()
        nodes = list(unvisited)

        # Thêm các cạnh vào đồ thị ảo
        for i in range(len(nodes)):
            for j in range(i + 1, len(nodes)):
                u, v = nodes[i], nodes[j]
                dist = self.distance(u, v)
                G.add_edge(u, v, weight=dist)

        # Tính trọng số MST
        mst_weight = 0
        if len(nodes) > 1:
            mst = nx.minimum_spanning_tree(G)
            mst_weight = sum(edge[2]['weight'] for edge in mst.edges(data=True))

        # Cộng thêm khoảng cách từ điểm hiện tại đến điểm gần nhất trong đám chưa thăm
        # để đảm bảo tính liên kết
        min_dist_to_unvisited = min([self.distance(current_city, u) for u in unvisited])

        return mst_weight + min_dist_to_unvisited

    def solve(self):
        # Priority Queue lưu tuple: (f, g, current_city, visited_mask, path)
        # visited_mask: Dùng bitmask (nhị phân) để đánh dấu các thành phố đã qua
        start_mask = 1 << self.initial_state
        # Heap chứa: (f-score, g-score, current_node, mask, path_history)
        pq = [(0, 0, self.initial_state, start_mask, [self.initial_state])]

        best_g = {}  # Lưu chi phí tốt nhất đến trạng thái (current, mask) để cắt tỉa

        while pq:
            f, g, current, mask, path = heapq.heappop(pq)

            # Kiểm tra xem trạng thái này có tồi hơn trạng thái đã biết không
            state_key = (current, mask)
            if state_key in best_g and g > best_g[state_key]:
                continue
            best_g[state_key] = g

            # Nếu đã đi qua tất cả các thành phố (mask full 1)
            if len(path) == self.n:
                # Quay về điểm đầu
                total_cost = g + self.distance(current, self.initial_state)
                return path + [self.initial_state], total_cost

            # Sinh các thành phố tiếp theo
            unvisited = []
            for i in range(self.n):
                if not (mask & (1 << i)):  # Kiểm tra bit thứ i là 0 (chưa thăm)
                    unvisited.append(i)

            for next_city in unvisited:
                new_g = g + self.distance(current, next_city)
                new_mask = mask | (1 << next_city)

                # Tính h(n)
                remain_unvisited = [u for u in unvisited if u != next_city]
                h = self.heuristic(next_city, remain_unvisited)

                new_f = new_g + h

                heapq.heappush(pq, (new_f, new_g, next_city, new_mask, path + [next_city]))

        return None, float('inf')


# --- PHẦN 2: GIAO DIỆN TKINTER ---

class TSPApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Bài Toán Người Giao Hàng (TSP) - A* Algorithm")
        self.root.geometry("1100x750")

        # Khung nhập liệu
        frame_input = tk.Frame(root, pady=10, bg="#f0f0f0")
        frame_input.pack(side=tk.TOP, fill=tk.X)

        tk.Label(frame_input, text="Số thành phố (N):", bg="#f0f0f0", font=("Arial", 11)).pack(side=tk.LEFT, padx=10)
        self.entry_n = tk.Entry(frame_input, width=8, font=("Arial", 11))
        self.entry_n.insert(0, "6")
        self.entry_n.pack(side=tk.LEFT, padx=5)

        # Nút chức năng
        btn_gen = tk.Button(frame_input, text="1. Sinh Bản Đồ", command=self.generate_map,
                            bg="#2196F3", fg="white", font=("Arial", 10, "bold"), padx=10)
        btn_gen.pack(side=tk.LEFT, padx=10)

        btn_solve = tk.Button(frame_input, text="2. Tìm Đường (A*)", command=self.solve_tsp,
                              bg="#4CAF50", fg="white", font=("Arial", 10, "bold"), padx=10)
        btn_solve.pack(side=tk.LEFT, padx=10)

        self.lbl_status = tk.Label(frame_input, text="Trạng thái: Chưa có dữ liệu",
                                   fg="#D32F2F", bg="#f0f0f0", font=("Arial", 11, "bold"))
        self.lbl_status.pack(side=tk.LEFT, padx=20)

        # Khung vẽ biểu đồ
        self.figure, self.ax = plt.subplots(figsize=(8, 6))
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.root)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.cities = []  # Lưu tọa độ (x, y)

    def generate_map(self):
        """Sinh tọa độ ngẫu nhiên và VẼ NGAY LẬP TỨC"""
        try:
            n_val = int(self.entry_n.get())
            if n_val < 3:
                messagebox.showerror("Lỗi", "Số thành phố phải >= 3")
                return
            if n_val > 15:
                messagebox.showwarning("Cảnh báo", "N lớn (>15) A* chạy sẽ rất lâu!")

            self.cities = []
            for _ in range(n_val):
                # Random tọa độ x, y từ 5 đến 95
                self.cities.append((random.randint(5, 95), random.randint(5, 95)))

            # Gọi hàm vẽ ngay lập tức với path=None
            self.draw_map(path_indices=None, title=f"Bản đồ mới: {n_val} thành phố")
            self.lbl_status.config(text="Đã sinh bản đồ. Hãy bấm Tìm Đường.", fg="blue")

        except ValueError:
            messagebox.showerror("Lỗi", "Vui lòng nhập số nguyên.")

    def solve_tsp(self):
        if not self.cities:
            messagebox.showwarning("Cảnh báo", "Vui lòng bấm 'Sinh Bản Đồ' trước.")
            return

        self.lbl_status.config(text="Đang tính toán A*... Xin chờ...", fg="orange")
        self.root.update()  # Cập nhật giao diện để hiện chữ "Đang tính toán"

        start_time = time.time()

        # Khởi tạo thuật toán
        solver = TSPSolverAStar(self.cities)
        path_indices, total_dist = solver.solve()

        end_time = time.time()
        run_time = end_time - start_time

        if path_indices:
            # Vẽ lại bản đồ kèm đường đi
            title_text = f"Kết quả A*: Chi phí = {total_dist:.2f} | Thời gian: {run_time:.4f}s"
            self.draw_map(path_indices, title_text)
            self.lbl_status.config(text=f"Hoàn tất! Chi phí: {total_dist:.2f}", fg="green")
        else:
            self.lbl_status.config(text="Không tìm thấy đường đi!", fg="red")

    def draw_map(self, path_indices=None, title=""):
        """Hàm vẽ dùng chung: Vẽ điểm và (nếu có) vẽ đường đi"""
        self.ax.clear()

        # 1. Luôn vẽ các thành phố (Nodes) trước
        x_vals = [c[0] for c in self.cities]
        y_vals = [c[1] for c in self.cities]

        # Vẽ điểm màu đỏ, kích thước lớn để dễ nhìn
        self.ax.scatter(x_vals, y_vals, c='red', s=200, zorder=3, edgecolors='black')

        # Đánh số thứ tự thành phố (0, 1, 2...)
        for i, (x, y) in enumerate(self.cities):
            self.ax.text(x, y, str(i), fontsize=10, color='white',
                         ha='center', va='center', fontweight='bold', zorder=4)

        # 2. Nếu có đường đi (path_indices khác None) thì vẽ mũi tên
        if path_indices:
            for i in range(len(path_indices) - 1):
                p1 = self.cities[path_indices[i]]
                p2 = self.cities[path_indices[i + 1]]

                # Vẽ mũi tên nối p1 -> p2
                self.ax.annotate("", xy=p2, xycoords='data', xytext=p1, textcoords='data',
                                 arrowprops=dict(arrowstyle="->", color="green", lw=2,
                                                 connectionstyle="arc3,rad=0"), zorder=2)

                # Vẽ đường mờ nối liền để dễ nhìn hơn
                self.ax.plot([p1[0], p2[0]], [p1[1], p2[1]], "g--", alpha=0.5, zorder=1)

        # Cấu hình biểu đồ
        self.ax.set_title(title, fontsize=12, fontweight='bold', color='#333333')
        self.ax.set_xlim(0, 100)
        self.ax.set_ylim(0, 100)
        self.ax.grid(True, linestyle=':', alpha=0.6)
        self.ax.set_xlabel("Tọa độ X")
        self.ax.set_ylabel("Tọa độ Y")

        # Quan trọng: Lệnh cập nhật canvas lên giao diện
        self.canvas.draw()


if __name__ == "__main__":
    root = tk.Tk()
    app = TSPApp(root)
    root.mainloop()