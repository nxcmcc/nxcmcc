# 你好，我是 lisinan

> **LLM 工程化工具精选索引** —— 聚焦「推理服务 · 微调训练 · RAG 应用 · Agent 框架」四件事，
> 记录每个项目的选型理由、部署踩坑与实际验证场景。

中国移动宁夏公司 · 大模型落地与应用侧

---

## 关于这个账号

这个账号是一个**精选索引（curated index）**，不是个人作品集：

- 仓库**全部为上游项目的 fork**，用于固定版本、跟读主线、验证部署，代码版权归各上游作者所有，遵循各自 LICENSE；
- 真正的内容价值在**每个项目下面的选型理由与踩坑笔记**，而不在 fork 本身；
- 上游项目更新很快，本索引的定位是"**帮你少试错**"，不是"帮你找最新的"。

> 如果你是第一次来：直接看下面的分类表 → 挑一个方向 → 读对应笔记。别把这个列表当"全都要装"。

---

## 一、推理服务 / Serving

模型上线的核心战场。先选一个 serving 基线跑通，再谈优化。

| 项目 | 上游 | 许可证 | 为什么收录 | 实践 |
|---|---|---|---|---|
| [vLLM](https://github.com/nxcmcc/vllm) | [vllm-project](https://github.com/vllm-project/vllm) ⭐98.7k | Apache-2.0 | 高吞吐 serving 事实基线，PagedAttention / 连续批处理；生态兼容性最好 | 📝 待补 |
| [SGLang](https://github.com/nxcmcc/sglang) | [sgl-project](https://github.com/sgl-project/sglang) ⭐39.7k | Apache-2.0 | RadixAttention + 前缀缓存，长上下文与结构化输出场景更省 | 📝 待补 |
| [DeepInfer](https://github.com/nxcmcc/DeepInfer) | [deepseek-ai](https://github.com/deepseek-ai/DeepInfer) ⭐28.0k | Apache-2.0 | DeepSeek 官方大规模推理框架，MoE / 超长序列的第一手参考 | 📝 待补 |
| [MindIE-LLM](https://github.com/nxcmcc/MindIE-LLM) | [Ascend](https://github.com/Ascend/MindIE-LLM) ⭐30 | 昇腾自有许可 | **昇腾 NPU 推理主路径**，国产算力替代必看 | 📝 待补 |
| [gpustack](https://github.com/nxcmcc/gpustack) | [gpustack](https://github.com/gpustack/gpustack) ⭐6.2k | Apache-2.0 | 集群级 GPU 管理 + 一键起 vLLM/SGLang，同时覆盖 CUDA / ROCm / 昇腾 | 📝 待补 |

**选型建议**：单机验证 → vLLM；长文本/多轮前缀复用 → SGLang；信创/昇腾 → MindIE-LLM；多机多卡运维成本高 → 直接上 gpustack。

## 二、微调与算子优化

| 项目 | 上游 | 许可证 | 为什么收录 | 实践 |
|---|---|---|---|---|
| [LlamaFactory](https://github.com/nxcmcc/LlamaFactory) | [hiyouga](https://github.com/hiyouga/LlamaFactory) ⭐76.5k | Apache-2.0 | 100+ LLM/VLM 统一微调入口，LoRA/QLoRA/DPO 开箱可用，性价比最高的起点 | 📝 待补 |
| [tilelang](https://github.com/nxcmcc/tilelang) | [tile-ai](https://github.com/tile-ai/tilelang) ⭐9.1k | 自定义许可 | 用 Python DSL 写 GPU/NPU kernel，算子级性能调优的现代方案 | 📝 待补 |

## 三、RAG 与 LLM 应用平台

面向业务的"能用起来"层。三者定位有重叠但侧重不同。

| 项目 | 上游 | 许可证 | 为什么收录 | 实践 |
|---|---|---|---|---|
| [Dify](https://github.com/nxcmcc/dify) | [langgenius](https://github.com/langgenius/dify) ⭐162.9k | 附加条款（见 LICENSE） | 可视化工作流 + Agent + RAG 一体，业务方自助搭建的首选 | 📝 待补 |
| [RAGFlow](https://github.com/nxcmcc/ragflow) | [infiniflow](https://github.com/infiniflow/ragflow) ⭐95.5k | Apache-2.0 | 深度文档理解（版面/表格/OCR）最强，复杂 PDF 知识库明显优于通用方案 | 📝 待补 |
| [FastGPT](https://github.com/nxcmcc/FastGPT) | [labring](https://github.com/labring/FastGPT) ⭐30.2k | 附加条款（见 LICENSE） | 知识库问答流程最顺，MCP / 工作流编排轻量，适合快速交付 | 📝 待补 |

> 许可提醒：Dify / FastGPT 带额外商用条款（多租户 SaaS、logo 等限制），对外交付前务必读 LICENSE。

## 四、Agent 框架与工具链

| 项目 | 上游 | 许可证 | 为什么收录 | 实践 |
|---|---|---|---|---|
| [deepseek-harness](https://github.com/nxcmcc/deepseek-harness) | [deepseek-ai](https://github.com/deepseek-ai/deepseek-harness) ⭐293.6k | MIT | "一切皆插件"的 Agent 运行时，架构参考价值极高 | 📝 待补 |
| [langchain](https://github.com/nxcmcc/langchain) | [langchain-ai](https://github.com/langchain-ai/langchain) ⭐150.7k | MIT | 模型/工具/检索的统一抽象层，生态最广，适合做集成层 | 📝 待补 |
| [pi](https://github.com/nxcmcc/pi) | [earendil-works](https://github.com/earendil-works/pi) ⭐126.8k | MIT | 统一 LLM API + Agent 循环 + TUI 的编码 Agent 工具箱，可扩展性设计值得学 | 📝 待补 |
| [langgraph](https://github.com/nxcmcc/langgraph) | [langchain-ai](https://github.com/langchain-ai/langgraph) ⭐46.2k | MIT | 有状态的图式编排，多 Agent / 人工介入 / 断点续跑，生产级 Agent 首选 | 📝 待补 |
| [awesome-deepseek-agent](https://github.com/nxcmcc/awesome-deepseek-agent) | [deepseek-ai](https://github.com/deepseek-ai/awesome-deepseek-agent) ⭐6.5k | — | 官方整理的 Agent 生态索引，找周边工具从这里起步 | — |

**学习路径建议**：先 langchain 建立抽象认知 → 再用 langgraph 把流程写成图 → 别一上手就搭多 Agent 系统。

## 五、模型获取与多模态

| 项目 | 上游 | 许可证 | 为什么收录 | 实践 |
|---|---|---|---|---|
| [modelscope](https://github.com/nxcmcc/modelscope) | [modelscope](https://github.com/modelscope/modelscope) ⭐9.3k | Apache-2.0 | 国内网络下模型/数据集获取最稳，`modelscope download` 直连 | 📝 待补 |
| [huggingface_hub](https://github.com/nxcmcc/huggingface_hub) | [huggingface](https://github.com/huggingface/huggingface_hub) ⭐4.1k | Apache-2.0 | 国际模型源的标准客户端，`hf` 命令行 + 镜像加速 | 📝 待补 |
| [ComfyUI](https://github.com/nxcmcc/ComfyUI) | [Comfy-Org](https://github.com/Comfy-Org/ComfyUI) ⭐151.0k | GPL-3.0 | 节点式扩散模型工作流，图像/视频生成的事实标准；**GPL-3.0，商用需评估** | 📝 待补 |

---

## 我的实践笔记

持续补充中。目前按"通用落地路径"组织，后续每个方向补一篇实测记录（硬件、量化方案、吞吐数据、踩坑清单）。

- [ ] `vLLM` 单机部署与 OpenAI 兼容接口压测基线
- [ ] `MindIE-LLM` 昇腾环境部署实录
- [ ] `RAGFlow` 复杂 PDF 解析效果对比
- [ ] `LlamaFactory` LoRA 微调最小可行流程

## 归档（不再维护）

| 项目 | 说明 |
|---|---|
| [cka-pre](https://github.com/nxcmcc/cka-pre) | 2018 年 Kubernetes / CNCF 学习笔记，已归档为历史资料，与当前方向无关 |

---

## 致谢与声明

- 本仓库收录的所有项目版权归各自上游作者与组织所有，请遵循对应 LICENSE（表中已标注，`附加条款` 类请务必自行确认商用边界）。
- 本索引仅代表个人技术选型观点，与所在单位立场无关；未使用中国移动品牌与商标。
- 结构化元数据（上游地址、许可证、star 数）：[`data/repos.json`](data/repos.json)。

<sub>Last updated: 2026-12-12 · 19 indexed projects</sub>
