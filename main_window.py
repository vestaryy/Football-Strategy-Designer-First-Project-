from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout,
                             QRadioButton, QLineEdit, QButtonGroup, QCheckBox, QMainWindow
                             )
import sqlite3
import sys
import os
from PyQt6.QtCore import Qt, QPoint, QPropertyAnimation, QEasingCurve, QMetaObject, QCoreApplication
from PyQt6.QtGui import QTransform, QIcon, QPainter, QColor, QPixmap
from PyQt6.QtWidgets import QApplication, QPushButton, QInputDialog, QMessageBox, QLabel, QWidget


def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)


class CustomDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Добавление футболиста")
        self.setFixedSize(300, 150)

        layout = QVBoxLayout()

        self.radio_player = QRadioButton("Игрок")
        self.radio_opponent = QRadioButton("Противник")

        self.button_group = QButtonGroup()
        self.button_group.addButton(self.radio_player)
        self.button_group.addButton(self.radio_opponent)

        self.radio_player.setChecked(True)

        self.surname_label = QLabel("Фамилия:")
        self.surname_input = QLineEdit()

        self.radio_player.toggled.connect(self.toggle_surname_input)
        self.radio_opponent.toggled.connect(self.toggle_surname_input)

        self.button_layout = QHBoxLayout()
        self.ok_button = QPushButton("Ок")
        self.cancel_button = QPushButton("Назад")

        self.ok_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)

        layout.addWidget(self.radio_player)
        layout.addWidget(self.radio_opponent)
        layout.addWidget(self.surname_label)
        layout.addWidget(self.surname_input)

        self.button_layout.addWidget(self.ok_button)
        self.button_layout.addWidget(self.cancel_button)
        layout.addLayout(self.button_layout)
        self.setLayout(layout)
        self.toggle_surname_input()

    def toggle_surname_input(self):
        if self.radio_player.isChecked():
            self.surname_label.show()
            self.surname_input.show()
        else:
            self.surname_label.hide()
            self.surname_input.hide()

    def get_data(self):
        if self.radio_player.isChecked():
            return "player", self.surname_input.text()
        else:
            return "opponent", None


class Instruction(QDialog):
    def __init__(self, parent=None, for_anim=True):
        super().__init__(parent)
        self.setWindowTitle('Инструкция')

        self.check_btn = QCheckBox('Больше не показывать')
        self.check_btn.clicked.connect(self.change_value)

        self.ok_btn = QPushButton('ОК')
        self.ok_btn.clicked.connect(lambda: self.close())

        self.label = QLabel()

        self.for_anim = for_anim

        if self.for_anim:
            self.setFixedSize(400, 100)
            self.label.setText(
                '<b>Перетащите игрока в точку, зажав ЛКМ, куда он должен перейти. '
                'После отпускания ЛКМ запоминается конечная точка игрока. '
                'Если хотите ее изменить, просто перетащите игрока в нужную точку. '
                'После передвижений игроков запустите анимацию с помощью кнопки.</b>'
            )
        else:
            self.setFixedSize(350, 80)
            self.label.setText(
                '<b>Кликните на игрока в режиме удаления, которого хотите удалить.<b>'
            )

        self.label.setWordWrap(True)

        layout = QVBoxLayout()
        layout.addWidget(self.label)

        buttons_layout = QHBoxLayout()
        buttons_layout.addWidget(self.check_btn)
        buttons_layout.addStretch()
        buttons_layout.addWidget(self.ok_btn)

        layout.addLayout(buttons_layout)
        self.setLayout(layout)

    def change_value(self):
        if self.for_anim:
            self.parent().show_again_anim = not self.check_btn.isChecked()
        else:
            self.parent().show_again_delete = not self.check_btn.isChecked()


class Player(QPushButton):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.dragging = False
        self.offset = QPoint()
        self.press_x = None
        self.press_y = None

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = True
            self.offset = event.position().toPoint()
            self.press_x = self.mapToParent(event.position().toPoint()).x()
            self.press_y = self.mapToParent(event.position().toPoint()).y()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.dragging and event.buttons() & Qt.MouseButton.LeftButton:
            new_pos = self.mapToParent(event.position().toPoint()) - self.offset
            if (600 > new_pos.x() > 200) and (0 < new_pos.y() < 600):
                self.move(new_pos)
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = False
            self.coord_x = self.x()
            self.coord_y = self.y()
        super().mouseReleaseEvent(event)


class Ui_Form(object):
    def setupUi(self, Form):
        Form.setFixedSize(650, 650)
        self.central_widget = QWidget(parent=Form)
        self.central_widget.setObjectName("central_widget")

        self.main_layout = QHBoxLayout(self.central_widget)
        self.main_layout.setObjectName("main_layout")

        self.buttons_container = QWidget(parent=self.central_widget)
        self.buttons_container.setObjectName("buttons_container")

        self.buttons_layout = QVBoxLayout(self.buttons_container)
        self.buttons_layout.setObjectName("buttons_layout")
        self.buttons_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.change_field = QPushButton(parent=self.buttons_container)
        self.change_field.setObjectName("pushButton")
        self.buttons_layout.addWidget(self.change_field)

        self.animation_btn = QPushButton(parent=self.buttons_container)
        self.animation_btn.setObjectName("animation_btn")
        self.buttons_layout.addWidget(self.animation_btn)

        self.start_animation = QPushButton(parent=self.buttons_container)
        self.animation_btn.setObjectName("start_animation")
        self.buttons_layout.addWidget(self.start_animation)

        self.clear_animation = QPushButton(parent=self.buttons_container)
        self.animation_btn.setObjectName("clear_animation")
        self.buttons_layout.addWidget(self.clear_animation)

        self.delete_player = QPushButton(parent=self.buttons_container)
        self.delete_player.setObjectName("delete_player")
        self.buttons_layout.addWidget(self.delete_player)

        self.append_player = QPushButton(parent=self.buttons_container)
        self.append_player.setObjectName("append_player")
        self.buttons_layout.addWidget(self.append_player)

        self.save_scheme = QPushButton(parent=self.buttons_container)
        self.save_scheme.setObjectName("pushButton")
        self.buttons_layout.addWidget(self.save_scheme)

        self.load_scheme = QPushButton(parent=self.buttons_container)
        self.load_scheme.setObjectName("pushButton")
        self.buttons_layout.addWidget(self.load_scheme)

        self.delete_scheme = QPushButton(parent=self.buttons_container)
        self.delete_scheme.setObjectName("pushButton")
        self.buttons_layout.addWidget(self.delete_scheme)

        self.clear = QPushButton(parent=self.buttons_container)
        self.clear.setObjectName("pushButton")
        self.buttons_layout.addWidget(self.clear)

        self.main_layout.addWidget(self.buttons_container)

        self.image_layout = QVBoxLayout()
        self.image_layout.setObjectName("image_layout")

        self.field = QLabel(parent=self.central_widget)
        self.field.setObjectName("field")
        self.field.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addWidget(self.field)

        self.main_layout.addLayout(self.image_layout)

        self.main_layout.setStretchFactor(self.buttons_container, 1)
        self.main_layout.setStretchFactor(self.image_layout, 3)

        Form.setCentralWidget(self.central_widget)

        self.retranslateUi(Form)
        QMetaObject.connectSlotsByName(Form)

    def retranslateUi(self, Form):
        _translate = QCoreApplication.translate
        Form.setWindowTitle(_translate("Form", "Проектировщик футбольной стратегии"))
        self.change_field.setText(_translate("Form", "🔃 Сменить поле"))
        self.delete_player.setText(_translate("Form", "❌Удалить игрока"))
        self.animation_btn.setText(_translate('Form', "🎬Режим анимации"))
        self.start_animation.setText(_translate('Form', "▶️Запуск анимации"))
        self.append_player.setText(_translate("Form", "➕Добавить игрока"))
        self.save_scheme.setText(_translate("Form", "💾 Сохранить схему"))
        self.delete_scheme.setText(_translate("Form", "🗑️ Удалить схему"))
        self.load_scheme.setText(_translate("Form", "📂 Загрузить схему"))
        self.clear.setText(_translate("Form", '🧹Очистить'))
        self.clear_animation.setText(_translate("Form", "🛠️ Сброс анимации"))


class MainWindow(QMainWindow, Ui_Form):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.initUI()

    def initUI(self):
        self.setObjectName('Проектировщик футбольной стратегии')
        self.setStyleSheet("""
                    QMainWindow {
                        background-color: #1b7541;
                    }
                """)
        self.setWindowIcon(QIcon(resource_path('images/ball.png')))

        self.change_field.clicked.connect(self.another_field)
        self.delete_player.clicked.connect(self.delete_player_handler)
        self.append_player.clicked.connect(self.append_player_handler)
        self.save_scheme.clicked.connect(self.save)
        self.delete_scheme.clicked.connect(self.remove_scheme)
        self.load_scheme.clicked.connect(self.load)
        self.clear.clicked.connect(self.clear_players)
        self.animation_btn.clicked.connect(self.animation_player_handler)
        self.start_animation.clicked.connect(self.do_animation)
        self.clear_animation.clicked.connect(self.reset_animation)

        self.con = sqlite3.connect(resource_path('db/saves_db'))
        self.show_again_delete = True
        self.show_again_anim = True
        self.animation_mode = False
        self.delete_mode = False
        self.players = []
        self.in_animation = []
        self.opponent_indentifier = '11011111110000111000011011111101110110010111011101110100'

        self.current_field = 'grass'

        self.button_style = """
                QPushButton {
                    color: white;
                    background-color: transparent;
                    border: 2px solid white;
                    padding: 8px;
                    font-weight: bold;
                    border-radius: 10px;
                    padding: 5px 10px;
                    margin: 10px;
                }
                QPushButton:hover {
                    color: #c4c4c4;
                    border: 2px solid #c4c4c4;
                }
                QPushButton:pressed {
                    border: 2px solid white;
                }
            """

        self.load_field_image()
        self.update_button_styles()

    def paintEvent(self, a0):
        painter = QPainter(self)
        painter.begin(self)
        painter.setBrush(QColor(*(23, 102, 58) if self.current_field == 'grass' else (68, 158, 201)))
        painter.drawRect(15, 45, 170, 560)
        painter.end()

    def update_button_styles(self):
        if self.current_field == 'grass':
            self.button_style = """
                QPushButton {
                    color: white;
                    background-color: transparent;
                    border: 2px solid white;
                    padding: 8px;
                    font-weight: bold;
                    border-radius: 10px;
                    padding: 5px 10px;
                    margin: 10px;
                }
                QPushButton:hover {
                    color: #c4c4c4;
                    border: 2px solid #c4c4c4;
                }
                QPushButton:pressed {
                    border: 2px solid white;
                }
            """
        else:
            self.button_style = """
                QPushButton {
                    color: white;
                    background-color: transparent;
                    border: 2px solid white;
                    padding: 8px;
                    font-weight: bold;
                    border-radius: 10px;
                    padding: 5px 10px;
                    margin: 10px;
                }
                QPushButton:hover {
                    color: black;
                    border: 2px solid black;
                }
                QPushButton:pressed {
                    border: 2px solid white;
                }
            """

        self.change_field.setStyleSheet(self.button_style)
        self.append_player.setStyleSheet(self.button_style)
        self.save_scheme.setStyleSheet(self.button_style)
        self.delete_scheme.setStyleSheet(self.button_style)
        self.load_scheme.setStyleSheet(self.button_style)
        self.clear.setStyleSheet(self.button_style)
        self.start_animation.setStyleSheet(self.button_style)
        self.clear_animation.setStyleSheet(self.button_style)
        if not self.animation_mode:
            self.animation_btn.setStyleSheet(self.button_style)
        else:
            self.animation_btn.setStyleSheet('''QPushButton {
                                color: white;
                                background-color: red;
                                border: 2px solid black;
                                padding: 8px;
                                font-weight: bold;
                                border-radius: 10px;
                                padding: 5px 10px;
                                margin: 10px;
                            }
                            QPushButton:hover {
                                color: black;
                            }

                        ''')

        if not self.delete_mode:
            self.delete_player.setStyleSheet(self.button_style)
        else:
            self.delete_player.setStyleSheet('''QPushButton {
                                color: white;
                                background-color: red;
                                border: 2px solid black;
                                padding: 8px;
                                font-weight: bold;
                                border-radius: 10px;
                                padding: 5px 10px;
                                margin: 10px;
                            }
                            QPushButton:hover {
                                color: black;
                            }

                        ''')

    def load_field_image(self):
        if self.current_field == 'grass':
            pixmap = QPixmap(resource_path('images/grass.png'))
            self.setStyleSheet("""
                        QMainWindow {
                            background-color: #1b7541;
                        }
                    """)
        else:
            pixmap = QPixmap(resource_path('images/hall.png')).transformed(QTransform().rotate(90))
            self.setStyleSheet('''QMainWindow {
                        background-color: #52c5fe;
                    }''')
        self.field.setPixmap(pixmap)
        self.field.setMaximumSize(pixmap.size())
        self.update_button_styles()

    def another_field(self):
        if self.current_field == 'grass':
            self.current_field = 'hall'
        else:
            self.current_field = 'grass'

        self.load_field_image()

    def animation_player_handler(self):
        if not (self.animation_mode or self.delete_mode):
            self.animation_mode = True
            self.animation_btn.setText('Выйти из режима')
            self.animation_btn.setStyleSheet('''QPushButton {
                                color: white;
                                background-color: red;
                                border: 2px solid black;
                                padding: 8px;
                                font-weight: bold;
                                border-radius: 10px;
                                padding: 5px 10px;
                                margin: 10px;
                            }
                            QPushButton:hover {
                                color: black;
                            }

                        ''')
            if self.show_again_anim:
                self.info = Instruction(self)
                self.info.show()



        else:
            self.animation_mode = False
            self.animation_btn.setText('🎬Режим анимации')
            self.animation_btn.setStyleSheet(self.button_style)

    def animation(self):
        if self.animation_mode:
            sender = self.sender()
            start_x = sender.press_x - sender.offset.x()
            start_y = sender.press_y - sender.offset.y()
            end_x = sender.x()
            end_y = sender.y()
            self.in_animation = [item for item in self.in_animation if item[0] != sender]
            self.in_animation.append((sender, start_x, start_y, end_x, end_y))

            sender.move(start_x, start_y)

    def do_animation(self):
        if self.in_animation:
            for player, start_x, start_y, end_x, end_y in self.in_animation:
                anim = QPropertyAnimation(player, b"pos", self)
                anim.setEasingCurve(QEasingCurve.Type.InOutCubic)
                anim.setDuration(1500)
                anim.setStartValue(QPoint(start_x, start_y))
                anim.setEndValue(QPoint(end_x, end_y))
                anim.start()
        else:
            QMessageBox.information(self, 'Информация', 'Вы не передвигали игроков в режиме анимации!')

    def delete_player_handler(self):
        if not (self.animation_mode or self.delete_mode):
            self.delete_mode = True
            self.delete_player.setText('Выйти из режима')
            self.delete_player.setStyleSheet('''QPushButton {
                    color: white;
                    background-color: red;
                    border: 2px solid black;
                    padding: 8px;
                    font-weight: bold;
                    border-radius: 10px;
                    padding: 5px 10px;
                    margin: 10px;
                }
                QPushButton:hover {
                    color: black;
                }

            ''')
            if self.show_again_delete:
                self.delete_info = Instruction(self, for_anim=False)
                self.delete_info.show()
        else:
            self.delete_mode = False
            self.delete_player.setText('❌Удалить игрока')
            self.delete_player.setStyleSheet(self.button_style)

    def remove_player(self):
        if self.delete_mode:
            self.players.remove(self.sender())
            self.sender().deleteLater()

    def reset_animation(self):
        for player, start_x, start_y, end_x, end_y in self.in_animation:
            player.move(start_x, start_y)
        self.in_animation.clear()

    def clear_players(self):
        for player in self.players:
            player.deleteLater()
        self.players.clear()
        self.in_animation.clear()

    def append_player_handler(self):
        dialog = CustomDialog(self)
        dialog.surname_input.setFocus()
        res = dialog.exec()
        type, name = dialog.get_data()
        if type == 'player' and res == QDialog.DialogCode.Accepted:
            player = Player(self)
            player.move(370, 300)
            player.setText(name)
            player.setStyleSheet(f"""
                    QPushButton {{
                        color: white;
                        padding-bottom: -50px;
                        background-image: url('{resource_path('images/red_shirt1.png').replace(chr(92), '/')}');
                        background-repeat: no-repeat;
                        background-position: center;
                        background-size: 10px 20px;
                        border: none;

                    }}
                """)
            player.resize(50 if len(name) <= 5 else 10 * len(name), 65)
            player.show()
            player.clicked.connect(self.remove_player)
            player.clicked.connect(self.animation)
            self.players.append(player)
        elif type == 'opponent' and res == QDialog.DialogCode.Accepted:
            player = Player(self)
            player.move(370, 300)
            player.setText(self.opponent_indentifier)
            player.setStyleSheet(f"""
                                QPushButton {{
                                    color: transparent;
                                    padding-bottom: -50px;
                                    background-image: url('{resource_path('images/black_circle.png').replace(chr(92), '/')}');
                                    background-repeat: no-repeat;
                                    background-position: center;
                                    background-size: 10px 20px;
                                    border: none;

                                }}
                            """)

            player.resize(50, 50)
            player.show()
            player.clicked.connect(self.remove_player)
            player.clicked.connect(self.animation)
            self.players.append(player)

    def save(self):
        name, ok_pressed = QInputDialog.getText(self, "Ввод", "Название схемы")
        if ok_pressed and name.strip():
            string = ''
            for player in self.players:
                string += f'{player.text().strip().replace(' ', 'ȸ')};{player.x()};{player.y()} '
            cur = self.con.cursor()
            ex = cur.execute('INSERT INTO saves(name, information) VALUES(?, ?)', (name.strip(), string))
            self.con.commit()

    def remove_scheme(self):
        cur = self.con.cursor()
        ex = cur.execute('SELECT name FROM saves').fetchall()
        names_of_schemes = []
        for counter in range(len(ex)):
            names_of_schemes.append(ex[counter][0])
        if names_of_schemes:
            scheme, ok_pressed = QInputDialog.getItem(
                self, "Удаление схемы", "Выберете схему",
                names_of_schemes, -1, False)
            if ok_pressed:
                delet = cur.execute('DELETE from saves WHERE name = ?', (scheme,))
                self.con.commit()

        else:
            QMessageBox.information(self, 'Информация', 'Нет сохраненных схем')

    def load(self):
        cur = self.con.cursor()
        ex = cur.execute('SELECT name FROM saves').fetchall()
        names_of_schemes = []
        for counter in range(len(ex)):
            names_of_schemes.append(ex[counter][0])
        if names_of_schemes:

            scheme, ok_pressed = QInputDialog.getItem(
                self, "Загрузка схемы", "Выберете схему",
                names_of_schemes, -1, False)

            if ok_pressed:
                line = cur.execute('SELECT information FROM saves WHERE name = ?', (scheme,)).fetchone()[
                    0].strip().split()
                self.clear_players()
                for item in line:
                    item = item.split(';')
                    player = Player(self)
                    if item[0] != self.opponent_indentifier:
                        player.move(int(item[1]), int(item[2]))
                        player.setText(item[0].replace('ȸ', ' '))
                        player.setStyleSheet(f"""
                                            QPushButton {{
                                                color: white;
                                                padding-bottom: -50px;
                                                background-image: url('{resource_path('images/red_shirt1.png').replace(chr(92), '/')}');
                                                background-repeat: no-repeat;
                                                background-position: center;
                                                background-size: 10px 20px;
                                                border: none;

                                            }}
                                        """)
                        player.resize(50 if len(item[0]) <= 5 else 10 * len(item[0]), 65)
                        player.show()
                        player.clicked.connect(self.remove_player)
                        player.clicked.connect(self.animation)
                        self.players.append(player)
                    else:
                        player.move(int(item[1]), int(item[2]))
                        player.setStyleSheet(f"""
                                                            QPushButton {{
                                                                color: transparent;
                                                                padding-bottom: -50px;
                                                                background-image: url('{resource_path('images/black_circle.png').replace(chr(92), '/')}');
                                                                background-repeat: no-repeat;
                                                                background-position: center;
                                                                background-size: 10px 20px;
                                                                border: none;

                                                            }}
                                                        """)
                        player.setText(self.opponent_indentifier)
                        player.resize(50, 50)
                        player.show()
                        player.clicked.connect(self.remove_player)
                        player.clicked.connect(self.animation)

                        self.players.append(player)
        else:
            QMessageBox.information(self, 'Информация', 'Нет сохраненных схем')


if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = MainWindow()
    ex.show()
    sys.exit(app.exec())
