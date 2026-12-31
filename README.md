# 你好，我是 nxcmcc

> **LLM 工程化工具精选索引** —— 聚焦「推理服务 · 微调训练 · RAG 应用 · Agent 框架」四件事，
> 记录每个项目「为什么选它」与「它解决什么问题」。

中国移动宁夏公司 · 大模型落地与应用侧

> 🌐 **网页版**：[nxcmcc.github.io](https://nxcmcc.github.io) —— 分类筛选 + 关键词搜索 + 深浅色，数据与本仓库每日同步。

> ⚠️ **免责声明（先读这段）**
> 本账号由个人（`lisinan`）独立维护，是**个人技术收藏与整理**，不是公司账号、不是公司项目、也不代表任何单位的官方立场。
> 此处提及「中国移动宁夏公司」**仅用于说明维护者的职业背景**，不构成该公司对本账号内容的认可、背书或授权；账号内容与该公司无关，不含任何公司内部资料、商业信息或未公开数据。
> 详见文末 [免责声明与使用条款](#免责声明与使用条款)。

---

## 关于这个账号

这个账号是一个**精选索引（curated index）**，不是个人作品集：

- 仓库**全部为上游项目的 fork**，用于固定版本、跟读主线、验证部署，代码版权归各上游作者所有，遵循各自 LICENSE；
- 真正的内容价值在**每个项目下面的选型理由与踩坑笔记**，而不在 fork 本身；
- 上游项目更新很快，本索引的定位是"**帮你少试错**"，不是"帮你找最新的"。

**关于能力标签**：表格最后一列只标**能区分选型的特征**，全部由公开文档推断，非实测结论：

| 标签 | 判定标准 | 命中 |
|---|---|---|
| **整站** | 装完即有管理界面与端到端链路，可直接对外服务，不需要自己拼装 | 5 |
| **OpenAI 兼容** | 文档明确的 `/v1/chat/completions` 等 OpenAI 格式接口，接现有系统不用改代码 | 8 |
| **内置量化** | 项目自带量化/压缩能力（AWQ / GPTQ / FP8 / QLoRA），而非仅能加载别人的量化权重 | 4 |
| **K8s 原生** | 以 Operator / CRD 形式交付，而非仅提供 Helm chart 或 Docker 镜像 | 4 |

**为什么只有这四个**：`私域部署`、`提供 API`、`支持自定义` 这类标注在开源集合里几乎全部成立，
标了等于没标。上表每个维度都在 4–8 个之间，**能真正用来排除选项**。没有标签不代表能力差，
只代表它不是这个项目的差异点 —— 比如 9 个项目一行标签都没有，那是因为它们是库、文档或单一组件。

> 如果你是第一次来：直接看下面的分类表 → 挑一个方向投。别把这个列表当"全都要装"。

---

## 一、推理服务 / Serving

模型上线的核心战场。先选一个 serving 基线跑通，再谈优化。

<!-- sync:推理服务 -->
| 项目 | 上游 | 许可证 | 为什么收录 | 能力 |
|---|---|---|---|---|
| [vllm](https://github.com/nxcmcc/vllm) | [vllm-project/vllm](https://github.com/vllm-project/vllm) ⭐100.0k | Apache-2.0 | 高吞吐 serving 事实基线，PagedAttention / 连续批处理；生态兼容性最好 | OpenAI 兼容 · 内置量化 |
| [sglang](https://github.com/nxcmcc/sglang) | [sgl-project/sglang](https://github.com/sgl-project/sglang) ⭐40.3k | Apache-2.0 | RadixAttention + 前缀缓存，长上下文与结构化输出场景更省 | OpenAI 兼容 · 内置量化 |
| [DeepInfer](https://github.com/nxcmcc/DeepInfer) | [deepseek-ai/DeepInfer](https://github.com/deepseek-ai/DeepInfer) ⭐28.3k | Apache-2.0 | DeepSeek 官方大规模推理框架，MoE / 超长序列的第一手参考 | OpenAI 兼容 |
| [MindIE-LLM](https://github.com/nxcmcc/MindIE-LLM) | [Ascend/MindIE-LLM](https://github.com/Ascend/MindIE-LLM) ⭐32 | 自定义/附加条款 | **昇腾 NPU 推理主路径**，国产算力替代必看 | OpenAI 兼容 · 内置量化 |
| [gpustack](https://github.com/nxcmcc/gpustack) | [gpustack/gpustack](https://github.com/gpustack/gpustack) ⭐6.3k | Apache-2.0 | 集群级 GPU 管理 + 一键起 vLLM/SGLang，同时覆盖 CUDA / ROCm / 昇腾 | 整站 · OpenAI 兼容 |
<!-- sync:end -->

**选型建议**：单机验证 → vLLM；长文本/多轮前缀复用 → SGLang；信创/昇腾 → MindIE-LLM；多机多卡运维成本高 → 直接上 gpustack。

## 二、微调与算子优化

<!-- sync:微调与算子 -->
| 项目 | 上游 | 许可证 | 为什么收录 | 能力 |
|---|---|---|---|---|
| [LlamaFactory](https://github.com/nxcmcc/LlamaFactory) | [hiyouga/LlamaFactory](https://github.com/hiyouga/LlamaFactory) ⭐76.8k | Apache-2.0 | 100+ LLM/VLM 统一微调入口，LoRA/QLoRA/DPO 开箱可用，性价比最高的起点 | 内置量化 |
| [tilelang](https://github.com/nxcmcc/tilelang) | [tile-ai/tilelang](https://github.com/tile-ai/tilelang) ⭐9.2k | 自定义/附加条款 | 用 Python DSL 写 GPU/NPU kernel，算子级性能调优的现代方案 | — |
<!-- sync:end -->

## 三、RAG 与 LLM 应用平台

面向业务的"能用起来"层。三者定位有重叠但侧重不同。

<!-- sync:RAG与应用平台 -->
| 项目 | 上游 | 许可证 | 为什么收录 | 能力 |
|---|---|---|---|---|
| [dify](https://github.com/nxcmcc/dify) | [langgenius/dify](https://github.com/langgenius/dify) ⭐164.0k | Apache-2.0 | 可视化工作流 + Agent + RAG 一体，业务方自助搭建的首选 | 整站 |
| [ragflow](https://github.com/nxcmcc/ragflow) | [infiniflow/ragflow](https://github.com/infiniflow/ragflow) ⭐97.4k | Apache-2.0 | 深度文档理解（版面/表格/OCR）最强，复杂 PDF 知识库明显优于通用方案 | 整站 · OpenAI 兼容 |
| [FastGPT](https://github.com/nxcmcc/FastGPT) | [labring/FastGPT](https://github.com/labring/FastGPT) ⭐30.3k | 自定义/附加条款 | 知识库问答流程最顺，MCP / 工作流编排轻量，适合快速交付 | 整站 · OpenAI 兼容 |
<!-- sync:end -->

> 许可提醒：Dify / FastGPT 带额外商用条款（多租户 SaaS、logo 等限制），对外交付前务必读 LICENSE。

## 四、Agent 框架与工具链

<!-- sync:Agent框架 -->
| 项目 | 上游 | 许可证 | 为什么收录 | 能力 |
|---|---|---|---|---|
| [deepseek-harness](https://github.com/nxcmcc/deepseek-harness) | [deepseek-ai/deepseek-harness](https://github.com/deepseek-ai/deepseek-harness) ⭐303.2k | MIT | 「一切皆插件」的 Agent 运行时，架构参考价值极高 | — |
| [langchain](https://github.com/nxcmcc/langchain) | [langchain-ai/langchain](https://github.com/langchain-ai/langchain) ⭐151.4k | MIT | 模型/工具/检索的统一抽象层，生态最广，适合做集成层 | — |
| [pi](https://github.com/nxcmcc/pi) | [earendil-works/pi](https://github.com/earendil-works/pi) ⭐130.8k | MIT | 统一 LLM API + Agent 循环 + TUI 的编码 Agent 工具箱，可扩展性设计值得学 | — |
| [langgraph](https://github.com/nxcmcc/langgraph) | [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) ⭐47.1k | MIT | 有状态的图式编排，多 Agent / 人工介入 / 断点续跑，生产级 Agent 首选 | — |
| [awesome-deepseek-agent](https://github.com/nxcmcc/awesome-deepseek-agent) | [deepseek-ai/awesome-deepseek-agent](https://github.com/deepseek-ai/awesome-deepseek-agent) ⭐6.6k | 自定义/附加条款 | 官方整理的 Agent 生态索引，找周边工具从这里起步 | — |
<!-- sync:end -->

**学习路径建议**：先 langchain 建立抽象认知 → 再用 langgraph 把流程写成图 → 别一上手就搭多 Agent 系统。

## 五、模型获取与多模态

<!-- sync:模型与工具链 -->
| 项目 | 上游 | 许可证 | 为什么收录 | 能力 |
|---|---|---|---|---|
| [modelscope](https://github.com/nxcmcc/modelscope) | [modelscope/modelscope](https://github.com/modelscope/modelscope) ⭐9.3k | Apache-2.0 | 国内网络下模型/数据集获取最稳，`modelscope download` 直连 | — |
| [huggingface_hub](https://github.com/nxcmcc/huggingface_hub) | [huggingface/huggingface_hub](https://github.com/huggingface/huggingface_hub) ⭐4.2k | Apache-2.0 | 国际模型源的标准客户端，`hf` 命令行 + 镜像加速 | — |
| [ComfyUI](https://github.com/nxcmcc/ComfyUI) | [Comfy-Org/ComfyUI](https://github.com/Comfy-Org/ComfyUI) ⭐154.1k | GPL-3.0 | 节点式扩散模型工作流，图像/视频生成的事实标准；**GPL-3.0，商用需评估** | 整站 |
<!-- sync:end -->

## 六、推理集群（负载分担 / 排队 / 认证）

把单点工具拼成集群，要先分清三层，否则会在网关层耗光时间：

**L1 接入**（谁在用、能用多少）→ **L2 路由**（打到哪个副本）→ **L3 队列**（资源不够时谁先跑）。

最容易踩的坑：以为装了 L1 就解决了负载分担。LiteLLM 的均衡是权重/轮询级别的，**完全不理解 KV cache** —— 同一个长 prompt 打到没有缓存的副本，TTFT 差 3~10 倍。L2 才是“高效”二字的真正来源。

<!-- sync:推理集群 -->
| 项目 | 上游 | 许可证 | 为什么收录 | 能力 |
|---|---|---|---|---|
| [litellm](https://github.com/nxcmcc/litellm) | [BerriAI/litellm](https://github.com/BerriAI/litellm) ⭐66.5k | 自定义/附加条款 | **L1 接入层**：虚拟 key + 预算 + 限流 + 多上游 fallback，一周内能对外发 key；注意它的负载均衡是权重/轮询级，**不理解 KV cache** | OpenAI 兼容 |
| [gateway-api-inference-extension](https://github.com/nxcmcc/gateway-api-inference-extension) | [kubernetes-sigs/gateway-api-inference-extension](https://github.com/kubernetes-sigs/gateway-api-inference-extension) ⭐822 | Apache-2.0 | **L2 事实标准**：Gateway API 的推理扩展（EPP），按 KV cache 亲和与队列深度挑选副本；star 少但它是 spec | K8s 原生 |
| [aibrix](https://github.com/nxcmcc/aibrix) | [vllm-project/aibrix](https://github.com/vllm-project/aibrix) ⭐5.3k | Apache-2.0 | **L2 实现**：云原生 LLM 基础设施，KV-aware 路由 + 分布式 KV cache + GPU 池化；Go 实现，比 llm-d 轻 | K8s 原生 |
| [Mooncake](https://github.com/nxcmcc/Mooncake) | [kvcache-ai/Mooncake](https://github.com/kvcache-ai/Mooncake) ⭐7.4k | Apache-2.0 | **L2 存储地基**：KVCache 池化与传输引擎，PD 分离的前置条件；国产 Kimi 系，信创友好 | — |
| [kueue](https://github.com/nxcmcc/kueue) | [kubernetes-sigs/kueue](https://github.com/kubernetes-sigs/kueue) ⭐3.3k | Apache-2.0 | **L3 准入层**：作业配额与 cohort 公平分享，解决多团队抢 GPU（而不是单请求排队） | K8s 原生 |
| [volcano](https://github.com/nxcmcc/volcano) | [volcano-sh/volcano](https://github.com/volcano-sh/volcano) ⭐6.2k | Apache-2.0 | **L3 调度层**：gang scheduling + 批队列，训练推理混部必看；华为系，国产化友好 | K8s 原生 |
<!-- sync:end -->

**分层建议**：L1 选一个就够（`litellm` 最快落地，Kuadrant/Higress 更“企业”）；L2 以 `gateway-api-inference-extension` 为锚，实现侧 `aibrix` / `llm-d` / `production-stack` **三选一**；L3 的 Kueue 与 Volcano **必须划清边界**（Kueue 管作业配额准入与 cohort 公平分享，Volcano 管 Pod 级 gang 调度与批队列），否则队列语义会打架。

**验证指标**：只有 TTFT(P50/P99)、KV cache 命中率、队列等待时间、副本间 GPU 利用率方差能证明“高效”。若加了 EPP 但 TTFT 不降，说明路由层白折腾。

---

## 关于实践笔记

本索引目前**只公开选型理由，不公开实践笔记**。

原因是这些笔记基于真实业务场景与运行数据编写（硬件配置、压力测试结果、内部拓扑等），
公开存在泄密风险。因此表格中不设「实践」列，仓库也不存放相应内容。

如果你需要交流具体落地经验，欢迎通过 Issue 或邮件联系，内部可另行沟通。

## 归档（不再维护）

<!-- sync:归档 -->
| 项目 | 说明 |
|---|---|
| [cka-pre](https://github.com/nxcmcc/cka-pre) | 2018 年 Kubernetes / CNCF 学习笔记，已归档为历史资料，与当前方向无关 |
<!-- sync:end -->

---

## 致谢与声明

### 免责声明与使用条款

**1. 账号身份**
本账号（GitHub `nxcmcc`）与本站内容由个人以 `lisinan` 名义独立创建与维护，属个人技术兴趣项目，**非任何机构、企业或组织的官方账号**。

**2. 与所在单位的关系**
文中提及的「中国移动宁夏公司」**仅用于客观说明维护者的职业背景**，不代表、不暗示、也不构成该公司：

- 对本账号任何内容的审核、认可、背书或推荐；
- 与本账号存在任何合作、授权或雇佣之外的关联；
- 对账号内容准确性、合法性或可用性承担任何责任。

本账号全部观点为个人技术判断，与所在单位立场无关。

**3. 品牌与商标**
本账号**未使用**「中国移动」「China Mobile」「CMCC」等名称、Logo、商标或视觉标识作为账号名称、头像、标识或宣传素材；正文中出现的单位名称仅为背景陈述，不构成商标性使用。相关名称与商标权利归其权利人所有。

**4. 内容边界**
本账号**不包含**任何公司内部资料、客户数据、未公开的经营或网络信息、涉密内容。所有条目均基于公开可获取的开源仓库与公开文档整理。

具体地：**本索引不公开任何实践记录** —— 不包含硬件配置、压力测试数据、生产环境拓扑、性能对照结果等实测内容。这些笔记基于真实业务场景编写，仅限内部使用。

**5. 第三方项目与许可证**
- 收录项目均为**上游项目的 fork**，版权归各上游作者与组织所有，使用请遵循对应 LICENSE（表中已标注，`自定义/附加条款` 类请务必自行确认商用边界与署名要求）；
- 本索引不复制上游代码、不主张对上游项目的任何著作权；
- 若权利人认为本索引的引用方式不当，提出后将于 3 个工作日内更正或删除。

**6. 无担保与责任限制**
本索引中的选型理由、部署建议、性能判断均为**个人经验与主观观点**，可能过时或有误，**不构成任何形式的技术承诺、选型保证或商业建议**。请自行验证后用于生产环境；因参考本索引产生的任何直接或间接损失，维护者不承担责任。

**7. 数据准确性**
表格中的 star 数、许可证、归档状态、相对上游的提交数由 [`scripts/sync.py`](scripts/sync.py) 每日通过 GitHub Actions 从 GitHub 公共 API 自动抓取，可能存在延迟或抓取失败；人工维护的选型理由存放在 [`data/repos.json`](data/repos.json)。

**8. 授权与转载**
本索引的原创文字（选型理由、笔记）采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权，转载或引用请注明出处并链回本仓库；第三方项目内容以各自 LICENSE 为准。

<!-- sync:footer -->
<sub>Last updated: 2026-12-31 · 24 indexed projects</sub>
<!-- sync:end -->
