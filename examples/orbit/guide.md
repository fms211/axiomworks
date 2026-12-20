# Orbit 2.1 · 何时获取结果

收到 202 表示请求已受理。按离线记录中的 `key` 跟踪任务进度。`QUEUED`、`PROCESSING` 表示仍在等待，`COMPLETE` 且存在 `artifact` 时获取一次产物。按任务号和序号去重。`FAILED` 时记录原因，检查请求字段后再决定是否重提。观察期结束仍在排队时，保留任务号，稍后继续查询原任务。相同标识对应不同载荷、或同一任务出现互相冲突的终态时，保留两份记录重新核定。

从 AxiomWorks 源码根目录执行 `python examples/orbit/replay.py` 回放模拟事件。左列为任务号。

```text
a READY demo.csv
b ERROR COLUMN_UNAVAILABLE
c PENDING
```

样例只在本地判读已有事件。正式服务需要依据自身的状态字段、重复事件标识和重试约定设计。
