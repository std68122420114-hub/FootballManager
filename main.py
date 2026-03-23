import sys
import sqlite3
from PyQt6.QtWidgets import QApplication, QMainWindow, QTableWidgetItem, QMessageBox
from PyQt6.uic import loadUi

class FootballApp(QMainWindow):
    def __init__(self):
        super().__init__()
        loadUi('football.ui', self)
        self.setWindowTitle("Worrapat Football Manager v2.0 (SQLite)")
        
        # เชื่อมต่อฐานข้อมูล SQLite (ถ้าไม่มีไฟล์มันจะสร้างให้เองชื่อ football_db.db)
        self.conn = sqlite3.connect('football_db.db')
        self.create_table() # สร้างตารางถ้ายังไม่มี
        
        # เชื่อมต่อปุ่มต่างๆ
        self.btn_add.clicked.connect(self.add_player)
        self.btn_edit.clicked.connect(self.edit_player)
        self.btn_delete.clicked.connect(self.delete_player)
        self.btn_clear.clicked.connect(self.clear_fields)
        self.btn_search.clicked.connect(self.search_player)
        self.tableWidget.itemClicked.connect(self.load_data_to_fields)
        
        self.load_all_data() # โหลดข้อมูลจากฐานข้อมูลมาโชว์ในตารางทันทีที่เปิดเครื่อง

    def create_table(self):
        cursor = self.conn.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS players 
                          (name TEXT, club TEXT, position TEXT, number TEXT)''')
        self.conn.commit()

    def load_all_data(self):
        self.tableWidget.setRowCount(0)
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM players")
        for row_data in cursor.fetchall():
            row = self.tableWidget.rowCount()
            self.tableWidget.insertRow(row)
            for column, data in enumerate(row_data):
                self.tableWidget.setItem(row, column, QTableWidgetItem(str(data)))

    def add_player(self):
        name = self.txt_name.text()
        if not name: return
        
        cursor = self.conn.cursor()
        cursor.execute("INSERT INTO players VALUES (?, ?, ?, ?)", 
                       (name, self.txt_club.text(), self.txt_pos.text(), self.txt_num.text()))
        self.conn.commit()
        self.load_all_data()
        self.clear_fields()

    def edit_player(self):
        name = self.txt_name.text()
        if not name: return
        
        cursor = self.conn.cursor()
        # ใช้ชื่อนักเตะเป็นหลักในการอัปเดต
        cursor.execute("UPDATE players SET club=?, position=?, number=? WHERE name=?", 
                       (self.txt_club.text(), self.txt_pos.text(), self.txt_num.text(), name))
        self.conn.commit()
        self.load_all_data()
        QMessageBox.information(self, "สำเร็จ", "แก้ไขข้อมูลในฐานข้อมูลแล้ว!")

    def delete_player(self):
        name = self.txt_name.text()
        if name:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM players WHERE name=?", (name,))
            self.conn.commit()
            self.load_all_data()
            self.clear_fields()

    def search_player(self):
        search_text = self.txt_name.text()
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM players WHERE name LIKE ?", ('%' + search_text + '%',))
        result = cursor.fetchall()
        
        self.tableWidget.setRowCount(0)
        for row_data in result:
            row = self.tableWidget.rowCount()
            self.tableWidget.insertRow(row)
            for column, data in enumerate(row_data):
                self.tableWidget.setItem(row, column, QTableWidgetItem(str(data)))

    def load_data_to_fields(self, item):
        row = item.row()
        self.txt_name.setText(self.tableWidget.item(row, 0).text())
        self.txt_club.setText(self.tableWidget.item(row, 1).text())
        self.txt_pos.setText(self.tableWidget.item(row, 2).text())
        self.txt_num.setText(self.tableWidget.item(row, 3).text())

    def clear_fields(self):
        self.txt_name.clear(); self.txt_club.clear(); self.txt_pos.clear(); self.txt_num.clear()
        self.load_all_data()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = FootballApp(); window.show(); sys.exit(app.exec())