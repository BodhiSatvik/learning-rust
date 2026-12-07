#!/usr/bin/env python3
"""claude_cost_split.py - where does Claude Code spend go? Reads local transcripts only (stdlib, no network).

Splits API list-price cost into re-read context (cache reads), new context (uncached input + cache
writes) and output, per model, and estimates how much of the context is tool output.

  python3 claude_cost_split.py [--root ~/.claude/projects] [--days 30] [--selftest]

Prices: USD per million tokens from https://platform.claude.com/docs/en/about-claude/pricing
(checked 2026-12-07). Output is aggregates only: no message text, file paths or project names,
and MCP tools are pooled into one row.
"""
import argparse, collections, glob, json, os, statistics, sys, tempfile, time

# model-id fragment -> (base input, 5m cache write, 1h cache write, cache read, output), USD/MTok
OPUS = (5, 6.25, 10, .5, 25); OPUS_OLD = (15, 18.75, 30, 1.5, 75); SONNET = (3, 3.75, 6, .3, 15)
PRICES = {
    'claude-fable-5-2': (8, 10, 16, .2, 40), 'claude-mythos-5-2': (8, 10, 16, .2, 40),
    'claude-fable-5-1': (10, 12.5, 20, .25, 50), 'claude-mythos-5-1': (10, 12.5, 20, .25, 50),
    'claude-fable-5': (10, 12.5, 20, 1, 50), 'claude-mythos-5': (10, 12.5, 20, 1, 50),
    'claude-opus-5-5': (4, 5, 8, .2, 20), 'claude-opus-5': OPUS, 'claude-opus-4-8': OPUS,
    'claude-opus-4-7': OPUS, 'claude-opus-4-6': OPUS, 'claude-opus-4-5': OPUS,
    'claude-opus-4-1': OPUS_OLD, 'claude-opus-4': OPUS_OLD,
    'claude-sonnet-5-5': (2, 2.5, 4, .1, 10), 'claude-sonnet-5': (2, 2.5, 4, .2, 10),
    'claude-sonnet-4-6': SONNET, 'claude-sonnet-4-5': SONNET, 'claude-sonnet-4': SONNET,
    'claude-haiku-5-5': (.1, .125, .2, .01, .5),  # prompts over 100K tokens pay 5x, see cost()
    'claude-haiku-4-5': (1, 1.25, 2, .1, 5),
}
CATS = ('tool results', 'tool_use inputs', 'assistant text', 'thinking', 'user text', 'injected context')
TR, TU, AT, TH, UT, IN = range(6)
FIELDS = ('input', 'w5', 'w1', 'read', 'output')


def price(model):
    hits = [k for k in PRICES if k in (model or '').replace('@', '-')]  # also matches Bedrock/Vertex ids
    return PRICES[max(hits, key=len)] if hits else None


def cost(c):
    """[input, 5m write, 1h write, read, output] dollars for one API call, or None if the model is unpriced."""
    p = price(c['model'])
    if not p:
        return None
    prompt = c['input'] + c['w5'] + c['w1'] + c['read']
    # fast mode is exactly 2x on every model that offers it; inference_geo "us" is 1.1x (pricing page)
    mult = (5 if 'haiku-5-5' in c['model'] and prompt > 100_000 else 1) * (2 if c['fast'] else 1) * (1.1 if c['us'] else 1)
    return [mult * c[f] * r / 1e6 for f, r in zip(FIELDS, p)]


def text_len(content):
    """Characters of text in a string or a list of blocks; attachments use {'content': ...} (images and PDFs are not counted)."""
    if isinstance(content, str):
        return len(content)
    return sum(text_len(b.get('text') or b.get('content')) for b in content or [] if isinstance(b, dict))


def contribution(o):
    """Estimated tokens (chars/4) that one transcript record adds to the context, by category, plus its tool results."""
    v, results, t = [0.0] * 6, [], o.get('type')
    c = (o.get('message') or {}).get('content')
    if t == 'attachment':  # CLAUDE.md, reminders, skill and tool listings, hook output
        v[IN] = text_len(o.get('rendered')) / 4
    elif t == 'user':
        for b in [{'type': 'text', 'text': c}] if isinstance(c, str) else c or []:
            if b.get('type') == 'tool_result':
                n = text_len(b.get('content')); v[TR] += n / 4; results.append((b.get('tool_use_id'), n))
            elif b.get('type') == 'text':
                v[IN if o.get('isMeta') else UT] += len(b.get('text') or '') / 4
    elif t == 'assistant':  # thinking text is usually omitted, so thinking uses the API's own counts later
        for b in c or []:
            if b.get('type') == 'text':
                v[AT] += len(b.get('text') or '') / 4
            elif b.get('type') == 'tool_use':
                v[TU] += len(json.dumps(b.get('input'))) / 4
    return v, results


def is_prompt(o):
    c = (o.get('message') or {}).get('content')
    if o.get('type') != 'user' or o.get('isMeta') or o.get('isCompactSummary'):
        return False
    return isinstance(c, str) or (any(b.get('type') == 'text' for b in c or [])
                                  and not any(b.get('type') == 'tool_result' for b in c or []))


def analyze(root, days, now=None):
    since = (now or time.time()) - days * 86400
    cutoff = time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime(since))
    nodes, calls, names, results, tool_ids, shape_of, fixed = {}, {}, {}, [], set(), {}, {}
    vol, prompts, compactions, files, lines = [0.0] * 6, collections.Counter(), set(), collections.Counter(), 0
    for path in sorted(glob.glob(os.path.join(os.path.expanduser(root), '**', '*.jsonl'), recursive=True)):
        if os.path.getmtime(path) < since:
            continue
        sub = f'{os.sep}subagents{os.sep}' in path
        pending, prev = [0.0] * 6, None  # content added since the previous API call in this file
        with open(path, encoding='utf-8', errors='replace') as fh:
            for line in fh:
                try:
                    o = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(o, dict):
                    continue
                uid, ts, m = o.get('uuid'), o.get('timestamp') or '', o.get('message') or {}
                if o.get('type') == 'api-request':  # newer versions log each request's system prompt + tools shape
                    shape_of[o.get('id')] = o.get('shapeHash')
                elif o.get('type') == 'api-request-shape':
                    sh = o.get('shape') or {}
                    fixed[o.get('shapeHash')] = (text_len(sh.get('system')) + len(json.dumps(sh.get('tools') or []))) / 4
                fresh = bool(uid) and uid not in nodes  # resumed sessions copy earlier records into new files
                v = [0.0] * 6
                if fresh:
                    v, res = contribution(o)
                    nodes[uid] = [o.get('parentUuid'), v]
                    for b in m.get('content') or [] if o.get('type') == 'assistant' else []:
                        if b.get('type') == 'tool_use':
                            names[b.get('id')] = b.get('name')
                    if ts >= cutoff:
                        vol = [a + b for a, b in zip(vol, v)]
                        results += [r for r in res if r[0] not in tool_ids]; tool_ids.update(r[0] for r in res)
                        prompts[o.get('sessionId')] += is_prompt(o) and not sub
                        if o.get('subtype') == 'compact_boundary':
                            compactions.add(o.get('sessionId'))
                            files['compactions'] += 1
                u = m.get('usage')
                if o.get('type') == 'assistant' and u and m.get('model') != '<synthetic>':
                    lines += ts >= cutoff
                    key = (m.get('id'), o.get('requestId'))
                    cc = u.get('cache_creation') or {}
                    w = u.get('cache_creation_input_tokens') or 0; w1 = min(cc.get('ephemeral_1h_input_tokens') or 0, w)
                    new = {'input': u.get('input_tokens') or 0, 'w5': w - w1, 'w1': w1,
                           'read': u.get('cache_read_input_tokens') or 0, 'output': u.get('output_tokens') or 0,
                           'think': (u.get('output_tokens_details') or {}).get('thinking_tokens')}
                    if key not in calls:  # first line of a streamed message: one API call
                        calls[key] = dict(new, model=m.get('model'), sub=sub, path=path, session=o.get('sessionId'),
                                          ts=ts, parent=o.get('parentUuid'), first=uid, delta=pending, prev=prev,
                                          vis=0.0, fast=u.get('speed') == 'fast', us=u.get('inference_geo') == 'us',
                                          ref=o.get('requestRef'))
                        pending, prev = [0.0] * 6, key
                    else:  # later lines repeat the usage; keep the most complete numbers
                        c = calls[key]
                        for f, x in new.items():
                            c[f] = x if c[f] is None else max(c[f], x or 0)
                    calls[key]['vis'] += v[AT] + v[TU]; calls[key]['ref'] = calls[key]['ref'] or o.get('requestRef')
                if fresh:
                    pending = [a + b for a, b in zip(pending, v)]
        files['sub' if sub else 'main'] += 1
    for c in calls.values():  # thinking stays in context (Claude Code keeps it), so add it to the message's record
        # shortcut: without thinking_tokens (older versions) thinking = output - visible chars/4, which runs high; use API counts when present
        c['think'] = c['think'] if c['think'] is not None else max(0, c['output'] - c['vis'])
        if c['first'] in nodes:
            nodes[c['first']][1][TH] += c['think']
    for c in calls.values():
        if c['prev'] in calls:
            c['delta'][TH] += calls[c['prev']]['think']
    calls = {k: c for k, c in calls.items() if c['ts'] >= cutoff}
    vol[TH] = sum(c['think'] for c in calls.values())
    known = [fixed[shape_of[c['ref']]] for c in calls.values() if shape_of.get(c['ref']) in fixed]
    default = statistics.median(known) if known else 0
    for c in calls.values():  # system prompt + tool definitions; calls without a logged shape get the median
        c['fixed'] = fixed.get(shape_of.get(c['ref']), default)
        c['shape'] = shape_of.get(c['ref']) in fixed
    cum = {}

    def context(uid):  # est. tokens by category on the path from the conversation root to uid
        path, seen = [], set()
        while uid and uid not in cum and uid in nodes and uid not in seen:
            path.append(uid); seen.add(uid); uid = nodes[uid][0]
        acc = cum.get(uid, [0.0] * 6)
        for x in reversed(path):
            acc = [a + b for a, b in zip(acc, nodes[x][1])]; cum[x] = acc
        return acc

    for c in sorted(calls.values(), key=lambda c: c['ts']):
        c['ctx'] = context(c['parent']); c['total'] = c['input'] + c['w5'] + c['w1'] + c['read']
    return dict(calls=calls, vol=vol, names=names, results=results, prompts=prompts, compactions=compactions,
                files=files, lines=lines, days=days, cutoff=cutoff)


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))] if xs else 0


def split(vec, total, fixed):
    """Shares of `total` context tokens by category plus a last share. Thinking counts are exact; the chars/4
    estimates and the logged system prompt + tools are scaled together to fill the rest. With nothing logged
    (fixed None) nothing is scaled and the last share is the remainder: system prompt, tools and estimate gap."""
    total = max(total, 1); th, est = min(vec[TH], total), sum(vec) - vec[TH]
    k = (total - th) / (est + fixed) if fixed is not None and est + fixed else 1
    shares = [th / total if i == TH else x * k / total for i, x in enumerate(vec)]
    over = sum(shares)
    return [x / over for x in shares] + [0] if over > 1 else shares + [1 - over]


def summarize(r):
    """Dollar totals per model and component, plus the inferred tool-output share of each component."""
    by_model, unpriced = collections.defaultdict(lambda: [0] * 6), collections.Counter()
    dollars, side = [0.0] * 5, collections.Counter()
    read_attr, new_attr = [0.0] * 7, [0.0] * 7  # 6 categories + system prompt/tool definitions/estimation gap
    think_usd = 0.0
    for c in r['calls'].values():
        row = by_model[c['model']]
        for i, f in enumerate(FIELDS):
            row[i] += c[f]
        row[5] += 1
        d = cost(c)
        if d is None:
            unpriced[c['model']] += c['total'] + c['output']; continue
        dollars = [a + b for a, b in zip(dollars, d)]; side['sub' if c['sub'] else 'main'] += sum(d)
        think_usd += d[4] * c['think'] / c['output'] if c['output'] else 0
        shares = split(c['ctx'], c['total'], c['fixed'] or None)
        read_attr = [a + d[3] * s for a, s in zip(read_attr, shares)]
        miss = c['read'] < c['w5'] + c['w1'] or not sum(c['delta'])  # a cache hit writes only what is new
        dshare = shares if miss else split(c['delta'], c['input'] + c['w5'] + c['w1'], 0)
        new_attr = [a + (d[0] + d[1] + d[2]) * s for a, s in zip(new_attr, dshare)]
    return dict(by_model=by_model, unpriced=unpriced, dollars=dollars, side=side, read_attr=read_attr,
                new_attr=new_attr, think_usd=think_usd)


def report(r):
    s, calls, out = summarize(r), r['calls'], print
    D = s['dollars']; tot = sum(D) or 1
    out(f"Claude Code cost split: last {r['days']} days (since {r['cutoff'][:10]}), API list prices, "
        f"{r['files']['main']} main + {r['files']['sub']} subagent transcripts")
    out(f"{r['lines']:,} assistant lines -> {len(calls):,} unique API calls (de-duplicated by message.id + requestId)\n")
    out(f"{'model':<20}{'calls':>8}{'uncached in':>13}{'write 5m':>13}{'write 1h':>13}{'cache read':>15}{'output':>12}{'USD':>11}")
    for model, row in sorted(s['by_model'].items(), key=lambda kv: -sum(kv[1][:5])):
        usd = sum(sum(cost(c) or [0]) for c in calls.values() if c['model'] == model)
        out(f"{str(model)[:19]:<20}{row[5]:>8,}" + ''.join(f"{x:>{w},}" for x, w in zip(row[:5], (13, 13, 13, 15, 12)))
            + (f"{usd:>11,.2f}" if price(model) else f"{'no price':>11}"))
    out(f"\n{'USD share':<28}{'USD':>11}{'share':>8}")
    for label, usd in (('re-read context (cache read)', D[3]), ('new context: uncached input', D[0]),
                       ('new context: cache write 5m', D[1]), ('new context: cache write 1h', D[2]),
                       ('output (incl. thinking)', D[4]), ('  of which thinking', s['think_usd'])):
        out(f"{label:<28}{usd:>11,.2f}{usd / tot:>8.1%}")
    out(f"{'total':<28}{tot:>11,.2f}   main thread {s['side']['main'] / tot:.0%}, subagents {s['side']['sub'] / tot:.0%}")
    if s['unpriced']:
        out(f"no price found (tokens only): {dict(s['unpriced'])}")
    vol = r['vol']; vt = sum(vol) or 1
    out(f"\nContext content, each item counted once (est. tokens = chars/4; thinking = API count)")
    for name, x in sorted(zip(CATS, vol), key=lambda kv: -kv[1]):
        out(f"  {name:<18}{x:>15,.0f}{x / vt:>8.1%}")
    by_tool = collections.defaultdict(list)
    for tid, n in r['results']:
        name = r['names'].get(tid) or 'unknown'
        by_tool['MCP (all servers)' if name.startswith('mcp__') else name].append(n)
    allr = [n for ns in by_tool.values() for n in ns]; rt = sum(allr) or 1
    out(f"\nTool results: {len(allr):,}, chars p50 {pct(allr, .5):,} p90 {pct(allr, .9):,} p99 {pct(allr, .99):,} max {max(allr or [0]):,}")
    out(f"  {'tool':<22}{'results':>8}{'est tokens':>13}{'share':>7}{'p50 chars':>10}{'p90':>8}{'max':>10}")
    for name, ns in sorted(by_tool.items(), key=lambda kv: -sum(kv[1]))[:12]:
        out(f"  {name[:21]:<22}{len(ns):>8,}{sum(ns) / 4:>13,.0f}{sum(ns) / rt:>7.1%}{pct(ns, .5):>10,}{pct(ns, .9):>8,}{max(ns):>10,}")
    ra, na = s['read_attr'], s['new_attr']
    cal = [(sum(c['ctx']) + c['fixed']) / c['total'] for c in calls.values() if c['shape'] and c['total']]
    out("\nInferred: each call's cache read is split by its context mix; new context by what was added since the last call")
    out(f"  system prompt + tool definitions read from request logs for {len(cal) / (len(calls) or 1):.0%} of calls"
        + (f"; chars/4 estimate / actual context tokens: median {statistics.median(cal):.2f}" if cal else
           " (none logged: last row = system prompt, tool definitions and estimation gap)"))
    out(f"  {'context part':<36}{'re-read USD':>12}{'share':>7}{'new-ctx USD':>12}{'share':>7}")
    for name, a, b in zip(CATS + ('system prompt + tool defs',), ra, na):
        out(f"  {name:<36}{a:>12,.2f}{a / (sum(ra) or 1):>7.1%}{b:>12,.2f}{b / (sum(na) or 1):>7.1%}")
    per_sess = collections.Counter(c['session'] for c in calls.values())
    peaks = collections.defaultdict(int)
    for c in calls.values():
        if not c['sub']:
            peaks[c['session']] = max(peaks[c['session']], c['total'])
    p = list(peaks.values()); pr = [n for n in r['prompts'].values() if n]
    out(f"\nSessions: {len(per_sess)} with calls; API calls per session (incl. subagents) median {statistics.median(per_sess.values() or [0]):.0f}"
        f" p90 {pct(per_sess.values(), .9)}; user messages per session median {statistics.median(pr or [0]):.0f} p90 {pct(pr, .9)}")
    out(f"Peak main-thread context per session (tokens): median {statistics.median(p or [0]):,.0f} p90 {pct(p, .9):,} max {max(p or [0]):,};"
        f" compactions {r['files']['compactions']} in {len(r['compactions'])} sessions")


def selftest():
    def rec(kind, uid, parent, **kw):
        return dict(type=kind, uuid=uid, parentUuid=parent, sessionId='s1', timestamp='2026-12-01T10:00:00Z', **kw)

    def usage(inp, w5, w1, read, out, **kw):
        return dict(input_tokens=inp, cache_creation_input_tokens=w5 + w1, cache_read_input_tokens=read, output_tokens=out,
                    cache_creation={'ephemeral_5m_input_tokens': w5, 'ephemeral_1h_input_tokens': w1}, **kw)

    opus = 'claude-opus-5-5'
    prompt = rec('user', 'u1', None, message={'role': 'user', 'content': 'x' * 400})
    a1 = rec('assistant', 'a1', 'u1', requestId='r1', message={'id': 'm1', 'model': opus, 'content': [
        {'type': 'thinking', 'thinking': ''}], 'usage': usage(10, 0, 1000, 0, 5)})  # partial output count
    a2 = rec('assistant', 'a2', 'a1', requestId='r1', message={'id': 'm1', 'model': opus, 'content': [
        {'type': 'tool_use', 'id': 't1', 'name': 'Read', 'input': {'p': 1}}],
        'usage': usage(10, 0, 1000, 0, 50, output_tokens_details={'thinking_tokens': 20})})
    res = rec('user', 'u2', 'a2', message={'role': 'user', 'content': [
        {'type': 'tool_result', 'tool_use_id': 't1', 'content': 'y' * 4000}]})
    req = {'type': 'api-request', 'id': 'q2', 'shapeHash': 'h1'}
    shape = {'type': 'api-request-shape', 'shapeHash': 'h1', 'shape': {'system': [{'type': 'text', 'text': 'z' * 400}], 'tools': []}}
    a3 = rec('assistant', 'a3', 'u2', requestId='r2', requestRef='q2', message={'id': 'm2', 'model': opus, 'content': [
        {'type': 'text', 'text': 'ok'}], 'usage': usage(5, 1100, 0, 1500, 10)})
    old = rec('assistant', 'a0', None, requestId='r0', message={'id': 'm0', 'model': opus, 'content': [],
              'usage': usage(1, 0, 0, 0, 999)}); old['timestamp'] = '2020-01-01T00:00:00Z'
    haiku = rec('assistant', 'h1', None, requestId='r3', message={'id': 'm3', 'model': 'claude-haiku-5-5', 'content': [],
                'usage': usage(0, 0, 0, 120_000, 100)})  # over 100K prompt tokens: 5x prices
    other = rec('assistant', 'x1', None, requestId='r4', message={'id': 'm4', 'model': 'claude-3-old', 'content': [],
                'usage': usage(7, 0, 0, 0, 3)})
    with tempfile.TemporaryDirectory() as root:
        os.makedirs(os.path.join(root, 'proj', 's1', 'subagents'))
        for name, recs in (('s1.jsonl', [prompt, a1, a2, res, req, shape, a3, old]), ('s2.jsonl', [prompt, a1, a2]),  # s2 = resumed copy
                           (os.path.join('s1', 'subagents', 'agent-1.jsonl'), [haiku, other])):
            with open(os.path.join(root, 'proj', name), 'w') as fh:
                fh.write('\n'.join(json.dumps(x) for x in recs) + '\nnot json\n')
        r = analyze(root, 30, now=time.mktime((2026, 12, 7, 0, 0, 0, 0, 0, 0)))
    s = summarize(r)
    assert len(r['calls']) == 4, r['calls'].keys()  # m0 is outside the window, copies are not recounted
    assert s['by_model'][opus][:6] == [15, 1100, 1000, 1500, 60, 2], s['by_model'][opus]
    expected = (10 * 4 + 1000 * 8 + 50 * 20) + (5 * 4 + 1100 * 5 + 1500 * .2 + 10 * 20) + 5 * (120_000 * .01 + 100 * .5)
    assert abs(sum(s['dollars']) - expected / 1e6) < 1e-9, (sum(s['dollars']), expected / 1e6)
    assert s['unpriced'] == {'claude-3-old': 10}, s['unpriced']
    assert r['results'] == [('t1', 4000)] and r['names']['t1'] == 'Read'
    m2 = r['calls'][('m2', 'r2')]
    assert m2['ctx'][TR] == 1000 and m2['ctx'][UT] == 100 and m2['ctx'][TH] == 20, m2['ctx']
    assert m2['fixed'] == 100.5 and m2['shape'], m2['fixed']  # 400 chars of system prompt + '[]' tools, /4
    k = (2605 - 20) / (1102 + 100.5)  # context 2605 tokens: 20 exact thinking, 1102 + 100.5 estimated, scaled by k
    assert abs(s['read_attr'][TR] - 1500 * .2 / 1e6 * 1000 * k / 2605) < 1e-12
    assert m2['delta'] == [1000, 2, 0, 20, 0, 0], m2['delta']  # tool result, tool_use input, m1's thinking
    kd = (1105 - 20) / 1002  # cache hit: 1105 new tokens = 20 thinking + 1002 estimated, scaled by kd
    assert abs(s['new_attr'][TR] - (5 * 4 + 1100 * 5) / 1e6 * 1000 * kd / 1105) < 1e-12
    print('selftest ok')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--root', default='~/.claude/projects')
    ap.add_argument('--days', type=int, default=30)
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        selftest(); sys.exit(0)
    report(analyze(a.root, a.days))
