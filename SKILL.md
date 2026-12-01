---
name: miyasu-pr
description: PR 本文を「概要 1〜2 行＋FigCraft で作った複数枚のシンプルなダークモード図解」に整える OSS スキル。レビュアーの認知負荷を下げ、パッと見で全体像が伝わる PR を作りたいときに使う。
license: MIT
metadata:
  version: "0.1.0"
---

# miyasu-pr (v0.1.0)

PR 本文の文字を最小限にし、**1 枚 1 テーマのシンプルなダークモード図解（FigCraft）** で「パッと見て全体像がわかる」状態を作るスキル。

## コア原則

1. **本文の文字は `## 概要` の 1〜2 行だけ**
   - 流れ・範囲・変更前と変更後・見てほしいところ・マージ後の操作・検証・plan などはすべて図にして概要の下に並べる。
2. **1 枚 1 テーマ（疎結合で複数枚）**
   - 1 枚の大きな図に情報を詰め込まない。話題ごとに薄い 1 枚へ分けて縦に並べる。
3. **文字は最小限・技術的詳細は削る**
   - クラス名・関数名・ファイル名・設定キー名・細かい例外処理など、流し読みのレビュアーが読まない細部は省く。
   - 各カードは「短い見出し（10 文字前後）＋補足 1 行」に収める。
4. **統一ダークモード**
   - `scripts/miyasu_pr.py` を使い、統一されたダークテーマと色の意味（青＝主役/変更後、緑＝やること/OK、赤＝やらないこと/NG、黄＝注意点）で出力する。
5. **事実を足さない**
   - 差分や実行済みの検証結果にない事実・コマンド・推測を補わない。

## 手順

1. **対象 PR の要点を抜き出す**
   - 何が変わるか・範囲（やること/やらないこと）・判断点・マージ後操作・検証結果だけに絞る。
2. **spec JSON を書く**（詳細は [references/spec-guide.md](references/spec-guide.md)）
   - `kind`: `flow` / `scope` / `compare` / `steps` / `points` / `checks` / `code`
   - 必要な型だけ 2〜4 枚選ぶ。
3. **FigCraft CLI で PNG と編集用 `.figcraft` を書き出す**
   ```sh
   python3 "${CLAUDE_SKILL_DIR}/scripts/miyasu_pr.py" <spec.json> <出力フォルダ>
   ```
   - 出力フォルダに `01-xxx.png`, `02-xxx.png`, ... と `figures.figcraft` が生成される。
   - 手直ししたい場合は `figures.figcraft` を FigCraft で開いて直接編集できる。
4. **書き出した PNG を必ず目視確認する**
   - 文字切れ・重なり・豆腐文字・情報過多があれば削って再生成する。
5. **PR 本文へ反映する**
   - 本文ファイル（`body.md`）を画像と同じフォルダに置き、`![節の名前](./01-flow.png)` で参照する。
   - `gh pr create` / `gh pr edit` に `--body-file body.md` と各画像の `--attach <絶対パス>` を渡す。
   - 反映後に本文を読み返し、すべての画像リンクが `user-attachments/assets` に置き換わっていることを確認する。

## バージョン運用

- 変更を加えたら `SKILL.md` の `metadata.version`・`scripts/miyasu_pr.py` の `VERSION`・`CHANGELOG.md` を更新し、SemVer タグ（`vX.Y.Z`）を打つ。
