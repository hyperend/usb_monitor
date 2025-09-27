# PyQt USB Serial Port Monitor

A simple Python application that demonstrates how to automatically detect and display USB serial port connections in a PyQt5 GUI. The port list refreshes in real-time when a USB-to-serial device is plugged in or unplugged.

This example is designed for **Linux** systems, as it uses `pyudev` for efficient, event-based hardware monitoring.

## Features

- **Real-time Updates**: Automatically updates the list of serial ports.
- **USB Filtering**: Displays only USB-based serial devices by checking for a Vendor ID (VID) and Product ID (PID).
- **Efficient Monitoring**: Uses `pyudev` to listen for kernel events, avoiding the need for constant polling.
- **Responsive GUI**: Performs hardware monitoring in a background thread (`QThread`) to keep the user interface from freezing.

## Requirements

- Python 3
- PyQt5
- pyserial
- pyudev

## Installation

1.  **Clone or download the script.**

2.  **Install the required Python packages.**
    It is highly recommended to use a virtual environment to avoid conflicts with system packages.

    ```bash
    # Create and activate a virtual environment (optional but recommended)
    python3 -m venv venv
    source venv/bin/activate

    # Install dependencies
    pip install PyQt5 pyserial pyudev
    ```

## Usage

To run the application, execute the script from your terminal:

```bash
python3 usb_monitor.py
```

A window will appear with a dropdown menu. The menu will populate with any connected USB serial devices. If you connect or disconnect a device, the list will update automatically.

## How It Works

1.  **GUI (PyQt5)**: The main window and dropdown (`QComboBox`) are built using PyQt5.
2.  **Port Listing (`pyserial`)**: The `serial.tools.list_ports.comports()` function provides the list of all available serial ports. The script filters this list to include only devices with a USB Vendor and Product ID.
3.  **Hardware Monitoring (`pyudev`)**: A `PortMonitor` object runs in a separate `QThread`. It uses `pyudev` to listen for kernel events related to the `tty` subsystem.
4.  **Thread Communication (Signals & Slots)**: When `pyudev` detects a change (like a USB device being added), the `PortMonitor` emits a `ports_changed` signal. This signal is connected to the `populate_ports` method in the main GUI thread, which then safely updates the dropdown menu with the new list of ports.
