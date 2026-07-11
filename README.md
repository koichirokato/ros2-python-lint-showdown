# ros2-python-lint-showdown — 5つの流儀を同じソースで比較する

ROS 2のPythonパッケージに対するlint/型チェックの運用パターンを、5つの流儀で
横並びに比較するモノレポです（元はROSJP LT「ament_flake8ハック vs 土俵を変える」
向けに作成）。`shared/sample_nodes/` の**同じ違反入りソース**を5つの流儀それぞれで
チェックし、どのアプローチがどの違反を検出できるかを実際に動かして確かめます。

| | 流儀 | 実行経路 | ベースイメージ |
|---|---|---|---|
| ⓪ | 何もしない（デフォルト） | `ros2 pkg create`直後のテンプレートのまま`colcon test` | `ros:jazzy-ros-base` |
| ① | 本物をハックする | `colcon test` → `ament_flake8`/`ament_mypy`の`--config`ハック | `ros:jazzy-ros-base` |
| ② | 土俵を変える（pre-commit） | `pre-commit run`、colcon/ament不使用 | `python:3.12-slim` |
| ③ | 土俵を変える（poetry + rosidl拡張） | ROSはスタブ生成にだけ使い、チェック自体はpoetry/flake8/mypy | 2段構成（ROS→Python） |
| ④ | 土俵を変える（uv + rosidl拡張） | ROSはスタブ生成にだけ使い、チェック自体はuv/ruff/ty | 2段構成（ROS→Python） |

## 前提条件

- Docker Engine + Docker Compose v2（`docker compose version` で確認できること）
- インターネット接続（初回ビルド時に`ros:jazzy-ros-base` / `python:3.12-slim`などのベースイメージとPyPIパッケージを取得します）
- ディスク空き容量の目安: 約4〜5GB（5サービス分のイメージ）
- 初回ビルド時間の目安: 数分〜十数分（回線速度・キャッシュの有無に依存）

ローカル環境にPythonツールチェーン（poetry/uv/flake8/mypy等）を個別にインストールする
必要はありません。すべてDockerコンテナ内で完結します。

## 実行方法

```bash
git clone https://github.com/koichirokato/ros2-python-lint-showdown.git
cd ros2-python-lint-showdown
docker compose build
docker compose up
```

サービス名がログの先頭に付くので、5つの結果を横に並べて比較できます。個別に1つだけ
実行したい場合は `docker compose up approach3-poetry` のようにサービス名を指定してください。

## 結果の読み方

①②③④はいずれも、意図的な違反を検出すると`exit code 1`（コンテナ失敗）で終わるように
揃えています。⓪も同じく`exit code 1`で終わりますが、①〜④とは違反の中身が別物です
（詳細は次節）。「exit code 1 = 正常終了（違反入りソースを正しく違反ありと判定できた）」
という前提で結果を読んでください。

## サンプルの違反一覧（`shared/sample_nodes/`）

- `legacy_typing_node.py` … 古い型ヒント（`typing.List`）→ flake8-pep585のPEA001 / ruffのUP006（①②③④全部、⓪はプラグイン未導入で未検出）
- `long_callback_node.py` … 40行超のコールバック → CFQ001 / C901（①②③はCFQ001とC901の両方、④はfor文の数でC901（mccabe）のみが引っかかる。⓪はプラグイン未導入で未検出）
- `complex_branch_node.py` … 循環的複雑度オーバー → C901 / CFQ004（①②③はC901とCFQ004の両方、④はC901のみ。⓪はプラグイン未導入で未検出）
- `import_order_node.py` … Google規約のimport順序違反 → I100 / I201 / PEA001（①②③全部検出。④はruffのisort（I001）とUP006で検出。⓪も`flake8-import-order`が依存で入っているため偶然I100/I201だけは検出）
- `bad_msg_type_node.py` … **RobotStatusメッセージのフィールドに間違った型を代入** → ③のmypy・④のtyのみ検出（⓪はそもそも型チェックのテストが無い）
- `clean_node.py` … 違反なし（誤検知しないことの確認用。①と⓪では後述のdocstring系ノイズが乗る）

## ⓪「何もしない」がベースラインになる理由

⓪は`ros2 pkg create --build-type ament_python`が生成する`test_flake8.py`/
`test_pep257.py`/`test_copyright.py`をそのまま使い、`.flake8`やmypy設定・追加の
flake8プラグイン（flake8-functions/pep585/import-order）は一切足していません。
`ros-jazzy-ament-flake8`をrosdep経由で入れるだけで`flake8-import-order`と
docstring系プラグイン（pydocstyle）が依存で付いてくるため、狙った独自ルール
（CFQ001/C901/PEA001）は１件も検出できない一方で、狙っていなかった
import順序（I100/I201）とdocstring不備（D400/D415等）だけが大量に検出され、
そのせいで`exit code 1`になります。mypyのテストは`ros2 pkg create`のデフォルト
テンプレートに含まれないため⓪には存在せず、当然`bad_msg_type_node.py`の型ミスも
見ていません。つまり⓪は「何もしなければ狙った違反は拾えず、無関係なノイズだけで
失敗する」という、①〜④が解決しようとした問題そのものを体現するベースラインです。

## ③（poetry）と④（uv）の構成

③は当初mypyしか実行していませんでしたが、それだと①②の代替になっていない
（flake8系のスタイルチェックが丸ごと抜け落ちる）ため、③にも`flake8` +
`flake8-functions` / `flake8-import-order` / `flake8-pep585` をpoetry依存として追加し、
`poetry run flake8` と `poetry run mypy` を両方実行する構成にしています。
つまり③は「①②の全チェックをcolcon/ament抜きのpoetryで再現しつつ、mypyだけは
rosidl生成スタブでRobotStatusの型まで見られる」という構成です。

④（uv）は③のAstral版で、パッケージ管理をuv、flake8系のスタイルチェックをruff、
mypyの代わりにAstralの新しい型チェッカー`ty`で行います。ruffは単一バイナリで
flake8本体＋flake8-functions/flake8-import-order/flake8-pep585相当のルールを
まとめて内蔵しているため、`pyproject.toml`の依存は`ruff`と`ty`の2つだけで済みます
（③はflake8本体＋プラグイン3つ＋mypyの計5パッケージが必要）。ただしルール名は
1対1対応ではなく、flake8-functionsのCFQ001（関数の行数）に相当するルールはruffに
無いため、④では長い関数の検知はmccabe（C901、for文が多いことによる複雑度超過）
経由になっています（詳細は後述）。

## 見どころ：`bad_msg_type_node.py` は①②では検知できず、③・④だけが検知する

①（ament_flake8/ament_mypy）と②（pre-commit）は、どちらも`custom_interfaces`の
`.pyi`型スタブを持たないため、`RobotStatus`のフィールド代入ミスを検知できません。
③（mypy）と④（ty）は、どちらも`rosidl_generator_mypy`で生成したスタブを読んでいるので
検知できます。`docker compose up`を実行すると、③・④とも次の3件が検出されます
（型チェッカーが違うのでエラーメッセージの文言は多少異なります）。

```
# ③（mypy）
sample_nodes/bad_msg_type_node.py:21: error: Incompatible types in assignment (expression has type "str", variable has type "float")  [assignment]
sample_nodes/bad_msg_type_node.py:22: error: Incompatible types in assignment (expression has type "str", variable has type "int")  [assignment]
sample_nodes/bad_msg_type_node.py:23: error: Incompatible types in assignment (expression has type "int", variable has type "str")  [assignment]

# ④（ty）
error[invalid-assignment]: Invalid assignment to data descriptor attribute `battery_voltage` on type `RobotStatus` with custom `__set__` method
error[invalid-assignment]: Invalid assignment to data descriptor attribute `error_code` on type `RobotStatus` with custom `__set__` method
error[invalid-assignment]: Invalid assignment to data descriptor attribute `status_text` on type `RobotStatus` with custom `__set__` method
```

この検知には`mypy.ini`の`check_untyped_defs = True`が必須です。サンプルノードの
メソッド（`publish_status(self):`など）は引数・戻り値の型注釈が無い「無注釈関数」なので、
デフォルト設定（`check_untyped_defs`未設定＝False）だとmypyは関数本体を型チェックせず、
③でも検知できなくなります（3つの`mypy.ini`すべてに明示設定しているのはこのためです）。
④（ty）はこの設定に相当するものが不要です。tyはpyright系と同じく無注釈関数の本体も
デフォルトで型推論の対象にするため、mypyのように明示的なオプトインをしなくても
最初から`bad_msg_type_node.py`を検知します。

## ①・⓪固有の注意点：`ros-jazzy-ament-flake8`はdocstring系プラグインも道連れで入る

①と⓪は`ros-jazzy-ament-flake8`をapt/rosdepで入れますが、この依存関係で
`python3-flake8-docstrings` / `python3-flake8-builtins` / `python3-flake8-comprehensions` /
`python3-flake8-quotes` も一緒にインストールされます。flake8はインストールされている
プラグインを`.flake8`側で明示的にオフにしない限り自動的に有効化するため、①・⓪だけは
`clean_node.py`を含む全ファイルにD100/D102/D103/D104/D107/D400（docstring不足系）が
大量に出ます（⓪は`.flake8`自体が無いので当然オフにもできません）。さらに⓪は
`test_pep257.py`（pydocstyle）でも同じくD213/D400/D415が大量に出ます。②③はpipで
`flake8`本体と狙ったプラグインだけを入れているのでこのノイズは出ません。①の
「誤検知しないことの確認」を厳密に見る場合は、この docstring 系コードをノイズとして
読み飛ばしてください。

## `.pyi`の実際の設置パス

`rosidl_generator_mypy`が生成する`.pyi`の実際のインストール先は次の通りです
（`approach3-poetry/Dockerfile`のstage1で`/ws/pyi_manifest.txt`に出力して確認できます）。

```
/ws/install/custom_interfaces/lib/python3.12/site-packages/custom_interfaces/
```

一般的には「colconワークスペースのPythonパッケージは`local/lib/pythonX.Y/dist-packages`に
入る」と思われがちですが、（Debian系のsysconfigパッチが効かないケースでは）素の
`lib/python3.12/site-packages`になります。`approach3-poetry/Dockerfile`と
`approach4-uv/Dockerfile`のCOPY元パスはこの実パスに合わせています。手元の環境で
`ros_distro`やベースイメージを変えて再現する場合は、この設置パスが変わっていないか
`pyi_manifest.txt`で確認してください。

## ③固有の注意点：`flake8-import-order`のバージョン指定は緩めすぎると壊れる

`pyproject.toml`で`flake8-import-order`を`^0.18`のように緩く指定すると、poetryが
古い`0.18.2`を解決することがあります。この版は`pkg_resources`（新しいsetuptoolsでは
同梱されなくなった）に依存しており、`flake8.exceptions.FailedToLoadPlugin`で
起動時に落ちます。①②で動作する`0.19.2`系を明示的に指定してください
（`flake8-import-order = "^0.19.2"`）。

## ④固有の注意点：`ty`は`rclpy`未インストールだと`unresolved-import`だらけになる

④の環境には`rclpy`/`geometry_msgs`をpipインストールしていません（③のmypyと同じで、
型スタブ生成が目的のcustom_interfacesだけがあればよいため）。mypyは
`ignore_missing_imports = True`でこれを黙らせていますが、tyのデフォルト設定のまま
`ty check`を実行すると、`rclpy`や`geometry_msgs`をimportしている全ファイルで
`error[unresolved-import]`が大量に出ます。ty側の等価な設定は`pyproject.toml`の
`[tool.ty.rules]`で個別ルールの重大度を変更する方式で、`unresolved-import = "ignore"`を
追加することで解消しています。これを入れても`custom_interfaces`（`extra-paths`で
読んでいるスタブ）経由の型チェックには影響せず、`bad_msg_type_node.py`の検知は
引き続き機能します。

## ④固有の注意点：`flake8-functions`のCFQ001（関数の行数）に相当するruffルールは無い

③までは`flake8-functions`のCFQ001で「関数が40行を超えたら検出」という行数ベースの
チェックをしていますが、ruffには同じ基準（行数）で関数を検出するルールがありません
（近いものとしてPylint由来のPLR0915「文の数が多すぎる」がありますが、基準が行数でなく
文の数なので閾値の意味が変わります）。今回の④では追加せず、
`long_callback_node.py`はmccabeのC901（for文が9個あるため複雑度超過）だけで
検出しています。「行数が長いだけで分岐の少ない関数」を①②③と同じ基準で
検出したい場合は、この差を埋める追加設定が必要です。

## ③(poetry) vs ④(uv) の実行速度

`docker buildx build --no-cache-filter lintcheck` でstage2（lintcheckステージ、ROSスタブ生成は
キャッシュ済みで除外）だけキャッシュを無効化して再ビルドすると、依存インストール部分の
所要時間を比較できます。

```bash
docker buildx build -f approach3-poetry/Dockerfile --no-cache-filter lintcheck -t timing-approach3 .
docker buildx build -f approach4-uv/Dockerfile --no-cache-filter lintcheck -t timing-approach4 .
```

| | ステップ | 所要時間 |
|---|---|---|
| ③ poetry | `pip install poetry`（poetry本体の導入） | 6.8s |
| ③ poetry | `poetry install --no-root`（flake8+3プラグイン+mypy、計16パッケージ） | 3.1s |
| ③ poetry | 合計 | **約9.9s** |
| ④ uv | `COPY --from=ghcr.io/astral-sh/uv:latest`（静的バイナリをコピーするだけ） | 0.2s |
| ④ uv | `uv sync`（ruff+ty、計2パッケージ） | 1.4s |
| ④ uv | 合計 | **約1.6s** |

依存導入だけで**約6倍**の差が出ます。poetryはPyPIから自分自身をpipで解決・ダウンロード
してからでないと使えない（`poetry`本体だけで十数個の推移的依存が付く）のに対し、uvは
公式イメージから単一の静的バイナリをコピーするだけなので、ここが大きな差になっています。

さらに実際のチェック実行（`docker run <image> `でコンテナ起動から`exit code`確定まで）を
それぞれ5回計測した平均は次の通りです。

| | 実行コマンド | 平均実行時間（5回） |
|---|---|---|
| ③ poetry | `poetry run flake8` + `poetry run mypy` | 約1.85s |
| ④ uv | `uv run ruff check` + `uv run ty check` | 約0.72s |

チェック実行自体も**約2.6倍**速く、ruff/tyはRust実装（flake8/mypyはPython実装）という
実装言語の違いがそのまま体感速度に表れています（計測環境によって絶対値は変わります。
上記は開発時の一例です）。

## ベースイメージ

`ros:jazzy-ros-base`（Ubuntu 24.04, LTS〜2029）を使っています。
最新LTSの`ros:lyrical-ros-base`（Ubuntu 26.04）はリリース直後で
`python3-flake8-import-order`等のapt対応が未確認のため見送りました。

## リポジトリ構成

```
ros2-python-lint-showdown/
├── docker-compose.yml          # 5サービスの定義
├── shared/
│   ├── sample_nodes/           # 全アプローチ共通の、違反入りサンプルソース
│   └── custom_interfaces/      # RobotStatusメッセージ定義（.msg）
├── approach0-default/          # ⓪ 何もしない
├── approach1-hack/              # ① ament_flake8/ament_mypyをハック
├── approach2-precommit/         # ② pre-commitに乗り換え
├── approach3-poetry/            # ③ poetry + rosidl拡張
│   └── stub_ws/                 #   custom_interfacesの.pyiスタブ生成用ROSワークスペース
└── approach4-uv/                 # ④ uv + ruff + ty + rosidl拡張
    └── stub_ws/                  #   同上（③と同一構成）
```

各`approachN-*/Dockerfile`の1行目に`# build context = repo root`とある通り、
すべて`docker-compose.yml`と同じリポジトリルートをビルドコンテキストにしています。
単体で`docker build`する場合も `-f approachN-*/Dockerfile .`（末尾はリポジトリルート）
のように実行してください。
