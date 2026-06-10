import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

class GeometricTransformApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Aplikasi Transformasi Geometri Kontemporer")
        self.root.geometry("900x600")

        # Koordinat segitiga asli (sebagai objek matriks homogen [x, y, 1])
        # Segitiga dengan titik (0,0), (2,0), (1,2)
        self.original_coords = np.array([
            [0, 2, 1, 0], # Titik X ditambah penutup ke titik awal
            [0, 0, 2, 0], # Titik Y ditambah penutup ke titik awal
            [1, 1, 1, 1]  # Koordinat homogen
        ])

        self.setup_ui()
        self.update_plot()

    def setup_ui(self):
        # Frame Utama
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Kontrol Panel (Sebelah Kiri)
        control_frame = ttk.LabelFrame(main_frame, text=" Kontrol Transformasi ", padding="10")
        control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)

        # 1. Kontrol Translasi (Pergeseran)
        ttk.Label(control_frame, text="Translasi (Tx, Ty):", font=('Helvetica', 10, 'bold')).pack(anchor=tk.W, pady=(5,0))
        
        ttk.Label(control_frame, text="Geser X:").pack(anchor=tk.W)
        self.slider_tx = ttk.Scale(control_frame, from_=-5, to=5, orient=tk.HORIZONTAL, command=self.on_slider_move)
        self.slider_tx.set(0)
        self.slider_tx.pack(fill=tk.X, pady=2)

        ttk.Label(control_frame, text="Geser Y:").pack(anchor=tk.W)
        self.slider_ty = ttk.Scale(control_frame, from_=-5, to=5, orient=tk.HORIZONTAL, command=self.on_slider_move)
        self.slider_ty.set(0)
        self.slider_ty.pack(fill=tk.X, pady=2)

        ttk.Separator(control_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)

        # 2. Kontrol Rotasi (Perputaran)
        ttk.Label(control_frame, text="Rotasi (Derajat θ):", font=('Helvetica', 10, 'bold')).pack(anchor=tk.W)
        self.slider_angle = ttk.Scale(control_frame, from_=0, to=360, orient=tk.HORIZONTAL, command=self.on_slider_move)
        self.slider_angle.set(0)
        self.slider_angle.pack(fill=tk.X, pady=2)

        ttk.Separator(control_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)

        # 3. Kontrol Scaling (Penskalaan)
        ttk.Label(control_frame, text="Scaling (Sx, Sy):", font=('Helvetica', 10, 'bold')).pack(anchor=tk.W)
        
        ttk.Label(control_frame, text="Skala X:").pack(anchor=tk.W)
        self.slider_sx = ttk.Scale(control_frame, from_=0.1, to=3, orient=tk.HORIZONTAL, command=self.on_slider_move)
        self.slider_sx.set(1)
        self.slider_sx.pack(fill=tk.X, pady=2)

        ttk.Label(control_frame, text="Skala Y:").pack(anchor=tk.W)
        self.slider_sy = ttk.Scale(control_frame, from_=0.1, to=3, orient=tk.HORIZONTAL, command=self.on_slider_move)
        self.slider_sy.set(1)
        self.slider_sy.pack(fill=tk.X, pady=2)
        
        # Tombol Reset
        ttk.Button(control_frame, text="Reset Objek", command=self.reset_transform).pack(side=tk.BOTTOM, fill=tk.X, pady=10)

        # Area Grafik (Sebelah Kanan)
        plot_frame = ttk.Frame(main_frame)
        plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.fig, self.ax = plt.subplots(figsize=(6, 6))
        self.canvas = FigureCanvasTkAgg(self.fig, master=plot_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def on_slider_move(self, event):
        self.update_plot()

    def reset_transform(self):
        self.slider_tx.set(0)
        self.slider_ty.set(0)
        self.slider_angle.set(0)
        self.slider_sx.set(1)
        self.slider_sy.set(1)
        self.update_plot()

    def calculate_transform(self):
        # Mengambil nilai dari sliders
        tx, ty = self.slider_tx.get(), self.slider_ty.get()
        angle = np.radians(self.slider_angle.get())
        sx, sy = self.slider_sx.get(), self.slider_sy.get()

        # Matriks Transformasi Homogen 3x3
        # 1. Matriks Translasi
        T = np.array([
            [1, 0, tx],
            [0, 1, ty],
            [0, 0,  1]
        ])

        # 2. Matriks Rotasi (terhadap titik pusat 0,0)
        R = np.array([
            [np.cos(angle), -np.sin(angle), 0],
            [np.sin(angle),  np.cos(angle), 0],
            [0,              0,             1]
        ])

        # 3. Matriks Scaling
        S = np.array([
            [sx,  0, 0],
            [0,  sy, 0],
            [0,   0, 1]
        ])

        # Kombinasi Transformasi: Hasil = T x R x S x Objek_Asli
        M_combined = T @ R @ S
        transformed_coords = M_combined @ self.original_coords
        
        return transformed_coords

    def update_plot(self):
        self.ax.clear()

        # Mengatur Grid dan Batas Grafik
        self.ax.set_xlim(-7, 7)
        self.ax.set_ylim(-7, 7)
        self.ax.axhline(0, color='black', linewidth=1.2)
        self.ax.axvline(0, color='black', linewidth=1.2)
        self.ax.grid(True, which='both', linestyle='--', linewidth=0.5)
        self.ax.set_aspect('equal')
        self.ax.set_title("Visualisasi Transformasi Geometri 2D")

        # Plot Objek Asli (Warna Abu-abu transparan sebagai referensi)
        self.ax.plot(self.original_coords[0], self.original_coords[1], color='gray', linestyle=':', label='Objek Asli', linewidth=2)
        self.ax.fill(self.original_coords[0], self.original_coords[1], color='gray', alpha=0.2)

        # Hitung koordinat baru berdasarkan transformasi
        new_coords = self.calculate_transform()

        # Plot Objek Hasil Transformasi (Warna Biru)
        self.ax.plot(new_coords[0], new_coords[1], color='#1f77b4', linestyle='-', label='Hasil Transformasi', linewidth=2.5)
        self.ax.fill(new_coords[0], new_coords[1], color='#1f77b4', alpha=0.4)

        # Menampilkan Titik Sudut Hasil Transformasi
        self.ax.scatter(new_coords[0][:-1], new_coords[1][:-1], color='red', zorder=5)

        self.ax.legend(loc='upper right')
        self.canvas.draw()

if __name__ == "__main__":
    root = tk.Tk()
    app = GeometricTransformApp(root)
    root.mainloop()