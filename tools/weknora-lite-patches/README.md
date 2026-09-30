# 本机 WeKnora Lite 移动进度兼容补丁

适用基线：`33c0333ec9474a6d090bab346e1d631a842bafaf`。当前仓库原检出保持干净，补丁只应用于 `.runtime/weknora-build` 的隔离构建副本。

原生文档移动在Lite模式没有Redis时仍写Redis进度，HTTP返回500，后台goroutine也会panic并终止进程；写入可能已经部分完成。补丁仅为文档移动进度加进程内存回退，使用项目既有sync.Map模式，保留Redis Set/SetNX/Get路径。权限、移动、索引与检索算法未改。

先对照当前源码和此补丁，升级时不要盲目重放。当前干净原检出可执行只读适用性检查：

```sh
git -C WeKnora apply --check ../tools/weknora-lite-patches/move-progress-no-redis.patch
```

重新创建隔离副本后，先在副本中检查并应用补丁，再使用既有本机工具链/缓存执行以下项目原生命令；不要在已打补丁的副本重复应用：

```sh
go test -tags sqlite_fts5 ./internal/application/service -run 'Test.*(KnowledgeMove|MoveKnowledge|Transfer|MoveProgress)' -count=1
SKIP_FRONTEND=1 GOFLAGS=-buildvcs=false GITHUB_SHA=33c0333ec9474a6d090bab346e1d631a842bafaf make build-lite
```

工具链和GOMODCACHE/GOCACHE仍指向项目 `.runtime` 中既有目录。`GOFLAGS`避免Go自动记录外层知识库仓库身份，`GITHUB_SHA`只给原生版本脚本提供真实上游基线；补丁身份另外通过SHA记录，不能仅凭页面版本号辨认运行候选。当前构建与Review摘要见 `evaluation/runtime/design-alignment-20260929/`。

进度随进程退出丢失，24小时只控制查询有效期；没有被再次读取的过期条目留到进程退出。此修复用于本机有限批次，不证明长期无界运行，也没有覆盖知识库克隆等其他Redis进度接口。

出现失败或重启后，先通过原生列表、原文件读回及检索范围核对每份文档实际位置和内容，再只继续未完成对象。不能把进度404当作没有执行，不能盲重试整批或直接改数据库。保留旧版与映射，不用补丁自动删除资料。

已授权本机启动继续使用 `.runtime/start_weknora.py`；启动前核已有监听，正常停止前核PID确为本项目进程。原无补丁二进制保留在 `.runtime/WeKnora-lite.base-33c0333`，但它仍有上述移动故障，不能回退后继续调用该故障入口。
