"""Routers generated from the combination manifest."""
import importlib.machinery
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))

from framework_core.workflows.routers import (description_of, distribution_errors,
                                              load_combinations, render_skill)

ROOT = Path(__file__).resolve().parents[1]
CHECKER = ROOT / 'tools/check-framework'


def load_checker():
    loader = importlib.machinery.SourceFileLoader('checker_routers', str(CHECKER))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


def copy_inputs(root):
    for relative in (
        'tools/framework_core/workflows/combinations.json',
        'tools/framework_core/workflows/catalog.json',
        'tools/framework_core/hosts/roster.json',
        'docs/guide/from-zero-to-one.md',
    ):
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / relative, target)
    shutil.copytree(ROOT / 'skill/flows', root / 'skill/flows')


class RouterContractTests(unittest.TestCase):
    def test_fifteen_routers_match_the_manifest(self):
        self.assertEqual(distribution_errors(ROOT), [])
        flows = load_combinations()['flows']
        self.assertEqual([item['id'] for item in flows], ['flow-%02d' % n for n in range(1, 16)])
        for flow in flows:
            text = (ROOT / 'skill/flows' / flow['id'] / 'SKILL.md').read_text(encoding='utf-8')
            self.assertNotIn('disable-model-invocation', text.split('---', 2)[1])
            self.assertLessEqual(len(description_of(flow)), 1024)
            self.assertLessEqual(text.count('\n'), 500)
            self.assertNotIn('`retro`', text)

    def test_successors_are_written_by_the_router(self):
        text = (ROOT / 'skill/flows/flow-02/SKILL.md').read_text(encoding='utf-8')
        self.assertIn('下一项是 to-tickets 与 plan-format.md，不采用该技能收尾中的直接 apply', text)
        self.assertIn('下一项是 tdd 与 discipline.md', text)
        self.assertIn('不把 subagent-driven-development 或 dispatching-parallel-agents 列为当前步骤必读', text)
        self.assertIn('规格同步完成后：下一项是把该需求写入初始化知识库', text)
        self.assertIn('knowledge-receipt.json', text)
        self.assertIn('进入规格时下一项只点名最小账本的新建', text)
        self.assertIn('下一项是读该活动 change 的 proposal.md、delta spec、design.md 与 tasks.md', text)
        self.assertIn('下一项只点名把已认可的 delta 写入 ledger/specs/', text)
        self.assertIn('回执留下之后，下一项只点名把该 change 目录移动到 ledger/archive/', text)
        self.assertNotIn('openspec-propose', text)
        self.assertNotIn('openspec status', text)
        self.assertNotIn('openspec-sync-specs', text)
        self.assertNotIn('openspec-archive-change', text)
        self.assertNotIn('归档完成后：下一项是询问是否摄入', text)
        self.assertIn('仍进入规格和 to-tickets', text)
        self.assertIn('诊断停在红信号、最小复现和根因', text)
        self.assertIn('Phase 5 不应用修复', text)
        self.assertIn('回归测试和修复只由 tdd 写', text)
        self.assertIn('Execution handoff 不是下一项', text)
        self.assertIn('不往 tasks.md 追加切片', text)
        self.assertIn('任何一个 coding agent 都可以有的能力', text)
        self.assertIn('不是只有 Claude Code 与 CodeBuddy', text)
        self.assertIn('当前安装事实不改宿主安装器', text)
        self.assertIn('退出必经，人点名仍可用', text)
        self.assertIn('不创建 tasks.md', text)
        self.assertNotIn('已有规格上下文的下一项是 openspec-explore', text)
        self.assertNotIn('顺序执行则下一项是 executing-plans', text)
        self.assertNotIn('工作区就绪后：下一项是 openspec-apply-change', text)
        self.assertNotIn('顺序执行点名', text)
        research = (ROOT / 'skill/flows/flow-10/SKILL.md').read_text(encoding='utf-8')
        self.assertIn('不点名下一个技能', research)
        release = (ROOT / 'skill/flows/flow-15/SKILL.md').read_text(encoding='utf-8')
        self.assertIn('不把 flow-14 写为下一项', release)
        self.assertIn('必须已有 flow-14 的验证证据', release)

    def test_triggers_for_observation_and_release_are_disjoint(self):
        flows = {item['id']: item for item in load_combinations()['flows']}
        for left, right in (('flow-06', 'flow-07'), ('flow-14', 'flow-15')):
            self.assertNotIn(flows[left]['trigger'], description_of(flows[right]))
            self.assertNotIn(flows[right]['trigger'], description_of(flows[left]))

    def test_skill_policy_no_longer_drops_the_stage_skills(self):
        text = (ROOT / 'docs/framework/skill-policy.md').read_text(encoding='utf-8')
        self.assertNotIn('不进入阶段必做步骤', text)
        self.assertIn('`retro` 不是自动必读', text)
        for name in ('diagnosing-bugs', 'to-tickets', 'tdd', 'code-review'):
            self.assertIn(name, text)

    def test_persona_block_matches_source_and_status_dictionary_stays_put(self):
        current = (ROOT / 'AGENTS.md').read_text(encoding='utf-8')
        source = (ROOT / 'docs/framework/agent-persona.md').read_text(encoding='utf-8')
        def block(text):
            return text.split('<!-- AGENT_PERSONA_START -->', 1)[1].split('<!-- AGENT_PERSONA_END -->', 1)[0]
        persona = block(current).strip()
        self.assertEqual(persona, source.strip())
        self.assertIn('写入初始化知识库', persona)
        self.assertNotIn('询问是否摄入', persona)
        guide = (ROOT / 'docs/guide/framework-model.md').read_text(encoding='utf-8')
        old = subprocess.check_output(['git', 'show', 'HEAD:docs/guide/framework-model.md'], cwd=ROOT, text=True)
        marker = '<!-- status-dictionary:start -->'
        self.assertEqual(guide.split(marker, 1)[1], old.split(marker, 1)[1])

    def test_brainstorming_layer_is_named_by_a_live_document(self):
        registry = json.loads((ROOT / 'skill/local-layers.json').read_text(encoding='utf-8'))
        self.assertIn('framework-rules.md', registry['brainstorming'])
        self.assertTrue((ROOT / 'skill/superpowers/brainstorming/framework-rules.md').is_file())
        agents = (ROOT / 'AGENTS.md').read_text(encoding='utf-8')
        matched = [line for line in agents.splitlines()
                   if 'brainstorming' in line and 'framework-rules.md' in line]
        self.assertTrue(matched)
        layer = (ROOT / 'skill/superpowers/brainstorming/framework-rules.md').read_text(encoding='utf-8')
        self.assertIn('to-tickets', layer)

    def test_flow_01_failure_stops_before_a_fix(self):
        text = (ROOT / 'skill/flows/flow-01/SKILL.md').read_text(encoding='utf-8')
        stop = ('只停在红信号、最小复现和根因。diagnosing-bugs 的 Phase 5 不在本路由应用修复：'
                '不把最小复现写成回归测试，也不应用修复。本路由不写修复，也不把 tdd 写成下一项。')
        self.assertIn(stop, text)
        self.assertIn('先读 [BOOTSTRAP.md](../../../BOOTSTRAP.md)，再读 [project-bootstrap](../../project-bootstrap/SKILL.md)。', text)
        self.assertNotIn('设计未批准时停止，不进入 flow-02。', text)
        self.assertNotIn('设计未批准时没有下一项技能。', text)
        self.assertIn('初始化完成后下一项是 `flow-02` 的方案讨论环节。', text)
        self.assertIn('初始化不写设计草案，也不等设计批准', text)
        self.assertNotIn('失败完成后，下一项是 diagnosing-bugs 与 discipline.md。', text)
        self.assertNotIn('回归测试和修复只由 tdd 写', text)
        flows = {item['id']: item for item in load_combinations()['flows']}
        self.assertEqual(flows['flow-01']['mentions'],
                         ['BOOTSTRAP.md', 'diagnosing-bugs', 'discipline.md', 'project-bootstrap'])

    def test_flow_02_names_the_design_discussion_stage(self):
        text = (ROOT / 'skill/flows/flow-02/SKILL.md').read_text(encoding='utf-8')
        self.assertIn('## 方案讨论', text)
        self.assertIn('[brainstorming](../../superpowers/brainstorming/SKILL.md)', text)
        self.assertIn('[framework-rules.md](../../superpowers/brainstorming/framework-rules.md)', text)
        self.assertIn('[codebase-design](../../matt-pocock/codebase-design/SKILL.md)', text)
        self.assertIn('[domain-modeling](../../matt-pocock/domain-modeling/SKILL.md)', text)
        self.assertIn('[framework-rules.md](../../matt-pocock/domain-modeling/framework-rules.md)', text)
        self.assertIn('三者都要', text)
        self.assertIn('一条线索一次只问一个问题', text)
        self.assertIn('已确认决策', text)
        self.assertIn('未决项', text)
        self.assertIn('accept-docs --approve design=SHA256', text)
        self.assertIn('用户不计算哈希', text)
        self.assertIn('不创建 `tasks.md`', text)
        self.assertIn('不创建账本 change', text)
        flows = {item['id']: item for item in load_combinations()['flows']}
        self.assertIn('codebase-design', flows['flow-02']['mentions'])
        self.assertIn('domain-modeling', flows['flow-02']['mentions'])

    def test_flow_14_failure_uses_the_same_stop(self):
        text = (ROOT / 'skill/flows/flow-14/SKILL.md').read_text(encoding='utf-8')
        stop = ('只停在红信号、最小复现和根因。diagnosing-bugs 的 Phase 5 不在本路由应用修复：'
                '不把最小复现写成回归测试，也不应用修复。本路由不写修复，也不把 tdd 写成下一项。')
        self.assertIn(stop, text)
        self.assertIn('改技能点名 [writing-skills](../../superpowers/writing-skills/SKILL.md)。', text)
        self.assertIn('改 Agent 所读文档点名 [writing-for-agents](../../matt-pocock/writing-for-agents/SKILL.md)。', text)
        self.assertIn('三种模式各自结束，不把另一种模式写为下一项。', text)
        self.assertIn('本路由覆盖改技能、改 Agent 所读文档和排障三种模式。三种模式各自结束。', text)
        self.assertNotIn('下一项是 writing-skills', text)
        self.assertNotIn('下一项是 writing-for-agents', text)
        self.assertNotIn('下一项是 tdd', text)
        self.assertNotIn('回归测试和修复只由 tdd 写', text)
        flows = {item['id']: item for item in load_combinations()['flows']}
        self.assertEqual(flows['flow-14']['mentions'],
                         ['diagnosing-bugs', 'discipline.md', 'writing-for-agents', 'writing-skills'])

    def test_flow_08_stops_in_the_design_conversation(self):
        text = (ROOT / 'skill/flows/flow-08/SKILL.md').read_text(encoding='utf-8')
        self.assertIn('先点名 [reverse-engineer](../../reverse-engineer/SKILL.md) 的交接部分。', text)
        self.assertIn('brainstorming 的架构路径', text)
        self.assertIn('[brainstorming](../../superpowers/brainstorming/SKILL.md)', text)
        self.assertIn('[framework-rules.md](../../superpowers/brainstorming/framework-rules.md)', text)
        self.assertIn('停在设计对话', text)
        self.assertIn('不把最小账本或 to-tickets 当作下一项', text)
        self.assertIn('不创建账本 change，包括未批准的 change。', text)
        self.assertIn('不创建账本 change。', text)
        self.assertNotIn('不创建已批准的账本 change', text)
        self.assertNotIn('下一项是 openspec-propose', text)
        self.assertNotIn('openspec', text)
        self.assertNotIn('下一项是 to-tickets', text)
        flows = {item['id']: item for item in load_combinations()['flows']}
        self.assertEqual(flows['flow-08']['mentions'],
                         ['brainstorming', 'framework-rules.md', 'reverse-engineer'])

    def test_review_findings_are_not_appended_to_tasks(self):
        rules = (ROOT / 'skill/matt-pocock/code-review/framework-rules.md').read_text(encoding='utf-8')
        self.assertIn('发现只写入交付报告，不往 tasks.md 追加切片。', rules)
        self.assertNotIn("change's task list", rules)
        self.assertNotIn('**Important** findings must be fixed before the work proceeds', rules)
        self.assertIn('评审不改业务源码，不往 tasks.md 追加切片。', rules)
        self.assertIn('→ ledger/changes/<change>/tasks.md', rules)
        self.assertNotIn('openspec/changes/', rules)
        upstream = (ROOT / 'skill/matt-pocock/code-review/SKILL.md').read_text(encoding='utf-8')
        self.assertNotIn('发现只写入交付报告，不往 tasks.md 追加切片。', upstream)
        flow04 = (ROOT / 'skill/flows/flow-04/SKILL.md').read_text(encoding='utf-8')
        self.assertIn('评审受管 diff 时点名 [code-review](../../matt-pocock/code-review/SKILL.md) 与 [framework-rules.md](../../matt-pocock/code-review/framework-rules.md)。', flow04)
        self.assertIn('存在人工改动冲突时停止。', flow04)
        self.assertNotIn('不往 tasks.md 追加切片', flow04)
        flow09 = (ROOT / 'skill/flows/flow-09/SKILL.md').read_text(encoding='utf-8')
        self.assertIn('规格已批准且实现之后，点名 [code-review](../../matt-pocock/code-review/SKILL.md) 与 [framework-rules.md](../../matt-pocock/code-review/framework-rules.md)。', flow09)
        self.assertIn('找不到 change 时报告无可用规格。', flow09)
        self.assertNotIn('不往 tasks.md 追加切片', flow09)

    def test_diagnosing_bugs_does_not_apply_a_fix(self):
        skill = (ROOT / 'skill/matt-pocock/diagnosing-bugs/SKILL.md').read_text(encoding='utf-8')
        discipline = (ROOT / 'skill/matt-pocock/diagnosing-bugs/discipline.md').read_text(encoding='utf-8')
        self.assertIn('只有明确给出理由时才跳过阶段。', skill)
        self.assertNotIn('Apply the fix', skill)
        self.assertNotIn('Fix + regression test', skill)
        self.assertNotIn('Turn the minimised repro into a failing test', skill)
        self.assertIn('不应用修复，也不写生产代码。', skill)
        self.assertIn('回归测试和修复只在活动路由把 tdd 写成下一项时由 tdd 做。', skill)
        self.assertIn('flow-01 与 flow-14 不把 tdd 写成下一项，所以这两条读完诊断就停。', skill)
        self.assertIn('本阶段不是实现器。', skill)
        self.assertNotIn('now write code', discipline)
        self.assertNotIn('Test first proves the fix', discipline)
        self.assertNotIn('Implement appropriate handling', discipline)
        self.assertIn('不写生产代码。', discipline)
        self.assertIn('查完根因后不先写测试再修复。', discipline)
        self.assertIn('回归测试和修复只在活动路由把 tdd 写成下一项时由 tdd 做。', discipline)

    def test_review_does_not_edit_business_source(self):
        rules = (ROOT / 'skill/matt-pocock/code-review/framework-rules.md').read_text(encoding='utf-8')
        self.assertNotIn('must be fixed before the work proceeds', rules)
        self.assertIn('评审不改业务源码，不往 tasks.md 追加切片。', rules)
        self.assertIn('发现写入交付报告。', rules)
        self.assertIn('活动路由把 tdd 写成下一项时，修改回到 tdd。', rules)
        self.assertIn('flow-04 与 flow-09 没有这句，评审到报告为止。', rules)
        self.assertIn('**Minor** 发现只写入交付报告，不往 tasks.md 追加切片。', rules)
        flow04 = (ROOT / 'skill/flows/flow-04/SKILL.md').read_text(encoding='utf-8')
        flow09 = (ROOT / 'skill/flows/flow-09/SKILL.md').read_text(encoding='utf-8')
        self.assertIn('评审受管 diff 时点名 [code-review](../../matt-pocock/code-review/SKILL.md) 与 [framework-rules.md](../../matt-pocock/code-review/framework-rules.md)。', flow04)
        self.assertIn('规格已批准且实现之后，点名 [code-review](../../matt-pocock/code-review/SKILL.md) 与 [framework-rules.md](../../matt-pocock/code-review/framework-rules.md)。', flow09)

    def test_brainstorming_next_item_is_announced_by_the_active_flow(self):
        rules = (ROOT / 'skill/superpowers/brainstorming/framework-rules.md').read_text(encoding='utf-8')
        skill = (ROOT / 'skill/superpowers/brainstorming/SKILL.md').read_text(encoding='utf-8')
        self.assertNotIn('1. The next step is `openspec-propose` or `openspec-update-change`.', rules)
        self.assertNotIn('2. After the spec, the next step is `to-tickets` and `plan-format.md`.', rules)
        self.assertIn('下一项只由活动中的 flow 正文宣布。', rules)
        self.assertIn('flow-02 宣布进入规格时，下一项只是活动 flow 已经写明的新建。', rules)
        self.assertIn('flow-08 已宣布停在设计对话、不创建账本 change、不把最小账本或 to-tickets 当作下一项。这句优先。', rules)
        self.assertNotIn('openspec-propose', rules)
        self.assertNotIn('openspec-update-change', rules)
        self.assertIn('该收尾不是下一项，除非活动 flow 点名它们。', rules)
        self.assertIn('to-tickets', rules)
        self.assertNotIn('invoke to-tickets skill to create the implementation slices', skill)
        self.assertNotIn('to-tickets is the next step', skill)
        self.assertNotIn('the ONLY skill you invoke after brainstorming is to-tickets', skill)
        self.assertNotIn('let `openspec-propose` create the artifacts', skill)
        self.assertNotIn('Invoke to-tickets skill', skill)
        self.assertNotIn('then the to-tickets skill', skill)
        self.assertIn('活动 flow 的下一项', skill)
        flow08 = (ROOT / 'skill/flows/flow-08/SKILL.md').read_text(encoding='utf-8')
        self.assertIn('停在设计对话', flow08)
        self.assertIn('不把最小账本或 to-tickets 当作下一项', flow08)

    def test_flow_02_readonly_audit_names_the_brief_and_hygiene_list(self):
        """Seam: the rendered flow-02 read-only audit section.

        Catches a missing familiarity split, a brief that drops one of the
        four items, a read-only slice handed out without delegation, or a
        hygiene list that edits files. Misses whether a later session
        actually follows the sentence.
        """
        text = (ROOT / 'skill/flows/flow-02/SKILL.md').read_text(encoding='utf-8')
        audit = text.split('## 只读审计', 1)[1].split('## 纯文档', 1)[0]
        self.assertIn('不点名实现技能，不写文件。', audit)
        self.assertIn('按熟悉度分档：单点问题直接检索；单模块再读该模块约束；陌生或跨模块才做结构快照。', audit)
        self.assertIn('简报至少含文件与行号、可复用代码、仓库里已经存在的局部快测命令、要用户拍板的问题。', audit)
        self.assertIn('只有用户已授权且宿主提供子代理时，才按互不重叠的目录做只读切片；否则主 Agent 自己读。', audit)
        self.assertIn('结束仍停在只读审计，不把最小账本或 to-tickets 写成下一项。', audit)
        self.assertIn('用户要看仓库卫生时，只出清单：死链、长期未改的文档是否和当前代码矛盾、没有任何入口执行的测试目录、嵌在主仓库目录里的 worktree、分支合入状态。', audit)
        self.assertIn('清单不改文件。', audit)
        self.assertIn('仍走纯文档并点名 [writing-for-agents](../../matt-pocock/writing-for-agents/SKILL.md)。', audit)
        self.assertIn('不重写 AGENTS.md，不新增小节，不执行 git worktree remove。', audit)
        docs = text.split('## 纯文档', 1)[1].split('## 既有规格修复', 1)[0]
        self.assertIn('被 Agent 读取的文档改动点名 [writing-for-agents](../../matt-pocock/writing-for-agents/SKILL.md)。', docs)
        self.assertIn('文档若改变公开接口或验收，改走新行为路径，不停留在纯文档路径。', docs)
        self.assertNotIn('oil-plan', text)
        self.assertNotIn('oil-delegate', text)
        self.assertNotIn('oil-bug-fix', text)

    def test_flow_02_tdd_keeps_one_red_and_limits_the_round(self):
        """Seam: flow-02 sentences that name tdd, and the tdd framework addition.

        Catches a round that expands into the full suite, or a rewrite of the
        RED/GREEN loop. Misses whether the commands a session runs are fast.
        """
        text = (ROOT / 'skill/flows/flow-02/SKILL.md').read_text(encoding='utf-8')
        cadence = ('切片自己的一次 RED 失败测试保留。写这一轮生产代码时，额外检查只跑编译、类型检查这类秒级检查。'
                   '这一轮改动写完后跑关联的局部快测，失败就修，修完重跑同一条。'
                   '全量、端到端和打包不在这一步用来声称验证通过。')
        self.assertGreaterEqual(text.count(cadence), 3)
        repair = text.split('## 既有规格修复', 1)[1].split('## 新行为', 1)[0]
        fresh = text.split('## 新行为', 1)[1].split('## 下一项', 1)[0]
        nxt = text.split('## 下一项', 1)[1].split('## 暂停的收尾', 1)[0]
        for section in (repair, fresh, nxt):
            self.assertIn(cadence, section)
        self.assertIn('tdd 进行中：' + cadence, nxt)
        discipline = (ROOT / 'skill/matt-pocock/tdd/discipline.md').read_text(encoding='utf-8')
        loop = ('RED      在已确认的 seam 写一条失败测试\n'
                'VERIFY   看着它失败，并确认失败原因正确\n'
                'GREEN    写出能通过它的最小实现\n'
                'REPEAT   一次只做一条切片')
        self.assertIn(loop, discipline)
        self.assertNotIn('The test passes, the other tests still pass', discipline)
        self.assertNotIn('All tests pass', discipline)
        self.assertIn('这一轮变绿只看刚写的那条测试，以及这轮结束后的关联局部快测', discipline)
        self.assertIn('全量、端到端和打包留到 verification-before-completion', discipline)
        self.assertIn('写这一轮生产代码时，额外检查只跑编译、类型检查这类秒级检查。', discipline)
        self.assertIn('这一轮改动写完后跑关联的局部快测，失败就修，修完重跑同一条。', discipline)
        self.assertIn('全量、端到端和打包不在这里用来声称验证通过。', discipline)
        self.assertIn('不授权把全量、端到端或打包扩进每一次变绿。', discipline)

    def test_flow_02_review_uses_risk_tiers_and_one_local_check(self):
        """Seam: flow-02 sentences that name code-review, and the review rules.

        Catches a light change that still demands a fresh read-only context,
        a local check used as the verification claim, or a fast check copied
        into the adaptation layer. Misses whether the reviewer actually ran.
        """
        text = (ROOT / 'skill/flows/flow-02/SKILL.md').read_text(encoding='utf-8')
        repair = text.split('## 既有规格修复', 1)[1].split('## 新行为', 1)[0]
        fresh = text.split('## 新行为', 1)[1].split('## 下一项', 1)[0]
        nxt = text.split('## 下一项', 1)[1].split('## 暂停的收尾', 1)[0]
        phrases = (
            '走轻量核对，不要求独立只读上下文。',
            '并发、数据格式与迁移、不可逆删除、鉴权、对外契约、打包发布，以及仓库已写明的高风险或禁改目录，才需要独立只读上下文。',
            '没有已授权的只读子代理时，报告标明自审。',
            '对照活动 change 核对允许修改的路径、本期不做、方案点名必须复用的代码。',
            '缺陷修复再核对改动是否在坏数据第一次产生的位置。',
            '亲自跑一次与本次改动相关的局部快测。',
            '这次通过不能代替 verification-before-completion。',
            '发现写入交付报告，不往 tasks.md 追加切片。',
            '要改源码回到 tdd。',
        )
        for phrase in phrases:
            for section in (repair, fresh, nxt):
                self.assertIn(phrase, section)
        claim = '声称验证通过只用这一步的全量、端到端和打包。局部快测通过不能代替这一步。'
        self.assertIn(claim, fresh)
        self.assertIn(claim, nxt)
        rules = (ROOT / 'skill/matt-pocock/code-review/framework-rules.md').read_text(encoding='utf-8')
        self.assertIn('评审不改业务源码，不往 tasks.md 追加切片。发现写入交付报告。', rules)
        self.assertIn('flow-04 与 flow-09 没有这句，评审到报告为止。', rules)
        self.assertIn('走轻量核对，不要求独立只读上下文。', rules)
        self.assertIn('才需要独立只读上下文。', rules)
        self.assertIn('没有已授权的只读子代理时，报告标明自审。', rules)
        self.assertIn('对照活动 change 核对允许修改的路径、本期不做、方案点名必须复用的代码。', rules)
        self.assertNotIn('OpenSpec', rules)
        self.assertIn('缺陷修复再核对改动是否在坏数据第一次产生的位置。', rules)
        self.assertIn('不把评审改回改业务源码。', rules)
        self.assertIn('flow-04 与 flow-09 只把这些问题写入交付报告，不把修改交回 tdd。', rules)
        self.assertNotIn('局部快测', rules)
        for rel, entry in (
            ('skill/flows/flow-04/SKILL.md',
             '评审受管 diff 时点名 [code-review](../../matt-pocock/code-review/SKILL.md) 与 [framework-rules.md](../../matt-pocock/code-review/framework-rules.md)。'),
            ('skill/flows/flow-09/SKILL.md',
             '规格已批准且实现之后，点名 [code-review](../../matt-pocock/code-review/SKILL.md) 与 [framework-rules.md](../../matt-pocock/code-review/framework-rules.md)。'),
        ):
            body = (ROOT / rel).read_text(encoding='utf-8')
            self.assertIn(entry, body)
            self.assertNotIn('不往 tasks.md 追加切片', body)
            self.assertNotIn('局部快测', body)
            self.assertNotIn('轻量核对', body)
            self.assertNotIn('要改源码回到 tdd', body)

    def test_flow_02_states_branch_facts_before_finishing(self):
        """Seam: the flow-02 sentences immediately before finishing the branch.

        Catches a dirty worktree marked cleanable, or a hygiene list that
        removes a worktree. Misses the menu the finishing skill shows later.
        """
        text = (ROOT / 'skill/flows/flow-02/SKILL.md').read_text(encoding='utf-8')
        fresh = text.split('## 新行为', 1)[1].split('## 下一项', 1)[0]
        nxt = text.split('## 下一项', 1)[1].split('## 暂停的收尾', 1)[0]
        facts = ('先用只读事实说明每条分支和工作树在哪、相对主干推没推、进没进主干、有没有未提交改动。'
                 '没有独立提交或工作区不干净的，不标成可清理。')
        self.assertIn('进入 finishing-a-development-branch 之前，' + facts, fresh)
        self.assertIn('验证通过后、进入 finishing-a-development-branch 之前：' + facts, nxt)
        self.assertIn('提交、推送、合并、删除和清理仍等待用户当次选择。', fresh)
        self.assertIn('提交、推送、合并、删除和清理仍等待用户当次选择。', nxt)
        self.assertIn('下一项才是 finishing-a-development-branch。', nxt)
        audit = text.split('## 只读审计', 1)[1].split('## 纯文档', 1)[0]
        self.assertIn('不执行 git worktree remove。', audit)
        finishing = (ROOT / 'skill/superpowers/finishing-a-development-branch/SKILL.md').read_text(encoding='utf-8')
        self.assertIn('git worktree remove', finishing)

    def test_stage_table_and_workflow_match_the_five_practices(self):
        """Seam: the stage-table handover cells and the workflow sections they cite.

        Catches a chain that the router states and the stage table does not.
        Misses sessions that skip the table. The persona block and the three
        cut lines are compared with HEAD so this slice cannot move them.
        """
        agents = (ROOT / 'AGENTS.md').read_text(encoding='utf-8')
        previous = subprocess.check_output(['git', 'show', 'HEAD:AGENTS.md'], cwd=ROOT, text=True)
        self.assertIn('<!-- AGENT_PERSONA_START -->', agents)
        self.assertIn('<!-- AGENT_PERSONA_END -->', agents)
        current_persona = agents.split('<!-- AGENT_PERSONA_START -->', 1)[1].split('<!-- AGENT_PERSONA_END -->', 1)[0]
        previous_persona = previous.split('<!-- AGENT_PERSONA_START -->', 1)[1].split('<!-- AGENT_PERSONA_END -->', 1)[0]
        self.assertEqual(
            current_persona,
            previous_persona.replace('只通过评审过的 OpenSpec 变更修改', '只通过评审过的账本 change 修改', 1),
        )
        self.assertIn('只通过评审过的账本 change 修改', current_persona)
        self.assertNotIn('OpenSpec', current_persona)
        self.assertIn('| 查询、解释、审计 | 路由 → 只读探索 → 事实、推断、未验证项与来源;不修改文件 |', agents)
        section = agents.split('<!-- AGENT_PERSONA_END -->', 1)[1].split('## 3.', 1)[0]
        self.assertIn('最小账本独占 proposal、delta spec、design、主规格以及新建、修订、同步、移动', section)
        self.assertNotIn('openspec-propose', section)
        self.assertNotIn('openspec status', section)
        self.assertNotIn('openspec-sync-specs', section)
        self.assertNotIn('openspec-archive-change', section)
        self.assertIn('`tasks.md` 的切片正文只由 `to-tickets` 写入', section)
        self.assertIn('主 Agent 用 `tdd` 实现', section)
        rows = {line.split('|')[1].strip(): line for line in agents.splitlines() if line.startswith('| ')}
        self.assertIn('额外检查只跑编译、类型检查这类秒级检查。', rows['6. IMPLEMENT'])
        self.assertIn('有效 RED → GREEN → REFACTOR → 相关回归 → TASK_VERIFIED。', rows['6. IMPLEMENT'])
        self.assertIn('走轻量核对，不要求独立只读上下文。', rows['7. REVIEW'])
        self.assertIn('亲自跑一次与本次改动相关的局部快测。', rows['7. REVIEW'])
        self.assertIn('不往 tasks.md 追加切片。', rows['7. REVIEW'])
        self.assertIn('要改源码回到 tdd。', rows['7. REVIEW'])
        self.assertIn('声称验证通过只用这一步的全量、端到端和打包。局部快测通过不能代替这一步。', rows['8. VERIFY'])
        self.assertIn('先用只读事实说明每条分支和工作树在哪、相对主干推没推、进没进主干、有没有未提交改动。', rows['9. INTEGRATE'])
        self.assertIn('没有独立提交或工作区不干净的，不标成可清理。', rows['9. INTEGRATE'])
        self.assertIn('不擅自提交、推送、部署或操作设备', rows['9. INTEGRATE'])
        workflow = (ROOT / 'docs/framework/development-workflow.md').read_text(encoding='utf-8')
        old_workflow = subprocess.check_output(
            ['git', 'show', 'HEAD:docs/framework/development-workflow.md'], cwd=ROOT, text=True)
        section2 = workflow.split('## 2.', 1)[1].split('## 3.', 1)[0]
        self.assertIn('最小账本独占 proposal、delta spec、design、主规格以及新建、修订、同步、移动', section2)
        self.assertNotIn('openspec-propose', section2)
        self.assertNotIn('openspec-update-change', section2)
        apply = workflow.split('## 7. APPLY', 1)[1].split('## 8.', 1)[0]
        self.assertIn('proposal.md', apply)
        self.assertIn('delta spec', apply)
        self.assertIn('design.md', apply)
        self.assertIn('tasks.md', apply)
        self.assertNotIn('openspec status', apply)
        self.assertNotIn('openspec instructions', apply)
        integrate = workflow.split('## 12. INTEGRATE', 1)[1].split('## 13.', 1)[0]
        self.assertIn('ledger/specs/', integrate)
        self.assertIn('ledger/archive/', integrate)
        self.assertNotIn('openspec-sync-specs', integrate)
        self.assertNotIn('openspec-archive-change', integrate)
        del old_workflow
        implement = workflow.split('## 8. IMPLEMENT', 1)[1].split('## 9.', 1)[0]
        review = workflow.split('## 10. REVIEW', 1)[1].split('## 11.', 1)[0]
        verify = workflow.split('## 11. VERIFY', 1)[1].split('## 12.', 1)[0]
        self.assertIn('1. RED:', implement)
        self.assertIn('切片自己的一次 RED 失败测试保留。', implement)
        self.assertIn('写这一轮生产代码时，额外检查只跑编译、类型检查这类秒级检查。', implement)
        self.assertIn('4. REGRESSION:', implement)
        self.assertIn('这一轮改动写完后跑关联的局部快测；失败就修，修完重跑同一条。', implement)
        self.assertIn('全量、端到端和打包不在这一步用来声称验证通过。', implement)
        self.assertIn('走轻量核对，不要求独立只读上下文。', review)
        self.assertIn('亲自跑一次与本次改动相关的局部快测。', review)
        self.assertIn('不往 tasks.md 追加切片。', review)
        self.assertIn('要改源码回到 `tdd`。', review)
        self.assertIn('声称验证通过只用这一步的全量、端到端和打包。局部快测通过不能代替这一步。', verify)
        self.assertIn('先用只读事实说明每条分支和工作树在哪、相对主干推没推、进没进主干、有没有未提交改动。', integrate)
        self.assertIn('没有独立提交或工作区不干净的，不标成可清理。', integrate)
        self.assertIn('推送、合并、删除和清理仍等用户当次选择。', integrate)

    def test_only_flow_01_and_flow_02_objects_change_and_other_routers_stay(self):
        """Seam: the combination manifest's other flow objects and their rendered files.

        Catches a render that rewrites flow-03 through flow-15, or a flow-02
        mention list that grows an openspec skill name.
        """
        current = load_combinations()['flows']
        previous = json.loads(subprocess.check_output(
            ['git', 'show', 'HEAD:tools/framework_core/workflows/combinations.json'],
            cwd=ROOT, text=True))['flows']
        self.assertEqual([item['id'] for item in current], [item['id'] for item in previous])
        for now, before in zip(current, previous):
            if now['id'] == 'flow-02':
                for banned in (
                    'openspec-apply-change',
                    'openspec-archive-change',
                    'openspec-explore',
                    'openspec-propose',
                    'openspec-sync-specs',
                    'openspec-update-change',
                ):
                    self.assertNotIn(banned, now['mentions'])
                self.assertIn('to-tickets', now['mentions'])
                self.assertIn('tdd', now['mentions'])
                self.assertEqual(now['name'], before['name'])
                self.assertEqual(now['trigger'], before['trigger'])
                continue
            if now['id'] == 'flow-01':
                self.assertEqual(now['mentions'], before['mentions'])
                self.assertEqual(now['name'], before['name'])
                self.assertEqual(now['trigger'], before['trigger'])
                continue
            if now['id'] == 'flow-08':
                self.assertEqual(now['mentions'], before['mentions'])
                self.assertEqual(now['name'], before['name'])
                self.assertEqual(now['trigger'], before['trigger'])
                self.assertIn('不创建账本 change', now['purpose'])
                self.assertNotIn('OpenSpec', now['purpose'])
                continue
            self.assertEqual(now, before)
            text = (ROOT / 'skill/flows' / now['id'] / 'SKILL.md').read_text(encoding='utf-8')
            old = subprocess.check_output(
                ['git', 'show', 'HEAD:skill/flows/%s/SKILL.md' % now['id']], cwd=ROOT, text=True)
            self.assertEqual(text, old)
        old_change = 'openspec/changes/bind-skill-endings-to-active-flow'
        names = subprocess.check_output(
            ['git', 'ls-tree', '-r', '--name-only', 'HEAD', old_change], cwd=ROOT, text=True)
        for rel in names.splitlines():
            moved = ROOT / rel.replace('openspec/changes/', 'ledger/changes/', 1)
            previous = subprocess.check_output(['git', 'show', 'HEAD:' + rel], cwd=ROOT)
            if rel.endswith('.openspec.yaml'):
                self.assertEqual(moved.with_name('.change.yaml').read_bytes(), previous)
                continue
            if rel.endswith(('proposal.md', 'design.md', 'tasks.md', 'specs/agent-workflow-routers/spec.md')):
                text = moved.read_text(encoding='utf-8')
                self.assertNotIn('openspec-propose', text)
                self.assertNotIn('openspec/changes', text)
                self.assertNotIn('openspec/specs', text)
                if rel.endswith('specs/agent-workflow-routers/spec.md'):
                    self.assertIn('to-tickets', text)
                    self.assertIn('tdd', text)
                continue
            self.assertEqual(moved.read_bytes(), previous)
        rendered = (ROOT / 'skill/flows/flow-02/SKILL.md').read_text(encoding='utf-8')
        self.assertEqual(rendered, render_skill(next(item for item in current if item['id'] == 'flow-02')))
        for name in ('oil-plan', 'oil-delegate', 'oil-bug-fix'):
            self.assertNotIn(name, rendered)

    def test_root_cause_explains_why_it_was_absent(self):
        """Seam: the root-cause statement in diagnosis.

        Catches a cause that names a line but not why the bug was absent
        before, or a commit message used as the conclusion. Misses whether
        the cited hash is the real introducing commit.
        """
        skill = (ROOT / 'skill/matt-pocock/diagnosing-bugs/SKILL.md').read_text(encoding='utf-8')
        discipline = (ROOT / 'skill/matt-pocock/diagnosing-bugs/discipline.md').read_text(encoding='utf-8')
        phase5 = skill.split('## Phase 5:', 1)[1].split('## Phase 6:', 1)[0]
        cause = ('根因陈述除了因果链和代码位置，还要能解释全部现象，包括为什么以前不出现、'
                 '为什么只在某些输入或环境下出现。查过历史就写引入提交的短哈希；'
                 '没查就写未验证，不凭提交说明下结论。')
        self.assertIn(cause, phase5)
        self.assertIn(cause, discipline)
        self.assertIn('不应用修复，也不写生产代码。', phase5)
        self.assertIn('本阶段不写回归测试', phase5)
        self.assertIn('回归测试和修复只在活动路由把 tdd 写成下一项时由 tdd 做。', phase5)
        self.assertIn('回归测试和修复只在活动路由把 tdd 写成下一项时由 tdd 做。', discipline)

    def test_bisect_runs_in_a_temporary_worktree(self):
        """Seam: bisection when the history is long.

        Catches a bisect that moves the current branch or index, or a
        cleanup that removes a worktree from the hygiene list. Misses
        whether the temporary directory was actually deleted.
        """
        skill = (ROOT / 'skill/matt-pocock/diagnosing-bugs/SKILL.md').read_text(encoding='utf-8')
        discipline = (ROOT / 'skill/matt-pocock/diagnosing-bugs/discipline.md').read_text(encoding='utf-8')
        bisect = ('提交多、范围看不出时，用 git worktree add --detach 在临时目录里 git bisect run。'
                  '复现材料还没提交的，用新文件名拷进去。结束只 git worktree remove 这个临时目录。'
                  '当前分支、工作区和暂存区不动。构建失败的版本用退出码 125 跳过。'
                  '新 worktree 要装依赖或联网时先问。')
        self.assertIn(bisect, skill)
        self.assertIn(bisect, discipline)
        self.assertIn('本技能仍不改生产代码。', skill)
        self.assertIn('本技能仍不改生产代码。', discipline)
        text = (ROOT / 'skill/flows/flow-02/SKILL.md').read_text(encoding='utf-8')
        audit = text.split('## 只读审计', 1)[1].split('## 纯文档', 1)[0]
        self.assertIn('不执行 git worktree remove。', audit)
        fresh = text.split('## 新行为', 1)[1].split('## 下一项', 1)[0]
        nxt = text.split('## 下一项', 1)[1].split('## 暂停的收尾', 1)[0]
        self.assertIn('仍不执行 git worktree remove。', fresh)
        self.assertIn('仍不执行 git worktree remove。', nxt)

    def test_symptom_patches_do_not_count_as_the_fix(self):
        """Seam: the judgment used while writing a fix, and the review beside it.

        Catches a null check or a deleted test reported as the root-cause fix.
        Misses whether the bad value really starts at the guard that was added.
        """
        denied = ('这些动作不算修复：说不清坏值从哪来，就在报错处加空值判断、try/catch、重试、sleep 或加大超时；'
                  '只对报告的那一个输入写特判；放宽、跳过或删除失败测试；'
                  '一次改好几处却说不清是哪一处起作用。'
                  '兜底如果还要，单独写明，不把它当成根因修复。'
                  '入口校验如果就是坏数据第一次产生的地方，空值判断仍然算修复。')
        tdd = (ROOT / 'skill/matt-pocock/tdd/discipline.md').read_text(encoding='utf-8')
        rules = (ROOT / 'skill/matt-pocock/code-review/framework-rules.md').read_text(encoding='utf-8')
        diagnosis = (ROOT / 'skill/matt-pocock/diagnosing-bugs/discipline.md').read_text(encoding='utf-8')
        self.assertIn(denied, tdd)
        anchor = '缺陷修复再核对改动是否在坏数据第一次产生的位置。'
        self.assertIn(anchor, rules)
        self.assertIn(denied, rules[rules.index(anchor):])
        self.assertIn('不把评审改回改业务源码。', rules)
        original = '让报错消失却说不清错误为什么发生，这不是修复，只是推迟。'
        self.assertIn(original, diagnosis)
        self.assertIn(denied, diagnosis)
        self.assertIn('本技能仍不改产品代码。', diagnosis)
        self.assertIn('没有一条先失败的测试，就不写生产代码', tdd)

    def test_existing_paths_are_checked_before_design_is_written(self):
        """Seam: the flow-02 sentences that name propose and update.

        Catches a design that cites a path the repository does not have,
        when the only copy of the check sits in a generated skill. Misses
        whether the human later accepts the Requirement.
        """
        text = (ROOT / 'skill/flows/flow-02/SKILL.md').read_text(encoding='utf-8')
        check = ('写 design 时，proposal 或 design 里写成已经有的文件路径、可复用符号和测试命令，'
                 '落盘前在仓库里核对。对不上就改这句或标成待确认。'
                 '将要新建的文件不要求事先存在。不另写 docs/ 规格，不另建任务契约。'
                 '核对通过不等于 Requirement 已被认可。')
        repair = text.split('## 既有规格修复', 1)[1].split('## 新行为', 1)[0]
        fresh = text.split('## 新行为', 1)[1].split('## 下一项', 1)[0]
        nxt = text.split('## 下一项', 1)[1].split('## 暂停的收尾', 1)[0]
        self.assertIn(check, repair)
        self.assertIn(check, fresh)
        self.assertIn(check, nxt)
        self.assertIn('不创建 tasks.md', repair)
        self.assertIn('不创建 tasks.md', fresh)
        for rel in (
            'skill/openspec/openspec-propose/SKILL.md',
            'skill/openspec/openspec-update-change/SKILL.md',
        ):
            self.assertFalse((ROOT / rel).exists())

    def test_unmatched_conclusions_are_not_forwarded(self):
        """Seam: verification claims and review findings taken from someone else.

        Catches a skipped test counted as a pass, or a finding handed to tdd
        before the code was re-read. Misses whether the trunk command was the
        same command.
        """
        verify = (ROOT / 'skill/superpowers/verification-before-completion/SKILL.md').read_text(encoding='utf-8')
        self.assertEqual(verify.count('相信代理的成功报告'), 1)
        self.assertIn('测试被删除、skip 或放宽不能当成通过。', verify)
        self.assertIn('对方说基线本来就失败时，在主干上跑同一条命令，不要为了证明无关而 stash 或 reset 当前改动。', verify)
        self.assertIn('主干对照不能用来声称全量验证已过。', verify)
        rules = (ROOT / 'skill/matt-pocock/code-review/framework-rules.md').read_text(encoding='utf-8')
        self.assertIn('独立只读上下文返回的每条问题，回读对应代码后才写入交付报告；读不出依据的标待确认或剔除，不交给 tdd。', rules)
        self.assertIn('审完看 git status 没有变化。', rules)
        self.assertIn('只 mock 自证、没有业务断言、靠固定长 sleep 的测试，同样只记进报告。', rules)
        self.assertIn('自审必须标明自审。', rules)
        self.assertIn('flow-04 与 flow-09 只把这些问题写入交付报告，不把修改交回 tdd。', rules)
        for rel in ('skill/flows/flow-04/SKILL.md', 'skill/flows/flow-09/SKILL.md'):
            body = (ROOT / rel).read_text(encoding='utf-8')
            previous = subprocess.check_output(['git', 'show', 'HEAD:' + rel], cwd=ROOT, text=True)
            self.assertEqual(body, previous)
            self.assertNotIn('要改源码回到 tdd', body)

    def test_branch_facts_add_a_judgment_before_finishing(self):
        """Seam: the read-only facts immediately before finishing the branch.

        Catches a deleted remote branch treated as cleanable on its own, or
        an ancestor check that misses a squash. Misses the menu the finishing
        skill shows after the user chooses.
        """
        text = (ROOT / 'skill/flows/flow-02/SKILL.md').read_text(encoding='utf-8')
        fresh = text.split('## 新行为', 1)[1].split('## 下一项', 1)[0]
        nxt = text.split('## 下一项', 1)[1].split('## 暂停的收尾', 1)[0]
        facts = ('先用只读事实说明每条分支和工作树在哪、相对主干推没推、进没进主干、有没有未提交改动。'
                 '没有独立提交或工作区不干净的，不标成可清理。')
        judgment = ('对还没进主干、且要用户决定或仍在进行的分支，读改动最多的一两个文件，'
                    '用一句人话写改了什么，并给一条建议和理由。'
                    '建议合并前用 git merge-tree --write-tree --name-only 看冲突文件，'
                    '这条命令不改分支、不改工作目录。'
                    '云端分支已删除不能单独当成可清理。'
                    '只看是不是主干祖先会漏掉 squash，也会把还没提交的新分支误判成已合入。'
                    'squash 或 rebase 之后整体补丁已在主干且工作区干净，可以标成可清理候选。'
                    '推送、合并、删除仍等用户当次选择。读不到 PR 就不要猜。不新做看板脚本。'
                    '仍不执行 git worktree remove。')
        self.assertIn('进入 finishing-a-development-branch 之前，' + facts + judgment, fresh)
        self.assertIn('验证通过后、进入 finishing-a-development-branch 之前：' + facts + judgment, nxt)
        self.assertNotIn('oil-dev', text)
        rendered = render_skill(next(item for item in load_combinations()['flows'] if item['id'] == 'flow-02'))
        self.assertEqual(text, rendered)
        agents = (ROOT / 'AGENTS.md').read_text(encoding='utf-8')
        previous = subprocess.check_output(['git', 'show', 'HEAD:AGENTS.md'], cwd=ROOT, text=True)
        def persona(text):
            return text.split('<!-- AGENT_PERSONA_START -->', 1)[1].split('<!-- AGENT_PERSONA_END -->', 1)[0]
        current_persona = persona(agents)
        previous_persona = persona(previous)
        self.assertEqual(
            current_persona,
            previous_persona.replace('只通过评审过的 OpenSpec 变更修改', '只通过评审过的账本 change 修改', 1),
        )
        self.assertIn('只通过评审过的账本 change 修改', current_persona)
        self.assertNotIn('OpenSpec', current_persona)
        self.assertIn('最小账本独占 proposal、delta spec、design、主规格以及新建、修订、同步、移动', agents)
        finishing = (ROOT / 'skill/superpowers/finishing-a-development-branch/SKILL.md').read_text(encoding='utf-8')
        self.assertIn('提交、推送、合并、删除和清理仍等待用户当次选择。', finishing)
        self.assertIn('git worktree remove', finishing)
        self.assertNotIn('做完就合并', finishing)
        for change in (
            'openspec/changes/bind-skill-endings-to-active-flow',
            'openspec/changes/absorb-five-flow-02-practices',
        ):
            names = subprocess.check_output(
                ['git', 'ls-tree', '-r', '--name-only', 'HEAD', change], cwd=ROOT, text=True)
            for rel in names.splitlines():
                moved = ROOT / rel.replace('openspec/changes/', 'ledger/changes/', 1)
                previous = subprocess.check_output(['git', 'show', 'HEAD:' + rel], cwd=ROOT)
                if rel.endswith('.openspec.yaml'):
                    self.assertEqual(moved.with_name('.change.yaml').read_bytes(), previous)
                    continue
                if rel.endswith(('proposal.md', 'design.md', 'tasks.md', 'specs/agent-workflow-routers/spec.md')):
                    text = moved.read_text(encoding='utf-8')
                    self.assertNotIn('openspec-propose', text)
                    self.assertNotIn('openspec status --json', text)
                    self.assertNotIn('openspec/changes', text)
                    self.assertNotIn('openspec/specs', text)
                    if rel.endswith('specs/agent-workflow-routers/spec.md'):
                        self.assertIn('to-tickets', text)
                    continue
                self.assertEqual(moved.read_bytes(), previous)

    def test_diagnosis_has_one_next_step(self):
        """Seam: diagnosing-bugs symptom purpose and the no-fix exit.

        Catches a symptom note that still authorizes a fix, a three-try
        repair loop, or a layer table that writes a concept page. Misses
        whether a session actually states a root cause.
        """
        skill = (ROOT / 'skill/matt-pocock/diagnosing-bugs/SKILL.md').read_text(encoding='utf-8')
        discipline = (ROOT / 'skill/matt-pocock/diagnosing-bugs/discipline.md').read_text(encoding='utf-8')
        self.assertNotIn('so later phases can verify the fix actually addresses it', skill)
        self.assertNotIn('If you have not completed Phase 1, you cannot propose fixes.', discipline)
        self.assertNotIn('When three fixes fail, question the architecture', discipline)
        self.assertNotIn('STOP after the third failed attempt.', discipline)
        self.assertNotIn('Do not start fix #4.', discipline)
        self.assertNotIn('One more fix attempt', discipline)
        self.assertNotIn('A fix that works is not the end of the investigation.', discipline)
        self.assertNotIn('The layer decides what you write down next', discipline)
        self.assertIn('记下症状是为了后面核对根因能不能解释同一现象', skill)
        self.assertIn('本技能不因此应用修复，也不把循环跑绿', skill)
        self.assertIn('不应用修复，也不写生产代码。', skill)
        self.assertIn('本技能不把循环跑绿', skill)
        self.assertIn('没有先查清根因，就不修复', discipline)
        self.assertIn('INFRA_ERROR', discipline)
        self.assertIn('本技能在根因前后都不改生产代码', discipline)
        self.assertIn('不存在「先试三次修复」', discipline)
        self.assertIn('失败落在内容、取用、验证、流程还是方法', discipline)
        self.assertIn('本技能不因此新建概念页，也不改 flow 契约', discipline)
        self.assertIn('概念页和问题页仍走 flow-02 的知识步骤', discipline)
        self.assertIn('本技能仍不改产品代码。', discipline)

    def test_bounded_design_does_not_start_implementation(self):
        """Seam: brainstorming's bounded exit and sub-project close.

        Catches an approved bounded design that starts implementation, or a
        sub-project that opens spec, plan, and implementation. Misses whether
        the active flow later names a spec step.
        """
        skill = (ROOT / 'skill/superpowers/brainstorming/SKILL.md').read_text(encoding='utf-8')
        rules = (ROOT / 'skill/superpowers/brainstorming/framework-rules.md').read_text(encoding='utf-8')
        self.assertNotIn('Implement via normal workflow', skill)
        self.assertNotIn('implementation proceeds directly', skill)
        self.assertNotIn('spec → plan → implementation cycle', skill)
        self.assertNotIn('Each sub-project gets its own spec → plan → implementation cycle.', skill)
        self.assertIn('批准之后收尾指向活动 flow', skill)
        self.assertIn('要改行为、接口或验收就等 flow 进入规格', skill)
        self.assertIn('探针停在建议', skill)
        self.assertIn('本技能不按有界路径直接写实现', skill)
        self.assertIn('每个子项目单独做一轮设计对话', skill)
        self.assertIn('本技能不替它启动 spec、plan、implementation', skill)
        self.assertIn('flow-08 不创建账本 change', skill)
        self.assertNotIn('openspec-propose', skill)
        self.assertIn('收尾指向活动 flow 的下一项', skill)
        self.assertIn('下一项只由活动中的 flow 正文宣布。', rules)
        self.assertIn('不按有界路径直接写实现。', rules)

    def test_narrow_cleanup_stays_with_implementation(self):
        """Seam: tdd's cleanup sentence in SKILL.md and discipline.md.

        Catches a red-to-green step that forbids all cleanup, or a sentence
        that still says both statements are true. Misses whether a session
        actually extracts a helper.
        """
        skill = (ROOT / 'skill/matt-pocock/tdd/SKILL.md').read_text(encoding='utf-8')
        discipline = (ROOT / 'skill/matt-pocock/tdd/discipline.md').read_text(encoding='utf-8')
        self.assertNotIn('Refactoring is not part of the loop.', skill)
        self.assertNotIn('Both are true here', discipline)
        self.assertIn('红到绿不夹带设计级重构', skill)
        self.assertIn('当前任务里的重复、命名和辅助函数仍在本技能的整理步做完', skill)
        self.assertIn('改 seam、模块职责或接口放到评审里讨论', skill)
        self.assertIn('真要改源码，回到 tdd', skill)
        self.assertIn('红到绿不夹带设计级重构', discipline)
        self.assertIn('本步范围内：', discipline)
        self.assertIn('本步范围外：', discipline)
        self.assertIn('这一轮变绿只看刚写的那条测试，以及这轮结束后的关联局部快测', discipline)
        self.assertIn('没有一条先失败的测试，就不写生产代码', discipline)

    def test_review_uses_the_active_change_and_conditional_context(self):
        """Seam: code-review spec source and whether a sub-agent is dispatched.

        Catches a missing spec that sends the user to a setup skill, or a
        review that always starts two sub-agents. Misses whether a host
        actually provides a read-only sub-agent.
        """
        skill = (ROOT / 'skill/matt-pocock/code-review/SKILL.md').read_text(encoding='utf-8')
        rules = (ROOT / 'skill/matt-pocock/code-review/framework-rules.md').read_text(encoding='utf-8')
        self.assertNotIn('setup-matt-pocock-skills', skill)
        self.assertNotIn('Issue both sub-agent calls', skill)
        self.assertNotIn('A spec file under', skill)
        self.assertNotIn('runs Standards and Spec as parallel sub-agents', rules)
        self.assertIn('规格就是活动 change', skill)
        self.assertNotIn('OpenSpec', skill)
        self.assertIn('不把 docs/、specs/ 或 .scratch/ 写成规格来源', skill)
        self.assertIn('无可用规格', skill)
        self.assertIn('低风险不派独立上下文', skill)
        self.assertIn('高风险只在已有授权的只读子代理时派', skill)
        self.assertIn('没有时报告标明自审', skill)
        self.assertIn('评审不改业务源码', skill)
        self.assertIn('代码是否符合本仓库', skill)
        self.assertIn('怎么改', skill)
        self.assertIn('低风险不派独立上下文', rules)
        self.assertIn('评审不改业务源码，不往 tasks.md 追加切片。发现写入交付报告。', rules)
        self.assertIn('走轻量核对，不要求独立只读上下文。', rules)
        self.assertIn('没有已授权的只读子代理时，报告标明自审。', rules)

    def test_delegated_implementer_does_not_commit(self):
        """Seam: subagent-driven-development's implementer and review exit.

        Catches an implementer told to commit, a dispatch of the upstream
        task reviewer, or this skill naming the next skill. Misses whether
        a host actually provides a sub-agent.
        """
        skill = (ROOT / 'skill/superpowers/subagent-driven-development/SKILL.md').read_text(encoding='utf-8')
        rules = (ROOT / 'skill/superpowers/subagent-driven-development/framework-rules.md').read_text(encoding='utf-8')
        self.assertNotIn('task-reviewer-prompt', skill)
        self.assertNotIn('finishing-a-development-branch', skill)
        self.assertNotIn('implements, tests, commits, self-reviews', skill)
        self.assertIn('被委派者仍用 tdd', skill)
        self.assertIn('实现者不提交', skill)
        self.assertIn('评审用 code-review', skill)
        self.assertIn('本技能结束时不自己提示下一个技能', skill)
        self.assertIn('提交仍等用户当次选择', skill)
        self.assertIn('每个任务一个新的子代理', skill)
        self.assertIn('控制器自己改会污染上下文', skill)
        self.assertIn('实现者不提交。', rules)
        self.assertIn('不要派上游的 `task-reviewer-prompt.md`。', rules)
        self.assertTrue((ROOT / 'skill/superpowers/subagent-driven-development/task-reviewer-prompt.md').is_file())

    def test_slices_land_in_tasks_and_handoff_does_not_choose(self):
        """Seam: to-tickets landing place and the execution handoff.

        Catches slices published to a scratch tracker, or a handoff that
        offers subagent versus inline execution. Misses whether a session
        later checks a box after TASK_VERIFIED.
        """
        skill = (ROOT / 'skill/matt-pocock/to-tickets/SKILL.md').read_text(encoding='utf-8')
        plan = (ROOT / 'skill/matt-pocock/to-tickets/plan-format.md').read_text(encoding='utf-8')
        self.assertNotIn('setup-matt-pocock-skills', skill)
        self.assertNotIn('.scratch/<feature-slug>', skill)
        self.assertNotIn('offer the execution choice', plan)
        self.assertNotIn('Subagent-driven (recommended)', plan)
        self.assertNotIn('Inline execution', plan)
        self.assertIn('切片正文只写入当前 change 的 tasks.md', skill)
        self.assertIn('不写 .scratch，不要求安装命令，不发到外部 tracker', skill)
        self.assertIn('每条切片切出一条窄而完整的路径', skill)
        self.assertIn('不再提供子代理执行或当轮执行的选择', plan)
        self.assertIn('勾选仍等该切片 TASK_VERIFIED', plan)
        self.assertIn('下一项由活动 flow 宣布', plan)
        self.assertIn('ledger/changes/<change>/tasks.md', plan)
        self.assertNotIn('openspec/changes/', plan)
        self.assertNotIn('current OpenSpec', plan)
        self.assertIn('规格覆盖', plan)


class RouterFalsificationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        copy_inputs(self.root)

    def exit_code(self):
        script = (
            'import importlib.machinery, importlib.util, sys\n'
            'from pathlib import Path\n'
            'loader = importlib.machinery.SourceFileLoader("checker", sys.argv[1])\n'
            'spec = importlib.util.spec_from_loader(loader.name, loader)\n'
            'module = importlib.util.module_from_spec(spec)\n'
            'loader.exec_module(module)\n'
            'errors = module.router_errors(Path(sys.argv[2]))\n'
            'print("\\n".join(errors))\n'
            'raise SystemExit(1 if errors else 0)\n'
        )
        result = subprocess.run([sys.executable, '-c', script, str(CHECKER), str(self.root)],
                                capture_output=True, text=True)
        return result.returncode, result.stdout

    def test_a_shared_trigger_exits_nonzero(self):
        path = self.root / 'tools/framework_core/workflows/combinations.json'
        data = json.loads(path.read_text(encoding='utf-8'))
        flows = {item['id']: item for item in data['flows']}
        flows['flow-15']['trigger'] = flows['flow-14']['trigger']
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        for flow in data['flows']:
            skill = self.root / 'skill/flows' / flow['id'] / 'SKILL.md'
            skill.write_text(render_skill(flow), encoding='utf-8')
        code, output = self.exit_code()
        self.assertEqual(code, 1)
        self.assertIn('flow-14', output)
        self.assertIn('flow-15', output)

    def test_a_missing_router_exits_nonzero(self):
        (self.root / 'skill/flows/flow-03/SKILL.md').unlink()
        code, output = self.exit_code()
        self.assertEqual(code, 1)
        self.assertIn('flow-03', output)

    def test_an_extra_guide_skill_exits_nonzero(self):
        path = self.root / 'docs/guide/from-zero-to-one.md'
        text = path.read_text(encoding='utf-8')
        text = text.replace('`writing-for-agents`', '`writing-for-agents`、`retro`', 1)
        path.write_text(text, encoding='utf-8')
        code, output = self.exit_code()
        self.assertEqual(code, 1)
        self.assertIn('flow-02', output)
        self.assertIn('retro', output)

    def test_a_projected_member_skill_exits_nonzero(self):
        leaked = self.root / '.cursor/skills/tdd'
        leaked.mkdir(parents=True)
        (leaked / 'SKILL.md').write_text('member', encoding='utf-8')
        code, output = self.exit_code()
        self.assertEqual(code, 1)
        self.assertIn('tdd', output)
        self.assertIn('cursor', output)

    def test_a_guessed_trae_path_exits_nonzero(self):
        path = self.root / 'tools/framework_core/hosts/roster.json'
        roster = json.loads(path.read_text(encoding='utf-8'))
        for item in roster['hosts']:
            if item['id'] == 'trae':
                item['discovery_dir'] = '.trae/skills'
        path.write_text(json.dumps(roster, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        guessed = self.root / '.trae/skills/flow-01'
        guessed.mkdir(parents=True)
        (guessed / 'SKILL.md').write_text('guess', encoding='utf-8')
        code, output = self.exit_code()
        self.assertEqual(code, 1)
        self.assertIn('trae', output)
        self.assertIn('CARRIER_UNKNOWN', output)


class SingleChainDocumentTests(unittest.TestCase):
    def test_spec_front_does_not_keep_openspec_as_the_next_step(self):
        text = (ROOT / 'ledger/specs/agent-workflow-routers/spec.md').read_text(encoding='utf-8')
        front = text.split('### Requirement: WR-37', 1)[0]
        for banned in (
            'openspec-propose',
            'openspec-update-change',
            'openspec status',
            'openspec instructions',
            'openspec-sync-specs',
            'openspec-archive-change',
            'openspec-apply-change',
            'openspec-explore',
            'openspec/changes',
            'openspec/specs',
            'OpenSpec change',
            'OpenSpec 技能',
        ):
            self.assertNotIn(banned, front)
        delta = (ROOT / 'ledger/archive/2026-12-20-bind-six-cause-and-claim-checks/specs/agent-workflow-routers/spec.md').read_text(encoding='utf-8')
        self.assertNotIn('openspec-propose', delta)
        self.assertNotIn('openspec-update-change', delta)
        self.assertIn('落盘前', delta)
    def test_stage_table_follows_the_single_chain(self):
        agents = (ROOT / 'AGENTS.md').read_text(encoding='utf-8')
        self.assertIn('<!-- AGENT_PERSONA_START -->', agents)
        self.assertIn('<!-- AGENT_PERSONA_END -->', agents)
        section = agents.split('<!-- AGENT_PERSONA_END -->', 1)[1].split('## 3.', 1)[0]
        self.assertIn('| 1. DISCOVERY |', section)
        self.assertNotIn('宏观任务状态', section)
        self.assertIn('最小账本独占 proposal、delta spec、design、主规格以及新建、修订、同步、移动', section)
        self.assertNotIn('openspec-propose', section)
        self.assertNotIn('openspec status', section)
        self.assertNotIn('openspec-sync-specs', section)
        self.assertNotIn('openspec-archive-change', section)
        self.assertIn('Phase 5 不应用修复', section)
        self.assertIn('Execution handoff 不是下一项', section)
        self.assertIn('不往 tasks.md 追加切片', section)
        self.assertIn('任何一个 coding agent 都可以有的能力', section)
        self.assertNotIn('顺序 executing-plans', section)
        self.assertLess(section.index('| 10. KNOWLEDGE |'), section.index('| 11. ARCHIVE |'))

    def test_workflow_contract_follows_the_single_chain(self):
        text = (ROOT / 'docs/framework/development-workflow.md').read_text(encoding='utf-8')
        self.assertNotIn('已有规格上下文用 `openspec-explore`', text)
        self.assertNotIn('顺序执行用 `superpowers:executing-plans`', text)
        self.assertNotIn('`openspec-apply-change` 负责上下文和宏观进度', text)
        self.assertNotIn('再用 `openspec-archive-change` 归档', text)
        self.assertIn('Phase 5 不应用修复', text)
        self.assertIn('Execution handoff 不是下一项', text)
        self.assertIn('不往 tasks.md 追加切片', text)
        self.assertIn('不创建 `tasks.md`', text)
        self.assertIn('SPECS_SYNCED → KNOWLEDGE_RECEIPT → ARCHIVED', text)

    def test_planning_skills_are_not_a_second_author_or_implementer(self):
        for rel in (
            'skill/openspec/openspec-propose/SKILL.md',
            'skill/openspec/openspec-update-change/SKILL.md',
            'skill/openspec/openspec-apply-change/SKILL.md',
        ):
            self.assertFalse((ROOT / rel).exists())
        flow = (ROOT / 'skill/flows/flow-02/SKILL.md').read_text(encoding='utf-8')
        self.assertIn('不创建 tasks.md', flow)
        self.assertIn('读该活动 change 的 proposal.md、delta spec、design.md 与 tasks.md', flow)
        self.assertIn('读四份文件不改业务源码', flow)
        plans = (ROOT / 'skill/superpowers/executing-plans/SKILL.md').read_text(encoding='utf-8')
        self.assertNotIn('Codex App', plans)
        self.assertNotIn('Mark as completed', plans)
        self.assertIn('本技能不实现', plans)
        self.assertIn('本技能不选择委派', plans)
