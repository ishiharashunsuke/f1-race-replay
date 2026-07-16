# Insights Menu

## 概要

Insights Menuは、レースリプレイの開始時に自動的に起動するPySide6ウィンドウです。テレメトリ分析ツールやインサイトウィンドウへの素早いアクセスを提供します。このメニューはリプレイと並行して開いたままになり、複数のインサイトウィンドウを起動できます。

![Insights Menu](../resources/insights-menu.png)

### 現在利用可能なインサイト
- **Example Insight Window** - PitWallWindowパターンを示す動作サンプル
- **Telemetry Stream Viewer** - 生のテレメトリデータをリアルタイムで表示

## 使い方

レースリプレイを開始し、「Race」セッションを開くと、メニューは自動的に起動します。

## メニューに新しいボタンを追加する

メニューに新しいインサイトボタンを追加するには、以下の手順に従ってください:

### ステップ1: インサイトウィンドウを作成する

まず、`PitWallWindow` ベースクラスを使ってインサイトウィンドウを作成します:

```python
# src/gui/my_custom_insight.py
from src.gui.pit_wall_window import PitWallWindow
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel

class MyCustomInsight(PitWallWindow):
    """My custom telemetry insight."""
    
    def setup_ui(self):
        """Create the custom UI."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout(central_widget)
        self.data_label = QLabel("Waiting for data...")
        layout.addWidget(self.data_label)
    
    def on_telemetry_data(self, data):
        """Process incoming telemetry data."""
        # Your data processing logic
        self.data_label.setText(f"Latest data: {data}")
    
    def on_stream_error(self, error_msg):
        """Handle errors."""
        self.data_label.setText(f"Error: {error_msg}")
```

### ステップ2: 起動メソッドを追加する

`src/gui/insights_menu.py` に、あなたのインサイト用の起動メソッドを追加します:

```python
def launch_my_custom_insight(self):
    """Launch my custom insight window."""
    print("🚀 Launching: My Custom Insight")
    from src.gui.my_custom_insight import MyCustomInsight
    window = MyCustomInsight()
    window.show()
    self.opened_windows.append(window)
```

### ステップ3: カテゴリーにボタンを追加する

`InsightsMenu` の `setup_ui()` メソッド内で、既存のカテゴリーにボタンを追加するか、新しいカテゴリーを作成します:

**既存のカテゴリーに追加する場合:**

```python
content_layout.addWidget(self.create_category_section(
    "Live Telemetry",
    [
        ("Telemetry Stream Viewer", "View raw telemetry data", self.launch_telemetry_viewer),
        ("My Custom Insight", "Description of what it does", self.launch_my_custom_insight),  # Add here
    ]
))
```

**新しいカテゴリーを作成する場合:**

```python
content_layout.addWidget(self.create_category_section(
    "Custom Analysis",
    [
        ("My Custom Insight", "Description of what it does", self.launch_my_custom_insight),
    ]
))
```

### ステップ4: ボタンをテストする

新しいボタンをテストするために、メニューを単体で実行します:

```bash
python -m src.gui.insights_menu
```

これにより、リプレイを開始せずにInsights Menuが起動します。リプレイを開始しない限りウィンドウはテレメトリに接続されませんが、ボタンが正しくインサイトウィンドウを起動することは確認できます。

## アーキテクチャ

### メニューの構成
```
InsightsMenu (QMainWindow)
├── ヘッダー
│   ├── タイトル: "🏎️ F1 Insights"
│   └── サブタイトル: "Launch telemetry insights and analysis tools"
├── スクロール可能なコンテンツ (QScrollArea)
│   ├── カテゴリーセクション1
│   │   ├── カテゴリーラベル (例: "EXAMPLE INSIGHTS")
│   │   ├── 区切り線
│   │   ├── インサイトボタン1 (名前 + 説明)
│   │   ├── インサイトボタン2
│   │   └── ...
│   ├── カテゴリーセクション2
│   │   └── ...
│   └── ストレッチ (フッターを下部に押し出す)
└── フッター
    ├── 情報ラベル: "Requires telemetry stream enabled"
    └── メニューを閉じるボタン
```

### 主要コンポーネント

**`create_category_section(category_name, insights)`**
- 複数のインサイトボタンを含むカテゴリーセクションを作成する
- `insights`: タプル `(name, description, callback)` のリスト
- 各タプルがクリック可能なボタンになる

**`create_insight_button(name, description, callback)`**
- 太字の名前と小さめの説明を持つスタイル付きボタンを作成する
- 最小の高さ: 50px
- ボタンを起動用のコールバックに接続する

**`opened_windows` リスト**
- 起動済みのすべてのインサイトウィンドウへの参照を保持する
- Pythonがアクティブなウィンドウをガベージコレクションしてしまうのを防ぐ
- メニューが閉じられてもウィンドウは開いたままになる

### 起動プロセス

1. ユーザーが `python main.py --viewer` でリプレイを開始する
2. `main.py` が `src.run_session` の `launch_insights_menu()` を呼び出す
3. メニューウィンドウが作成され、表示される
4. ユーザーがインサイトボタンをクリックして分析ウィンドウを開く
5. 各インサイトは独立したテレメトリ接続を持つ、それぞれ専用のウィンドウで起動する

## カスタマイズ

### スタイリング

このメニューはインラインのスタイルシートを使用しており(外部CSSは使用しません)、デフォルトテーマは最小限のスタイリングのダークテーマです:

- **背景**: ダーク(システムテーマから継承)
- **フォント**: 各種サイズのArial (タイトル24pt、ボタン12pt、説明文10pt)
- **ボタン**: 名前と説明付きで最小50pxの高さ
- **カーソル**: ボタン上ではポインティングハンドカーソル

外観をカスタマイズするには、`setup_ui()` メソッドを編集してスタイルシートを追加します:

```python
self.setStyleSheet("""
    QMainWindow {
        background-color: #1e1e1e;
    }
    QPushButton {
        background-color: #2d2d2d;
        border: 1px solid #3d3d3d;
        border-radius: 4px;
        padding: 8px;
    }
    QPushButton:hover {
        border: 1px solid #e10600;  /* Ferrari red */
        background-color: #3d3d3d;
    }
""")
```

### ウィンドウのサイズと位置

`__init__()` 内で調整します:

```python
self.setGeometry(50, 50, 300, 600)  # x, y, width, height
```

### ボタンのレイアウトと外観

`create_insight_button()` を修正してボタンをカスタマイズします:

```python
def create_insight_button(self, name, description, callback):
    button = QPushButton()
    
    # Custom layout
    btn_layout = QVBoxLayout()
    name_label = QLabel(name)
    name_label.setFont(QFont("Arial", 14, QFont.Bold))  # Larger font
    
    desc_label = QLabel(description)
    desc_label.setFont(QFont("Arial", 9, QFont.Italic))  # Italic description
    
    btn_layout.addWidget(name_label)
    btn_layout.addWidget(desc_label)
    
    button.setLayout(btn_layout)
    button.setMinimumHeight(60)  # Taller buttons
    button.clicked.connect(callback)
    
    return button
```

## 関連ドキュメント

- [PitWallWindow.md](./PitWallWindow.md) - インサイト作成用のベースクラス
- [../src/gui/insights_menu.py](../src/gui/insights_menu.py) - メニューの実装
- [../src/gui/example_pit_wall_window.py](../src/gui/example_pit_wall_window.py) - インサイトの例
