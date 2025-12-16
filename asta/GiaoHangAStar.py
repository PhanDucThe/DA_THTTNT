import tkinter as tk
from tkinter import messagebox
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import random
import math
import heapq
import time


class TSPSolverAStar:
    def __init__(self, cities):
        """
        cities: List các tọa độ [(x1, y1), (x2, y2), ...]
        """
        self.cities = cities
        self.n = len(cities)
        self.initial_state = 0  # Bắt đầu từ thành phố 0

    def distance(self, city1, city2):
        x1, y1 = self.cities[city1]
        x2, y2 = self.cities[city2]
        return math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)

    def heuristic(self, current_city, unvisited):
        """
        Hàm Heuristic h(n): Ước lượng chi phí còn lại.
        Sử dụng trọng số của Cây khung nhỏ nhất (MST) của các đỉnh chưa thăm
        + khoảng cách từ đỉnh hiện tại đến đỉnh gần nhất trong tập chưa thăm.
        """
        if not unvisited:
            return self.distance(current_city, self.initial_state)

        # Tạo graph ảo gồm các đỉnh chưa thăm để tính MST
        G = nx.Graph()
        nodes = list(unvisited)

        # Thêm các cạnh vào graph ảo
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

        # Cộng thêm khoảng cách từ current_city đến điểm gần nhất trong unvisited
        min_dist_to_unvisited = min([self.distance(current_city, u) for u in unvisited])

        return mst_weight + min_dist_to_unvisited

    def solve(self):
        # Priority Queue lưu tuple: (f, g, current_city, visited_mask, path)
        # visited_mask: Dùng bitmask để lưu các thành phố đã qua (ví dụ 0011 là đã qua tp 0 và 1)
        start_mask = 1 << self.initial_state
        pq = [(0, 0, self.initial_state, start_mask, [self.initial_state])]

        while pq:
            f, g, current, mask, path = heapq.heappop(pq)

            # Nếu đã đi qua tất cả các thành phố
            if len(path) == self.n:
                # Quay về điểm đầu
                return path + [self.initial_state], g + self.distance(current, self.initial_state)

            # Sinh các trạng thái kế tiếp
            unvisited = []
            for i in range(self.n):
                if not (mask & (1 << i)):  # Nếu thành phố i chưa thăm
                    unvisited.append(i)

            for next_city in unvisited:
                new_g = g + self.distance(current, next_city)
                new_mask = mask | (1 << next_city)

                # Tính h(n) cho trạng thái mới
                remain_unvisited = [u for u in unvisited if u != next_city]
                h = self.heuristic(next_city, remain_unvisited)

                new_f = new_g + h

                heapq.heappush(pq, (new_f, new_g, next_city, new_mask, path + [next_city]))

        return None, float('inf')


class TSPApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Bài Toán Người Giao Hàng (TSP) - Thuật Toán A*")
        self.root.geometry("1000x700")

        # --- INPUT FRAME ---
        frame_input = tk.Frame(root, pady=10)
        frame_input.pack(side=tk.TOP, fill=tk.X)

        tk.Label(frame_input, text="Số lượng thành phố (N):", font=("Arial", 10)).pack(side=tk.LEFT, padx=10)
        self.entry_n = tk.Entry(frame_input, width=10)
        self.entry_n.insert(0, "6")  # Mặc định nhỏ để chạy nhanh demo
        self.entry_n.pack(side=tk.LEFT, padx=5)

        btn_gen = tk.Button(frame_input, text="1. Sinh Bản Đồ", command=self.generate_map, bg="lightblue")
        btn_gen.pack(side=tk.LEFT, padx=10)

        btn_solve = tk.Button(frame_input, text="2. Tìm Đường (A*)", command=self.solve_tsp, bg="lightgreen")
        btn_solve.pack(side=tk.LEFT, padx=10)

        self.lbl_status = tk.Label(frame_input, text="Trạng thái: Sẵn sàng", fg="blue", font=("Arial", 10, "bold"))
        self.lbl_status.pack(side=tk.LEFT, padx=20)

        # --- VISUALIZATION ---
        self.figure, self.ax = plt.subplots(figsize=(8, 6))
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.root)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        self.cities = []  # List tọa độ (x, y)

    def generate_map(self):
        try:
            n = int(self.entry_n.get())
            if n < 3 or n > 12:  # Cảnh báo nếu N quá lớn
                messagebox.showwarning("Lưu ý", "Với A*, N nên nhỏ hơn 13 để demo nhanh (vì độ phức tạp rất lớn).")

            self.cities = []
            for _ in range(n):
                self.cities.append((random.randint(0, 100), random.randint(0, 100)))

            self.draw_map(path=None, title=f"Bản đồ với {n} thành phố")
            self.lbl_status.config(text="Đã sinh bản đồ mới.")

        except ValueError:
            messagebox.showerror("Lỗi", "Vui lòng nhập số nguyên.")

    def solve_tsp(self):
        if not self.cities:
            messagebox.showwarning("Cảnh báo", "Hãy sinh bản đồ trước.")
            return

        self.lbl_status.config(text="Đang tính toán A*... Vui lòng đợi.")
        self.root.update()

        start_time = time.time()
        solver = TSPSolverAStar(self.cities)
        path_indices, total_dist = solver.solve()
        end_time = time.time()

        if path_indices:
            path_coords = [self.cities[i] for i in path_indices]
            title = f"Tìm thấy đường đi tối ưu!\nChi phí: {total_dist:.2f} | Thời gian: {end_time - start_time:.4f}s"
            self.draw_map(path_indices, title)
            self.lbl_status.config(text=f"Hoàn tất. Chi phí: {total_dist:.2f}")
        else:
            messagebox.showerror("Lỗi", "Không tìm thấy đường đi.")

    def draw_map(self, path_indices=None, title=""):
        self.ax.clear()

        # Vẽ các thành phố
        x_vals = [c[0] for c in self.cities]
        y_vals = [c[1] for c in self.cities]
        self.ax.scatter(x_vals, y_vals, c='red', s=100, zorder=2)

        # Đánh số thành phố
        for i, (x, y) in enumerate(self.cities):
            self.ax.text(x + 2, y + 2, str(i), fontsize=12, color='darkblue')

        # Vẽ đường đi nếu có
        if path_indices:
            path_x = [self.cities[i][0] for i in path_indices]
            path_y = [self.cities[i][1] for i in path_indices]

            # Vẽ mũi tên dẫn đường
            for i in range(len(path_indices) - 1):
                p1 = self.cities[path_indices[i]]
                p2 = self.cities[path_indices[i + 1]]
                self.ax.arrow(p1[0], p1[1], p2[0] - p1[0], p2[1] - p1[1],
                              head_width=2, length_includes_head=True, color='green', zorder=1)

        self.ax.set_title(title)
        self.ax.set_xlim(-5, 105)
        self.ax.set_ylim(-5, 105)
        self.ax.grid(True, linestyle='--', alpha=0.6)
        self.canvas.draw()


if __name__ == "__main__":
    root = tk.Tk()
    app = TSPApp(root)
    root.mainloop()