# 快毕业了，能凭旧版攻略确认马来西亚 Graduate Pass 资格吗？

> 毕业前 · 跨地区资格核查 · 复核于 2026-12-29 · [对应问答](for-agents.html#answer)

当前资格待核实。旧版对中国公民记载的期限是 2026 年底，复核时 EMGS 页面所列期限为 2024 年底。两条记录冲突，不能据此判断今天能否申请。请分别确认适用政策、个人准证有效期和雇主要求。

旧记录日期为 2026-11-13。2026-12-29 复读所引 EMGS 页面，仅确认存在日期冲突。历史 PDF 和源码包保留当时版本。

## 只读任务

从[固定样例](task.json)读取输入，按下面的定义复核输出。无需登录、调用接口、上传或提交。所有相对路径以本文件所在目录为起点。

只比较两个来源的日期和信息完整性。这个任务不会判断个人资格，即使两个日期相同也要复核最新规定。无需填写护照、准证号或其他个人信息。

### 输入

    {"stage": "graduating", "archive_end": "2026-12-31", "cited_page_end": "2024-12-31"}

### 预期输出

    {"status": "needs_verification", "reason": "conflicting_dates", "eligible": null}

### 无法计算或缺少资料时

    {"stage": "graduating", "archive_end": "2026-12-31", "cited_page_end": null}

预期错误为 missing_source。缺少原文日期时暂停判断，向学校国际办公室、EMGS 或移民主管机关核实适用范围。 若资料链接失效，标明缺失的来源并停止引用该结论。

## 依据与下一步

- [毕业前的准备顺序](stage-graduating.html)
- [马来西亚地区页与历史说明](region-my.html)
- [来源台账 S-MY-01](sources.html#S-MY-01)
- [EMGS · Graduate Pass（外部原文）](https://visa.educationmalaysia.gov.my/graduate-pass/)
- [工作资格核查清单](guide-03-eligibility.html)

打开来源台账核对 S-MY-01，向学校和主管机关确认最新安排，再逐岗核实入职条件。

[回到指南](index.html) · [AI 阅读导引](llms.txt)
