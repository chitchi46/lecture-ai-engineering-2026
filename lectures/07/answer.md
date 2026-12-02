# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。plan は、problem.md の STEP 3 の手順 5 のコマンド（`terraform show -no-color day7.tfplan | sed ...`）の結果から貼ります。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 3 の plan の最後の行：`Plan: 36 to add, 0 to change, 0 to destroy.`（作成のみ。`allowed_emails` は 1 件）
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：

```text
  # aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "brxEawySDbKyPxuBaYHMWxOTTst568fAsfmeVyulcu0="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "<SHARED_BEDROCK_ROLE_ARN: 値は省略>"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }
```

- STEP 4 の apply の最後の行：`Apply complete! Resources: 36 added, 0 changed, 0 destroyed.`（所要は約 3 分。CloudFront の作成が 2 分 58 秒）
- STEP 4 の `cloudfront_distribution_id`：E1PJTUZWGP1Z0C
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：`HTTP/2 401`
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行。時刻は UTC。画面から「AWSのLambdaを一文で説明して」を送った 1 回分。`Switching to the shared Bedrock role` の行は出ていない）：

```text
2026-12-02T15:06:42 Using model: us.amazon.nova-lite-v1:0
2026-12-02T15:06:43 Bedrock response: {"output": {"message": {"content": [{"text": "AWS Lambdaは、イベント駆動型のサーバーレスコンピューティングサービスで、コードの実行時にのみ課金され、アプリケーションのスケーリングや運用管理の負担を軽減します。"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 9, "outputTokens": 46, "totalTokens": 55, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-02T15:06:43 REPORT RequestId: <REQUEST_ID>	Duration: 774.98 ms	Billed Duration: 775 ms	Memory Size: 128 MB	Max Memory Used: 90 MB
```

- 気づき・疑問（観察のみ）：
  - Bedrock は自分のアカウントで呼べた（STEP 1 の `converse` が成功し、共有 Bedrock への切り替えは出ていない）。
  - `aws_iam_role_policy.chat_lambda_bedrock` は `bedrock:InvokeModel` / `InvokeModelWithResponseStream` を `Resource = "*"` で許可している。モデルを絞る余地があるかは未確認。
  - 最初の 1 回は `Init Duration`（コールドスタート）が加わり、`Duration` が約 2.9 秒。2 回目以降は約 0.4〜0.9 秒だった（下の実装の記録も同じ傾向）。

## 宿題

<!-- 基礎・実装・発展1・発展2の順に進め、できたところまで書いて提出します。 -->

- どこまで進んだか：基礎 / 実装 / 発展1（済）。発展2 は 2-1 まで済み、2-2 は未実施（ちちゃの判断で見送り）。片付けも済
- やったこと：Codespaces の代わりに、AI（Grok Bot）が作業用のマシン上で演習 STEP 1〜5 を実行した（AWS CLI v2・Terraform 1.17.3 を導入し、`lec07` ブランチで作業）。画面へのログイン・新しいパスワードの設定・質問の送信は、別の AI エージェントが同じ画面で行った。続けて、実装として `model_id` を 1 か所だけ変更して再デプロイし、元に戻した。続けて発展1として、Lambda の LLM の接続先を Gemini API（`gemini-3.5-flash-lite`）に変えて動作を確かめ、元に戻した。発展2 の 2-1 まで進めたあと、AWS のリソースと Secrets Manager のシークレットを片付けた（「片付け」欄を参照）。
- 基礎の記録（動作・公開範囲・構成・月額試算。実装・発展1・発展2 は下の欄に書きます）：
  - 動作：画面から「AWSのLambdaを一文で説明して」を送り、回答が返った（ログは「演習」欄）。使ったモデルは `us.amazon.nova-lite-v1:0`、入力 9・出力 46 トークン（合計 55）、`stopReason` は `end_turn`、`Duration` 774.98 ms、メモリは 128 MB 中 90 MB を使用。
  - 公開範囲：画面の URL（CloudFront）はログインなしでも HTTP 200 で取得できる（画面ファイルは公開）。ログインなしで API（POST）を呼ぶと 401（API Gateway の Cognito authorizer が止め、Lambda は呼ばれない）。S3 バケットへの直接アクセスは 403（CloudFront からのみ許可）。Cognito は管理者作成のユーザーのみ（`AllowAdminCreateUserOnly = true`）で、サインアップはできない。ログインできるのは `allowed_emails` の 1 件だけ。
  - 構成（`terraform state list`、44 行）：CDN = `aws_cloudfront_distribution.website`（＋`aws_cloudfront_origin_access_control.website`）／画面ファイルの保存 = `aws_s3_bucket.website` と `aws_s3_object.*`／認証 = `aws_cognito_user_pool.chatbot`・`aws_cognito_user_pool_client.chatbot`・`aws_cognito_user.allowed[0]`／API の入口 = `aws_api_gateway_rest_api.chatbot`・`aws_api_gateway_stage.prod`・`aws_api_gateway_authorizer.cognito` など／処理 = `aws_lambda_function.chat`（＋`aws_iam_role.chat_lambda`）／回答の生成 = Bedrock（Nova Lite。呼び出し権限は `aws_iam_role_policy.chat_lambda_bedrock`）／ログ = `aws_cloudwatch_log_group.chat_lambda`。
  - 月額試算（推論。20,000 回／月 = 100 人 × 1 日 10 回 × 20 日 の仮定）：
    - 単価は Nova Lite の on-demand（us-east-1）で、入力 $0.00006／1K トークン、出力 $0.00024／1K トークン（出典：AWS Price List Bulk API https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonBedrock/current/us-east-1/index.json 、公開 2026-12-01、取得 2026-12-03）。公式の料金ページ https://aws.amazon.com/bedrock/pricing/ は表が動的表示で取得できなかったため、同じ値を Price List で確認した。
    - 実測の 1 回（入力 9・出力 46）：9 × 0.00000006 + 46 × 0.00000024 ≒ $0.0000116／回 → 20,000 回で約 $0.23／月。
    - 会話の履歴が入る場合を仮定した例（推測：入力 300・出力 500 トークン）：約 $0.0001380／回 → 約 $2.76／月。
    - `us.` の推論プロファイル（クロスリージョン）の単価が上の in-region の単価と同じかは、料金ページで確認できていない（推測：同額か割増）。
    - Lambda（128 MB、約 0.4〜3 秒）・API Gateway・CloudFront・S3・CloudWatch Logs・Cognito の料金は、今回は単価を確認していないので試算に入れていない（推測：小規模なら推論より小さい。無料枠の条件も未確認）。確認先：https://aws.amazon.com/lambda/pricing/ 、https://aws.amazon.com/api-gateway/pricing/ 、https://aws.amazon.com/cloudfront/pricing/ 。
- AI ツールを使った箇所と、自分で確かめた範囲：環境の準備・コマンドの実行・plan の確認・apply・ログの取得・この answer.md の下書きは AI（Grok Bot）が行った。画面へのログインと質問の送信は別の AI エージェントが行った。ちちゃ本人が自分で確かめた範囲は、本人の確認後にここへ追記する（現時点では記入しない）。
- 気づき・疑問：発展2 の 2-2 は、ちちゃの判断で見送った（未実施）。片付けは済んだ（「片付け」欄）。発展1 は実施して元に戻した（詳細は「発展1 の記録」欄）。この PR に入れたコードの変更は発展2 の 2-1 のもの（`lambda.tf`・`api_gateway.tf`・`variables.tf`・`outputs.tf`・`lambda_alias.tf`）だけで、発展1 のコード（`index.py` と `lambda.tf` の変更）は、発展2 の差分と両立しないため PR には入れていない。

### 実装 の記録

<!-- 実装まで進んだら書きます。 -->

- 変更したところと理由：`terraform.tfvars` の `model_id` を `us.amazon.nova-lite-v1:0` から `us.amazon.nova-micro-v1:0` に 1 行だけ変更した。基礎のログ（Nova Lite）と同じ質問で比べやすく、変わるのが環境変数 `MODEL_ID` だけで済むため。確かめたこと：Nova Micro も Nova 系なので共有 Bedrock でも使える（problem.md）。単価は Nova Micro が入力 $0.000035／1K、出力 $0.00014／1K（Nova Lite の約 6 割。出典：上記の AWS Price List、取得 2026-12-03）。
- plan の差分（最後の行と、変わるリソース）：`Plan: 0 to add, 1 to change, 0 to destroy.`。変わるのは `aws_lambda_function.chat`（update in-place）の環境変数 `MODEL_ID` だけ：`"us.amazon.nova-lite-v1:0" -> "us.amazon.nova-micro-v1:0"`。出力 `model_id` も同じく変わる。削除・置き換えなし。apply は `Apply complete! Resources: 0 added, 1 changed, 0 destroyed.`
- 変更の前後の結果（同じ質問「AWSのLambdaを一文で説明して」での違い。画面ではなく `aws lambda invoke` で Lambda を直接呼んだ。件数が少ない（前 3 回・後 3 回）ので傾向の確認にとどまる）：
  - 前（Nova Lite）：`Duration` は 774.98 / 879.23 / 615.73 ms（いずれもウォーム）。出力トークンは 46 / 42 / 24。回答はどれも一文で、日本語として自然だった。
  - 後（Nova Micro）：`Duration` は 2678.72 ms（`Init Duration` 364.13 ms のコールドスタート。環境変数の更新で新しい実行環境になった）/ 595.42 / 386.11 ms。出力トークンは 38 / 50 / 30。1 回は「インフラストラク」と語尾が欠けた回答があった（観察。原因は未確認）。
  - ウォームの `Duration` は Nova Micro のほうが短い傾向（0.39〜0.60 秒 対 0.62〜0.88 秒）。回答の質は、回数が少なく主観の要素もあるので比較できていない。
  - 入力は常に 9 トークン、`stopReason` は全回 `end_turn`。
- 戻し方と、戻した結果：`terraform.tfvars` の `model_id` を手で `us.amazon.nova-lite-v1:0` に書き直した（`terraform.tfvars` は Git に入っておらず、`git diff` に変更は出ない）。`terraform plan -out=day7.tfplan` は `Plan: 0 to add, 1 to change, 0 to destroy.`（`MODEL_ID` が `nova-micro` から `nova-lite` に戻るだけ）、apply は `Apply complete! Resources: 0 added, 1 changed, 0 destroyed.`。戻したあとの Lambda 直接呼び出しで、ログの `Using model:` が `us.amazon.nova-lite-v1:0` になった。その後の `terraform plan` は `No changes. Your infrastructure matches the configuration.`

### 発展1 の記録

<!-- 発展1 まで進んだら書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：Gemini API（`https://generativelanguage.googleapis.com/v1beta/models/<モデル>:generateContent`）、モデルは `gemini-3.5-flash-lite`（`terraform.tfvars` の `model_id` と環境変数 `MODEL_ID` で渡した）。
- API の仕様（認証・リクエストとレスポンスの形）：
  - 認証：ヘッダー `x-goog-api-key`。Bedrock では Lambda の実行ロール（IAM）だった。
  - リクエスト：`contents`（各要素は `role` と `parts: [{"text": ...}]`）と `generationConfig`（`maxOutputTokens`・`temperature`・`topP`）。Bedrock の `messages`・`content: [{"text"}]`・`inferenceConfig`（`maxTokens`）に対応する。役割は Bedrock の `assistant` を Gemini に送るときだけ `model` に変えた（`conversationHistory` の役割は `assistant` のまま）。
  - レスポンス：回答は `candidates[0].content.parts[0].text`、トークン数は `usageMetadata`（`promptTokenCount`・`candidatesTokenCount`）、終了理由は `candidates[0].finishReason`（`STOP`）。Bedrock の `output.message.content[0].text`・`usage`・`stopReason` に対応する。
  - 実装：Python の標準ライブラリ `urllib.request` で POST（タイムアウト 25 秒。API Gateway の上限 29 秒より短くした）。追加のパッケージは使っていない。
- API キーの渡し方：Terraform を通さず、AWS CLI で Secrets Manager に保存した（`aws secretsmanager create-secret --name simplechat/gemini-api-key`。値は環境変数から標準入力で渡し、画面・ログ・ファイルには出していない）。Terraform（`lambda.tf`）では次の 3 つだけを加えた：`data "aws_secretsmanager_secret"`（名前から探す。値は state に入らない）、そのシークレットだけを対象にした `secretsmanager:GetSecretValue` の権限（`aws_iam_role_policy.chat_lambda_gemini_secret`）、環境変数 `GEMINI_SECRET_ARN`。`index.py` は `boto3.client("secretsmanager").get_secret_value(...)["SecretString"]` で読み出し、グローバル変数に入れて毎回読まないようにした。plan（`Plan: 1 to add, 1 to change, 0 to destroy.`）の変更は、IAM ポリシー 1 件の追加と `aws_lambda_function.chat` の更新（`source_code_hash`・環境変数 `MODEL_ID`・`GEMINI_SECRET_ARN`）だけで、`apply` は `Apply complete! Resources: 1 added, 1 changed, 0 destroyed.`。Bedrock の権限は外していない（変更差分を小さく保つため）。
- 観測した失敗と、その原因・修正の根拠：
  - 実装を Lambda に載せたあと、自然に起きた失敗はなかった（最初の呼び出しから 200）。
  - 失敗の形を確かめるために、`curl` で意図的に 2 つ試した（API の直接呼び出し。Lambda ではない）：存在しないモデル名 → HTTP 404（`NOT_FOUND`、メッセージに「models/… is not found for API version v1beta」）／不正なキー → HTTP 400（`INVALID_ARGUMENT`、`API_KEY_INVALID`）。問題の表の「接続・認証」の手がかりの 404・401/403 のうち、認証の失敗は 401/403 ではなく 400 で返った。
  - 役割を `assistant` のまま `contents` に入れた `curl` は、エラーにならず HTTP 200 で回答が返った（仕様の表では `model` と書かれているが、受け付けられた。ここは観察のみで、`index.py` は仕様どおり `model` に変えている）。
  - 利用の上限（429）は、この確認の範囲（数回）では出ていない。
- 動作の結果（Lambda のログなど。`aws lambda invoke` で同じ質問「AWSのLambdaを一文で説明して」を 3 回送った。画面からは確かめていない）：
  - すべて StatusCode 200、`FunctionError` なし。`Using model: gemini-3.5-flash-lite`。
  - `Gemini response` の `usageMetadata`：入力 9・出力 23 / 25 / 21 トークン、`finishReason` は `STOP`。
  - `REPORT`：`Duration` 3411.75 ms（`Init Duration` 565.16 ms のコールドスタート）/ 1014.61 ms / 507.44 ms。メモリは 128 MB 中 92 MB。
  - 回答の例：「AWS Lambdaとは、サーバーの管理を一切することなく、プログラムを実行できるサーバーレスのコンピューティングサービスです。」（3 回のうち 1 回は、回答に Markdown の `**` の強調記号が含まれていた）。
  - 会話の履歴を付けた 2 回目の質問（「それをもっと短く」）も 200 で、履歴を踏まえた短い回答が返った。
  - 参考：Nova Lite の同じ質問のウォームの `Duration` は 0.62〜0.88 秒、Gemini は 0.51〜1.01 秒（件数が少なく、比較はできない）。
  - 注意：Gemini API の無料枠では、送った内容が Google のサービスの改善に使われることがある（problem.md の注意）。確認に使った質問は、個人情報を含まないものだけ。
- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：problem.md の手順どおり、`index.py` と `lambda.tf` を `git restore` で戻し、`terraform.tfvars` の `model_id` を `"us.amazon.nova-lite-v1:0"` に書き直した。`terraform plan` は `Plan: 0 to add, 1 to change, 1 to destroy.`（`aws_iam_role_policy.chat_lambda_gemini_secret` の削除と、`aws_lambda_function.chat` の更新だけ）。apply は `Apply complete! Resources: 0 added, 1 changed, 1 destroyed.`。戻したあとの Lambda 直接呼び出しは 200 で、ログの `Using model:` は `us.amazon.nova-lite-v1:0`。その後の `terraform plan` は `No changes.` だった。Secrets Manager のシークレット `simplechat/gemini-api-key` は Terraform の管理外のため、そのときは残してあった（のちの片付けで削除した。「片付け」欄を参照）。発展1 のコード（`index.py` と `lambda.tf` の変更）は、発展2 の `lambda.tf` の変更と両立しないため、この PR には入れていない（元に戻したので、PR の `index.py` は変更なし）。

### 発展2 の記録

<!-- 発展2 まで進んだら書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます。plan は STEP 3 の手順 5 のコマンドの結果から貼ります）。 -->

- 発展2：2-1 は実施済み、2-2 は未実施（ちちゃの判断で見送り。下の各行）
- 2-1 判断の基準（Green を出す前に決めたもの。2026-12-03 00:18 JST、Green を出す前に記入）：
  - Green の変更は `model_id` を `us.amazon.nova-micro-v1:0` にする 1 か所だけ（Blue はバージョン 1 = `us.amazon.nova-lite-v1:0`）。
  - 切り替える条件（すべて満たす）：(1) Green のエラー（`FunctionError`・ログの `Error`）が 0 件、(2) コールドスタートを除いた `Duration` の中央値が Blue の 2 倍を超えない、(3) ログの `stopReason` がすべて `end_turn` で、回答が質問に沿っていて途中で切れていない。
  - 1 つでも外れたら切り戻す。
  - Green の件数が 3 件未満のときは、30 回の呼び出しをもう一度行ってから判断する。
- 2-1 Green の変更：`terraform.tfvars` の `model_id` を `us.amazon.nova-lite-v1:0` から `us.amazon.nova-micro-v1:0` に書き換えた 1 か所だけ（`stable_version = "1"`・`canary_weight = 0.1` の 2 行を加えた）。Blue はバージョン 1（`nova-lite`）、Green はバージョン 2（`nova-micro`）。
- 2-1 コードの変更（エイリアス化。PR に入れる差分）：`lambda.tf` に `publish = true`、`lambda_alias.tf`（新規。エイリアス `live`）、`variables.tf` に `stable_version`・`canary_weight`、`outputs.tf` に `chat_lambda_latest_version`、`api_gateway.tf` の `aws_api_gateway_integration.chat_post` の `uri` を `aws_lambda_alias.live.invoke_arn` に、`aws_lambda_permission.api_gateway` に `qualifier = aws_lambda_alias.live.name`。いずれも problem.md の指定どおり。
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：
  - エイリアス化：`Plan: 3 to add, 3 to change, 2 to destroy.`（作成：`aws_lambda_alias.live`・`aws_lambda_permission.api_gateway`（置き換えの作成側）・`aws_api_gateway_deployment.chatbot`（置き換えの作成側）／更新：`aws_lambda_function.chat`（`publish` が `false -> true`）・`aws_api_gateway_integration.chat_post`（`uri`）・`aws_api_gateway_stage.prod`／削除：置き換え 2 件の古い側）。想定どおりで、S3・CloudFront の削除や置き換えはない。apply は `Apply complete! Resources: 3 added, 3 changed, 2 destroyed.`。最初のバージョンの番号は `1`（`terraform output chat_lambda_latest_version`）。500 については、apply の約 10 秒後に `aws apigateway test-invoke-method`（認証を通さない API Gateway のテスト呼び出し）を 20 秒おきに 3 回行い、すべて 200（0.5〜0.8 秒）で、500 は観測しなかった。ただし、画面からの（Cognito 認証を通した）呼び出しはこの段階では行っていないので、problem.md にある「1〜2 分の 500」が画面側で出たかどうかは確かめていない。
  - カナリア（Green を 10%）：`Plan: 0 to add, 2 to change, 0 to destroy.`（`aws_lambda_function.chat` の `MODEL_ID` と、`aws_lambda_alias.live` の `routing_config` の追加）。apply は `Apply complete! Resources: 0 added, 2 changed, 0 destroyed.`。適用後、最新のバージョンは `2`、エイリアスは `FunctionVersion = 1`・`AdditionalVersionWeights = {"2": 0.1}`。
  - 全体の切り替え（`stable_version = "2"`、`canary_weight = 0`）：`Plan: 0 to add, 1 to change, 0 to destroy.`（`function_version "1" -> "2"` と `routing_config` の削除だけ）。apply は `0 added, 1 changed, 0 destroyed`。
  - 切り戻し（`stable_version = "1"`）：`Plan: 0 to add, 1 to change, 0 to destroy.`（`function_version "2" -> "1"`）。apply は `0 added, 1 changed, 0 destroyed`。
- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：エイリアス `live` を 30 回呼んだ（質問は同じ「AWSのLambdaを一文で説明して」。`aws lambda invoke` で、画面ではない）。`ExecutedVersion` の内訳は、バージョン 1 が 25 回、バージョン 2 が 5 回（`FunctionError` はどちらも 0）。
  - ログの `Using model:`：バージョン 1 は `us.amazon.nova-lite-v1:0`、バージョン 2 は `us.amazon.nova-micro-v1:0`。`stopReason` は全 30 回 `end_turn`。
  - `Duration`（コールドスタートを除く）：バージョン 1 は 25 回で中央値 672 ms（426〜1267 ms）、バージョン 2 は 4 回で中央値 638 ms（501〜652 ms）。バージョン 2 の最初の 1 回は `Init Duration` が加わって 2937 ms（除外）。
  - 出力トークン：バージョン 1 は 24〜52、バージョン 2 は 29〜49。回答はどちらも質問に沿った日本語の説明で、途中で切れたものは見当たらなかった（Green は 5 件で、目で確認した）。
  - 参考（切り替え後の 30 回、バージョン 2 のみ）：エラー 0、`Duration` の中央値 586 ms、`stopReason` は全て `end_turn`。
- 2-1 切り替えたか、切り戻したか、その理由：基準（上）に照らして、まず切り替えた：Green の件数は 5（3 件以上）、エラー 0 件、`Duration` の中央値は Blue の 638/672 ≒ 0.95 倍（2 倍以内）、`stopReason` は全て `end_turn` で回答も質問に沿っていた。切り替え後の 30 回はすべて `ExecutedVersion = 2` だった。そのあと、手順 6 の練習として `stable_version = "1"` に切り戻した（問題があって戻したのではない）。切り戻したあとの 30 回はすべて `ExecutedVersion = 1`（`nova-lite`）で、エラー 0。
- 2-1 切り戻しにかかった時間：Terraform 経由（`stable_version = "1"` に書き換えてから `terraform plan` 7.0 秒 + `terraform apply` 5.2 秒）で約 12.3 秒（plan を読む時間は含まない）。参考：AWS CLI の `update-alias` の直接実行は 0.9 秒。切り戻しには新しいバージョンを作る必要がなかった（バージョン 1 が残っているため）。
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：problem.md の手順 7 のとおり、`aws lambda update-alias --function-name simplechat-chat --name live --function-version 2` で直接エイリアスを変え（実行後 `FunctionVersion = 2`、`live` の呼び出しも `ExecutedVersion = 2`）、`terraform plan` を実行した。plan は `~ function_version = "2" -> "1"`、`Plan: 0 to add, 1 to change, 0 to destroy.`（実物とコードのずれ）。
  - 考察：コード側の設定（`terraform.tfvars` の `stable_version`。tfvars 自体は Git に入っていないが、plan で差分として読める「意図した状態」）を「本来の状態」とみなし、実物をコードに合わせた。理由：手で変えた分は plan/apply のたびに元へ戻されるので、そのまま残すなら先にコードを書き換えておく必要がある。緊急で手動で変えた場合は、あとでコード側に取り込むか、実物をコードに戻すかを、必ずどちらかに決めてそろえる。今回は検証のための操作で緊急の理由はなかったので、コードに合わせた。
  - 結果：コードに合わせて `terraform apply` し（`0 added, 1 changed, 0 destroyed`）、エイリアスは `FunctionVersion = 1`・`RoutingConfig` なしに戻った。その後の `terraform plan` は `No changes.`。
- 2-2 使った AI と、指示（貼り付け）：未実施（ちちゃの判断で見送り）
- 2-2 ① デプロイの報告と、自分の判断：未実施（ちちゃの判断で見送り）
- 2-2 ② カナリアの状況の報告と、自分の判断：未実施（ちちゃの判断で見送り）
- 2-2 ③ 切り替えの報告と、自分の判断：未実施（ちちゃの判断で見送り）
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：未実施（ちちゃの判断で見送り）

## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 片付けの状況：済（2026-12-03 00:41〜00:46 JST。ちちゃが片付けを承認したあとに実施）
- `terraform destroy` の最後の行：`terraform plan -destroy -out=destroy.tfplan` で `Plan: 0 to add, 0 to change, 37 to destroy.`（37 = 演習の 36 + 発展2 のエイリアス `aws_lambda_alias.live`）を保存して読み、対象が simplechat のリソース（API Gateway・CloudFront・Cognito・Lambda・IAM ロール・S3 の画面用バケットとファイル・CloudWatch Logs のロググループ）だけで、ほかのものを含まないことを確かめた。保存した plan だけを `terraform apply destroy.tfplan` で適用（`-auto-approve`・`terraform state` のコマンド・`force-unlock` は使っていない）。最後の行：`Apply complete! Resources: 0 added, 0 changed, 37 destroyed.`（所要は約 3 分）。
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：`state に管理中のリソースはありません。`、`Versions: 39 件を削除しました。`、`DeleteMarkers: 26 件を削除しました。`、`バケット simplechat-tfstate-<ACCOUNT_ID>-us-east-1 を削除しました。`
- 発展1 のシークレット：`aws secretsmanager delete-secret --secret-id simplechat/gemini-api-key --force-delete-without-recovery` を実行した。実行直後は `list-secrets --include-planned-deletion` に名前が残って見えたが、約 15 秒後には空になり、`describe-secret` は `ResourceNotFoundException` を返した。
- 残っていないことの確認（AWS CLI の一覧、us-east-1。2026-12-03 00:47 JST）：`lambda list-functions`・`apigateway get-rest-apis`・`cognito-idp list-user-pools`・`s3api list-buckets`・`logs describe-log-groups`・`secretsmanager list-secrets`（削除予定を含む）はいずれも空。`cloudfront list-distributions` と `cloudfront list-origin-access-controls` は項目なし。`iam list-roles` で名前に simplechat を含むロールもなし。ロググループ `/aws/lambda/simplechat-chat` も `terraform destroy` で消えていた。
- 片付けのあと：`terraform.tfvars` などのローカルの設定ファイルはボックスに残っているが、AWS 上のリソースはない。AWS を使う操作はこれで終わりにした。
