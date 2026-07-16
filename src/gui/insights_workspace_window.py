from PySide6.QtWidgets import QMainWindow, QTabWidget


class InsightsWorkspaceWindow(QMainWindow):
    """
    Single window that hosts insight windows (DriverTelemetryWindow,
    TrackPositionWindow, etc.) as tabs instead of separate floating windows.

    Each tab is keyed so that clicking the same menu button twice focuses
    the existing tab rather than opening a duplicate.
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("F1 Race Replay - Insights Workspace")
        self.resize(1100, 800)

        self._tabs = QTabWidget()
        self._tabs.setTabsClosable(True)
        self._tabs.tabCloseRequested.connect(self._close_tab)
        self.setCentralWidget(self._tabs)

        self._open_tabs = {}

    def show_tab(self, key, title, factory):
        """Show the tab for `key`, creating it via `factory()` on first use."""
        widget = self._open_tabs.get(key)
        if widget is None:
            widget = factory()
            self._open_tabs[key] = widget
            index = self._tabs.addTab(widget, title)
        else:
            index = self._tabs.indexOf(widget)
        self._tabs.setCurrentIndex(index)
        self.show()
        self.raise_()
        self.activateWindow()

    def _close_tab(self, index):
        widget = self._tabs.widget(index)
        for key, w in list(self._open_tabs.items()):
            if w is widget:
                del self._open_tabs[key]
        if self._tabs.currentIndex() == index and self._tabs.count() > 1:
            # Switch away first: removing the currently active page directly
            # left the window visually blank (Qt still reported isVisible()
            # == True, but nothing was actually painted) on macOS.
            self._tabs.setCurrentIndex(0 if index != 0 else 1)
        self._tabs.removeTab(index)
        self._stop_client(widget)
        widget.deleteLater()

    def closeEvent(self, event):
        for widget in list(self._open_tabs.values()):
            self._stop_client(widget)
        self._open_tabs.clear()
        event.accept()

    @staticmethod
    def _stop_client(widget):
        # Stop the widget's telemetry QThread directly instead of routing
        # through widget.close(): once a tab is removed from the QTabWidget
        # it becomes parentless again, and Qt then treats it as an
        # independent top-level window, so closing it there risks
        # triggering QApplication's quit-on-last-window-closed behaviour.
        client = getattr(widget, "client", None)
        if client is not None and client.isRunning():
            client.stop()
            if not client.wait(2000):
                print("Warning: Telemetry client did not stop in time")
