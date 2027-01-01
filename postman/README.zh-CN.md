# KlearData Postman 入门包

[English](README.md) · [Cookbook](../README.zh-CN.md) · [API Key 与 OAuth](../quickstarts/oauth.zh-CN.md)

版本 **1.2.0**：四平台入门包，九个付费请求分别提供英文与中文合成 Examples。
每个请求可选择 English 或中文示例；真实 API 返回不做翻译。
双语 Collection 作为独立副本发布，旧链接保留；
空白环境配置未变，仍为 1.1.0。
[验收及发布状态](../docs/acceptance/postman-social-2026-12-31.md)。
[1.1.1 发布核验](../docs/acceptance/postman-maintenance-2026-12-31.md)。
[双语示例验收](../docs/acceptance/bilingual-examples-2027-01-01.md)。

无需登录即可浏览[公共工作区](https://www.postman.com/tqt-123-s-team/workspace/kleardata-api-cookbook)、
[Collection](https://www.postman.com/tqt-123-s-team/kleardata-api-cookbook/collection/6valuf4/kleardata-social-media-starter-english-chinese)
和[空白环境](https://www.postman.com/tqt-123-s-team/kleardata-api-cookbook/environment/1965505-5d231d5c-936a-4cbb-a7e6-eea2f24801ae)。
可以先查看合成 Examples；真实凭证与响应保留在自己的私密工作区。

将 [Collection v2.1 文件](kleardata.postman_collection.json) 和
[空白环境模板](kleardata.postman_environment.example.json)导入支持 pm.execution.skipRequest
的当前 Postman 客户端。入门包使用 API Key，仅连接 **KlearData 生产** https://api.kleardata.ai，
覆盖小红书、抖音、快手、视频号的搜索与详情，小红书一页一级评论及原任务结果读取。文件不含账户凭证或真实响应；
Response Examples 为合成示例，不代表实时取数结果。

## 导入与配置

1. 下载两个 JSON 或克隆 Cookbook，在 Postman 的 **Import** 中导入，选中对应环境。
2. base_url 保持 https://api.kleardata.ai，将自己的 API Key 填入 api_key 的本地私密值，
   避免分享或同步。secret 类型只在界面中遮蔽显示，不能保证导出后的环境文件可安全公开。
3. 在客户端设置中将请求超时设为 **130000 ms**，关闭自动跟随重定向；Collection 也声明了 followRedirects=false。
4. 初始保持 confirm_paid_request=false，键、绑定和结果 ID 均为空。可以先查看合成 Examples，不发送请求。

OAuth 继续使用[已有 Python / Node.js 授权指南](../quickstarts/oauth.zh-CN.md)。
本版 Postman 入门包说明 API Key 用法，不执行 OAuth 登录、刷新或自动替换已有连接；
两种方式的权限、用量与计费差异仍由该指南维护。

## 每次只确认一笔付费请求

| 请求 | 公开接口 | 输入 | 初始上限 |
| --- | --- | --- | --- |
| Search notes v2 | POST /v2/native/social/xhs/notes/search | query、page | 8 Credits |
| Read note v2 | POST /v2/native/social/xhs/notes/detail | note_id | 8 Credits |
| Read comments v1 | POST /v1/native/social/xhs/notes/comments | note_id | 8 Credits |
| Search Douyin videos v1 | POST /v1/native/social/douyin/videos/search | keyword | 17 Credits |
| Read Douyin video v1 | POST /v1/native/social/douyin/videos/detail | video_id | 8 Credits |
| Search Kuaishou videos v1 | POST /v1/native/social/kuaishou/videos/search | keyword | 24 Credits |
| Read Kuaishou video v2 | POST /v2/native/social/kuaishou/videos/detail | photo_id | 8 Credits |
| Search within a WeChat Channel v1 | POST /v1/native/social/wechat-channels/videos/search | username、keyword | 17 Credits |
| Read WeChat Channels video v1 | POST /v1/native/social/wechat-channels/videos/detail | object_id | 17 Credits |
| Read original result | GET /v1/native/results/{query_id} | 环境中的 result_id | 不新增采购 |

上限沿用 Cookbook 请求样例，不是固定报价或采购授权。每行对应一笔单独确认的逻辑请求；
只选择任务需要的请求，发送前核对当前价格和账户权限。合法空页也可能收费，读取保存结果及
同键重放不构成新采购。

每笔请求在 Body 中把 REPLACE_WITH_... 替换成字面的 JSON 字符串，核对 max_credits。
使用完整请求体，本版不展开正文中嵌套的 Postman 变量。准备好后，将私密环境的
confirm_paid_request 设置为字符串 true，对这一笔请求点击 **Send**。
确认会立即重置为 false，本地输入无效时也会消耗本次确认；Runner 在执行一笔请求后也会停止。
建议逐条 Send，不为付费 Collection 设置定时运行。

先选择平台并阅读对应[配方](../examples/README.zh-CN.md)。小红书搜索确认成功后，人工选择
真实笔记 ID 填入详情与评论正文；抖音使用 video_id，快手 v2 使用文档支持的 photo_id 引用。
ID 保持字符串。Collection 不自动选作品、串行采购、循环或分页，合成 Examples 不能用于真实采购。

视频号搜索仅限**已知的指定视频号内**，需要准确的 v2_<hex>@finder 标识和不超过 100 个 Unicode
字符的关键词。此 Postman 详情模板使用不超过 32 位的数字字符串 object_id，不能用搜索 doc_id 替代。
需要独立确认作品引用；export/share 引用见[Python / Node.js 详情配方](../examples/wechat_channels/video_detail/README.zh-CN.md)，
搜索结果本身可能不足以继续详情调用。

首次确认发送时，只有原请求的键为空才会生成键；发送前保存键与完整正文、路由的绑定：

| 请求 | 原键 | 原输入绑定 |
| --- | --- | --- |
| 搜索 | search_key | search_binding |
| 详情 | detail_key | detail_binding |
| 评论 | comments_key | comments_binding |
| 抖音搜索 | douyin_search_key | douyin_search_binding |
| 抖音详情 | douyin_detail_key | douyin_detail_binding |
| 快手搜索 | kuaishou_search_key | kuaishou_search_binding |
| 快手详情 | kuaishou_detail_key | kuaishou_detail_binding |
| 视频号搜索 | channels_search_key | channels_search_binding |
| 视频号详情 | channels_detail_key | channels_detail_binding |

这些值保留在私密环境中。再次确认并用相同正文、原键发送时，仍读取同一任务。
已有绑定时，改正文、替换或清空原键都会被阻止。确实要提交已授权的新逻辑请求或新页面时，
先处理原任务、保存完整响应及私密环境，再只清空对应能力的 key 和 binding，准备新输入与预算。
不能靠清空它们绕过未知执行结果。

## 读取原结果

确认成功的 200 或处理中 202 会在取得有效原身份时记录原始 result_id，部分失败响应也提供原 job_id。
选择 **Read original result** 后点击 Send，需要 API Key 与结果 ID，无需付费确认，不自动轮询。

手填时使用原 job_id。成功展示 ID 保留从 nsearch_ 开始的完整原生 ID，只省略前面的展示标签。
客户端按原生 ID 格式识别，不依赖标签文字。
客户端固定构造 KlearData 结果 URL，不跟随任意返回地址；GET 的结果身份须与请求 ID 一致才通过测试。

- **200**：校验能力、原身份、data 封装和扣费；付费响应还必须在请求上限内。继续保存完整 JSON，
  元数据通过不代表全部业务字段或覆盖范围都验证成功。
- **202**：识别为原任务待完成，不当作已取得数据；按 poll_after_seconds 与恢复动作等待后再显式 GET。
- **其他状态或非 JSON**：完成断言失败，检查实际 error.code、hint、next_action，不自动重试或更换键。
- **超时**：可能已执行或扣费，保留正文、原键和之前取得的原任务引用，遵循
  [原任务恢复](../examples/README.zh-CN.md#待完成与已保存结果)。未收到有效响应身份时，result_id 可能为空。

单独授权续页时，仅复制已确认成功响应中的非空完整 meta.next_input，不猜测或拼造游标。
每页显式发送，结果未知就停止后续操作。

## 发布与更新

1. 以仓库中的两个 JSON 为维护源，发布时递增 info.version，并在公共工作区 README 标明
   来源 Git 提交与验收日期。
2. 通过 Cookbook CI，检查凭证、键、绑定及真实响应；环境始终分发新的空白模板。
3. 保持公共工作区 URL 稳定，用仓库文件更新 Collection 与环境。如果 Postman 导入为新资源，
   先核验新链接，再更新指南及工作区 README；保留旧入口兼容已有链接，明确标出当前版本。
4. 将公共 Collection Fork 到私密工作区，导入空白环境，检查 10 个请求、18 个合成 Examples、
   20 个空白凭证/状态槽、生产域名及 confirm_paid_request=false。导入和 Fork 无需调用
   KlearData API，验收时不启用付费发送。
5. 未登录重新打开公开链接，将观察结果、剩余范围和来源版本/提交记录到带日期的验收回执。

已有 Fork 可能保留旧版本。替换使用过的私密副本前，先保存完整响应、原键和绑定，确保原任务可恢复。

## 隐私、维护与验证

API Key 只在校验通过后放入请求局部鉴权变量，不写入脚本或响应 Examples。
绑定包含原查询/笔记输入及键，所以使用后的环境文件也可能包含私密材料。不要提交或公开使用后的导出环境，
分发时始终从仓库中的空白模板开始。

GitHub 的 postman/ 是维护源，公共工作区分发从这些文件导入的 Collection 与空白环境。
先修改仓库源文件，再更新并核验公开副本，避免两边独立维护不同版本。

npm test 离线检查默认值、配方契约、原键重放、202/失败语义、鉴权/域名保护及无额外脚本调用。
本地验收还使用官方 Schema、Collection SDK 和 Postman Runtime，模拟响应并禁止外部网络。
详见[验收记录](../docs/acceptance/postman-2026-12-30.md)：初始检查使用模拟 HTTP，
随后本机 Postman 桌面已在 KlearData 生产完成评论 v1、原键回放及原结果 GET 实测。
[API Key 后续回执](../docs/acceptance/postman-2026-12-31.md)记录了桌面搜索/详情、各自原键重放，
以及早期四请求版本的匿名回读。[四平台回执](../docs/acceptance/postman-social-2026-12-31.md)记录
1.1.0 导入、个人私密工作区 Fork、空白环境配置，以及未登录访问 10 个请求和 9 个合成 Examples。
网页端发送请求及在 Postman 内完成 OAuth 授权流程仍未验收。

[搜索说明](https://docs.kleardata.ai/capabilities/native-http%3Asocial.xhs.note.search.v2) · [详情说明](https://docs.kleardata.ai/capabilities/native-http%3Asocial.xhs.note.detail.v2) · [评论说明](https://docs.kleardata.ai/capabilities/native-http%3Asocial.xhs.note.comments) · [常见问题](../docs/troubleshooting.zh-CN.md)
