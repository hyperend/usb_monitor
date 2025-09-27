
import sys
import serial.tools.list_ports
import pyudev
from PyQt5.QtWidgets import QApplication, QMainWindow, QComboBox, QVBoxLayout, QWidget, QLabel
from PyQt5.QtCore import QThread, pyqtSignal, QObject

class PortMonitor(QObject):
    """
    Monitors for TTY device changes in a background thread using pyudev.
    """
    ports_changed = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.running = True
        self.context = pyudev.Context()
        self.monitor = pyudev.Monitor.from_netlink(self.context)
        self.monitor.filter_by(subsystem='tty')

    def monitor_ports(self):
        """
        The core monitoring loop. Emits a signal when a device event occurs.
        """
        observer = pyudev.MonitorObserver(self.monitor, self._device_event_callback)
        observer.start()
        while self.running:
            # Keep the thread alive while the observer runs in the background
            QThread.msleep(500)
        observer.stop()

    def _device_event_callback(self, action, device):
        """
        Callback function for device events.
        """
        print(f"UDEV event: {action} for {device.device_node}")
        self.ports_changed.emit()

    def stop(self):
        """
        Stops the monitoring loop.
        """
        self.running = False

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("USB Serial Port Monitor")
        self.setGeometry(100, 100, 400, 150)

        # --- UI Setup ---
        layout = QVBoxLayout()
        self.label = QLabel("Available USB Serial Ports:")
        self.port_combo = QComboBox()
        layout.addWidget(self.label)
        layout.addWidget(self.port_combo)

        central_widget = QWidget()
        central_widget.setLayout(layout)
        self.setCentralWidget(central_widget)

        # --- Initial Population ---
        self.populate_ports()

        # --- Background Thread for Monitoring ---
        self.monitor_thread = QThread()
        self.port_monitor = PortMonitor()
        self.port_monitor.moveToThread(self.monitor_thread)

        # --- Connections ---
        self.monitor_thread.started.connect(self.port_monitor.monitor_ports)
        self.port_monitor.ports_changed.connect(self.populate_ports)
        self.app = QApplication.instance()
        self.app.aboutToQuit.connect(self.stop_monitor_thread)

        # --- Start Monitoring ---
        self.monitor_thread.start()

    def populate_ports(self):
        """
        Clears and repopulates the QComboBox with available USB serial ports.
        """
        print("Refreshing port list...")
        self.port_combo.clear()

        # Filter for USB devices only (they have a VID and PID)
        all_ports = serial.tools.list_ports.comports()
        usb_ports = [p for p in all_ports if p.vid is not None and p.pid is not None]

        if not usb_ports:
            self.port_combo.addItem("No USB devices found")
            self.port_combo.setEnabled(False)
        else:
            for port in sorted(usb_ports):
                self.port_combo.addItem(f"{port.device}: {port.description}")
            self.port_combo.setEnabled(True)

    def stop_monitor_thread(self):
        """
        Cleanly stops the background thread before the application quits.
        """
        print("Stopping monitor thread...")
        self.port_monitor.stop()
        self.monitor_thread.quit()
        self.monitor_thread.wait()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
