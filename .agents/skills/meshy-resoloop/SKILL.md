---
name: meshy-resoloop
description: "Use when Meshy で小物を生成、画像から 3D 化、Meshy タスクを再開、または Meshy 素材を ResoLoop / Resonite に取り込む依頼がある場合。普通の Blender モデリングには使わない。"
---

# Meshy → ResoLoop

## 実行ゲート

1. 対象プロジェクトの `AGENTS.md` を読む。有機的・曖昧な形や画像参考には Meshy、寸法・機械構造・低ポリの厳密な再現には Blender を選ぶ。対象、用途、寸法、向き、原点、確認済み parent を決める。
2. 手順と CLI は usaturn/create-reso-world の commit `e347ac69238ebc563b1e4d31331037d7899cb01f` のものを使う（[手順](https://github.com/usaturn/create-reso-world/blob/e347ac69238ebc563b1e4d31331037d7899cb01f/docs/meshy-resoloop.md)・[CLI](https://github.com/usaturn/create-reso-world/blob/e347ac69238ebc563b1e4d31331037d7899cb01f/scripts/meshy.py)。リンクは内容の確認用）。public の create-reso-world を `mktemp -d` の一時ディレクトリに clone してこの commit を checkout し、手順はその checkout の `docs/meshy-resoloop.md` を読む。checkout は手順と CLI の読み取り元に限り、参照する範囲は Meshy の準備・生成・変換（`plan`〜`convert`）まで。CLI（checkout の `scripts/meshy.py`）は `uv run --no-project` で起動し、`--project` に書き込み先の実パスを渡す。プロジェクト cwd に依存しない。world・item の書き込み先は登録された clone ではなく対象の studio worktree（agent-workspace の `AGENTS.md`「編集前の確認（必須）」）とし、`plan` の前に確定する。CLI には checkout の `scripts/meshy_cli_guard.mjs` と npm の `meshy-cli`（導入は手順と checkout の `.devcontainer/install_meshy.bash`）が要る。agent-workspace の Dev Container には導入されていないので、無ければ導入を利用者に依頼して止まり、`plan` に進まない。
3. キーは有無だけを確認する。値を求めたり表示・保存したりしない。未設定なら手順の zsh 非表示入力を利用者が行い、そのシェルからエージェントを再起動する。既存の Herdr / VS Code プロセスには後から継承されない。
4. 課金前に local fixture と help で操作を確認する。生成対象、operation 名、送信件数、予算上限、モデル、texture / PBR / 解像度、画像の外部送信を明示した許可を得る。text preview と refine は別 operation・別送信で計2件。再生成は追加許可。キーがあるだけでは許可にならない。
5. `plan`（offline）→保存した request の確認→許可範囲内で `submit --confirm-paid`（一度）→`status` / `wait`→`download`。image はプロジェクト内の local file だけ。`balance` も自動で呼ばず、利用者の明示指示で実行する。wrapper を迂回した create / 認証操作は禁止。
   三角形数を減らすときは、成功した image operation のサムネイルを `thumbnail` で確かめてから `--kind remesh`（別の課金1件、生成から3日以内）。手順の Remesh の節に従い、ローカルで減らして再ベイクしない。
6. 完全な download manifest の GLB だけを `convert`（offline）へ渡す。既存出力を上書きしない。元 GLB、個別 mesh・階層・texture を残し、変換 report の bounds / 三角形数 / 素材を確認する。
7. exporter は source culling を保持しないため convert は既定拒否。利用者がこの損失だけを承認した場合に限り `--allow-culling-change`。素材ごとの `material_culling` / `warnings` を読む。透明・transmission・rig・animation・非対応 shader の検査は解除されない。
8. Windows へ bundle 一式を渡す。URL、parent（bundle の `slot.parent` と指定先の一致。違えば適用しない）、ownership、共有 state 一つを確認して `diff`→変更内容の承認→`apply`。再 diff→承認済み再 apply / `test` と実機表示で受け入れる。手順の Windows handoff の節の確認（`validate`・`inspect` を含む）も行う。`diff`・`apply` は、手順 2 で確定した同じ studio worktree に対して、対象プロジェクトの規則と agent-workspace の手順（world・item は `studio_worktree.py run` 経由）で実行し、helper が行わない確認はその前後に司令塔・利用者が行う（エージェントは live 操作を自動実行しない）。この経路を通せないときは bundle の引き渡しまでで止める。未検証の live 操作を自動実行せず、所有外の編集・prune / adopt は行わない。

## 復旧と報告

- `content/generated/meshy/<operation>/operation.json` と `.resoloop/meshy-cli/operations/` の journal を保持。rebuild 後も同じプロジェクトから再開する。
- `submitting` / `unknown` は**再送しない**。`list` と journal / Meshy 側の記録を照合し、確認できた task ID を `attach`。特定できなければ停止・報告。既知 task は `status` / `wait`、partial download は同じ task の `download`。
- 成果報告: operation / task ID、課金件数・予算、source / blend / bundle / report、parent / state、素材の拒否・許可、検証結果。実 API、標準 rebuild、Windows の texture 表示・無変更収束は実測なしで成功扱いにしない。PR の Issue の参照は対象プロジェクトの規則に従い、自動 close しない。Meshy 連携の導入の経緯は `usaturn/create-reso-world#50`。
