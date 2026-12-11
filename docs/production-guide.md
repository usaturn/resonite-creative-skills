# Resonite のワールド・アイテム制作ガイド

制作の単位を決め、素材と仕組みを作り、Resonite で実際に使って保存後の状態まで確かめます。コマンド例は agent-workspace の Dev Container と [ResoLoop の NuGet 公開版 0.2.0](https://github.com/orange3134/resoloop/releases/tag/v0.2.0) を基準にしています。

## 制作の単位を選ぶ

| 種類 | 選ぶ場面 | 作るもの |
| --- | --- | --- |
| world | 空間を開いて歩き、視点や照明、配置した物との相互作用をまとめて体験する | シーンを所有する独立ワールド |
| assets | メッシュ、画像、音声などを複数の作品へ渡す | 元素材と用途・単位・向きなどの情報。独立管理が必要なら `generic` のリポジトリを使える |
| item | 道具や小物を保存し、ほかのワールドに持ち込んで単独で使う | 自分のルート、素材、操作や必要な ProtoFlux を持つアイテム |

特定のワールドに据え付けて使う機構は、そのワールドで制作します。複数のワールドで装備したり、インベントリから取り出して使ったりする道具は、別の item として制作します。

create-reso-world の `check-layout` でも `world`・`assets`・`items` という名前を使います。これは create-reso-world 内のローカル構成に適用する検査種別です。たとえば `items` はその構成に `items/` があることを確認します。独立した作品を作るときに選ぶ雛形の名前は単数形の `item` です。 [create-reso-world の構成検査](https://github.com/usaturn/create-reso-world/blob/e347ac69238ebc563b1e4d31331037d7899cb01f/README.md#ワールド以外のローカル構成を検査する)

world・item の作成は [agent-workspace の repo-create の種類一覧](https://github.com/usaturn/agent-workspace/blob/main/.agents/skills/repo-create/SKILL.md#用意している種類) から始めます。作成後は、作品側の `docs/production.md` から `docs/studio.md` に進みます。登録、常設の studio worktree、ファイル配置、初回の state の登録、反映と復旧はその文書に従います。制作宣言の diff・apply は、対象の studio worktree に対して agent-workspace の `studio_worktree.py run` を使います。

## 素材を用意する

### Blender で作る

1. 用途、実寸、正面、原点を決め、[blender-modeler](../.agents/skills/blender-modeler/SKILL.md) を使って大まかな形から作ります。配置したときのシルエットや、回転・把持の支点を見てから形状と UV を詰めます。
2. [resonite-blender](https://github.com/orange3134/resoloop/blob/v0.2.0/skills/codex/resonite-blender/SKILL.md) に沿って静的メッシュと素材を出力します。下の `parent_slot` には反映先として確認した親 Slot を指定し、`artifacts/lamp-export` は新しい出力先にします。

   ```bash
   resoloop blender export blender/lamp.blend --output artifacts/lamp-export --parent "$parent_slot"
   resoloop validate artifacts/lamp-export/model.apply.json
   ```

3. 生成した宣言と `report.json` を読み、階層、素材、テクスチャ、UV を確認します。取り込み後は Resonite の実画面でも色、表裏、向き、寸法を確認します。衝突、照明や操作を作品に組み込むときは [resonite-build](https://github.com/orange3134/resoloop/blob/v0.2.0/skills/codex/resonite-build/SKILL.md) と作品の反映手順に沿って進めます。

### Meshy を使う場合

画像を元に形を試したいときは、任意の素材生成手段として [meshy-resoloop](../.agents/skills/meshy-resoloop/SKILL.md) を参照します。生成した素材も寸法・向き・原点・材質を確認してから使います。Blender での制作や既存素材の改修は Meshy の API なしで進められます。

### Resonite にあるものを取り込んで改修する

1. 対象を利用・改修できることを確認し、意図した ResoniteLink の接続先と取り込む Slot を特定します。対象の小物など必要な部分木を選びます。ワールド全体の `Root` は import が拒否します。下の `resonite_link_url`、`source_slot` は確認した接続先と Slot を指定します。出力先は新しいディレクトリです。
2. import で観測を保存します。bundle の summary で取得範囲、tree で階層、refs で対象から外へ出る参照を確認します。`observed_key` には tree などが返した Slot または Component の正確なキーを使います。

   ```bash
   resoloop import "$source_slot" --output artifacts/lamp-observation --url "$resonite_link_url"
   resoloop bundle summary artifacts/lamp-observation
   resoloop bundle tree artifacts/lamp-observation
   resoloop bundle refs artifacts/lamp-observation --key "$observed_key" --direction out
   ```

3. 観測結果を残し、使う部品と依存を選びます。たとえばランプを別の item に移すなら、取得できた形状と寸法を手掛かりに、利用できる元素材を用意して Blender で調整し、メッシュ、素材の provider、必要な部品を新しい item の宣言に組み直します。bundle の観測を手掛かりに、必要なテクスチャや音声の元ファイルを別途用意し、新しい所有ルートに置いた後で座標・見た目・材質と参照先を確認します。 [公開版の bundle 分析](https://github.com/orange3134/resoloop/blob/v0.2.0/docs/BUNDLE-ANALYSIS.md)
4. import には元のセッションにある個体を改修する用途もあります。その manifest と state は取り込んだ対象に結び付きます。独立した world・item に転用するときは、作品の宣言に専用の所有キーを付け、その作品の state で反映します。 [公開版の既存コンテンツ取り込み](https://github.com/orange3134/resoloop/blob/v0.2.0/docs/EXISTING-IMPORT.md)

## Resonite 内のツールを作る

1. 誰がどこで使い、どんな入力がどんな変化を起こせばよいか決めます。壁に固定する操作盤のようにワールド固有の参照を持つ機構は world に、持ち出して装備する道具は item に置きます。ツールごとの宣言、所有キー、ルートと state を分けます。
2. 装備ツールでは、把持・装備の入口と装備中の操作に必要な構成を item のルート内にまとめます。まず一つの操作を作り、装備して結果を見てから、解除と再装備でも意図した状態になるか試します。
3. 操作 UI は Canvas と操作要素を宣言し、新しいボタン等の標準の配線には `$recipe` を使います。代表の操作を一つ作って、実際に押したときに処理が動き、利用者に結果が表示される順で確認します。 [resonite-uix](https://github.com/orange3134/resoloop/blob/v0.2.0/skills/codex/resonite-uix/SKILL.md)
4. 既存の Component で表現しにくい挙動は、`flux/` の `.pg` に ProtoFlux のソースを置きます。装備や UI の入力、処理、表示・音・状態の出力をつなぎ、保存して残す値と操作のたびに初期化する値を決めます。拡張子を除いたファイル名は英大文字で始め、英数字とアンダースコアで構成します。その名前を `module` にも指定します。たとえば `flux/Tool.pg` の宣言は `module Tool` です。`resoloop flux check flux/Tool.pg` で診断を確認し、`resoloop flux build flux/Tool.pg` でビルドします。検証用のセッションと親 Slot を特定し、作品の運用と同梱スキルに沿って Flux モジュールを反映します。Slot・Component 宣言の反映は作品の studio 手順に従います。 [resonite-flux](https://github.com/orange3134/resoloop/blob/v0.2.0/skills/codex/resonite-flux/SKILL.md)
5. 検証対象を専用の親 Slot（たとえば `ResoLoop_Test_Lamp`）の下に置きます。改修を反映するときは装備を解除し、対象を確かめます。`tool_slot`、`canvas_slot` は監査したい実際のルート、`tool_state` はその制作宣言に対応する state です。監査で構成を確認したあと、実際に装備・押下して動作を確認します。

   ```bash
   resoloop tool audit "$tool_slot" --state "$tool_state"
   resoloop uix audit "$canvas_slot" --state "$tool_state"
   ```

## Resonite で確認する

### world

- **Blockout と視線**。利用者の高さと視点から入り口、目印、目的地を見ます。立ち止まる位置と視線の向きで、必要な案内や操作対象が見えるかを確認します。
- **床・壁・collider と移動**。入り口から主な動線を自分で歩きます。床の境界、階段、狭い通路、壁際で、すり抜け、落下、引っ掛かりが起きないかを確かめます。
- **照明**。利用する位置と向きから、床、段差、操作対象を見分けられるかを確認します。
- **保存後**。ワールドを保存して開き直し、同じ動線を歩きます。配置と照明が戻り、通行と必要な操作が機能することを確認します。

### item

- **構成と見た目**。保存するルートに `ObjectRoot` を置き、用途に応じて collider、`Grabbable` や装備用の構成をそろえます。実画面で形、向き、素材、テクスチャを確認します。
- **操作と装備**。実際に把持し、装備する道具なら装備・解除・再装備を試します。操作 UI があれば実際に入力し、表示や ProtoFlux の反応を確かめます。
- **自己完結と監査**。Flux の参照と素材の provider が item と一緒に移るようルート内に収めます。対象ルートと対応する state を使って `resoloop item audit "$item_slot" --state "$item_state" --strict` を実行します。外部参照が意図したものなら、参照先、メンバー、理由を記録します。監査結果の `externalRoleCandidates` を読み、特定の宛先には `--allow-external`、特定の参照元メンバーの役割には `--allow-external-role` を使えます。コンポーネント型を指定した役割は一致する全コンポーネントに適用されるため、許可する範囲が必要な箇所に収まるかを確認します。
- **保存後**。インベントリに保存し、別のワールドで保存したアイテムを取り出します。元のワールドを開いているときだけ有効な参照が残っていないか、見た目、操作、Flux の反応を再確認します。

### 確認結果を残す

scene summary や offline SVG は宣言上の構成や配置の確認に使います。実画面、実際の操作、保存後に開き直した状態の確認は、それぞれ実機で行って初めて完了です。確認したワールドまたはアイテムの版、実機で行った操作、保存後の結果を記録します。実機に接続できない項目は未確認として記録します。
