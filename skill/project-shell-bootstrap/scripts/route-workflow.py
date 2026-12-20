#!/usr/bin/env python3
"""Recommend one workflow from docs/guide/workflow-guide.md without starting it.

The command is read-only. It never creates files, never calls tools/framework and
never executes the recommended flow; it only returns the workflow number, the
reason and the verbatim first sentence from the public guide.
"""
import argparse
import json
import re
import sys
from pathlib import Path


DISTRIBUTION = Path(__file__).resolve().parents[3]
GUIDE = DISTRIBUTION / 'docs/guide/workflow-guide.md'

FLOW_NAMES = {
    1: '工程初始化', 2: '日常开发', 3: '模块生命周期', 4: '公共壳升级',
    5: '知识检索与回流', 6: '逆向观察', 7: '产品行为观察', 8: '产品设计交接',
    9: '已验证功能差距追踪', 10: '公开市场研究交接', 11: '发布候选检查',
    12: '发布渠道适配', 13: '构建产物登记', 14: '公共工程壳验证与 CI',
    15: '公共工程壳版本发布',
}

# intent -> (workflow number, prompt label or None, reason, next workflow numbers)
INTENTS = {
    'init': (1, None, '项目第一次接入工程壳（根目录还没有 framework-project.json）', []),
    'audit': (2, '只读审计', '只要答案，不改任何文件', []),
    'doc': (2, '纯文档', '只改文档，不改接口和验收含义', []),
    'spec-fix': (2, '既有规格修复', '已有规格里的某个场景没有实现对', []),
    'design-discussion': (2, '方案讨论', '要谈方案本身：先谈清设计决策，不写代码', []),
    'new-behavior': (2, '新行为', '新功能、新接口，或要改验收标准', []),
    'module-lifecycle': (3, None, '模块新增、删除、移动，或对外职责改变', []),
    'shell-upgrade': (4, None, '公共工程壳出了新版本，业务项目要跟进', []),
    'knowledge-query': (5, '查询', '写新代码前先查已有知识结论', []),
    'knowledge-return': (5, '回流', '问题已验证解决，要沉淀经验', []),
    'reverse': (6, None, '用户明确要求逆向一个还不了解的目标', [7, 8]),
    'product-recon': (7, None, '已有观察证据，要整理成产品视图', [8]),
    'design-handoff': (8, None, '要把产品视图接进开发流程', []),
    'gap-track': (9, None, '规格已批准、代码写完，想知道还差什么', []),
    'market-research': (10, None, '需要市场或竞品的外部事实', []),
    'release': (13, None, '要发布：先登记产物（13），再查候选（11），最后适配渠道（12）', [11, 12]),
    'package-register': (13, None, '已经构建出 dist/，要登记产物哈希与来源', [11, 12]),
    'candidate': (11, None, '产物已登记，判断够不够格进入发布准备', [12]),
    'channel': (12, None, '候选已 READY，为具体渠道准备材料', []),
    'shell-ci': (14, None, '正在改公共工程壳本身，按门禁验证', [15]),
    'shell-release': (15, None, '公共壳有未发布内容，要发版本', []),
}


def extract_prompts(text):
    """Return {(flow_number, label_or_None): prompt} parsed from the guide."""
    prompts = {}
    pattern = re.compile(r'^### 工作流 (\d+) · .*$', re.MULTILINE)
    matches = list(pattern.finditer(text))
    for index, match in enumerate(matches):
        number = int(match.group(1))
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        section = text[start:end]
        label = None
        lines = section.splitlines()
        position = 0
        while position < len(lines):
            line = lines[position]
            bold = re.fullmatch(r'\*\*(.+?)\*\*', line.strip())
            if bold:
                label = bold.group(1).strip()
            if line.strip() == '```text':
                body = []
                position += 1
                while position < len(lines) and lines[position].strip() != '```':
                    body.append(lines[position])
                    position += 1
                prompts.setdefault((number, label), '\n'.join(body).strip())
            position += 1
    return prompts


def load_prompts(root=None):
    root = Path(root or DISTRIBUTION)
    prompts = extract_prompts((root / 'docs/guide/workflow-guide.md').read_text(encoding='utf-8'))
    missing = [number for number in FLOW_NAMES if not any(key[0] == number for key in prompts)]
    if missing:
        raise ValueError('workflow guide lacks prompt sections: ' + ', '.join(str(n) for n in missing))
    return prompts


def pick_prompt(prompts, number, label):
    if label is not None:
        key = (number, label)
        if key not in prompts:
            raise ValueError('workflow %d has no prompt path named %s' % (number, label))
        return prompts[key]
    if (number, None) in prompts:
        return prompts[(number, None)]
    entries = [value for key, value in sorted(prompts.items()) if key[0] == number]
    if not entries:
        raise ValueError('workflow %d has no prompt' % number)
    return entries[0]


def recommend(intent, target=None, initialized='auto', root=None):
    root = Path(root or DISTRIBUTION)
    prompts = load_prompts(root)
    detected = None
    if initialized in ('yes', 'no'):
        detected = initialized == 'yes'
    elif target is not None:
        detected = (Path(target) / 'framework-project.json').exists()
    if detected is False:
        number, label, reason, next_flows = 1, None, '项目第一次接入工程壳（根目录还没有 framework-project.json）', []
    elif intent == 'init':
        number, label, reason, next_flows = INTENTS['init']
    elif intent in INTENTS:
        number, label, reason, next_flows = INTENTS[intent]
    else:
        raise ValueError('unknown intent: %s' % intent)
    return {
        'schema': 'workflow-recommendation/v1',
        'intent': intent,
        'flow': 'flow-%02d' % number,
        'workflow': number,
        'name': FLOW_NAMES[number],
        'path': label,
        'reason': reason,
        'prompt': pick_prompt(prompts, number, label),
        'flow_skill': 'skill/flows/flow-%02d/SKILL.md' % number,
        'next_flows': ['flow-%02d' % item for item in next_flows],
        'initialized': detected,
        'executes': False,
        'next_step': 'RECOMMEND_ONLY',
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--intent', help='用户意图标识；用 --list-intents 查看全部取值')
    parser.add_argument('--target', help='目标工程路径；用于只读判断是否已接入工程壳')
    parser.add_argument('--initialized', choices=('auto', 'yes', 'no'), default='auto',
                        help='是否已接入；auto 时由 --target/framework-project.json 判断')
    parser.add_argument('--list-intents', action='store_true', help='列出可用意图与工作流映射')
    parser.add_argument('--framework', help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if args.list_intents:
        listing = [{'intent': intent, 'flow': 'flow-%02d' % value[0], 'path': value[1],
                    'reason': value[2]} for intent, value in sorted(INTENTS.items())]
        print(json.dumps({'schema': 'workflow-intents/v1', 'intents': listing},
                         ensure_ascii=False, indent=2))
        return 0
    if not args.intent:
        parser.error('--intent is required unless --list-intents is given')
    try:
        payload = recommend(args.intent, args.target, args.initialized, args.framework)
    except ValueError as error:
        print(json.dumps({'schema': 'workflow-recommendation/v1', 'error': str(error)},
                         ensure_ascii=False, indent=2))
        return 2
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
