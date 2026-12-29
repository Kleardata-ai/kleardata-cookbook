# Claude and ChatGPT actual-use receipt — 2026-12-29

[Cookbook](../../README.md) · [Claude guide](../../integrations/claude/) · [OpenAI guide](../../integrations/openai/) · [Single-page analysis recipe](../../examples/xiaohongshu/comments_to_insights/)

**Not accepted end to end.** ChatGPT's signed-out website produced two observed
answers, both with report-quality defects. Claude reached sign-in but could not
be exercised without a signed-in session. File upload and KlearData MCP tool
mounting were not verified in either client. This does not qualify Claude Code,
Codex, a provider API, or any other product as a substitute for those web paths.

## Input and operation

The recipe from Cookbook main `ee781b9440475d178becbd663f54e3bee096fe90` was
used without changing its data or baseline Chinese prompt. Its synthetic saved
JSON was exported through the existing CSV exporter and preparation script.
The prepared JSON has 13 source rows, 12 distinct comment IDs, one removed
duplicate, 10 nonempty bodies and two empty bodies. Nine comments contain
substantive experience or concern text; one only asks for a link.

The exact recipe prompt and prepared JSON were pasted as text into a new ChatGPT
web conversation. The authored reference report was not supplied. A single
corrective follow-up was then sent in that same conversation. No file was uploaded.
The website displayed no exact model name or build; account was signed out.
These observations cannot be generalized to a named model or signed-in plan.

Input file SHA-256: `29028d5c6370dec1096eee7f32136aa3c2f427c5db13123acc036d81247d2929`.

## ChatGPT first answer: failed

- All five supplied coverage numbers were displayed correctly.
- Its adopted-ID ledger listed c01–c04 and c06–c09, omitting c05; it reported
  **8** substantive IDs rather than **9**, then used 8 as the theme denominator.
- It incorrectly attributed the resulting 11-versus-12 ledger mismatch to absent
  duplicate mapping, although all 12 unique IDs were supplied.
- Ten nonempty source quotes matched verbatim. Two additional footnotes invented
  `正文为空，未知。` for the empty strings c11 and c12, while describing them as
  original quotations. Empty-body explanations are not source quotes.
- It retained the synthetic/single-page limitations and separated some purchase
  concerns correctly, but those strengths do not override the failed counts/quotes.

First answer visible-text SHA-256: `2a57da87e3866076de40c335ca7c913bbf25dfbba2ebe92cac632f23c2485e43`.

## Corrective follow-up: still failed

The follow-up requested an explicit ID ledger, no second subtraction of removed
rows, exact quotes, no invented empty-body footnotes, and consistent corrections
across the introduction, tables and conclusion. It did not provide the reference
answer or the expected analysis count.

The new ledger accounted for all 12 IDs and correctly reconciled 9 adopted +
1 link request + 2 empty bodies. All 10 nonempty quotation footnotes matched the
input; empty-body explanations were separated from quotations. No theme proportions
were emitted. However, the introduction still said:

> 确认实际有 9 条非空正文，其中 8 条具有实质分析价值，1 条属于低信息记录。空正文有 2 条。

That contradicts its later corrected 10-nonempty/9-substantive tables and conclusion.
The whole answer therefore remains unaccepted. This was assisted correction in
the same conversation, not a clean first-pass success or proof of reliability.

Corrected answer visible-text SHA-256: `78185aeb3791ddbe507bcf65cefa22dfc7ca2157893b83cb5ee1384f8c3d2dfe`.

## Claude and sign-in boundary

Opening the Claude website first showed `Performing security verification` and
subsequently reached `Sign in or create an account | Claude.ai`, with Google,
Apple and email sign-in choices. No prompt or attachment was submitted, so no
Claude analysis-quality outcome is claimed. A signed-in session is required to
continue the same test.

ChatGPT's page also showed Log in / Sign up and described file upload as a
signed-in feature. Only its accessible text-paste path was exercised. Account
entitlements, upload behavior and custom MCP setup remain pending. Neither
client has a verified `connection_status` or a paid KlearData result in this run.

## Repeat after sign-in

1. Prepare the same synthetic JSON using the linked recipe; use a new conversation.
2. Record actual product, account/plan accessibility and any displayed model/build.
   Keep account identities, private conversation URLs and credentials out of commits.
3. Test file upload separately from text paste. Apply the same baseline prompt,
   preserve the original answer, and inspect all IDs, quotations and coverage.
4. Check the introduction, tables and conclusion against the same ID ledger.
   A corrective reply does not erase an earlier failure or automatically pass.
5. Separately verify an existing KlearData connection using the MCP quickstart.
   Reuse working authorization. Do not buy data merely to qualify a text report.

## Evidence limits / 中文结论

This run used only committed synthetic input and visible web UI. The original
visible response texts and audit were retained locally; hashes above allow later
checking. Web text capture is not a provider API response, internal model identity,
usage receipt or claim about all releases. No new KlearData data request was made.

ChatGPT 实际生成了报告，但首轮漏算 c05、分母错误，并为缺正文记录补写“原话”。
追加核对后表格及引语修复，开头却仍与后文矛盾，故整体未通过。Claude 已到登录页，
尚未提交任务，不能评价其报告质量。需在当前浏览器登录后继续，文件上传和 MCP 均待验收。
