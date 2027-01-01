# botyaraclock ⏰

A modern, feature-rich clock application built with Python and PyQt6.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![PyQt6](https://img.shields.io/badge/PyQt6-6.5+-green.svg)

## ✨ Features

- 🕐 **Analog & Digital Clock** — Beautiful clock face with real-time updates
- 🔢 **Binary Clock** — BCD (Binary-Coded Decimal) representation of time
- ⏱️ **Stopwatch** — High-precision stopwatch with lap tracking
- ⏲️ **Timer** — Countdown timer with presets and circular progress display
- 🍅 **Pomodoro** — Built-in Pomodoro technique timer (25/5/15 min)
- ⏰ **Alarms** — Set multiple alarms with repeat options (daily, weekdays, custom)
- 🌍 **World Clock** — Track time in multiple timezones simultaneously
- 📊 **Time Info** — Comprehensive time information (Unix timestamp, Julian date, moon phase, and more)
- ⚙️ **Settings** — Highly customizable with 13 beautiful themes
- 🌐 **Multilingual** — English and Russian interface
- 🎨 **13 Themes** — Dark, Dracula, Nord, Gruvbox, Tokyo Night, Catppuccin, and more
- 🔔 **Notifications** — System notifications for timers and alarms
- 📱 **System Tray** — Minimize to tray support

## 📸 Screenshots

> *Coming soon...*

## 🚀 Installation

### Requirements

- **Python 3.10+**
- **PyQt6 6.5+**
- **pytz** (timezone data)
- **plyer** (for notifications)
- **platformdirs** (OS-specific configuration directories)

### Linux (Arch/Manjaro)

```bash
# Clone the repository
git clone https://github.com/dimasbotyara/botyaraclock.git
cd botyaraclock

# Create a virtual environment and install all runtime dependencies
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt

# Run the application
python main.py
```

### Linux (Ubuntu/Debian)

```bash
# Clone the repository
git clone https://github.com/dimasbotyara/botyaraclock.git
cd botyaraclock

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

### Windows

```bash
# Clone the repository
git clone https://github.com/dimasbotyara/botyaraclock.git
cd botyaraclock

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

### macOS

```bash
# Clone the repository
git clone https://github.com/dimasbotyara/botyaraclock.git
cd botyaraclock

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

## 🎨 Themes

botyaraclock includes 13 beautiful themes:

- **Dark** (default)
- **Midnight Blue**
- **Dracula**
- **Nord**
- **Gruvbox**
- **Monokai**
- **Solarized Dark**
- **Catppuccin Mocha**
- **Tokyo Night**
- **Rosé Pine**
- **Ayu Dark**
- **Light**
- **Solarized Light**

## 🛠️ Configuration

On first run, a setup wizard will guide you through:

1. **Language selection** (English / Русский)
2. **Theme selection** (with live preview)
3. **Time format** (24H / 12H)
4. **Visible pages** (choose which features to display)

Configuration is saved in the operating system's per-user configuration directory via
[`platformdirs`](https://platformdirs.readthedocs.io/):

- **Linux**: `$XDG_CONFIG_HOME/botyaraclock/config.json` or `~/.config/botyaraclock/config.json`
- **macOS**: `~/Library/Application Support/botyaraclock/config.json`
- **Windows**: `%LOCALAPPDATA%\botyaraclock\config.json`

The application never writes configuration files to the project or executable directory.

## 📋 Usage

### Clock Page
- Displays analog and digital time
- Real-time updates every second
- Shows current date and day of week

### Binary Clock
- Binary-Coded Decimal (BCD) representation
- 6 columns (hours, minutes, seconds)
- 4 rows (bit values: 8, 4, 2, 1)

### Stopwatch
- Start/Pause/Resume functionality
- Lap recording with split times
- Precision up to centiseconds

### Timer
- Quick presets: 1, 5, 10, 15, 30, 60 minutes
- Custom time input (HH:MM:SS)
- Circular progress visualization
- Desktop notification when finished

### Pomodoro
- Fixed intervals: 25 min work / 5 min short break / 15 min long break
- Session tracking with visual indicators
- Automatic phase transitions
- Desktop notifications

### Alarms
- Multiple alarms support
- Repeat modes: once, daily, weekdays, weekends, custom days
- Enable/disable individual alarms
- Audio + desktop notification alerts

### World Clock
- Add/remove cities from 40 predefined locations
- Real-time updates for all timezones
- UTC offset display
- Search functionality

### Info Page
- Current time (with milliseconds)
- Date information (day of year, week number, quarter)
- Unix timestamp
- Julian date
- ISO 8601 format
- UTC offset & DST status
- Swatch Internet Time
- Moon phase calculation
- Approximate sunrise/sunset times

### Settings
- Change language, theme, time format
- Configure system tray behavior
- Toggle visible pages
- Window size preferences
- Reset to defaults

## 📦 Packaging and releases

The project includes `pyproject.toml`, so it can be installed as a package:

```bash
python -m pip install .
# or use the console entry point
botyaraclock
```

The tracked font and its OFL license are declared as package data. The
PyInstaller specification also bundles the complete `resources/` directory,
so standalone builds do not depend on files from the source checkout.

Releases are created automatically by GitHub Actions when a semantic-version
tag is pushed:

```bash
git tag v0.1.0
git push origin v0.1.0
```

The release workflow publishes Linux, Windows, and macOS standalone ZIP
archives together with the Python wheel and source archive. Application and
archive names use the lowercase `botyaraclock` spelling consistently. CI also
validates all declared runtime dependencies, compiles the sources, runs tests,
and builds the Python distributions.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [PyQt6](https://www.riverbankcomputing.com/software/pyqt/) — Qt bindings for Python
- [Nerd Fonts](https://www.nerdfonts.com/) — Icon fonts (JetBrains Mono)
- [plyer](https://github.com/kivy/plyer) — Cross-platform notifications
- All theme inspirations from their respective authors
