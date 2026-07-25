STYLES = """
QMainWindow {
    background-color: #121212;
}

#Sidebar {
    background-color: #1e1e1e;
    min-width: 200px;
    max-width: 200px;
    border-right: 1px solid #333;
}

#Sidebar QPushButton {
    background-color: transparent;
    color: #b0b0b0;
    border: none;
    padding: 15px 20px;
    text-align: left;
    font-size: 14px;
    font-weight: bold;
}

#Sidebar QPushButton:hover {
    background-color: #333;
    color: #ffffff;
}

#Sidebar QPushButton[active="true"] {
    background-color: #3d5afe;
    color: #ffffff;
    border-left: 4px solid #ffffff;
}

#ContentArea {
    background-color: #121212;
}

QLabel {
    color: #ffffff;
}

#ClockLabel {
    font-size: 72px;
    font-weight: bold;
}

#DateLabel {
    font-size: 24px;
    color: #b0b0b0;
}

/* Timer and Stopwatch Styles */
QLineEdit {
    background-color: #2c2c2c;
    color: white;
    border: 1px solid #444;
    border-radius: 5px;
    padding: 5px;
    font-size: 18px;
}

QPushButton#ActionBtn {
    background-color: #3d5afe;
    color: white;
    border-radius: 5px;
    padding: 10px;
    font-weight: bold;
    min-width: 100px;
}

QPushButton#ActionBtn:hover {
    background-color: #536dfe;
}

QPushButton#ResetBtn {
    background-color: #cf6679;
    color: white;
    border-radius: 5px;
    padding: 10px;
    font-weight: bold;
    min-width: 100px;
}

QPushButton#ResetBtn:hover {
    background-color: #ff7597;
}
"""
