# PitWallWindow 開発者ガイド

## 概要

`PitWallWindow` は、F1 Race Replayプロジェクトでテレメトリ対応のカスタムウィンドウを作成する際の複雑さを軽減するベースクラスです。テレメトリストリームへの接続に関するすべての複雑な処理を担い、開発者はウィンドウ自体の機能構築だけに集中できます。

![PitWall Window Template](../resources/pit-wall-window-template.png)

## PitWallWindowを使う理由

`PitWallWindow` を使わない場合、以下を自分で行う必要があります:
- `TelemetryStreamClient` の作成と設定
- データ受信、接続状態、エラーに関するQtシグナルの接続
- ウィンドウを閉じる際の適切なクリーンアップ処理
- 接続状態とメッセージ数の管理

`PitWallWindow` を使えば、以下を行うだけで済みます:
1. クラスを継承する
2. `setup_ui()` を実装してインターフェースを作成する
3. `on_telemetry_data()` を実装してデータを処理する

## テンプレートの利用

素早く始めるには、[`pit_wall_window_template.py`](../src/gui/pit_wall_window_template.py) テンプレートファイルを使用してください。必要なインポートとメソッドのひな型があらかじめ用意された構成になっているため、インサイトの中核ロジックの実装に集中できます。


## クイックスタート

```python
from src.gui.pit_wall_window import PitWallWindow
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel

class MyInsightWindow(PitWallWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("My Custom Insight")
    
    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        self.info_label = QLabel("Waiting for data...")
        layout.addWidget(self.info_label)
    
    def on_telemetry_data(self, data):
        if 'frame_index' in data:
            self.info_label.setText(f"Frame: {data['frame_index']}")
```

ウィンドウは自動的にテレメトリストリームに接続し、データの受信を開始します。

**例:**

```python
def on_telemetry_data(self, data):
    # Update frame counter
    if 'frame_index' in data:
        self.frame_label.setText(f"Frame: {data['frame_index']}")
    
    # Process driver data
    if 'frame' in data and 'drivers' in data['frame']:
        drivers = data['frame']['drivers']
        for code, driver in drivers.items():
            speed = driver.get('speed', 0)
            if speed > 300:  # Highlight high-speed moments
                self.highlight_driver(code, speed)
```

### `on_connection_status_changed(status)` (任意)

接続状態が変化したときに呼び出されます。

**パラメーター:**
- `status` (str): "Connected"、"Connecting..."、"Disconnected" のいずれか

**例:**

```python
def on_connection_status_changed(self, status):
    if status == "Connected":
        self.enable_controls()
    else:
        self.disable_controls()
```

### `on_stream_error(error_msg)` (任意)

ストリームエラーが発生したときに呼び出されます。エラーはすでにステータスバーに表示されていますが、独自の処理を追加できます。

**パラメーター:**
- `error_msg` (str): エラーの説明

**例:**

```python
def on_stream_error(self, error_msg):
    self.error_log.append(f"[{datetime.now()}] {error_msg}")
```

## 組み込み機能

### ステータスバー

すべての `PitWallWindow` には以下を含むステータスバーが備わっています:
- **接続ステータス**: 現在の接続状態を色分けして表示(緑=接続中、オレンジ=接続処理中、赤=切断)
- **メッセージカウンター**: 受信した合計メッセージ数を表示

ステータスバーには追加のウィジェットを加えることもできます:

```python
def setup_ui(self):
    # ... your UI setup ...
    
    # Add custom status widget
    my_status = QLabel("Custom Info")
    self.status_bar.addPermanentWidget(my_status)
```

### 自動クリーンアップ

ベースクラスはウィンドウを閉じる際の適切なクリーンアップ処理を担い、テレメトリクライアントが停止され、リソースが解放されることを保証します。

## ウィンドウの実行

### スタンドアロン

```python
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyInsightWindow()
    window.show()
    sys.exit(app.exec())
```

### メインアプリケーションから

メインアプリケーションにメニュー項目やボタンを追加します:

```python
def launch_my_insight(self):
    self.insight_window = MyInsightWindow()
    self.insight_window.show()
```
