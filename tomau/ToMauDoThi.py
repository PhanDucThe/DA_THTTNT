import tkinter as tk
from tkinter import messagebox
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import random


class GraphColoringApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Demo Thuật Toán Tô Màu Đồ Thị - Bài Tập AI")
        self.root.geometry("1000x700")

        # --- KHUNG NHẬP LIỆU (Input Parameters) ---
        input_frame = tk.Frame(self.root, pady=10)
        input_frame.pack(side=tk.TOP, fill=tk.X)

        tk.Label(input_frame, text="Số lượng đỉnh (Nodes):", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        self.entry_nodes = tk.Entry(input_frame, width=10)
        self.entry_nodes.insert(0, "10")  # Giá trị mặc định
        self.entry_nodes.pack(side=tk.LEFT, padx=5)

        tk.Label(input_frame, text="Xác suất nối cạnh (0.1 - 1.0):", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        self.entry_prob = tk.Entry(input_frame, width=10)
        self.entry_prob.insert(0, "0.4")  # Giá trị mặc định
        self.entry_prob.pack(side=tk.LEFT, padx=5)

        # Nút chức năng
        btn_gen = tk.Button(input_frame, text="1. Tạo Đồ Thị Ngẫu Nhiên", command=self.generate_graph, bg="lightblue")
        btn_gen.pack(side=tk.LEFT, padx=10)

        btn_run = tk.Button(input_frame, text="2. Chạy Tô Màu (Theo thuật toán)", command=self.run_coloring_algorithm,
                            bg="lightgreen")
        btn_run.pack(side=tk.LEFT, padx=10)

        # --- KHUNG HIỂN THỊ KẾT QUẢ ---
        self.info_label = tk.Label(self.root, text="Trạng thái: Chưa có đồ thị", font=("Arial", 12, "bold"), fg="blue")
        self.info_label.pack(pady=5)

        # --- KHUNG VẼ ĐỒ THỊ (Matplotlib canvas) ---
        self.figure, self.ax = plt.subplots(figsize=(8, 6))
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.root)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Biến lưu trữ đồ thị
        self.G = None
        self.pos = None  # Vị trí các đỉnh để vẽ không bị nhảy lung tung

    def generate_graph(self):
        """Tạo đồ thị ngẫu nhiên dựa trên input người dùng"""
        try:
            n = int(self.entry_nodes.get())
            p = float(self.entry_prob.get())

            if n <= 0 or p < 0 or p > 1:
                messagebox.showerror("Lỗi", "Vui lòng nhập số đỉnh > 0 và xác suất từ 0 đến 1.")
                return

            # Tạo đồ thị ngẫu nhiên
            self.G = nx.erdos_renyi_graph(n, p)
            # Tính toán layout (vị trí) cố định cho các đỉnh
            self.pos = nx.spring_layout(self.G, seed=42)

            self.draw_graph(node_colors='lightgray', title="Đồ thị ban đầu (Chưa tô màu)")
            self.info_label.config(text=f"Đã tạo đồ thị với {n} đỉnh và {self.G.number_of_edges()} cạnh.")

        except ValueError:
            messagebox.showerror("Lỗi", "Dữ liệu nhập vào không hợp lệ.")

    def run_coloring_algorithm(self):
        """Thực hiện thuật toán theo yêu cầu: Chọn Max Bậc -> Tô màu -> Hạ bậc"""
        if self.G is None:
            messagebox.showwarning("Cảnh báo", "Vui lòng tạo đồ thị trước.")
            return

        # Sao chép đồ thị để tính toán (không ảnh hưởng đồ thị gốc khi vẽ)
        nodes = list(self.G.nodes())

        # Dictionary lưu màu của các đỉnh (Kết quả)
        node_colors_result = {}

        # Tính bậc ban đầu cho tất cả các đỉnh (dùng dictionary để mô phỏng việc hạ bậc)
        current_degrees = {node: self.G.degree(node) for node in nodes}

        # Bảng màu (Danh sách tên màu hoặc mã Hex)
        palette = ['red', 'green', 'blue', 'yellow', 'orange', 'purple', 'cyan', 'magenta', 'pink', 'brown', 'gray']

        # --- BẮT ĐẦU THUẬT TOÁN ---
        # Lặp lại cho đến khi tô màu hết các đỉnh
        while len(node_colors_result) < len(nodes):

            # Bước 1: Chọn đỉnh có bậc lớn nhất trong số các đỉnh chưa tô
            uncolored_nodes = [n for n in nodes if n not in node_colors_result]

            # Sắp xếp giảm dần theo bậc hiện tại
            uncolored_nodes.sort(key=lambda x: current_degrees[x], reverse=True)

            # Lấy đỉnh có bậc lớn nhất (đầu danh sách sau khi sort)
            u = uncolored_nodes[0]

            # Tìm màu hợp lệ cho u
            # Kiểm tra màu của các đỉnh kề (neighbors) đã được tô
            neighbor_colors = {node_colors_result[v] for v in self.G.neighbors(u) if v in node_colors_result}

            # Chọn màu có chỉ số nhỏ nhất mà chưa bị các đỉnh kề dùng
            color_index = 0
            while color_index in neighbor_colors:
                color_index += 1

            # Gán màu
            node_colors_result[u] = color_index

            # Bước 2 & 3: Hạ bậc
            # Đỉnh đã tô màu (u): coi như loại khỏi xét duyệt (bậc logic = -1 hoặc 0, nhưng ta đã loại khỏi list uncolored_nodes rồi)
            current_degrees[u] = 0

            # Những đỉnh có liên hệ (kề với u) và chưa tô màu: bậc := bậc - 1
            for v in self.G.neighbors(u):
                if v not in node_colors_result:
                    current_degrees[v] = current_degrees[v] - 1

        # --- KẾT THÚC THUẬT TOÁN ---

        # Chuẩn bị dữ liệu để vẽ
        # Chuyển đổi index màu thành tên màu thực tế
        final_colors = []
        num_colors_used = max(node_colors_result.values()) + 1

        for node in self.G.nodes():
            c_idx = node_colors_result[node]
            # Nếu hết màu trong bảng palette thì dùng màu đen, hoặc random (để demo đơn giản ta dùng modulo)
            final_colors.append(palette[c_idx % len(palette)])

        self.draw_graph(node_colors=final_colors, title=f"Kết quả: Đã tô xong dùng {num_colors_used} màu")
        self.info_label.config(text=f"Hoàn tất! Số màu tối ưu tìm được: {num_colors_used}. (Thuật toán tham lam)")

    def draw_graph(self, node_colors, title):
        """Hàm vẽ đồ thị lên giao diện"""
        self.ax.clear()
        nx.draw(self.G, pos=self.pos, ax=self.ax, with_labels=True,
                node_color=node_colors, node_size=600, font_color='white', font_weight='bold', edge_color='gray')
        self.ax.set_title(title)
        self.canvas.draw()


if __name__ == "__main__":
    root = tk.Tk()
    app = GraphColoringApp(root)
    root.mainloop()