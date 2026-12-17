# 日本語翻訳ガイドライン

このリポジトリの文書を日本語に訳すときの方針、文体と表記、用語の訳語をまとめます。訳す人とレビューする人は、作業の前にこのページを読んでください。日本語で新しく書く文書（ブログ記事、スライドなど）も、用語と表記はこのページに従います。

## 1. 原文との対応

### 1.1 見出しと訳注

- **見出し構成は原文と同じにします。** 節の追加、削除、並べ替えはしません。原文との差分を追いやすくするためです。
- 日本語の読者向けの補足は、該当箇所に「訳注:」として短く書きます。
- 原文が更新されたら、同じ変更を訳にも入れます（6.2）。

### 1.2 冒頭の一文

各ファイルの先頭に、原文へのリンクと、どちらを優先するかを 1 文で書きます。原文の版やコミットは書きません。

```markdown
> この文書は [facilitator/run-sheet.md](../run-sheet.md) の日本語訳です。内容が食い違う場合は原文を優先します。
```

訳を作業フォルダに置かない文書（サンプルのキックオフページの訳など）は、「作業フォルダで使うのは英語版です。」を続けます。

### 1.3 訳さないもの

- **テストやスキルが読むブロック。** 解答集の `## 8. Expectations for automated tests` の YAML ブロックのような機械用の値は、原文のまま残します。節見出しと前後の説明文だけ訳します。
- ファイル名、フォルダ名、パス、コマンド、ツール名（`file_read`、`Read` など）。
- サンプルのデータ（`discovery/` の下のエクスポートや Signal Brief）。顧客の発言は、スキルが訳文と原文を並べて引用します（共通ルール Project language）。
- 原文の注意書き（解答集の冒頭のネタバレ注意など）は、訳して同じ位置に残します。

### 1.4 作業フォルダに置くファイル

- AI アシスタントが読むファイル（サンプルのキックオフページ、データ）は、英語版を作業フォルダに置いて使います。訳は読むための参考です。
- 例外は、チームが記入するページの日本語版（`facilitator/ja/kickoff.md`）です。チームは日本語版に日本語で記入し、そのまま `discovery/kickoff.md` として作業フォルダに置きます。そのため、ラベルと説明は訳し、**スキルが読む値は英語のまま残します**。例: `production`、`signal-briefs`、`synthetic`、`Higher is better`、`Lower is better`、`Yes`、`No`。値の意味は、初出で括弧に添えます（例:「Higher is better（高いほうがよい）」）。

### 1.5 リンク

- 日本語版同士のリンクは相対パスにします（例: `run-sheet.md`、`samples/anycompany-air/kickoff.md`）。
- 日本語版のないもの（サンプルのデータ、スキル、スクリプト）へのリンクは、英語版を指します。
- 本文中でファイルを名前だけで示している箇所（例:「`dry-run-air.md` を参照」）は、日本語版を指すものとして扱います。作業フォルダに置くファイルとして示すときは、英語版を指すことを明記します。

## 2. 英語のまま残す語と、日本語で書く語

### 2.1 スキルの画面表示に合わせる

日本語で Discovery を進めると、スキルはチャットと成果物を日本語で書きます。ただし、`skills/aidlc-discovery/SKILL.md` の共通ルール Project language により、次の値は日本語の実行でも英語のまま表示されます。ファシリテーターが画面で見る文字と一致させるため、文書でもこれらは英語のまま書きます。

- 方法論の名前: North Star、How Might We、Today statement、Working Backwards、PR/FAQ、customer journey、Day 1、フェーズ名（Signals、Working Backwards、Prototype、Validate、Handoff）。riskiest assumption と pre-mortem もスキルでは方法論の名前に含まれますが、日本語版では訳します（2.2）。
- 意思決定の値: commit、pivot、park
- エビデンスラベル: **Known**、**Assumed**、**Needs evidence**
- データ入力、ステータスの値: `production`、`signal-briefs`、`synthetic`、Complete、In progress、Not started、Deferred、Saved、Draft、Missing
- 成果物テンプレートの見出し、値の前のラベル（`Verdict:`、`**Decision:**` など）、テンプレートが定める表の見出し、選択肢の値（`GREEN | AMBER | RED` など）
- ファイル名、フォルダ名、パス、コマンド

書き方の規則:

- 英語のまま残す語は、**各ファイルの初出だけ**訳語を括弧で添えます。例:「Today statement（現状の課題文）」「**Needs evidence**（要エビデンス）」。2 回目からは英語だけにします。
- 英語の語に日本語の助詞を直接つけてかまいません。例:「North Star を決める」「Validate に回す」。
- スキルのルールとは別に、このガイドラインの判断で英語のまま残す語もあります。Discovery brief がそれにあたります（5.6）。
- 実際の画面表示は、スキルの版によって変わります。訳を確定する前に、日本語で一度 Discovery を実行し、画面に出る語と選択肢の文言（「すべて同意」など）を確かめます。

### 2.2 スキルの表示が安定しない語は日本語で書く

次の語は、日本語で実施すると、訳されたり英語のままだったりして安定しません。日本語版では表の訳語で書きます。

| 原文 | 訳語 | 成果物の見出し（英語のまま出る） |
|------|------|----------------------------------|
| readiness check | 準備度チェック | `prfaq.md` の `## Readiness check` |
| riskiest assumption | 最もリスクの高い前提 | `riskiest-assumption.md` の `# Riskiest assumption: [use case]`、`risk-review.md` の `## Riskiest assumption`、`persona-critique.md` の `Riskiest assumption:` |
| pre-mortem | プレモーテム | `risk-review.md` の `## Pre-mortem` |

- 初出の補足は 5 章の用語集に従います。
- 本文は訳語で書き、成果物の特定の節を指すときだけ、英語の見出しをコード表記で添えます。例:「`prfaq.md` の準備度チェック（`## Readiness check`）を開く」「最もリスクの高い前提の `## Who tests it first` に書く」。
- 成果物の見出しが英語に固定されているのは、共通ルール Project language が成果物のテンプレートの見出しを英語のまま残すよう定めているためです。チャットでも、この見出しが英語のまま写されることがあります。

### 2.3 AI アシスタント

原文の "the assistant"（チャットで Discovery を進める AI）と "the app"（それを動かす AWS Quick や Claude Cowork）は、どちらも「AI アシスタント」と訳します。「アシスタント」だけの表記は使いません。

- 各ファイルの初出は「AI アシスタント（AWS Quick または Claude Cowork）」とし、2 回目からは「AI アシスタント」とします。初出が話し言葉の台詞の中にあるときは、台詞の外で最初に出てくる箇所に補足を添えます。
- アプリとして扱う文でも同じ語を使います。例:「AI アシスタントにフォルダへのアクセスを許可する」「AI アシスタントの画面を共有する」。
- サインインやインストールのように特定の製品の操作を説明する箇所は、製品名で書きます（例:「AWS Quick Desktop または Claude Cowork にサインインする」）。
- プロダクトの機能として AI を提案する文（例:「アプリに AI アシスタントを入れる」、AnyCompany Air の振替アシスタント）は、この規則の対象外です。

## 3. 貼り付ける文、話す文、記入する文

- **「貼り付ける」ブロック（チーム役の回答、開始プロンプト）は日本語に訳します。** スキルはチームが書く言語をプロジェクト言語として記録するので、貼り付ける文が日本語なら、ワークショップ全体が日本語で進みます。スキルに渡す値は英語のまま残します。例:

  ```
  AI-DLC Discovery を開始してください。プロジェクト: anycompany-air。
  ```

- `List my skills` のようにチャットに入力する短い依頼も訳します（例:「スキルの一覧を表示して」）。ファイル名、パス、ツール名はそのまま残します。
- 「言うこと」「声に出して言う」の台詞は、ファシリテーターが参加者に向けて口にする言葉です。逐語訳ではなく、日本語の会議でそのまま言える自然な話し言葉にします。
- ロールカードの台詞も、受講者が自分の言葉で言い換える前提の話し言葉にします。
- メールの文例やチャットに投稿するメッセージは、受け取る人にそのまま送る文なので訳します。
- チームが記入するページは、1.4 の規則に従います。

## 4. 文体と表記

### 4.1 文体

- 本文は「です・ます」調にします。
- 箇条書きの文体は、内容で決めます。
  - 作業や確認を指示する内容（手順、確認項目、うまくいっている状態、ファシリテーションのコツなど）は常体にします。例:「`List my skills` の結果を確認する」「参加者に予想を書いてもらう」。
  - 太字のラベルで始まる段落（例:「**会場:**」）も、指示する内容なら常体にします。
  - 事実を並べる内容（会社や顧客の説明、チームの役とその考え、候補のユースケース、データの一覧、解答集の正解や落とし穴の説明など）は「です・ます」調にします。表のセルも同じです。例:「レジャー旅行者は乗客の約 60% です。」
  - 名詞で終わる短い項目（「担当者: デジタル部門長。」など）は、そのままでかまいません。
- 「Facilitator practice」などの太字ラベルは、5.2 の訳語表に従って訳し、後ろにコロン（全角「：」ではなく半角「:」）を置きます。
- 原文の短い文の積み重ねを生かします。1 文に 1 つの内容を書き、長い連体修飾で文をつなげません。
- 原文が避けている誇張表現（「非常に」「大幅に」など）は訳でも足しません。数字があれば数字を書きます。

### 4.2 表記

- 英数字は半角にします。数字は 3 桁区切りのカンマを使います（例: 350,108）。小数点、パーセント、時刻は原文のまま（例: 12.2%、09:00、p95）。
- 和文と英数字のあいだには半角スペースを入れます（例:「AWS Quick Desktop で」「4 から 6 人」「前に AI アシスタントが」）。全角の句読点やかっこの隣には入れません。
- 括弧は全角「（）」、かぎ括弧は「」を使います。顧客の発言や画面の文言の引用は「」で囲みます。英語の原文を残す引用は "" のままにします。
- カタカナ語は語末の長音をつけます（例: ユーザー、マネージャー、テレメトリー、パートナー）。ただし AWS Quick の画面に出る語は、画面の表記に合わせて長音をつけません（フォルダ、コンピュータ）。画面の外の本文でも同じ語は同じ表記にします（例:「作業フォルダ」）。すでに使っている「ブラウザ」「ディレクトリ」「カテゴリ」も、そのままにします。
- 時間の長さは「30 分」「2 時間」、期限は「7 日後のフォローアップ」のように書きます。
- 架空の企業名、人物名、プロダクトの仮称は訳しません（AnyCompany Air、Karim、Helena、Daniel、Choose My Flight）。
- 英国式つづりの語（centre、travellers など）は、訳すと差がなくなるので気にしなくてかまいません。

### 4.3 Markdown

- 箇条書きの記号（`-`、`1.`）のあとには、必ず半角スペースを入れます。かぎ括弧で始まる項目も `- 「…」` と書きます。`-「…」` と書くとリストにならず、前後の行と 1 つの段落につながって表示されます。
- 太字のラベルは `**ラベル:**` とし、コロンを太字の中に入れます。原文と同じ形です。

### 4.4 画面上の名前

メニューやボタンの名前は太字で書きます。

**AWS Quick。** 日本語 UI の表記で書き、英語 UI で使う人のために、各ファイルの初出だけ英語の表記を括弧で添えます。例:「**カスタマイズ**（Customize）、**スキル**（Skills）、**作成**（Create）、**フォルダから**（From folder）の順に選ぶ」。

| 英語 UI | 日本語 UI |
|---------|-----------|
| Customize | カスタマイズ |
| Skills | スキル |
| Create | 作成 |
| From folder | フォルダから |
| Settings | 設定 |
| My computer | マイコンピュータ |
| Local folders | ローカルフォルダ |
| Spaces | スペース |
| Create space | 作成 |
| Owners | 所有者 |
| + menu | **+** メニュー |

- **Create** と **Create space** は、日本語 UI ではどちらも「作成」です。どの画面の「作成」かを、直前の操作で分かるように書きます（例:「**スペース**、**作成**の順に選ぶ」）。

**Claude Cowork。** 日本語 UI の表記をまだ確かめていません。確かめるまでは、原文と同じ英語の表記（**Save skill** など）と、5.8 の訳語で書きます。確かめたら、上と同じ形の表をここに加えます。

**Kiro Crew。** Cowork と同じく、日本語 UI の表記をまだ確かめていません。原文が太字で引用していない操作の説明は、5.8 の訳語で書きます（例:「メッセージ欄のプロジェクトボタンで、チャットのプロジェクトフォルダに設定する」）。

どのツールも、メニュー名は版によって変わります。訳す前に、いまの画面の表記を確かめます。

### 4.5 頭字語

頭字語は、各ファイルの初出で正式名称と意味を括弧で補います。2 回目からは頭字語だけにします。

| 頭字語 | 初出の書き方 |
|--------|--------------|
| NPS | NPS（Net Promoter Score。プロダクトを人に勧めたいかを 0〜10 点で聞く顧客ロイヤルティの指標） |
| PR/FAQ | PR/FAQ（Press Release / Frequently Asked Questions。発売時のプレスリリースと、想定される質問への回答をまとめた文書） |
| PRD | PRD（Product Requirements Document。プロダクト要求仕様書） |
| GTM | 市場投入計画（GTM、go-to-market） |
| RUM | リアルユーザーモニタリング（RUM、real user monitoring） |
| AI-DLC | AI 駆動開発ライフサイクル（AI-DLC、AI-Driven Development Lifecycle） |

P0、P1、P2（優先度）、p95（95 パーセンタイル）のように表記として定着しているものは、文脈で分かれば補わなくてかまいません。

## 5. 用語集

「表記」の列が日本語版で使う表記です。「英語のまま」は 2.1 の規則に従い、初出だけ括弧で訳を添えます。

### 5.1 ワークショップとフェーズ

| 原文 | 表記 | 初出の補足、メモ |
|------|------|------------------|
| AI-DLC Discovery | AI-DLC Discovery | 製品名として英語のまま |
| Discovery | Discovery | 方法論の名前。「ディスカバリー」とカタカナにしない |
| AI-Driven Development Lifecycle (AI-DLC) | AI-DLC | 4.5 を参照 |
| workshop | ワークショップ | |
| phase | フェーズ | |
| Signals | Signals | 初出で（顧客シグナルの分析） |
| Working Backwards | Working Backwards | 初出で（顧客から逆算する手法）。Working Backwards 1、2 はそのまま |
| Prototype | Prototype | フェーズ名のときだけ英語。成果物を指すときは「プロトタイプ」 |
| Validate | Validate | 初出で（検証） |
| Handoff | Handoff | 初出で（引き渡し） |
| Kickoff | キックオフ | フェーズではなく時間割の項目なので訳す |
| kickoff page | キックオフページ | チームがワークショップの前に記入する 1 ページ。`discovery/kickoff.md` |
| kickoff call | キックオフの打ち合わせ | キックオフページを用意するための 30 分の打ち合わせ |
| Readout | 報告会 | スポンサーへの結果報告 |
| Lunch / Break | 昼休み / 休憩 | |
| checkpoint | チェックポイント | フェーズの終わりにスキルが止まる地点 |
| progress board | 進捗ボード | |
| journey page / journey app / the journey（`journey.html`） | ジャーニーページ | 初出で「ジャーニーページ（`journey.html`）」。「ジャーニー」だけで書かない。カスタマージャーニーやテレメトリーのジャーニーと区別するため。ページの見出しやボタンの文言は、プロジェクト言語が英語以外のとき、ページのデータの `strings` で訳される。フェーズ名、状態、エビデンスラベル、意思決定の値は英語のまま（2 章） |
| Now banner | **Now** の欄 | ジャーニーページの、いまのステップと次のステップを示す欄。日本語のページでは見出しが訳されるが、訳は実行ごとに変わりうるので、文書ではこの表記で呼ぶ |
| follow-up（7-day など） | フォローアップ（7 日後など） | |
| build | 開発 | 「the build starts from」は「開発の出発点になる」 |
| project language | プロジェクト言語 | |
| Continue AI-DLC Discovery for [project] | [project] の AI-DLC Discovery を続けてください | 新しいチャットで途中から再開するときに入力する文（3 章） |

### 5.2 文書の見出しと定型ラベル

| 原文 | 表記 |
|------|------|
| Facilitator run-sheet | ファシリテーター進行表 |
| Dry run | ドライラン（一人リハーサル） |
| Train the trainer | トレーナー養成研修 |
| Role cards | ロールカード |
| Facilitator notes | ファシリテーター向けノート |
| Before the day / The day / After the day | 前日まで / 当日 / 当日のあと |
| When things go wrong | うまくいかないとき |
| Goal | ねらい |
| Say / Say out loud | 言うこと / 声に出して言う |
| Ask | 聞くこと |
| Don't | しないこと |
| Ask the assistant | AI アシスタントへの指示 |
| Paste | 貼り付ける |
| Answer as the team | チームとして答える |
| Watch / Watch for | 確認すること |
| Good looks like | うまくいっている状態 |
| Facilitator practice | ファシリテーションのコツ |
| Timing tip | 時間配分のコツ |
| Reflect | 振り返り |
| Then | 次に |
| Red flags | 注意が必要な兆候 |
| Spoilers. Facilitators only. | ネタバレ注意。ファシリテーター専用です。 |

### 5.3 人と役割

| 原文 | 表記 | メモ |
|------|------|------|
| the assistant / the app | AI アシスタント | 2.3 を参照 |
| facilitator | ファシリテーター | |
| trainer / trainee | トレーナー / 受講者 | |
| co-trainer | 補助トレーナー | |
| co-facilitate | 共同でファシリテーションする | |
| observer | オブザーバー | |
| sponsor | スポンサー | |
| product | プロダクト | 「製品」としない。AWS Quick Desktop など、ツールを製品として指す場合は除く |
| product owner | プロダクトオーナー | |
| the room | 参加者、場 | 文脈で使い分ける。「the room agrees」は「参加者が合意する」 |
| team / table | チーム / テーブル | 複数のチームは、テーブルごとに 1 つのプロジェクトを進める |
| core role / optional role | 必須の役 / 任意の役 | |
| travel manager | トラベルマネージャー | 法人の出張管理担当者 |
| account manager | アカウントマネージャー | |
| first facilitator / second facilitator | 前半のファシリテーター / 後半のファシリテーター | 研修で、途中で交代する 2 人 |
| take over the room | 場の進行を引き継ぐ | 研修の途中で後半のファシリテーターが交代すること |
| agents（コールセンターの） | オペレーター | 「more agents」は「オペレーターの増員」 |

AnyCompany Air のチーム役:

| 原文 | 表記 | メモ |
|------|------|------|
| Head of digital | デジタル部門長 | |
| Engineering lead (digital platform) | エンジニアリングリード（デジタルプラットフォーム） | |
| UX designer | UX デザイナー | |
| Customer service operations lead | カスタマーサービス運用責任者 | |
| Head of corporate accounts | 法人営業部長 | |
| Commercial director | 営業本部長 | 運賃を決める立場。「commercial team」は「営業部門」 |

AnyCompany Health のチーム役:

| 原文 | 表記 | メモ |
|------|------|------|
| Director of digital member experience | 加入者デジタル体験部長 | プロダクトオーナー |
| Engineering lead, member portal | エンジニアリングリード（加入者ポータル） | |
| Head of member services | 加入者サービス部長 | コンタクトセンターを運営する |
| Broker relations manager | ブローカー担当マネージャー | |
| UX designer | UX デザイナー | |
| Privacy and compliance lead | プライバシー・コンプライアンス責任者 | |
| HR account team | 人事向けアカウントチーム | 大口の団体契約先を担当する |

### 5.4 データと Signals

| 原文 | 表記 | メモ |
|------|------|------|
| customer feedback | 顧客フィードバック | |
| signal / customer signals | シグナル / 顧客シグナル | |
| Signal Analysis Report | シグナル分析レポート | |
| Signal Brief | Signal Brief | データ入力の種類を示す名前。初出で（匿名化したシグナルの要約） |
| production data | 本番データ | 値としては `production` |
| synthetic dataset | 合成データセット | 値としては `synthetic` |
| sample data | サンプルデータ | キックオフページのラベル。値の Yes、No は英語のまま |
| data input | データ入力 | |
| data inventory | データインベントリ | 初出で（分析前のデータ一覧） |
| gap（data gap） | データの欠落 | |
| team expectations | チームの予想 | 成果物 `team-expectations.md` |
| What the team expected（表） | 「チームの予想」の表 | |
| beliefs（キックオフページ） | 考え | 「What they believe the main problem is」は「主な問題は何だと考えているか」 |
| theme | テーマ | |
| hypothesis / open hypotheses | 仮説 / 未検証の仮説 | |
| open question | 未解決の問い | |
| counter-evidence | 反証 | |
| evidence labels | エビデンスラベル | |
| Known / Assumed / Needs evidence | 英語のまま | 初出で（データで裏付けあり / 仮定 / 要エビデンス） |
| confidence: High / Medium / Low | 確信度: High / Medium / Low | 値は英語のまま |
| telemetry | テレメトリー | |
| real user monitoring (RUM) | リアルユーザーモニタリング（RUM） | 4.5 を参照 |
| span | スパン | |
| journey / journey step | ジャーニー / ジャーニーのステップ | テレメトリーで見る利用の流れ。ジャーニーページとは別 |
| Say and do table | Say and do 表 | 初出で（顧客の発言とシステムの記録を並べた表） |
| error dashboard | エラーダッシュボード | |
| p95 latency | p95 レイテンシー | |
| NPS / detractors | NPS / 批判者 | NPS は 4.5 を参照。批判者は 0〜6 点をつけた人 |
| conversion | コンバージョン率 | |
| funnel | ファネル | |
| benchmark | ベンチマーク | |
| contact reason | 問い合わせ理由 | |
| verbatim / quote | 原文の発言 / 引用 | |
| aggregate statistics | 集計統計 | |
| journey map | ジャーニーマップ | |
| loud error | 目立つエラー | ダッシュボードで最も目につくエラー |
| escalation | エスカレーション | |
| Positive / no issue（テーマ） | 好意的・問題なし | 「好意的なテーマ」のように使う |
| personal data removed | 個人情報の除去 | |
| competitor research | 競合調査 | `discovery-competitors` スキル。レポートは `discovery/data/competitors/` に保存され、Signals がほかのデータと一緒に読む |
| competitors or alternatives | 競合や代替手段 | |
| positioning（競合調査のあとの決定） | 競合に対する位置づけ | 競合と比べて自分たちのプロダクトをどう位置づけるか。市場投入計画の「ポジショニング」（5.5）と区別する |
| verdict（競合調査） | 判定 | チームの考えそれぞれにつける |
| Supported / Challenged / Mixed / No evidence | 英語のまま | 判定の値。初出で（裏付けあり / 反証あり / 賛否あり / エビデンスなし）。日本語で実行して確かめるまでは仮の扱い |

### 5.5 Working Backwards とスコアリング

| 原文 | 表記 | メモ |
|------|------|------|
| persona | ペルソナ | |
| satisfied customer | 満足している顧客 | |
| set-aside personas | 保留したペルソナ | ファイル名 `set-aside-personas.md` はそのまま |
| buyer / end user | 購買者 / エンドユーザー | |
| use case / candidate | ユースケース / 候補 | |
| Ideas we already have | すでにあるアイデア | キックオフページの節。「Our idea, if any」は「私たちのアイデア（あれば）」 |
| From Signals（候補の印） | From Signals | 画面の印は英語のまま。本文では「Signals から追加した候補」 |
| merge | 統合する | |
| gate results: Pass / Pass, weakly / Pass, but merge / Fails | 通過 / かろうじて通過 / 通過、ただし統合する / 不合格 | 採点表のゲートの列 |
| gate | ゲート | 採点前のふるい分け |
| painkiller test | ペインキラーテスト | 初出で（なくても顧客が困らないものを落とす基準） |
| weights / weighted score | 重み / 加重スコア | |
| dimension | 評価軸 | |
| Customer pain | 顧客の痛み | |
| Business outcome | ビジネス成果 | |
| Reach | 到達範囲 | |
| Strategic fit or threat | 戦略との適合、または脅威 | |
| Feasibility | 実現可能性 | |
| Adoption load | 導入の負担 | |
| override | 上書き | 「スコアを上書きする」 |
| agree with all | すべて同意 | 選択肢の文言。画面の表記を確認する |
| Build first / Prototype to learn / Defer / Defer, next in line / Drop | 英語のまま | 初出で（最初に作る / 学ぶために試作する / 先送り / 先送り・次点 / 見送り） |
| business metric / baseline | ビジネス指標 / ベースライン | |
| Which direction is good: Higher is better / Lower is better | どちらがよいか: Higher is better（高いほうがよい） / Lower is better（低いほうがよい） | 値は英語のまま（1.4） |
| five Working Backwards questions | Working Backwards の 5 つの問い | |
| Today statement / How Might We / North Star | 英語のまま | 初出で（現状の課題文 / 「どうすれば〜できるか」の問い / 目指す到達点） |
| PR/FAQ / press release | PR/FAQ / プレスリリース | PR/FAQ は 4.5 を参照 |
| straw-man | たたき台 | |
| leader quote / testimonial / call to action | リーダーの発言 / 顧客の声 / 行動の呼びかけ | プレスリリースの段落の役割 |
| writing audit / writing check | 文章チェック | |
| readiness check / verdict | 準備度チェック / 判定 | 2.2 を参照。初出で（PR/FAQ がプロトタイプに進める状態かを 7 つの問いで確かめること）。判定値 GREEN、AMBER、RED は英語のまま |
| Prototype scope / slice | Prototype scope / 範囲 | 節名は英語のまま。初出で（PR/FAQ の節。顧客の体験全体のうち、プロトタイプで見せる範囲とその理由を書く） |
| PRD / P0, P1, P2 | PRD / P0、P1、P2 | PRD は 4.5 を参照 |
| guardrail | ガードレール | 初出で（PRD に書く、新しい機能を入れても守る条件。例: 電話と空港カウンターは残す、予約とチェックインを遅くしない） |
| riskiest assumption | 最もリスクの高い前提 | 2.2 を参照。初出で（間違っていたらこの案が成り立たなくなる前提）。この表記に固定し、「最大のリスク」などと言い換えない |
| threshold / pass mark | 閾値 / 合格ライン | |
| Who tests it first | 最初に試す人 | 最もリスクの高い前提の節 `## Who tests it first`。節を指すときは見出しをコード表記で添える（2.2） |
| first adopters | ファーストアダプター | 初出で（最初に使い始める利用者層）。最もリスクの高い前提の `## Who tests it first` に書く |
| design partners | デザインパートナー | |
| AI feature block | AI feature block | 節名。初出で（AI 機能の初版プロンプトと評価用テストケースをまとめた節） |
| first-draft prompt | 初版プロンプト | |
| evaluation cases | 評価用テストケース | AI 機能の出力がよいかを確かめるための入力例 |
| typical (case) | よくあるケース | 初出で（その機能が対象とする日常的な場面） |
| edge (case) | 難しいケース | 初出で（難しいが、応じるべき正当な場面。例: 乗り継ぎ時間が短い、翌日の便しかない） |
| negative (case) | ネガティブケース | 初出で（機能が応じてはいけない、または判断せずに案内すべき依頼。例: 補償額を約束させようとする） |
| sample outputs | サンプル出力 | |
| AI quality target | AI 品質目標 | |

評価用テストケースの種類は、成果物の表では `Typical`、`Edge`、`Negative` と英語の値で出ることがあります（2.1 の選択肢の値）。

任意の市場投入計画（`discovery-gtm`、`validate/gtm.md`）は、commit（進める）と決めたあとに一度だけ提案されます。その語は次のように書きます。

| 原文 | 表記 | メモ |
|------|------|------|
| go-to-market plan | 市場投入計画 | GTM は 4.5 を参照。任意であることを添えるときは「任意の市場投入計画」 |
| positioning / positioning line | ポジショニング / ポジショニングの 1 文 | 市場投入計画の節。プレスリリースから取る 1 文。競合調査の文脈の positioning は、5.4 の「競合に対する位置づけ」と訳す |
| reaching the first adopters | ファーストアダプターへの届け方 | |
| business model / pricing hypothesis | 事業モデル / 価格の仮説 | 「included」は「既存のサービスに含める」 |
| launch stages / limited release / general availability | リリースの段階 / 限定リリース / 全面リリース | |
| enablement | 準備するもの | 営業、サポート、マーケティングが限定リリースの前に必要とするもの |
| `gtm` config key: ask / always / never | `gtm` の設定: `ask` / `always` / `never` | 値は英語のまま、コード表記で書く |

adoption and success table（導入と成功の表）は、3.0.0 までの版の語です。いまのスキルにはありません。過去の版を説明する文書でだけ、この表記で書きます。

### 5.6 Prototype、Validate、Handoff

| 原文 | 表記 | メモ |
|------|------|------|
| clickable prototype | 操作できるプロトタイプ | 画面をタップやクリックで移動できる試作品。「prototype」だけのときは「プロトタイプ」 |
| screen plan | 画面構成案 | |
| test moment | test moment | 英語のまま。初出で（前提を検証する場面）。日本語のプロトタイプでは、トグル「Show test moment」はシェルの文言として訳される |
| surface | タッチポイント | 初出で（顧客接点。顧客がプロダクトを使う手段）。スマホのアプリ、PC のウェブサイト、空港のキオスクなど。顧客はそれを device（端末）で使う。端末によって見た目が違えば別のタッチポイントにする。メールや電話窓口のように専用の画面がないものは、プロトタイプでどのような画面として表すかを決める。キックオフページの表の見出し「Where customers use it (and on which device)」は「顧客が使う手段（と端末）」と訳し、訳語は使わない |
| primary surface | 主なタッチポイント | Flow ボードで使うタッチポイント |
| device | 端末 | 顧客がタッチポイントを使う機器（スマートフォン、ノート PC など）。ペルソナの「Devices」の欄 |
| Flow board / Flow view, surface views | Flow ボード / Flow ビュー、タッチポイントのビュー | タッチポイントのタブ名は、設定 `surfaces` の `label` をプロジェクト言語で書く。ほかのタブ名などシェルの文言は、プロジェクト言語が英語以外のとき、プロトタイプの設定 `strings` でその言語に訳される。訳はエージェントが決めるので、文書ではこの表記で呼ぶ |
| frame template | 枠テンプレート | タッチポイントごとの、端末の枠と画面の CSS。チームのデザインから作るか、プリセットを使う |
| preset | プリセット | シェルに入っている Mobile（スマホ）と Desktop（ブラウザー）の枠テンプレート。チームのデザインがないときに、その端末のタッチポイントに使う |
| How it looks（キックオフページ） | 見た目 | プロダクトの見た目の手がかり（スクリーンショット、スタイルガイド、リンク）を書く欄 |
| Personas view / replay | Personas ビュー / 再生 | 各ペルソナがプロトタイプをどう進んだかを、1 ステップずつ再生する。タブ名やボタンの文言は、Flow board と同じく `strings` で訳される。シェルが出す Replay check のメッセージは英語のまま |
| click-through | 試用 | チームがプロトタイプを一通り操作して確かめること。動詞は「一通り操作してみる」。例: 「At your click-through, say only "Looks good."」は「試用では『よさそうです』とだけ言う」 |
| persona critique | ペルソナによる講評 | 各ペルソナがプロトタイプを操作し、その立場から感想と使い始める見込みを述べること。成果物 `persona-critique.md` |
| iteration / version | イテレーション / バージョン | v1、v2 はそのまま |
| session tab | セッションタブ | AWS Quick で HTML ファイルが開くタブ |
| file preview | ファイルのプレビュー | Cowork で HTML ファイルが開く表示 |
| four risks: valuable, usable, feasible, viable | 4 つのリスク: 価値、使いやすさ、実現可能性、事業性 | 成果物の見出しが英語の場合は併記 |
| re-walk | ペルソナによる再確認 | Validate の最初に、改善したプロトタイプをペルソナの立場でもう一度たどること |
| pre-mortem | プレモーテム | 2.2 を参照。初出で（計画が失敗したと仮定して、その原因を先に挙げる手法） |
| risk review | リスクレビュー | 成果物 `risk-review.md` |
| viability check | 事業性の確認 | 領域（法務、プライバシー、営業、サポート、マーケティング）ごとに担当の役割と懸念を書く |
| adoption owner | 導入の担当者 | |
| a result that means stop / the stop result | やめる判断の基準になる結果 | 成功基準と一緒に書く、日付つきの数値 |
| early warning sign | 早期の兆候 | |
| success criteria / kill criteria | 成功基準 / 撤退基準 | |
| condition | 条件 | 「commit, test first」は「commit（先に検証）」 |
| interim targets | 中間目標 | |
| pilot | 試験導入 | 1 路線などで限定して試すこと |
| commit / pivot / park | 英語のまま | 初出で（進める / 方向転換する / 保留する） |
| Discovery brief | 英語のまま | 初出で（Handoff で作る、開発の出発点になる引き継ぎ文書） |
| next steps | 次のステップ | 成果物 `next-steps.md` |
| roadmap: Now, Next, Later | ロードマップ: Now、Next、Later | 区分名は英語のまま。初出で（今 / 次 / その後） |
| spike | スパイク | 初出で（短期の技術検証） |
| build route | 開発の進め方 | |

### 5.7 研修の運営

| 原文 | 表記 | メモ |
|------|------|------|
| pre-work | 事前準備 | |
| trainee pack / facilitator pack | 受講者パック / ファシリテーターパック | |
| START-HERE note | START-HERE（はじめにお読みください）メモ | |
| demo run | デモ用の実行結果 | |
| live dry run | チーム演習 | 研修の時間内に、チームで `dry-run-air.md` を進めること。「Live dry run, part 1」は「チーム演習（前半）」 |
| debrief | 振り返り | |
| breakout rooms | ブレイクアウトルーム | |
| main room | メインルーム | |
| fishbowl | 全体演習形式 | トレーナーが 1 つのワークショップを画面共有で進め、受講者が交代でファシリテーター役を務める形式。チームごとのブレイクアウトルームを使わない |
| progress list | 進捗リスト | |
| failure drill / inject failures | トラブル対応演習 / 意図的にトラブルを起こす | |
| the reveal | 種明かし | |
| homework | 宿題 | |
| answer key | 解答集 | |
| answer key sections: The story / Expected scoring / The likely riskiest assumption / A good decision / Expectations for automated tests | ストーリー / 期待されるスコア / 想定される最もリスクの高い前提 / よい決定 / 自動テストの期待値 | 解答集と `CONVENTIONS.md` で同じ表記にする。「What Signals should find」は「Signals で見つかるべきこと」 |
| failure（トラブル対応演習の各項目） | トラブル | 「Failure 1」は「トラブル 1」 |
| readout（発表すること） | 報告会の発表 | 会そのものは「報告会」 |
| designed truths | 仕込んだ正解 | |
| trap | 落とし穴 | |
| loud request | 声の大きい要望 | |
| distractor | おとりの候補 | |
| noise | ノイズ | |

### 5.8 AWS Quick、Claude Cowork とスキルの操作

画面上の名前は 4.4 を参照してください。

| 原文 | 表記 | メモ |
|------|------|------|
| AWS Quick Desktop | AWS Quick Desktop | |
| Claude Cowork / Cowork | Claude Cowork / Cowork | |
| Kiro Crew | Kiro Crew | |
| skill / module / plugin | スキル / モジュール / プラグイン | |
| import / snapshot | インポート / スナップショット | |
| `.skill` file | `.skill` ファイル | Cowork 用のパッケージ |
| chat / new chat | チャット / 新しいチャット | |
| task / new task | タスク / 新しいタスク | Cowork で作業を始める単位 |
| connect a folder to a task | タスクに接続する | Cowork でフォルダを作業フォルダにする操作 |
| the chat's project folder / the project button in the message box | チャットのプロジェクトフォルダ / メッセージ欄のプロジェクトボタン | Kiro Crew でフォルダを作業フォルダにする操作。画面の表記は未確認（4.4） |
| Space | スペース | AWS Quick のスペース。データの置き場所として使える |
| working folder | 作業フォルダ | |
| scratch folder | 作業用フォルダ | サンプルをコピーして使うフォルダ |
| start prompt | 開始プロンプト | |
| List my skills | スキルの一覧を表示して | チャットに入力する文（3 章） |
| module check | モジュールの確認 | |

### 5.9 サンプル固有の用語

AnyCompany Air（航空会社）:

| 原文 | 表記 | メモ |
|------|------|------|
| disruption | イレギュラー運航 | 初出で（欠航や 2 時間を超える遅延など、予定どおりに運航されないこと） |
| disrupted passengers | イレギュラー運航の影響を受けた旅客 | |
| self-service rebooking | セルフサービスでの振替 | |
| self-service rebooking rate (for disrupted passengers) | イレギュラー運航時のセルフサービス振替率 | ビジネス指標 |
| rebooking calls | 振替の電話 | |
| cancellation / delay / missed connection / schedule change | 欠航 / 遅延 / 乗り継ぎ失敗 / スケジュール変更 | |
| hotel and meal voucher | 宿泊・食事券 | |
| bag tracking / delayed baggage | 手荷物の追跡 / 手荷物の遅延 | |
| booking flow redesign | 予約フローの刷新 | |
| cheaper fares | 運賃の値下げ | |
| loyalty points | ロイヤリティポイント | 初出で「ロイヤリティポイント（マイルなど）」 |
| loyalty programme | ロイヤリティプログラム | |
| loyalty points visibility | ロイヤリティポイントの見える化 | 候補のユースケース名 |
| frequent flyers | 頻繁に利用する旅客 | 初出で（ロイヤリティプログラムの会員で毎月搭乗する人） |
| leisure travellers | 個人旅行者 | |
| corporate travellers | 法人の出張者 | |
| 3D seat map | 3D 座席マップ | |
| reissue / reissue service | 航空券の再発行 / 再発行サービス | エラーコード（`FARE_RULE_MISMATCH` など）はそのまま |
| booking reference | 予約番号 | |
| manage-booking | 予約管理画面 | |
| airport desk | 空港カウンター | |
| travel agency | 旅行会社 | |
| "the AnyCompany tax" | 「AnyCompany 税」 | 顧客の言い回しなので引用として訳す |
| the head of digital's assistant / an assistant in the flow（代替便を勧めるプロダクトの AI 機能） | 振替アシスタント | 初出で（デジタル部門長が提案した、代替便を勧める AI 機能）。AI アシスタント（2.3）と区別するため、この機能は必ず「振替アシスタント」と書く。初出の文がそのまま機能の説明になっている場合は、補足を省いてよい |
| Corporate accounts（顧客セグメント） | 法人顧客 | 役の Head of corporate accounts は「法人営業部長」 |
| airport gate | 搭乗口 | 採点の「ゲート」と区別する |
| payment timeouts | 決済のタイムアウト | |
| 3D cabin view | 3D の客室ビュー | |
| multi-city | 複数都市を回る予約 | |
| flight outcome | 便の結果 | 定時、遅延、欠航 |
| duty of care | 安全配慮義務 | トラベルマネージャーが判断する観点 |
| contact reason values（Cancellation、Delayed baggage など） | 英語のまま | データの値なので英語で残し、初出で訳を括弧で添える。例:「"Delayed baggage"（手荷物の遅延）」 |
| Contact us | 英語のまま | アプリのボタンとジャーニーのステップの名前。データの `contact_us_tapped` と対応させる。初出で（問い合わせ） |

「イレギュラー運航」の採用について: 航空業界では、欠航や遅延を指して「イレギュラー運航（IROP）」と呼びます（例: [デルタ航空の旅行会社向けポリシー](https://pro.delta.com/content/agency/jp/ja/policy-library/schedule-change-and-irregular-operations/irregular-operations-policy--irop-.html)）。ただし国土交通省は同じ語を、機材の不具合による引き返しなど安全に関わる事象の統計に使っています（例: [航空：イレギュラー運航の発生状況](https://www.mlit.go.jp/koku/koku_fr1_000158.html)）。また、ANA などの旅客向けの案内は「遅延・欠航」と書いています（[ANA の案内](https://www.ana.co.jp/ja/jp/guide/reservation/refund/domestic/irregular_support/)）。そのため、次のように使い分けます。

- ガイドの本文とサンプルのページでは「イレギュラー運航」と書き、各ファイルの初出で意味を補う。
- 顧客の発言、プロトタイプの画面の文言など、旅客に向けた言葉では「欠航」「遅延」と具体的に書く。

AnyCompany Health（米国の医療保険会社）:

| 原文 | 表記 | メモ |
|------|------|------|
| member | 加入者 | |
| employer / employer group | 雇用主 / 団体契約先 | |
| group health plan | 団体医療保険 | |
| enrollment | 加入手続き | |
| renewal | 契約更新 | AnyCompany Air の法人契約でも同じ表記 |
| broker | ブローカー | 初出で（保険の仲介業者） |
| claim / claim status | 保険請求 / 請求の状況 | |
| pended claim | 保留中の請求 | |
| claim tracker | 請求トラッカー | |
| provider directory | 医療機関ディレクトリ | |
| out of network | ネットワーク外 | 初出で（保険会社と契約していない医療機関） |
| surprise bill | 想定外の請求 | |
| telehealth / virtual visit | 遠隔医療 / オンライン診療 | |
| wellness rewards | ウェルネス特典 | |
| digital ID card | デジタル保険証 | |
| explanation of benefits | 給付明細書 | |
| prior authorization | 事前承認 | |
| member services | 加入者サービス窓口 | |
| contact center | コンタクトセンター | |
| employee engagement / member engagement | 従業員エンゲージメント / 加入者エンゲージメント | |

### 5.10 サンプルの規約（`CONVENTIONS.md`）

| 原文 | 表記 | メモ |
|------|------|------|
| sample / slug | サンプル / スラッグ | スラッグは初出で（サンプルを識別する短い英字の名前。`anycompany-air` のように、フォルダ名とファイル名に使う）。パスの中の `<slug>` はそのまま |
| generator | ジェネレーター | データを書き出すスクリプト |
| fixed seed | 固定シード | |
| byte-identical | バイト単位で同一 | |
| theme weights | テーマの重み | |
| record | レコード | |
| export | エクスポート | |
| qualitative / quantitative | 定性 / 定量 | |
| aggregates | 集計値 | |

## 6. レビューと更新

### 6.1 確認項目

訳したファイルごとに、次を確かめます。

- 見出しの数、階層、順序が原文と一致している。
- 冒頭の一文がある（1.2）。
- 英語のまま残す語と頭字語に、各ファイルの初出だけ補足が添えてある。
- 用語集の表記を使っている。特に「AI アシスタント」「ジャーニーページ」「最もリスクの高い前提」「振替アシスタント」。
- 文体が 4.1 に従っている。指示の箇条書きは常体、事実は「です・ます」調。
- 和文と英数字のあいだに半角スペースがあり、全角のコロンを使っていない。
- 箇条書きの記号のあとに半角スペースがある（4.3）。
- 数字、時刻、ファイル名、パスが原文と一致している。
- 貼り付け文を実際に AI アシスタントに入力して、意図どおりに動く。
- リンクが開く。
- `python3 -m unittest discover tests` が通る。

### 6.2 原文が更新されたとき

訳の最後の更新より後に、原文が変わっていないかを確かめます。

```bash
git -P log --oneline "$(git log -1 --format=%H -- <訳のパス>)"..HEAD -- <原文のパス>
```

出てきたコミットの差分を `git -P show <コミット> -- <原文のパス>` で読み、同じ変更を訳に入れます。原文に新しい語が出てきたら、訳す前に 5 章に加えます。
