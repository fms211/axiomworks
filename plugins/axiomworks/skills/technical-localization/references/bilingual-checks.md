# 中英文术语与语义核对

## 用上下文决定译法

| 源文 | 合适的译文 | 要核对的事实 |
| --- | --- | --- |
| 请求已受理 | The request was accepted. | 是否仅代表服务接收 |
| 作业已完成 | The job has completed. | 完成是否包含失败，另查结果状态 |
| 默认等待 500 ms | The default timeout is 500 ms. | 从哪一步开始计时 |
| 最多重试 3 次 | Retry up to three times. | 初次尝试是否另计 |
| 仅在设备空闲时可用 | Available only when the device is idle. | idle 是否为正式状态名 |
| You must restart the client. | 必须重启客户端。 | 重启对象和必要性 |
| You can omit this field. | 可以省略此字段。 | 省略和传入空值的差异 |

若原文为 “The SDK retries up to three times”，主语是 SDK。译为“SDK 最多自动重试 3 次”，避免让读者手动重复调用。若原文给出 “three attempts in total”，则明确“包括首次请求在内，最多尝试 3 次”。

## 保留能被机器识别的部分

`Device {id} timed out after {seconds} s` 可译为“设备 {id} 在等待 {seconds} s 后超时”。对照插值系统检查占位符名称、数量、复数和转义。若这句话是用户会搜索的原始日志，在说明中保留日志原文并追加解释。

Markdown 或组件文件中分别检查正文、代码围栏、行内代码、短代码、HTML 属性和 frontmatter。页面显示标题可翻译，稳定标识按路由约定处理。链接文字和目标地址分别校对。

## 一次反向核对

中文“当温度低于 0 °C 时停止采样”若译成 “Stop sampling at or below 0 °C”，把严格小于改成了小于等于。用 −1、0、1 三个输入分别阅读原文和译文，确认判断一致。对入口、按钮和告警的高风险语句采用同一方法。
