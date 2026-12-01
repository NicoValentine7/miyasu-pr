# miyasu-pr

PR 本文を「**概要 1〜2 行＋1 枚 1 テーマのシンプルなダークモード図解（FigCraft）**」にする AI エージェント向けスキルです。

- **1 枚 1 テーマ（疎結合）**: 流れ・範囲・比較・検証などを薄い 1 枚ずつに分割
- **文字最小限**: 流し読みのレビュアーが読まない細かい技術詳細は省き、パッと見の全体像に集中
- **統一ダークモード**: GitHub に馴染むダークパレット＋色の意味統一（青・緑・赤・黄）
- **編集可能な `.figcraft` も同時出力**: 自動生成した図を FigCraft でそのまま微調整可能

## 前提

- [FigCraft](https://github.com/storytold/figcraft) の `figcraft-cli` がビルド済みであること
  - 既定パス: `~/work/tools/figcraft/target/release/figcraft-cli`
  - 別の場所にある場合は環境変数 `FIGCRAFT_CLI=/path/to/figcraft-cli` で指定

## クイックスタート

```sh
python3 scripts/miyasu_pr.py examples/sample-spec.json ./out
```

`./out` に以下が出力されます：
- `01-flow.png`, `02-scope.png`, `03-compare.png`, `04-checks.png` ...（2x 解像度 PNG）
- `figures.figcraft`（FigCraft で開いて編集可能）

## スキルとしてインストール

```sh
git clone https://github.com/NicoValentine7/miyasu-pr.git ~/.claude/skills/miyasu-pr
```

## 仕様・バージョン履歴

- 図の JSON 仕様: [references/spec-guide.md](references/spec-guide.md)
- 変更履歴: [CHANGELOG.md](CHANGELOG.md)
- ライセンス: [MIT](LICENSE)
