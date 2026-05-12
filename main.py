import sys
import json
import os
from datetime import datetime
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout,
    QHBoxLayout, QMessageBox, QTableWidget, QTableWidgetItem, QCheckBox,
    QFileDialog, QSpinBox
)

class WeatherDiary(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Weather Diary — Дневник погоды")
        self.records = []
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        # Форма ввода
        form_layout = QHBoxLayout()
        self.date_edit = QLineEdit()
        self.date_edit.setPlaceholderText("YYYY-MM-DD")
        self.temp_edit = QSpinBox()
        self.temp_edit.setRange(-50, 50)
        self.desc_edit = QLineEdit()
        self.desc_edit.setPlaceholderText("Описание погоды")
        self.rain_check = QCheckBox("Осадки")
        form_layout.addWidget(QLabel("Дата:"))
        form_layout.addWidget(self.date_edit)
        form_layout.addWidget(QLabel("Темп.:"))
        form_layout.addWidget(self.temp_edit)
        form_layout.addWidget(QLabel("Описание:"))
        form_layout.addWidget(self.desc_edit)
        form_layout.addWidget(self.rain_check)
        layout.addLayout(form_layout)

        btn_add = QPushButton("Добавить запись")
        btn_add.clicked.connect(self.add_record)
        layout.addWidget(btn_add)

        # Фильтрация
        filter_layout = QHBoxLayout()
        self.filter_date = QLineEdit()
        self.filter_date.setPlaceholderText('YYYY-MM-DD')
        self.filter_temp = QSpinBox()
        self.filter_temp.setRange(-50, 50)
        self.filter_temp.setSpecialValueText("Не фильтровать")
        btn_filter = QPushButton("Применить фильтр")
        btn_filter.clicked.connect(self.apply_filter)
        filter_layout.addWidget(QLabel("Дата:"))
        filter_layout.addWidget(self.filter_date)
        filter_layout.addWidget(QLabel("Темп. >"))
        filter_layout.addWidget(self.filter_temp)
        filter_layout.addWidget(btn_filter)
        layout.addLayout(filter_layout)

        # Таблица
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Дата", "Темп.", "Описание", "Осадки"])
        layout.addWidget(self.table)

        # Сохранение/Загрузка
        save_load_layout = QHBoxLayout()
        btn_save = QPushButton("Сохранить JSON")
        btn_load = QPushButton("Загрузить JSON")
        btn_save.clicked.connect(self.save_json)
        btn_load.clicked.connect(self.load_json)
        save_load_layout.addWidget(btn_save)
        save_load_layout.addWidget(btn_load)
        layout.addLayout(save_load_layout)

        self.setLayout(layout)

    def add_record(self):
        date_str = self.date_edit.text().strip()
        try:
            datetime.strptime(date_str, '%Y-%m-%d')
        except Exception:
            QMessageBox.warning(self, "Ошибка", "Дата должна быть в формате YYYY-MM-DD!")
            return

        desc = self.desc_edit.text().strip()
        if not desc:
            QMessageBox.warning(self, "Ошибка", "Описание не должно быть пустым!")
            return

        temp = self.temp_edit.value()
        rain = self.rain_check.isChecked()
        record = {"date": date_str, "temp": temp, "desc": desc, "rain": rain}
        self.records.append(record)
        self.update_table(self.records)

    def update_table(self, records):
        self.table.setRowCount(0)
        for rec in records:
            row_pos = self.table.rowCount()
            self.table.insertRow(row_pos)
            self.table.setItem(row_pos, 0, QTableWidgetItem(rec["date"]))
            self.table.setItem(row_pos, 1, QTableWidgetItem(str(rec["temp"])))
            self.table.setItem(row_pos, 2, QTableWidgetItem(rec["desc"]))
            self.table.setItem(row_pos, 3, QTableWidgetItem("Да" if rec["rain"] else "Нет"))

    def apply_filter(self):
        filtered = self.records
        date_val = self.filter_date.text().strip()
        filter_temp = self.filter_temp.value()
        if date_val:
            filtered = [r for r in filtered if r["date"] == date_val]
        if filter_temp != self.filter_temp.minimum():
            filtered = [r for r in filtered if r["temp"] > filter_temp]
        self.update_table(filtered)

    def save_json(self):
        fname, _ = QFileDialog.getSaveFileName(self, "Сохранить файл", "", "JSON Files (*.json)")
        if fname:
            with open(fname, 'w', encoding='utf-8') as f:
                json.dump(self.records, f, ensure_ascii=False, indent=2)
            QMessageBox.information(self, "Успех", "Файл успешно сохранён!")

    def load_json(self):
        fname, _ = QFileDialog.getOpenFileName(self, "Открыть файл", "", "JSON Files (*.json)")
        if fname:
            with open(fname, 'r', encoding='utf-8') as f:
                self.records = json.load(f)
            self.update_table(self.records)
            QMessageBox.information(self, "Успех", "Файл успешно загружен!")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = WeatherDiary()
    window.show()
    sys.exit(app.exec_())