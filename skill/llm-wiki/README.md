# llm-wiki 公共适配

权威的调用方式和完成契约见 [SKILL.md](SKILL.md)。
公共适配保留 query、init、ingest、batch、digest、status、lint、graph、delete 和 crystallize 这些工作流。
辅助脚本只用 Python 标准库，不安装依赖，不调用供应商，不自动提交，也不写全局别名。
生成知识仍然是代理的任务；准备来源不等于摄入完成。
原先的本地 Bash 实现已经换掉，为的是路径可移植、路由写明、写入不覆盖、失败看得见。上游出处见 [声明](../../THIRD_PARTY_NOTICES.md)。
