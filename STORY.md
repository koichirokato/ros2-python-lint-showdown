# ros2-python-lint-showdown — 5ラウンドの記録

同じ違反入りソース（`shared/sample_nodes/`）を5つの流儀で順にチェックし、
前のラウンドで残った課題を次のラウンドがどう解決したかを、実際の出力とともに並べた記録。

検証コマンド: `docker compose up`
対象: `shared/sample_nodes/*.py`（6ファイル）
全ラウンドとも `exit code 1`（意図的な違反により失敗）

---

## 検証に使ったソースコード（`shared/sample_nodes/`）

全ラウンド共通で、以下6ファイルを同じままチェックしている。

### `bad_msg_type_node.py`
```python
import rclpy
from rclpy.node import Node

from custom_interfaces.msg import RobotStatus


class BadMsgTypeNode(Node):
    """RobotStatusメッセージのフィールドに間違った型を代入するノード。

    flake8/mccabe/import-order では検知できない。
    rosidl_generator_mypy が生成した .pyi スタブを読んだ mypy だけが検知できる
    （このLTの③のポイント）。
    """

    def __init__(self):
        super().__init__('bad_msg_type_node')
        self.publisher = self.create_publisher(RobotStatus, 'robot_status', 10)

    def publish_status(self):
        msg = RobotStatus()
        msg.battery_voltage = 'not_a_float'  # float64のはずが文字列
        msg.error_code = 'not_an_int'        # int32のはずが文字列
        msg.status_text = 42                 # stringのはずが数値
        self.publisher.publish(msg)


def main():
    rclpy.init()
    node = BadMsgTypeNode()
    rclpy.spin(node)
    rclpy.shutdown()
```

### `clean_node.py`（誤検知しないことの確認用、違反なし）
```python
import rclpy
from rclpy.node import Node

from custom_interfaces.msg import RobotStatus


class CleanNode(Node):
    """全ルールに違反しない、きれいな実装のノード（誤検知しないことの確認用）。"""

    def __init__(self) -> None:
        super().__init__('clean_node')
        self.publisher = self.create_publisher(RobotStatus, 'robot_status', 10)
        self.history: list[float] = []

    def publish_status(self, voltage: float, code: int, text: str) -> None:
        msg = RobotStatus()
        msg.battery_voltage = voltage
        msg.error_code = code
        msg.status_text = text
        self.publisher.publish(msg)
        self.history.append(voltage)


def main() -> None:
    rclpy.init()
    node = CleanNode()
    rclpy.spin(node)
    rclpy.shutdown()
```

### `complex_branch_node.py`（mccabe C901 違反）
```python
import rclpy
from rclpy.node import Node


class ComplexBranchNode(Node):
    """分岐が多く循環的複雑度が高いノード。mccabe C901 違反。"""

    def __init__(self):
        super().__init__('complex_branch_node')

    def classify(self, x: int, y: int) -> str:
        if x == 1:
            return 'a'
        elif x == 2:
            if y == 1:
                return 'b1'
            elif y == 2:
                return 'b2'
            else:
                return 'b3'
        elif x == 3:
            if y > 0:
                return 'c_pos'
            else:
                return 'c_neg'
        elif x == 4:
            return 'd'
        elif x == 5:
            return 'e'
        elif x == 6:
            return 'f'
        else:
            return 'unknown'


def main():
    rclpy.init()
    node = ComplexBranchNode()
    rclpy.spin(node)
    rclpy.shutdown()
```

### `import_order_node.py`（Google規約のimport順序違反）
```python
from geometry_msgs.msg import Twist
from typing import List

import rclpy
from rclpy.node import Node


class ImportOrderNode(Node):
    """import順序がGoogle規約に違反しているノード（サードパーティ→標準ライブラリの順）。"""

    def __init__(self):
        super().__init__('import_order_node')
        self.history: List[Twist] = []

    def record(self, msg: Twist) -> None:
        self.history.append(msg)


def main():
    rclpy.init()
    node = ImportOrderNode()
    rclpy.spin(node)
    rclpy.shutdown()
```

### `legacy_typing_node.py`（古い型ヒント）
```python
from typing import List, Optional

import rclpy
from rclpy.node import Node


class LegacyTypingNode(Node):
    """typing.List / Optional など、Python 3.9以前スタイルの型ヒントを使うノード。

    Google Style Guide 2.21（モダンな型ヒント）違反：
    list[int] / X | None ではなく List[int] / Optional[X] を使っている。
    """

    def __init__(self):
        super().__init__('legacy_typing_node')
        self.values: List[int] = []
        self.last_error: Optional[str] = None

    def add_value(self, v: int) -> List[int]:
        self.values.append(v)
        return self.values


def main():
    rclpy.init()
    node = LegacyTypingNode()
    rclpy.spin(node)
    rclpy.shutdown()
```

### `long_callback_node.py`（40行超のコールバック。9個のforループが複雑度も押し上げる）
```python
import rclpy
from rclpy.node import Node


class LongCallbackNode(Node):
    """コールバックが40行を超えるノード。

    Google Style Guide 3.18.2（関数の長さ）違反：flake8-functions の CFQ001。
    """

    def __init__(self):
        super().__init__('long_callback_node')
        self.timer = self.create_timer(1.0, self.long_callback)

    def long_callback(self):
        total = 0
        for i in range(5):
            total += i
        for i in range(5, 10):
            total += i
        # ... 同じ形の for ループが range(10, 15) から range(40, 45) まで、計9個続く
        self.get_logger().info('total=%d' % total)
        self.get_logger().info('done step 1')
        self.get_logger().info('done step 2')
        # ... 'done step 3' から 'done step 20' まで、計20個のログ出力が続く
        self.get_logger().info('done step 20')
        return total


def main():
    rclpy.init()
    node = LongCallbackNode()
    rclpy.spin(node)
    rclpy.shutdown()
```

（全文は `shared/sample_nodes/long_callback_node.py` を参照。省略なしの完全版は63行。）

---

## 0. 何もしない（デフォルト）

`ros2 pkg create` 直後のテンプレートのまま `colcon test`。rosdep経由で
`ros-jazzy-ament-flake8` を入れただけで、`.flake8`もmypy設定も追加していない。

**実際の出力（抜粋）**
```
FAILED test/test_flake8.py::test_flake8
  bad_msg_type_node.py:4:1: I100 Import statements are in the wrong order
  clean_node.py:4:1: I100 Import statements are in the wrong order  # ← 違反ゼロのはずのファイルまで誤検知
  import_order_node.py:2:1: I100 / I201 ...
  bad_msg_type_node.py:8:1 / clean_node.py:8:1 / long_callback_node.py:6:1: D400 First line should end with a period
  Found 10 code style errors / warnings

FAILED test/test_pep257.py::test_pep257
  D213 / D400 / D415 が clean_node.py を含む全ファイルに大量発生（15件）

# mypyのテスト自体が存在しない → bad_msg_type_node の型ミスは検査対象外
```

**結果**: 狙った独自ルール（CFQ001 / C901 / CFQ004 / PEA001）は1件も検出できない。
検出されるのはdocstring不備とimport順序という無関係なノイズだけで、しかも誤検知ゼロのはずの
`clean_node.py`まで引っかかる。何もしなければ「拾いたいものは拾えず、拾いたくないものだけ拾う」。

---

## 1. 本物をハックする

`ament_flake8` / `ament_mypy` に `--config` を足す。

**どう変えたか**: `.flake8`（`import-order-style=google` / `max-complexity=5` /
`max-function-length=40`）と `mypy.ini`（`check_untyped_defs=True`）を追加し、
`flake8-functions` / `flake8-pep585` をpipで導入。ament_flake8・ament_mypyはそのまま使う。

**実際の出力（抜粋）**
```
test/test_flake8.py F    [ 50%]
test/test_mypy.py  .    [100%]  # ← "合格"だが、rosidlスタブが無く型ミスをそもそも見ていないだけ

--- 検出されたエラーコード一覧 ---
['C901', 'CFQ001', 'CFQ004', 'D100', 'D102', 'D103', 'D104', 'D107', 'D400', 'I100', 'I201', 'PEA001']

44 errors across 10 files
  'D'-type（docstring）: 36 件   ← ros-jazzy-ament-flake8が引き連れてくるflake8-docstrings由来
  'C'/'I'/'P'-type（狙ったルール）: 8 件
```

**結果**: 狙った8件（CFQ001 / C901 / CFQ004 / I100 / I201 / PEA001）は全部検出できた。
ただし`ros-jazzy-ament-flake8`が依存で連れてくるdocstring系プラグインを止める手段がなく、
44件中36件がノイズ。さらにmypyは相変わらず`bad_msg_type_node.py`の型ミスを検知できない
（rosidlの`.pyi`スタブをament_mypyに読ませる経路が無いため）。

---

## 2. 土俵を変える（pre-commit）

colcon / ament を使わず `pre-commit run --all-files`。

**どう変えたか**: ROSの実行経路そのものを捨て、`python:3.12-slim`上でpipから`flake8`本体と
狙ったプラグインだけを入れる。`ros-jazzy-ament-flake8`を経由しないので、道連れの
docstring系プラグインが入らない。

**実際の出力（全文）**
```
flake8 (Google style, colcon不使用)......................................Failed
  complex_branch_node.py:11:5: CFQ004 / C901
  long_callback_node.py:15:5: CFQ001 / C901
  import_order_node.py:2:1: PEA001 / I100 / I201
  legacy_typing_node.py:1:1: PEA001

mypy（rosidlスタブなし）.................................................Passed
  Success: no issues found in 6 source files  # ← bad_msg_type_nodeを見逃している
```

**結果**: docstringノイズが消え、狙った8件だけがきれいに検出される。`clean_node.py`も
誤検知ゼロ。ただしmypyは①と同じ理由（rosidlスタブ無し）で`bad_msg_type_node.py`の型ミスを
"Success"扱いのまま見逃す — colcon/amentを離れても、型スタブの経路を作らない限りここだけは
解決しない。

---

## 3. 土俵を変える（poetry + rosidl拡張）

ROSはスタブ生成にだけ使い、チェック自体は poetry / flake8 / mypy。

**どう変えたか**: 2段構成のDockerfileにした。stage1でROSの`rosidl_generator_mypy`を使い
`custom_interfaces`（`RobotStatus`メッセージ）の`.pyi`型スタブだけを生成、stage2はROS抜きの
素のPython + poetryで、そのスタブを`mypy_path`に読み込ませてチェックする。

**実際の出力（全文）**
```
complex_branch_node.py:11:5: CFQ004 / C901
import_order_node.py:2:1: PEA001 / I100 / I201
legacy_typing_node.py:1:1: PEA001
long_callback_node.py:15:5: CFQ001 / C901

bad_msg_type_node.py:21: error: Incompatible types in assignment (expression has type "str", variable has type "float")  [assignment]
bad_msg_type_node.py:22: error: Incompatible types in assignment (expression has type "str", variable has type "int")  [assignment]
bad_msg_type_node.py:23: error: Incompatible types in assignment (expression has type "int", variable has type "str")  [assignment]
Found 3 errors in 1 file (checked 6 source files)

--- flake8 exit:1 / mypy exit:1 ---
```

**結果（見どころ）**: ①②では原理的に不可能だった`RobotStatus`フィールドの型ミス検出に、
初めて到達。スタイル系8件は②と同じ精度を維持したまま、mypyが`.pyi`スタブ経由で
`battery_voltage` / `error_code` / `status_text`への誤った型代入を3件とも検出する。

---

## 4. 土俵を変える（uv + ruff + ty）

同じrosidl拡張、チェック本体だけAstral製ツールチェーンに差し替え。

**どう変えたか**: ③のpoetry/flake8/mypyを、パッケージ管理はuv、スタイルチェックはruff、
型チェックはAstralの新しい型チェッカー`ty`に置き換えた。`.pyi`スタブの生成経路
（ROS→stage1）は③と同一。

**実際の出力（全文）**
```
C901 `classify` is too complex (10 > 5)          — complex_branch_node.py
I001 Import block is un-sorted or un-formatted    — import_order_node.py
UP006 Use `list` instead of `List`                — import_order_node.py / legacy_typing_node.py ×2
C901 `long_callback` is too complex (10 > 5)      — long_callback_node.py
Found 6 errors. [4 fixable with --fix]

error[invalid-assignment]: Invalid assignment to `battery_voltage` on type `RobotStatus`
error[invalid-assignment]: Invalid assignment to `error_code` on type `RobotStatus`
error[invalid-assignment]: Invalid assignment to `status_text` on type `RobotStatus`
Found 3 diagnostics

--- ruff exit:1 / ty exit:1 ---
```

**結果**: ③と完全に対になる結果。ruffがスタイル系8件相当（CFQ004だけは相当ルールが無く
未検出）、tyが同じ`.pyi`スタブ経由で型ミス3件を検出。しかも`ty`は`check_untyped_defs`の
ような追加オプトインなしで、最初から無注釈関数の中身まで見てくれる。

---

## 4の続き：どれだけ速くなったか

検出力が③と同等なら、あとは速度の話になる。
`docker buildx build --no-cache-filter lintcheck`でstage2だけキャッシュを外して計測。

**依存インストール**
| | 内訳 | 時間 |
|---|---|---|
| ③ | `pip install poetry` | 6.8s |
| ③ | `poetry install`（16パッケージ） | 3.1s |
| ③ | 合計 | **9.9s** |
| ④ | uvバイナリをCOPY | 0.2s |
| ④ | `uv sync`（2パッケージ） | 1.4s |
| ④ | 合計 | **1.6s** |

→ 約6.2倍

**実行時間（5回平均）**
| | 時間 |
|---|---|
| ③ flake8 + mypy | 約1.85s |
| ④ ruff + ty | 約0.72s |

→ 約2.6倍（ruff/tyはRust実装、flake8/mypyはPython実装）

---

## 5ラウンドの検出力まとめ

◯ = 検出、✕ = 未検出、△ = 誤検知あり／設定はあるが実質機能せず

| ルール | ⓪ 何もしない | ① ハック | ② pre-commit | ③ poetry | ④ uv |
|---|---|---|---|---|---|
| CFQ001（関数の行数） | ✕ | ◯ | ◯ | ◯ | △ |
| C901（循環的複雑度） | ✕ | ◯ | ◯ | ◯ | ◯ |
| CFQ004（return数） | ✕ | ◯ | ◯ | ◯ | ✕ |
| PEA001 / UP006（古い型ヒント） | ✕ | ◯ | ◯ | ◯ | ◯ |
| I100/I201 / I001（import順序） | △ | ◯ | ◯ | ◯ | ◯ |
| RobotStatus型ミス（bad_msg_type_node） | ✕ | ✕ | ✕ | ◯ | ◯ |
| 誤検知なし（clean_node） | ✕ | ✕ | ◯ | ◯ | ◯ |

---

詳細な設定ファイルやハマりどころ（`.pyi`の実設置パス、flake8-import-orderのバージョン地雷、
tyの`unresolved-import`対処など）は `README.md` を参照。このドキュメントは
`docker compose up`の実出力をもとにした要約。
