# resonite-creative-skills

種類: `generic`

開発は [usaturn/agent-workspace](https://github.com/usaturn/agent-workspace) の登録プロジェクトとして行います。

検証入口: `./scripts/verify.sh`

## 内容

Resonite のワールド・アイテムの制作で使う、Blender・制作系のエージェント用スキルを置くリポジトリです。

制作の種類の選び方、素材やツールの作り方、Resonite での確認は [ワールド・アイテム制作ガイド](docs/production-guide.md) を参照してください。

| スキル | 内容 |
|---|---|
| `blender-modeler` | Blender での汎用のメッシュモデリング。blockout、モディファイアの構成、整理、寸法・原点の決め方 |
| `hard-surface` | 工業機器・機械・乗り物・扉などのハードサーフェスのモデリング。製造上の継ぎ目、Boolean、ベベル |
| `prop-artist` | 日用品・家具・道具・容器などの小物と再利用する部品。寸法、シルエット、摩耗、ピボット |
| `uv-workflow` | Blender の UV 展開とレイアウト。シーム、テクセル密度、重ね、アトラス、ベイク前提の UV |
| `procedural-modeling` | パイプ・ケーブル・建物・道路などをパラメータで生成する手続き的モデリング |
| `geometry-nodes` | Geometry Nodes による散布・カーブ・再利用するノードグループ・パラメトリックな素材 |
| `horror-style` | ホラーの美術方針（明示の指定があるとき） |
| `sci-fi-punk-worlds` | SF パンク系の世界の美術方針（cyberpunk・steampunk などを明示したとき） |
| `dark-gritty-mood` | 局所的な暗さ・汚れ・劣化の美術方針（明示の指定があるとき） |
| `brutalist-mood` | ブルータリズム建築・記念碑的なコンクリートの美術方針（明示の指定があるとき） |
| `meshy-resoloop` | Meshy で生成した 3D 素材を ResoLoop / Resonite に取り込む手順。create-reso-world の手順と CLI を使う |

移行元: [usaturn/create-reso-world](https://github.com/usaturn/create-reso-world) の commit `e347ac69238ebc563b1e4d31331037d7899cb01f` の `.agents/skills/`。無改変で写しています。例外として、`meshy-resoloop` は create-reso-world を指す参照と適用の手順だけを書き直しています。

## 構成

```text
.agents/skills/<name>/SKILL.md                            # 実体（「内容」の表の 11 個）
.agents/skills/references/modular-environment-design.md  # 共有の参照文書
.agents/skills/references/set-dressing-patterns.md       # 共有の参照文書
.agents/skills/references/texture-baking.md              # 共有の参照文書
.agents/skills/references/blender-skills-LICENSE.txt     # MIT の表記
.agents/skills/references/blender-skills-sources.json    # 出典の記録
.claude/skills/<name> -> ../../.agents/skills/<name>      # Claude Code 用の相対 symlink（スキルごと）
.claude/skills/references -> ../../.agents/skills/references  # Claude Code 用の相対 symlink（共有の参照文書）
docs/production-guide.md                                 # ワールド・アイテム制作ガイド
scripts/verify.sh                                         # 検証入口
scripts/check_skills.py                                   # 構造の検査（「内容」の表・実体・symlink・相対リンク・出典の対応）
```

実体は `.agents/skills/<name>/` に置きます。Claude Code は `.claude/skills/` の相対 symlink を読み、Pi は `--skill` で渡したディレクトリを読みます。SKILL.md の `../references/...` は symlink のパスからも辿れます。

## 読み込み方

agent-workspace の main worktree（root）から起動するエージェントに、起動時にパスを足して読み込ませます。登録された clone（`projects/resonite-creative-skills`）は編集せず、その `origin/main` を空の一時ディレクトリに展開して使います。

```bash
# agent-workspace の checkout の root で実行する
PARENT="$(uv run --no-project python .agents/scripts/agent_tmp.py root)"
CLONE="$PARENT/projects/resonite-creative-skills"
# clone が無いときだけ実行する
(cd "$PARENT" && uv run --project tools/devenv --locked python -m tools.workspace prepare resonite-creative-skills)
```

```bash
CREATIVE_ROOT="$(mktemp -d)" &&
  git -C "$CLONE" fetch --no-tags origin main &&
  git -C "$CLONE" archive refs/remotes/origin/main | tar -x -C "$CREATIVE_ROOT"
```

`git archive` は symlink を保ち、clone の作業ツリーにも worktree の登録にも触れません。展開が成功した場合だけ次のブロックを実行します。

```bash
claude --add-dir "$CREATIVE_ROOT"
pi --skill "$CREATIVE_ROOT/.agents/skills"
```

確認: Claude Code は `/context`、Pi は起動時の一覧か `/skill:` の補完で、「内容」の表の 11 個（例: `blender-modeler`・`meshy-resoloop`）が使えることを確かめます。同名のスキルと取り違えないよう、Pi は RPC の `get_commands` で `sourceInfo.path` が `$CREATIVE_ROOT/.agents/skills/` の下であることを、Claude Code は `--add-dir` を外した起動と比べます。

ResoLoop の同梱スキル（agent-workspace の `.agents/projects/resoloop.md` の「同梱スキル」で `SKILL_ROOT` に同期したもの）と一緒に使うときは、次のように並べます。

```bash
claude --add-dir "$SKILL_ROOT" --add-dir "$CREATIVE_ROOT"
pi --skill "$SKILL_ROOT/.agents/skills" --skill "$CREATIVE_ROOT/.agents/skills"
```

セッションの使用中は `CREATIVE_ROOT` を消さないでください。使い終わったら、`mktemp -d` で作った本人が消します。新しい版を読むときは、新しい一時ディレクトリに展開し直します。

## ライセンスと出典

- `meshy-resoloop` 以外のスキル（`blender-modeler`・`hard-surface`・`prop-artist`・`uv-workflow`・`procedural-modeling`・`geometry-nodes`・`horror-style`・`sci-fi-punk-worlds`・`dark-gritty-mood`・`brutalist-mood`）と、共有の参照文書 3 つ（`modular-environment-design.md`・`set-dressing-patterns.md`・`texture-baking.md`）は [arjun988/blender-skills](https://github.com/arjun988/blender-skills)（commit `8f778d2405a214b508d4c7d80742be8e43acdd52`）の文書を元に create-reso-world で書き直した派生物で、MIT License の条件で配布します。表記は `.agents/skills/references/blender-skills-LICENSE.txt`、文書ごとの出典と改変の要約は `.agents/skills/references/blender-skills-sources.json` にあります。
- `meshy-resoloop` は arjun988/blender-skills の派生物ではありません。Meshy の手順と CLI は create-reso-world のものを参照します。
- それ以外のファイルのライセンスは、まだ定めていません。
