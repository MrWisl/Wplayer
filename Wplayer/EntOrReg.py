from PyQt6 import QtCore, QtWidgets


class EnterOrReg(object):
    def setupUi(self, EnterOrReg):
        EnterOrReg.setObjectName("EnterOrReg")
        EnterOrReg.resize(434, 266)
        EnterOrReg.setFixedSize(434, 266)
        self.loginenter = QtWidgets.QLineEdit(parent=EnterOrReg)
        self.loginenter.setGeometry(QtCore.QRect(140, 50, 251, 22))
        self.loginenter.setObjectName("loginenter")
        self.passwordenter = QtWidgets.QLineEdit(parent=EnterOrReg)
        self.passwordenter.setGeometry(QtCore.QRect(140, 100, 251, 22))
        self.passwordenter.setObjectName("passwordenter")
        self.label = QtWidgets.QLabel(parent=EnterOrReg)
        self.label.setGeometry(QtCore.QRect(40, 50, 55, 16))
        self.label.setObjectName("label")
        self.label_2 = QtWidgets.QLabel(parent=EnterOrReg)
        self.label_2.setGeometry(QtCore.QRect(40, 100, 55, 16))
        self.label_2.setObjectName("label_2")
        self.enterbtn = QtWidgets.QPushButton(parent=EnterOrReg)
        self.enterbtn.setGeometry(QtCore.QRect(100, 160, 181, 28))
        self.enterbtn.setObjectName("enterbtn")
        self.registrationbtn = QtWidgets.QPushButton(parent=EnterOrReg)
        self.registrationbtn.setGeometry(QtCore.QRect(100, 200, 181, 28))
        self.registrationbtn.setObjectName("registrationbtn")

        self.retranslateUi(EnterOrReg)
        QtCore.QMetaObject.connectSlotsByName(EnterOrReg)

    def retranslateUi(self, EnterOrReg):
        _translate = QtCore.QCoreApplication.translate
        EnterOrReg.setWindowTitle(_translate("Form", "Вход/Регистрация"))
        self.label.setText(_translate("Form", "Логин"))
        self.label_2.setText(_translate("Form", "Пароль"))
        self.enterbtn.setText(_translate("Form", "Войти"))
        self.registrationbtn.setText(_translate("Form", "Зарегестрироваться"))
