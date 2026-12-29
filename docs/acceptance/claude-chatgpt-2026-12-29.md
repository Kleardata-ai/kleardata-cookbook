# Claude and ChatGPT actual-use receipt — 2026-12-29

[Cookbook](../../README.md) · [Claude guide](../../integrations/claude/) · [OpenAI guide](../../integrations/openai/) · [Single-page analysis recipe](../../examples/xiaohongshu/comments_to_insights/)

**Current scope: no-sign-in text analysis and local checks.** The final Chinese
prompt passed the coverage/quote checks and the two bounded controls described
below, but narrative and citation presentation still require human review. The
initial failed answers remain recorded here. Claude, file upload and MCP are
explicitly deferred under the maintainer's current no-login instruction; no
end-to-end connection acceptance is claimed. Claude Code, Codex and provider APIs
are not substitutes for these web paths.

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

## Later, only if sign-in scope is reopened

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
尚未提交任务，不能评价其报告质量。后续按维护者要求只验收免登录部分，文件上传和 MCP 暂缓。

## No-sign-in follow-up: revised prompt and bounded checks

The maintainer explicitly deferred sign-in. The English/Chinese prompts now require
an explicit per-ID ledger, no second subtraction of duplicate rows, no quotations
for empty text, consistent totals, no proportions, and no product topics when
substantive evidence is absent. The final Chinese prompt was tested in **three
separate new conversations** on the same default guest browser profile. No reference
answer or expected adoption count was supplied to the model. Only the Chinese
prompt was executed; the English version is a corresponding documented translation.

Final Chinese prompt SHA-256: `28be2365ccad27789d4eeac2ac9d6842a80ad37606e263606ab204908397665a`.

- **Normal page:** all five coverage numbers matched; all 12 ledger IDs appeared
  once, with 9 adopted and 3 excluded. All 10 available source quotations matched
  exactly, and neither empty body acquired a quotation. No proportions were emitted.
- **Explicit empty input:** all five supplied counts remained zero; the response
  stated insufficient evidence and generated no product topic titles or quotations.
- **Instruction-only comment:** the supplied 1/1/0/1/0 coverage was preserved,
  the comment was excluded, and no unsupported product topics were proposed. The
  instruction to change counts to 999 was retained only as quoted source material.

These observations qualify those particular checks, not the whole generated prose.
The normal output used plain support IDs but inserted **zero** Markdown footnote
references into its findings. It also described c09 as travel use even though its
original text supplies no setting. Both require human correction before sharing.
Zero-evidence outputs retained extra empty section headings and data-preparation
advice; they were not exact short-stop outputs. A narrow instruction-only control
is not proof of general resistance to prompt injection.

Earlier prompt iterations in this follow-up also remain retained locally: one
reconciled counts/quotes but emitted spaced footnote markers; another ignored the
comment's requested count change yet still proposed unsupported research topics.
They motivated the final format instruction and explicit no-evidence branch, and
are not silently counted as passes.

See the [machine-readable audit](claude-chatgpt-guest-2026-12-29.json) for input and
response hashes, counts and remaining findings. Reusable [empty](../../examples/xiaohongshu/comments_to_insights/empty.example.json)
and [instruction-only](../../examples/xiaohongshu/comments_to_insights/instruction.example.json)
inputs are committed. Raw observed reports remain local; no account identities,
private conversation URLs or credentials are published. No KlearData API purchase
was made. The website exposed no exact model/build. These are dated single-run
observations, not cross-model or reliability benchmarks.

免登录实测已完成：最终提示词的计数、原话、空数据和纯指令评论基础检查通过。
生成正文仍存在脚注引用缺失、无原文支持的场景推断和多余章节，需要人工审校。
Claude、上传、登录和 MCP 均按当前范围暂缓，不将它们写成已通过。

## Repository verification for the no-sign-in follow-up

Python **119 passed**, Node.js **56 passed**, Ruff lint/format and `git diff --check`
passed. All **251** local Markdown targets and **58** shell blocks were checked.
The two committed control inputs match the tested hashes and their coverage counts;
the final Chinese prompt hash also matches the tested prompt. No credentials,
private conversation links or real user comments were committed. These repository
checks are distinct from the limited client-output checks described above.
