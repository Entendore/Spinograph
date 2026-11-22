import sys
import math
import random
import noise
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QSlider, 
                             QPushButton, QGroupBox, QFormLayout, QColorDialog)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPixmap, QLinearGradient

# --- Spirograph Class ---
class LayeredSpirograph:
    def __init__(self, width, height, layers=3):
        self.layers = layers
        self.width = width
        self.height = height
        self.reset(width, height)

    def reset(self, width, height):
        self.R = random.randint(50, 200)
        self.r = random.randint(10, 100)
        self.d = random.randint(10, 150)
        self.color_offsets = [random.random()*360 for _ in range(self.layers)]
        self.t = 0
        self.speed = random.randint(1, 10)
        self.points = [[] for _ in range(self.layers)]
        # Perlin noise parameters for subtle motion
        self.noise_x = random.uniform(0, 100)
        self.noise_y = random.uniform(0, 100)
        self.noise_speed = random.uniform(0.001, 0.005)

    def update_point(self, noise_level=1.0):
        # Keep spirograph roughly centered with small Perlin offsets
        base_cx = self.width / 2
        base_cy = self.height / 2
        offset_x = (noise.pnoise1(self.noise_x) - 0.5) * 100  # ±50 px
        offset_y = (noise.pnoise1(self.noise_y) - 0.5) * 100  # ±50 px
        self.cx = base_cx + offset_x
        self.cy = base_cy + offset_y
        self.noise_x += self.noise_speed
        self.noise_y += self.noise_speed

        t_rad = math.radians(self.t)
        for i in range(self.layers):
            scale = 1 + noise_level*0.5
            x = (self.R - self.r) * math.cos(t_rad + i*0.1) * scale + self.d * math.cos(((self.R - self.r)/self.r) * (t_rad + i*0.1)) * scale
            y = (self.R - self.r) * math.sin(t_rad + i*0.1) * scale - self.d * math.sin(((self.R - self.r)/self.r) * (t_rad + i*0.1)) * scale
            self.points[i].append((self.cx + x, self.cy + y))
            if len(self.points[i]) > 500:
                self.points[i].pop(0)
        self.t += self.speed * noise_level

# --- Main Widget ---
class ProfessionalSpirograph(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Professional Psychedelic Spirograph")
        self.setGeometry(100, 100, 1200, 900)

        # Default parameters
        self.num_spirographs = 5
        self.layers = 3
        self.spirographs = [LayeredSpirograph(self.width(), self.height(), self.layers) for _ in range(self.num_spirographs)]

        # Layout
        main_layout = QHBoxLayout()
        self.setLayout(main_layout)

        # --- Sidebar Controls ---
        sidebar = QVBoxLayout()

        # Spirograph settings
        spiro_group = QGroupBox("Spirograph Settings")
        spiro_layout = QFormLayout()

        self.num_slider = QSlider(Qt.Orientation.Horizontal)
        self.num_slider.setRange(1, 20)
        self.num_slider.setValue(self.num_spirographs)
        self.num_slider.valueChanged.connect(self.update_num_spirographs)
        spiro_layout.addRow(QLabel("Number of Spirographs:"), self.num_slider)

        self.layer_slider = QSlider(Qt.Orientation.Horizontal)
        self.layer_slider.setRange(1, 5)
        self.layer_slider.setValue(self.layers)
        self.layer_slider.valueChanged.connect(self.update_layers)
        spiro_layout.addRow(QLabel("Layers per Spirograph:"), self.layer_slider)

        spiro_group.setLayout(spiro_layout)
        sidebar.addWidget(spiro_group)

        # Color settings
        color_group = QGroupBox("Background Gradient")
        color_layout = QVBoxLayout()
        self.bg1_button = QPushButton("Select Color 1")
        self.bg1_button.clicked.connect(self.select_bg1)
        self.bg2_button = QPushButton("Select Color 2")
        self.bg2_button.clicked.connect(self.select_bg2)
        color_layout.addWidget(self.bg1_button)
        color_layout.addWidget(self.bg2_button)
        color_group.setLayout(color_layout)
        sidebar.addWidget(color_group)

        # Action buttons
        action_group = QGroupBox("Actions")
        action_layout = QVBoxLayout()
        self.reset_button = QPushButton("Clear & Randomize")
        self.reset_button.clicked.connect(self.reset_spirographs)
        self.save_button = QPushButton("Save Image")
        self.save_button.clicked.connect(self.save_image)
        action_layout.addWidget(self.reset_button)
        action_layout.addWidget(self.save_button)
        action_group.setLayout(action_layout)
        sidebar.addWidget(action_group)
        sidebar.addStretch()
        main_layout.addLayout(sidebar, 0)

        # Drawing area
        self.drawing_area = QPixmap(self.size())
        self.drawing_area.fill(Qt.GlobalColor.black)
        main_layout.addStretch(1)

        # Perlin noise variables
        self.noise_time = 0.0
        self.bg_noise_time = 0.0
        self.gradient_angle = 0.0
        self.bg_color1 = QColor(0, 0, 0)
        self.bg_color2 = QColor(30, 30, 30)

        # Timers
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_spiro)
        self.timer.start(20)
        self.random_timer = QTimer()
        self.random_timer.timeout.connect(self.randomize_parameters)
        self.random_timer.start(5000)

    # --- Sidebar Callbacks ---
    def update_num_spirographs(self, val):
        self.num_spirographs = val
        while len(self.spirographs) < val:
            self.spirographs.append(LayeredSpirograph(self.width(), self.height(), self.layers))
        while len(self.spirographs) > val:
            self.spirographs.pop()

    def update_layers(self, val):
        self.layers = val
        for spiro in self.spirographs:
            spiro.layers = val
            spiro.points = [[] for _ in range(val)]

    def select_bg1(self):
        color = QColorDialog.getColor()
        if color.isValid():
            self.bg_color1 = color

    def select_bg2(self):
        color = QColorDialog.getColor()
        if color.isValid():
            self.bg_color2 = color

    def reset_spirographs(self):
        for spiro in self.spirographs:
            spiro.reset(self.width(), self.height())
        self.drawing_area.fill(Qt.GlobalColor.black)

    def save_image(self):
        self.drawing_area.save("professional_spirograph.png", "PNG")

    def randomize_parameters(self):
        for spiro in self.spirographs:
            spiro.R = random.randint(50, 200)
            spiro.r = random.randint(10, 100)
            spiro.d = random.randint(10, 150)
            spiro.speed = random.randint(1, 10)
            spiro.color_offsets = [random.random()*360 for _ in range(spiro.layers)]

    # --- Spirograph Update ---
    def get_noise_level(self):
        self.noise_time += 0.01
        return 0.5 + noise.pnoise1(self.noise_time)

    def get_bg_colors(self):
        self.bg_noise_time += 0.0005  # very slow for smooth gradient
        r1 = int((noise.pnoise1(self.bg_noise_time) + 0.5) * 255) % 256
        g1 = int((noise.pnoise1(self.bg_noise_time + 5) + 0.5) * 255) % 256
        b1 = int((noise.pnoise1(self.bg_noise_time + 10) + 0.5) * 255) % 256
        r2 = int((noise.pnoise1(self.bg_noise_time + 15) + 0.5) * 255) % 256
        g2 = int((noise.pnoise1(self.bg_noise_time + 20) + 0.5) * 255) % 256
        b2 = int((noise.pnoise1(self.bg_noise_time + 25) + 0.5) * 255) % 256
        self.bg_color1 = QColor(r1, g1, b1)
        self.bg_color2 = QColor(r2, g2, b2)
        return self.bg_color1, self.bg_color2

    def update_spiro(self):
        noise_level = self.get_noise_level()
        painter = QPainter(self.drawing_area)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Rotating gradient around center
        self.gradient_angle += 0.002
        cx = self.width() / 2
        cy = self.height() / 2
        radius = 200  # small radius to keep gradient centered
        x1 = cx + math.cos(self.gradient_angle) * radius
        y1 = cy + math.sin(self.gradient_angle) * radius
        x2 = cx - math.cos(self.gradient_angle) * radius
        y2 = cy - math.sin(self.gradient_angle) * radius
        color1, color2 = self.get_bg_colors()
        gradient = QLinearGradient(x1, y1, x2, y2)
        gradient.setColorAt(0, color1)
        gradient.setColorAt(1, color2)
        painter.fillRect(0, 0, self.width(), self.height(), QBrush(gradient))

        # Draw spirographs
        for spiro in self.spirographs:
            spiro.update_point(noise_level=noise_level)
            for layer_index, layer_points in enumerate(spiro.points):
                for i in range(len(layer_points)-1):
                    ratio = i / max(len(layer_points), 1)
                    hue = (ratio*360 + spiro.color_offsets[layer_index]) % 360
                    color = QColor.fromHsv(int(hue), 255, 255)
                    pen = QPen(color)
                    pen.setWidth(2)
                    painter.setPen(pen)
                    painter.drawLine(int(layer_points[i][0]), int(layer_points[i][1]),
                                     int(layer_points[i+1][0]), int(layer_points[i+1][1]))
        painter.end()
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.drawPixmap(0, 0, self.drawing_area)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ProfessionalSpirograph()
    window.show()
    sys.exit(app.exec())
