import sqlite3
import sys
import os
import tempfile
from PyQt6.QtCore import QUrl, Qt, QSize
from PyQt6.QtGui import QPixmap, QIcon
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
from PyQt6.QtWidgets import QApplication, QMainWindow, QFileDialog, QWidget, QErrorMessage, QPushButton, \
    QAbstractItemView, QHeaderView, QMessageBox, QGridLayout
from PyQt6 import QtWidgets
from CAlbum import Ui_Form
from WPAlbum import Ui_Albplayer
from CSong import SongC
from DelAlb import DelAlbUI
from WPMW import WPMW
from EntOrReg import EnterOrReg


class DelAlbum(QWidget, DelAlbUI):
    def __init__(self, mainwindow, ID):
        self.__window_new = None
        super().__init__()
        self.setupUi(self)
        self.ID = ID
        self.deleteAlbum()
        self.DelAlbSol.accepted.connect(self.Delete)
        self.DelAlbSol.rejected.connect(self.Exit)
        self.mainwindow = mainwindow

    def deleteAlbum(self):
        con = sqlite3.connect("wplayer.sqlite3")
        cur = con.cursor()
        albums = cur.execute("""SELECT name FROM Albums WHERE name != 'Все песни' and user_id = ?""",
                             (self.ID,)).fetchall()
        for album in albums:
            self.Albums.addItem(album[0])
        con.commit()
        con.close()

    def Delete(self):
        con = sqlite3.connect("wplayer.sqlite3")
        cur = con.cursor()
        answer = QMessageBox.question(self, 'Предупреждение', 'Вы хотите удалить данный альбом',
                                      QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if answer == QMessageBox.StandardButton.Yes:
            cur.execute("delete from Songs Where album = ? and user = ?",
                        (self.Albums.currentText(), self.ID ))
            cur.execute("delete from Albums WHERE name = ? and user_id = ?",
                        (self.Albums.currentText(), self.ID))
        con.commit()
        con.close()
        self.mainwindow.hide()
        self.__window_new = WPlayerMain(self.ID)
        self.__window_new.show()
        self.mainwindow.hide()
        self.close()

    def Exit(self):
        self.close()


class AlbumShower(QWidget, Ui_Albplayer):
    def __init__(self, playerclass, ID):
        super().__init__()
        self.setupUi(self)
        self.ID = ID
        self.player = playerclass
        self.namealb = None

    @staticmethod
    def data(connect, start, end):
        return connect[start:end]

    def openAlbum(self, name,  desc=None, img=None):
        self.namealb = name
        self.show()
        self.namealbum.setText(name)
        self.descriptionalb.setText(desc)
        if img:
            self.imglabel.setPixmap(QPixmap(img).scaled(self.imglabel.width(), self.imglabel.height()))
        else:
            self.imglabel.setText(name)
        self.GenerateTable()

    def GenerateTable(self):
        chunk = 100

        con = sqlite3.connect("wplayer.sqlite3")
        cur = con.cursor()
        songs = cur.execute("SELECT name, id FROM songs WHERE album = ? and user = ?",
                            (self.namealb, self.ID)).fetchall()

        self.allsongs.clear()
        self.allsongs.setColumnCount(5)
        self.allsongs.setRowCount(len(songs))
        self.allsongs.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.allsongs.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.allsongs.horizontalHeader().setVisible(False)
        self.allsongs.setColumnHidden(4, True)
        self.allsongs.blockSignals(True)

        for start in range(0, len(songs), chunk):
            end_row = min(start + chunk, len(songs))
            songs_data = self.data(songs, start, end_row)
            for r, songdata in enumerate(songs_data):
                item = QtWidgets
                self.allsongs.setItem(r, 0, item.QTableWidgetItem(songdata[0]))
                self.allsongs.setItem(r, 1, item.QTableWidgetItem('Запустить'))
                self.allsongs.setItem(r, 2, item.QTableWidgetItem('Остановить'))
                self.allsongs.setItem(r, 3, item.QTableWidgetItem('Удалить'))
                self.allsongs.setItem(r, 4, item.QTableWidgetItem(str(songdata[1])))

        con.commit()
        con.close()
        self.allsongs.blockSignals(False)
        self.allsongs.cellClicked.connect(self.ChooseSongAndAction)

    def ChooseSongAndAction(self, row, col):
        con = sqlite3.connect("wplayer.sqlite3")
        cur = con.cursor()

        song_clicked = self.sender()
        solution = song_clicked.item(row, col).text()
        ids = song_clicked.item(row, 4).text()
        song = cur.execute("SELECT music_file FROM songs WHERE id = ? and user = ?",
                           (ids, self.ID)).fetchone()

        if solution == 'Удалить':
                answer = QMessageBox.question(self, 'Confirmation', 'Вы хотите удалить данную песню',
                                          QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
                if answer == QMessageBox.StandardButton.Yes:
                    cur.execute('DELETE FROM songs WHERE id = ? and user = ?', (ids, self.ID))
                    song_clicked.removeRow(row)

        self.player.Play(song, solution)
        con.commit()
        con.close()


class Player(QWidget):
    def __init__(self):
        super().__init__()
        self.player = QMediaPlayer(self)
        audio_output = QAudioOutput(self)
        self.player.setAudioOutput(audio_output)
        self.temp_file = None # Переменная для хранения пути к файлу

    def Play(self, song, solution):
        self.cleanup()
        self.temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")

        try:
            self.temp_file.write(song[0])
        except IOError as e:
            print(f"Ошибка записи в файл: {e}")
        finally:
            self.temp_file.flush()
            self.temp_file.close()

        if not self.temp_file:
            return

        url = QUrl.fromLocalFile(self.temp_file.name)

        if solution == 'Запустить':
            self.player.setSource(url)
            self.player.play()
        elif solution == 'Остановить':
            self.player.stop()


    def cleanup(self):
        if self.temp_file is not None:
            try:
                self.player.stop()
                os.remove(self.temp_file.name)
            except Exception as e:
                pass
            finally:
                self.temp_file = None

    def closeEvent(self, event):
        self.cleanup()
        event.accept()


class CSong(QWidget, SongC):
    def __init__(self, ID):
        super().__init__()
        self.setupUi(self)
        self.ID = ID
        self.file = None
        self.error = QErrorMessage(self)
        self.init_conUi()

    def init_conUi(self):
        self.musicfile.clicked.connect(self.OpenMusic)
        self.SongSolution.accepted.connect(self.AddMusic)
        self.SongSolution.rejected.connect(self.closeWindow)
        self.addsong()

    def addsong(self):
        con = sqlite3.connect('wplayer.sqlite3')
        cur = con.cursor()
        self.ChooseAlb.clear()
        self.ChooseAlb.addItem('Все песни')
        all_albums = cur.execute("SELECT name FROM Albums where user_id=?", (self.ID,)).fetchall()
        for album in all_albums:
            self.ChooseAlb.addItem(album[0])

    def OpenMusic(self):
        self.file, _ = QFileDialog.getOpenFileName(self, 'Add Song', "", "Music Files (*.mp3)")
        self.NameLine.setText(self.file.split('/')[-1])

    def AddMusic(self):
        con = sqlite3.connect('wplayer.sqlite3')
        cur = con.cursor()

        if not self.file:
            self.error.showMessage('Вы не выбрали файл c песней')
            return

        if not self.NameLine.text():
            self.error.showMessage('Вы не ввели название песни')
            return

        with open(self.file, 'rb') as f:
            file = f.read()
            test = cur.execute("""SELECT album FROM Songs 
                                WHERE music_file = ? AND album = ? AND user = ?""",
                               (file, self.ChooseAlb.currentText(), self.ID)).fetchone()
            if not test:
                all_test = cur.execute("""SELECT album FROM Songs 
                                WHERE music_file = ? AND album = ? AND user = ?""",
                               (file, 'Все песни', self.ID)).fetchone()
                if not all_test and self.ChooseAlb.currentText() != 'Все песни':
                    cur.execute("INSERT INTO Songs(name, album, music_file, user) VALUES (?, ?, ?, ?)",
                                (self.NameLine.text(), 'Все песни', file, self.ID))
                cur.execute("INSERT INTO Songs(name, album, music_file, user) VALUES (?, ?, ?, ?)",
                            (self.NameLine.text(), self.ChooseAlb.currentText(), file, self.ID))
            elif test[0] == 'Все песни':
                self.error.showMessage('Такая песня уже есть. Смените название или Выберете другую песню')
                con.close()
                return
            elif test[0] == self.ChooseAlb.currentText():
                self.error.showMessage(f'Такая песня уже есть в альбоме {self.ChooseAlb.currentText()}')
                con.close()
                return
        con.commit()
        con.close()
        self.close()

    def closeWindow(self):
        self.close()


class CreateAlbum(QWidget, Ui_Form):
    def __init__(self, parent=None):
        super(CreateAlbum, self).__init__()
        self.image = None
        self.setupUi(self)
        self.SetImage.setText('Выбрать файл')
        self.SetImage.clicked.connect(self.SetAlbumImage)
        self.mainwindow = parent
        self.Solution.accepted.connect(self.CreateBtnAlbum)
        self.Solution.rejected.connect(self.CancelBtn)

    def SetAlbumImage(self):
        file, _ = QFileDialog.getOpenFileName(self, 'Выбрать картинку')
        if file:
            with open(file):
                self.image = QPixmap(file)
                self.image = self.image.scaled(90, 110)
                self.imglbl.setPixmap(self.image)
                self.image = file
        else:
            QErrorMessage(self).showMessage('Файл не найден или поврежден!')

    def CreateBtnAlbum(self):
        errorinf = QErrorMessage(self)
        name = self.Name.text()
        if not name:
            errorinf.showMessage('Введите имя')
            return
        description = self.Description.toPlainText()
        image = self.image
        self.mainwindow.CreateBtn(name, description, image)
        self.close()

    def CancelBtn(self):
        self.close()


class WPlayerMain(QMainWindow, WPMW):
    x = 0
    y = 33
    def __init__(self, ID):
        super().__init__()
        self.setupUi(self)
        self.createalbum = None
        self.albplayer = None
        self.songadder = None
        self.albdeleter = None
        self.ID = ID
        self.player = Player()
        self.container = QWidget()
        self.scrollArea.setWidget(self.container)
        self.container.setAutoFillBackground(True)
        self.scrollArea.setWidgetResizable(True)
        self.grid_layout = QGridLayout(self.container)
        self.grid_layout.setHorizontalSpacing(0)
        self.grid_layout.setVerticalSpacing(0)
        self.grid_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self.AllSongsAlbum()
        self.loadBtn()
        self.BtnCon()

    def AllSongsAlbum(self):
        con = sqlite3.connect('wplayer.sqlite3')
        cur = con.cursor()
        test = cur.execute("""select name from Albums WHERE name = ? and user_id = ?""",
                           ('Все песни', self.ID,)).fetchone()

        if not test:
            cur.execute("INSERT INTO Albums(name, user_id) VALUES (?, ?)", ('Все песни', self.ID,))

        con.commit()
        con.close()


    def loadBtn(self):
        con = sqlite3.connect('wplayer.sqlite3')
        cur = con.cursor()
        res = cur.execute("SELECT * FROM Albums WHERE name != 'Все песни' AND user_id = ?", (self.ID,)).fetchall()
        con.close()

        while self.grid_layout.count():
            widget = self.grid_layout.takeAt(0).widget()
            if widget:
                widget.deleteLater()

        button_width = 90
        button_height = 110
        cols_in_row = 7

        for idx, data in enumerate(res):
            btn = QPushButton(self.container)
            btn.setFixedSize(button_width, button_height)
            btn.setObjectName(data[1])

            if data[4]:
                img = QPixmap(data[4]).scaled(button_width, button_height, Qt.AspectRatioMode.KeepAspectRatio)
                btn.setIcon(QIcon(img))
                btn.setIconSize(QSize(button_width, button_height))
            else:
                btn.setText(data[1])
            btn.clicked.connect(self.ShowAlbum)
            self.grid_layout.addWidget(btn, idx // cols_in_row, idx % cols_in_row)
        self.scrollArea.updateGeometry()

    def BtnCon(self):
        self.allsongsbtn.clicked.connect(self.ShowAlbum)
        self.addalbum.clicked.connect(self.AddAlbum)
        self.installsong.triggered.connect(self.AddSong)
        self.deletealb.triggered.connect(self.DelAlb)

    def AddAlbum(self):
        self.createalbum = CreateAlbum(self)
        self.createalbum.show()

    def CreateBtn(self, name, description=None, image=None):
        con = sqlite3.connect('wplayer.sqlite3')
        cur = con.cursor()
        havealbumtest = cur.execute("SELECT * FROM albums WHERE name = ?", (name,)).fetchone()

        if havealbumtest:
            self.errorMsg.showMessage("Альбом с таким именем уже существует.")
            return

        cur.execute("INSERT INTO Albums(name, description, image, user_id) VALUES (?, ?, ?, ?)",
                    (name, description, image, self.ID))
        con.commit()
        con.close()

        button_width = 90
        button_height = 110
        btn = QPushButton(self.container)
        btn.setFixedSize(button_width, button_height)
        btn.setObjectName(name)

        if image:
            img = QPixmap(image).scaled(button_width, button_height)
            btn.setIcon(QIcon(img))
            btn.setIconSize(QSize(button_width, button_height))
        else:
            btn.setText(name)

        btn.clicked.connect(self.ShowAlbum)
        grid_layout = self.container.layout()

        if grid_layout is None:
            grid_layout = QGridLayout(self.container)
            grid_layout.setHorizontalSpacing(0)
            grid_layout.setVerticalSpacing(0)
            grid_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        last_btn_count = grid_layout.count()
        next_row = last_btn_count // 7
        next_col = last_btn_count % 7
        grid_layout.addWidget(btn, next_row, next_col)
        self.scrollArea.updateGeometry()

    def ShowAlbum(self):
        con = sqlite3.connect('wplayer.sqlite3')
        cur = con.cursor()
        name = self.sender().objectName()
        description, image = cur.execute("SELECT description, image FROM Albums WHERE name = ? and user_id = ?",
                                         (name, self.ID)).fetchone()
        self.albplayer = AlbumShower(self.player, self.ID)
        self.albplayer.openAlbum(name, description, image)
        con.commit()
        con.close()

    def AddSong(self):
        self.songadder = CSong(self.ID)
        self.songadder.show()

    def DelAlb(self):
        self.albdeleter = DelAlbum(self, self.ID)
        self.albdeleter.show()

    def closeEvent(self, event):
        if hasattr(self, 'albplayer') and isinstance(self.albplayer, Player):
            self.albplayer.player.stop()
            self.albplayer.cleanup()
        event.accept()


class EntOrReg(QWidget, EnterOrReg):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.mainWindow = None
        self.enterbtn.clicked.connect(self.Enter)
        self.registrationbtn.clicked.connect(self.Reg)

    def Reg(self):
        con = sqlite3.connect('wplayer.sqlite3')
        cur = con.cursor()
        login = self.loginenter.text()
        password = self.passwordenter.text()

        if not login:
            QErrorMessage(self).showMessage('Введите логин!')
            return

        if not password:
            QErrorMessage(self).showMessage('Введите пароль!')
            return

        test = cur.execute("Select login from members where login = ?", (login,)).fetchone()

        if test:
            QErrorMessage(self).showMessage('Такой пользователь уже существует повторите попытку')
            return

        cur.execute("INSERT INTO members (login, password) VALUES (?, ?)", (login, password,))
        ids = cur.execute("SELECT id FROM members WHERE login = ?", (login,)).fetchone()
        con.commit()
        con.close()

        self.mainWindow = WPlayerMain(ids[0])
        self.mainWindow.show()
        self.close()


    def Enter(self):
        con = sqlite3.connect('wplayer.sqlite3')
        cur = con.cursor()

        login = self.loginenter.text()
        password = self.passwordenter.text()

        if not login:
            QErrorMessage(self).showMessage('Введите логин!')
            return

        if not password:
            QErrorMessage(self).showMessage('Введите пароль!')
            return

        testlogin = cur.execute("Select login, password, id from members where login = ?", (login,)).fetchone()
        
        if not testlogin:
            QErrorMessage(self).showMessage('Такого пользователя не существует')
            return
        
        if testlogin[1] != password:
            QErrorMessage(self).showMessage('Пароли не совпадают')
            return

        con.commit()
        con.close()
        self.mainWindow = WPlayerMain(testlogin[-1])
        self.mainWindow.show()
        self.close()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = EntOrReg()
    window.show()
    sys.exit(app.exec())