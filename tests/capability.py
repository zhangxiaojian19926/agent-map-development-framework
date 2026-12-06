"""这台机器能不能跑某些用例。

受限执行环境（例如本机的沙箱）会保护几类文件：Agent 行为文件 `.claude/agents/*`、
Git 钩子 `.git/hooks/*` 与子模块声明 `.gitmodules`。这些路径写不进去时，
依赖它们的用例连夹具都搭不起来，那是「本机缺这个能力」，不是断言失败。

缺能力时按能力跳过并写明缺哪一项；在有能力的机器（CI、普通开发机）上它们照常执行，
断言一条不减。能力名写错直接报错，不许悄悄跳过。
"""
import tempfile
from pathlib import Path

PROBES = {
    'plain_file': ('probe.txt',),
    'git_hook': ('.git', 'hooks', 'probe'),
    'agent_definition': ('.claude', 'agents', 'probe.md'),
    'gitmodules': ('.gitmodules',),
}

REASONS = {
    'plain_file': '本执行环境连普通文件都写不了',
    'git_hook': '本执行环境禁止写入 .git/hooks/（受保护的 Git 钩子目录）',
    'agent_definition': '本执行环境禁止写入 .claude/agents/（受保护的 Agent 定义目录）',
    'gitmodules': '本执行环境禁止写入 .gitmodules（受保护的 Git 子模块声明）',
}


def _probe(parts):
    """在一个临时目录里真写一次这个路径。"""
    with tempfile.TemporaryDirectory() as d:
        target = Path(d).joinpath(*parts)
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text('probe', encoding='utf-8')
        except OSError:
            return False
        return True


def available(name):
    """这台机器能不能写这类文件。能力名不认识时直接报错。"""
    if name not in PROBES:
        raise KeyError('unknown capability: ' + name)
    return _probe(PROBES[name])


def missing(*names):
    """这些能力里本机缺哪几个。"""
    return [name for name in names if not available(name)]


def require(testcase, *names):
    """缺能力就跳过这条用例，并写明缺的是哪一项。"""
    absent = missing(*names)
    if absent:
        detail = '；'.join('%s：%s' % (name, REASONS.get(name, '本执行环境缺少这项写入能力'))
                          for name in absent)
        testcase.skipTest('缺能力 ' + detail + '。这条用例要真实搭建这类夹具，'
                          '在 CI 与普通开发机上照常执行，断言一条不减。')


def short_temp_dir(prefix='mavis-cap-'):
    """路径足够短的临时目录。

    unix socket 的路径上限是 104 字节（macOS）/108（Linux）；默认临时目录在受限环境里
    可能长到这个上限之外，短路径目录用来放 socket。
    """
    for base in ('/tmp', '/var/tmp'):
        try:
            return tempfile.mkdtemp(prefix=prefix, dir=base)
        except OSError:
            continue
    return None
