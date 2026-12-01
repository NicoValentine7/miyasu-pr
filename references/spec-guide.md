# spec.json リファレンス

`scripts/miyasu_pr.py` に渡す JSON の形式。

```json
{
  "figures": [
    { "kind": "flow", "slug": "flow", "title": "流れ", "lead": "一言補足（省略可）", ... }
  ]
}
```

## 図の型（`kind`）一覧

| `kind` | 用途 | 必須フィールド |
|---|---|---|
| `flow` | 処理や業務の流れ（横並びステップ） | `steps`: `[{ "label", "sub"?, "icon"?, "tone"? }]` |
| `scope` | やること / やらないことの 2 カラム | `do`: `string[]`, `dont`: `string[]` |
| `compare` | 変更前 → 変更後の対比 | `before`: `{ "label"?, "items": string[] }`, `after`: `{ "label"?, "items": string[] }` |
| `steps` | マージ後の操作など番号付き手順 | `items`: `[{ "text", "sub"?, "tone"? }]` |
| `points` | 見てほしいところ・注意点 | `items`: `[{ "label", "sub"?, "icon"?, "tone"? }]` |
| `checks` | 検証結果リスト | `items`: `[{ "state": "ok"|"todo"|"ng", "text", "code"? }]` |
| `code` | `terraform plan` などの要約出力 | `lines`: `string[]` |

## `tone`（色の意味）

- `null`（省略）: 通常カード（グレー）
- `"accent"`: 主役・変更後・新しく追加したもの（青）
- `"ok"`: 完了・やること・正常系（緑）
- `"warn"`: 注意点・見てほしいところ（黄）
- `"ng"`: やらないこと・失敗（赤）

## 読みやすく保つコツ

- **1 枚 1 テーマ**: `flow` の中に検証結果やデプロイ手順まで混ぜない。
- **短い語にする**: 1 ボックスの見出しは 10 文字前後、補足は 1 行に収まる長さにする。
- **技術詳細を削る**: 差分を見れば分かるファイル名・クラス名・関数名・細かな設定キーは書かない。
