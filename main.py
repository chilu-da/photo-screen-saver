import sys
import random
import time
from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPixmap, QCursor
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QLabel,
    QGraphicsBlurEffect,
)


# =========================
# 設定
# =========================

PICTURES_DIR = Path(__file__).parent / "pictures"

# 各モニターを操作しなくなってから
# スクリーンセーバーを表示するまでの秒数
IDLE_SECONDS = 60

# 写真の切り替え間隔
IMAGE_INTERVAL_MS = 8000

# 背景のぼかし量
BLUR_RADIUS = 50

# 対応画像
IMAGE_EXTENSIONS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".bmp",
}


# =========================
# スクリーンセーバー
# =========================

class ScreenSaver(QMainWindow):
    def __init__(self, screen, images):
        super().__init__()

        self.screen = screen
        self.screen_geometry = screen.geometry()
        self.images = images

        self.current_index = random.randrange(
            len(self.images)
        )

        # 最後にこのモニター上で
        # マウスを確認した時刻
        self.last_active_time = time.time()

        self.screensaver_active = False

        # =========================
        # ウィンドウ設定
        # =========================

        self.setWindowFlags(
            Qt.FramelessWindowHint
            | Qt.WindowStaysOnTopHint
            | Qt.Tool
        )

        self.setGeometry(
            self.screen_geometry
        )

        # =========================
        # コンテナ
        # =========================

        self.container = QWidget(self)

        self.setCentralWidget(
            self.container
        )

        # =========================
        # 背景
        # =========================

        self.background_label = QLabel(
            self.container
        )

        self.background_label.setAlignment(
            Qt.AlignCenter
        )

        self.background_label.setStyleSheet(
            "background-color: black;"
        )

        self.blur_effect = QGraphicsBlurEffect()

        self.blur_effect.setBlurRadius(
            BLUR_RADIUS
        )

        self.background_label.setGraphicsEffect(
            self.blur_effect
        )

        # =========================
        # 前景
        # =========================

        self.image_label = QLabel(
            self.container
        )

        self.image_label.setAlignment(
            Qt.AlignCenter
        )

        self.image_label.setStyleSheet(
            "background: transparent;"
        )

        # =========================
        # 画像タイマー
        # =========================

        self.image_timer = QTimer(self)

        self.image_timer.timeout.connect(
            self.next_image
        )

    # =========================
    # 表示
    # =========================

    def show_screensaver(self):
        if self.screensaver_active:
            return

        self.screensaver_active = True

        self.setGeometry(
            self.screen_geometry
        )

        self.current_index = random.randrange(
            len(self.images)
        )

        self.show()

        self.raise_()

        self.show_image()

        self.image_timer.start(
            IMAGE_INTERVAL_MS
        )

    # =========================
    # 非表示
    # =========================

    def hide_screensaver(self):
        if not self.screensaver_active:
            return

        self.screensaver_active = False

        self.image_timer.stop()

        self.hide()

        self.last_active_time = time.time()

    # =========================
    # 写真表示
    # =========================

    def show_image(self):
        image_path = self.images[
            self.current_index
        ]

        original = QPixmap(
            str(image_path)
        )

        if original.isNull():
            return

        screen_size = self.container.size()

        if (
            screen_size.width() <= 0
            or screen_size.height() <= 0
        ):
            return

        # =========================
        # 背景
        # =========================

        background = original.scaled(
            screen_size,
            Qt.KeepAspectRatioByExpanding,
            Qt.SmoothTransformation,
        )

        x = (
            background.width()
            - screen_size.width()
        ) // 2

        y = (
            background.height()
            - screen_size.height()
        ) // 2

        background = background.copy(
            x,
            y,
            screen_size.width(),
            screen_size.height(),
        )

        self.background_label.setPixmap(
            background
        )

        self.background_label.setGeometry(
            self.container.rect()
        )

        # =========================
        # 前景
        # =========================

        foreground = original.scaled(
            screen_size,
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation,
        )

        self.image_label.setPixmap(
            foreground
        )

        self.image_label.setGeometry(
            self.container.rect()
        )

        self.image_label.raise_()

    # =========================
    # 次の画像
    # =========================

    def next_image(self):
        self.current_index += 1

        if self.current_index >= len(
            self.images
        ):
            self.current_index = 0

            random.shuffle(
                self.images
            )

        self.show_image()

    # =========================
    # サイズ変更
    # =========================

    def resizeEvent(self, event):
        super().resizeEvent(event)

        self.background_label.setGeometry(
            self.container.rect()
        )

        self.image_label.setGeometry(
            self.container.rect()
        )

        if self.screensaver_active:
            self.show_image()


# =========================
# 画像読み込み
# =========================

def load_images():
    if not PICTURES_DIR.exists():
        print(
            "picturesフォルダが存在しない"
        )
        sys.exit(1)

    images = [
        path
        for path in PICTURES_DIR.iterdir()
        if path.is_file()
        and path.suffix.lower()
        in IMAGE_EXTENSIONS
    ]

    if not images:
        print(
            "picturesフォルダ内に画像がない"
        )
        sys.exit(1)

    random.shuffle(images)

    return images


# =========================
# モニター管理
# =========================

class MonitorManager:
    def __init__(
        self,
        app,
        screensavers
    ):
        self.app = app
        self.screensavers = screensavers

        self.monitor_timer = QTimer()

        self.monitor_timer.timeout.connect(
            self.check_monitors
        )

    # =========================
    # 監視開始
    # =========================

    def start(self):
        self.monitor_timer.start(500)

    # =========================
    # モニター監視
    # =========================

    def check_monitors(self):
        cursor_pos = QCursor.pos()

        now = time.time()

        for saver in self.screensavers:

            # カーソルがこのモニター上にある
            cursor_on_screen = (
                saver.screen_geometry.contains(
                    cursor_pos
                )
            )

            if cursor_on_screen:

                # このモニターを使用中
                saver.last_active_time = now

                # スクリーンセーバー解除
                if saver.screensaver_active:
                    saver.hide_screensaver()

            else:

                # このモニターを操作していない時間
                idle_time = (
                    now
                    - saver.last_active_time
                )

                # 一定時間以上なら表示
                if (
                    idle_time >= IDLE_SECONDS
                    and not saver.screensaver_active
                ):
                    saver.show_screensaver()


# =========================
# メイン
# =========================

def main():
    app = QApplication(sys.argv)

    # 画像読み込み
    images = load_images()

    # 全モニター取得
    screens = app.screens()

    if not screens:
        print(
            "モニターが検出されなかった"
        )
        sys.exit(1)

    # モニターごとに
    # スクリーンセーバーを作成
    screensavers = []

    for screen in screens:

        saver = ScreenSaver(
            screen,
            images.copy()
        )

        screensavers.append(
            saver
        )

    # 監視開始
    manager = MonitorManager(
        app,
        screensavers
    )

    manager.start()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()