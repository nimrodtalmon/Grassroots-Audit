#!/usr/bin/env python3
"""stale.py GLP [PAPERS] --- the reports whose audited artifact no longer exists at a GLP checkout.
   stale.py --stub OLD NEW COMMIT --- write the alias page left at a moved report's old path.

GLP is a checkout of EShapiro2/GLP (the commit to compare against, normally main); PAPERS, optional, a checkout of
its branch `papers`, against which the reports under papers/ are checked (without it they are skipped).  A report
sits at the GLP path of what it audits plus `.md` (CONTRIBUTING.md); a report whose path is gone has gone stale by a
rename or a move in GLP, or audits a file that was supplied and never was in GLP, though what it says of the commit
it records still stands.  Each line says which:

    programs/currencies/coins/GC.glp.md: renamed at GLP <commit>; now programs/currencies/coins/Coins.glp
        calculus/NAMES.txt records the rename and the new file exists: a confirmed rename, the report is moved.
    papers/X.pdf.md: absent at papers <commit>; no rename recorded
        nothing records a rename: check by hand (the file may have been supplied, not published) before moving.

A paper is a file, so a file under papers/ whose path minus `.md` has no extension (e.g.
papers/Villagers-review-2026-11-28.md) audits no path of the branch papers: it is a supplement to a report, and is
not listed.  (Elsewhere a report may audit a directory, e.g. cascade/Coins.md.)

A moved report leaves at its old path an alias page (CONTRIBUTING.md, "Keep reports at live paths"): its first line
is "Moved: <new report path> at GLP <commit>.", then one line a finding, holding each of that finding's old
anchors and a link to the same finding at the new path, so an old link <old path>#<finding anchor> still lands on
the finding.  A finding's anchors are its heading's (GitHub's slug) and the explicit ones, `<a id="cssn-9"></a>`,
written just above the heading or on it; the link goes to the explicit one where there is one.  An alias has no
finding heading, so it is no report.  Each alias must name a live report directly, each of its lines must link to
the finding it names, and each link in the audit's Markdown to <alias>#<fragment> must find that fragment among
the alias's anchors; otherwise it is listed:
    programs/gsc/GSN.glp.md: alias to a missing report programs/gsc/Groups.glp.md
    programs/gsc/A.glp.md: alias to an alias programs/gsc/B.glp.md (a chain); name the live report
    programs/gsc/GSN.glp.md: alias anchor #finding-3---x is no finding of programs/gsc/Groups.glp.md
    programs/gsc/GSN.glp.md: alias line of Finding 2 links to #finding-1---x, an anchor of Finding 1
    ISSUES.md: link programs/gsc/GSN.glp.md#cssn-9 finds no anchor of the alias
`--stub OLD NEW COMMIT`, run after `git mv OLD NEW`, writes the alias at OLD from the findings of NEW, and points
every alias that named OLD at NEW instead, keeping every anchor that alias had, so aliases never chain and an old
fragment survives any number of moves.

The index and the public files (SKIP) are no reports.  Exit 1 if any report is stale or any alias broken.
Standard library only.
"""
import os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {'README.md', 'REPORT-TEMPLATE.md', 'CONTRIBUTING.md', 'ISSUES.md'}   # as bin/status.py
SKIP_DIRS = {'bin', 'sections', 'docs'}

MOVED = re.compile(r'\AMoved:[ \t]*(\S+?)(?:[ \t]+at GLP[ \t]+(\S+?))?\.?[ \t]*$', re.M)
FINDING = re.compile(r'^## (Finding (\d+).*?)[ \t]*$', re.M)
ANCHOR = re.compile(r'<a id="([^"]+)"></a>')
ABOVE = re.compile(r'(?:[ \t]*(?:<a id="[^"]+"></a>[ \t]*)+\n(?:[ \t]*\n)*)+\Z')   # anchor lines just above a heading
ALIAS_LINE = re.compile(r'^((?:<a id="[^"]+"></a>)+)Finding (\d+): \[[^\]]*\]\([^)#]*#([^)]+)\)', re.M)
LINK = re.compile(r'\]\(([^)\s#]+\.md)#([^)\s]+)\)')


def slug(heading):
    """GitHub's anchor for a heading: lower case, punctuation other than '-' and '_' dropped, spaces to '-'."""
    return re.sub(r'[^\w\- ]', '', heading.strip().lower()).replace(' ', '-')


def findings(text):
    """[(number, [anchor, ...])] of a report's finding headings: the explicit anchors just above the heading or on
    it, then the heading's own."""
    out = []
    for m in FINDING.finditer(text):
        before = ABOVE.search(text[:m.start()])
        explicit = ANCHOR.findall(before.group(0)) if before else []
        explicit += [a for a in ANCHOR.findall(m.group(1)) if a not in explicit]
        head = slug(ANCHOR.sub('', m.group(1)))
        out.append((int(m.group(2)), explicit + [head] if head not in explicit else explicit))
    return out


def alias_lines(text):
    """[(number, [anchor, ...], linked fragment)] of an alias page's lines."""
    return [(int(m.group(2)), ANCHOR.findall(m.group(1)), m.group(3)) for m in ALIAS_LINE.finditer(text)]


def stub_target(text):
    """The report path an alias names, or None where the text is a report: an alias begins "Moved: <path>" and has
    no finding heading."""
    text = text.lstrip('﻿')
    m = MOVED.match(text)
    if m and not FINDING.search(text):
        return m.group(1).strip('`')
    return None


def alias(old, new, commit, report, kept=()):
    """The alias page at OLD for the report at NEW (both paths from the audit root), from the report's text; KEPT,
    the lines of an older alias at OLD, whose anchors are kept beside the report's."""
    rel = os.path.relpath(new, os.path.dirname(old) or '.').replace(os.sep, '/')
    lines = ['Moved: %s at GLP %s.' % (new.replace(os.sep, '/'), commit), '']
    old_anchors = {}
    for n, anchors, _ in kept:
        old_anchors.setdefault(n, []).extend(anchors)
    for n, anchors in findings(report):
        ids = anchors + [a for a in old_anchors.get(n, []) if a not in anchors]
        to = anchors[0]
        lines.append('%sFinding %d: [%s#%s](%s#%s)  ' % (''.join('<a id="%s"></a>' % a for a in ids), n,
                                                         new.replace(os.sep, '/'), to, rel, to))
    return '\n'.join(lines).rstrip() + '\n'


def reports(root):
    for d, dirs, files in os.walk(root):
        rel = os.path.relpath(d, root)
        dirs[:] = sorted(x for x in dirs if not x.startswith('.') and not (rel == '.' and x in SKIP_DIRS))
        for f in sorted(files):
            p = os.path.normpath(os.path.join(rel, f))
            if f.endswith('.md') and p not in SKIP:
                yield p, open(os.path.join(root, p), encoding='utf-8').read()


def stub(old, new, commit, root=ROOT):
    """Write the alias at OLD for the report at NEW; repoint the aliases that named OLD."""
    old, new = os.path.normpath(old), os.path.normpath(new)
    report = open(os.path.join(root, new), encoding='utf-8').read()
    if stub_target(report) is not None:
        sys.exit('%s is an alias, not a report' % new)
    open(os.path.join(root, old), 'w', encoding='utf-8').write(alias(old, new, commit, report))
    for p, text in reports(root):
        t = stub_target(text)
        if p != old and t is not None and os.path.normpath(t) == old:
            c = MOVED.match(text.lstrip('﻿')).group(2) or commit
            open(os.path.join(root, p), 'w', encoding='utf-8').write(alias(p, new, c, report, alias_lines(text)))
            print('%s: alias now names %s' % (p, new.replace(os.sep, '/')))
    return 0


def renames(glp):
    """Former name (lower case) -> file name now, from calculus/NAMES.txt's rows 'OLD | Name | File | term | row'."""
    out, p = {}, os.path.join(glp, 'calculus', 'NAMES.txt')
    if not os.path.exists(p):
        return out
    for line in open(p, encoding='utf-8'):
        cols = [c.strip() for c in line.split('|')]
        if len(cols) == 5 and cols[2]:
            for old in (cols[0], cols[4]):
                if old and old.lower() != cols[2].lower():
                    out[old.lower()] = cols[2]
    return out


def find(glp, name):
    for d, dirs, files in os.walk(glp):
        dirs[:] = [x for x in dirs if not x.startswith('.')]
        if name in files:
            return os.path.relpath(os.path.join(d, name), glp)
    return None


def head(repo):
    try:
        return subprocess.run(['git', '-C', repo, 'rev-parse', '--short=8', 'HEAD'],
                              capture_output=True, text=True).stdout.strip() or '?'
    except OSError:
        return '?'


def check_alias(root, p, text, target):
    """The problems of the alias P naming TARGET."""
    path = os.path.join(root, target)
    if not os.path.exists(path):
        return ['%s: alias to a missing report %s' % (p, target)]
    report = open(path, encoding='utf-8').read()
    if stub_target(report) is not None:
        return ['%s: alias to an alias %s (a chain); name the live report' % (p, target)]
    of = {a: n for n, anchors in findings(report) for a in anchors}
    out = []
    for n, anchors, to in alias_lines(text):
        if to not in of:
            out.append('%s: alias anchor #%s is no finding of %s' % (p, to, target))
        elif of[to] != n:
            out.append('%s: alias line of Finding %d links to #%s, an anchor of Finding %d' % (p, n, to, of[to]))
    if len(alias_lines(text)) != len(ANCHOR.findall(text)) and not alias_lines(text):
        out.append('%s: alias has anchors but no line "Finding N: [..](..#..)"' % p)
    return out


def check_links(root, aliases):
    """The links of the audit's Markdown to <alias>#<fragment> whose fragment is no anchor of the alias."""
    ids = {p: set(ANCHOR.findall(t)) for p, t in aliases.items()}
    out = []
    for d, dirs, files in os.walk(root):
        dirs[:] = sorted(x for x in dirs if not x.startswith('.'))
        for f in sorted(files):
            if not f.endswith('.md'):
                continue
            src = os.path.normpath(os.path.relpath(os.path.join(d, f), root))
            for m in LINK.finditer(open(os.path.join(d, f), encoding='utf-8').read()):
                to = os.path.normpath(os.path.join(os.path.dirname(src), m.group(1)))
                if to in ids and m.group(2) not in ids[to]:
                    out.append('%s: link %s#%s finds no anchor of the alias' % (src, to.replace(os.sep, '/'), m.group(2)))
    return out


def main(argv, root=ROOT):
    if len(argv) == 5 and argv[1] == '--stub':
        return stub(argv[2], argv[3], argv[4], root)
    if len(argv) < 2 or argv[1].startswith('-'):
        sys.exit(__doc__)
    glp, papers = argv[1], (argv[2] if len(argv) > 2 else None)
    heads = {glp: ('GLP', head(glp))}
    if papers:
        heads[papers] = ('papers', head(papers))
    names, bad, aliases = renames(glp), 0, {}
    for p, text in reports(root):
        target = stub_target(text)
        if target is not None:
            aliases[p] = text
            for line in check_alias(root, p, text, target):
                bad += 1
                print(line)
            continue
        artifact = p[:-3]
        if artifact.startswith('papers' + os.sep):
            if not papers or not os.path.splitext(artifact)[1]:
                continue                   # unchecked, or a supplement: a paper is a file, with an extension
            base = papers
        else:
            base = glp
        if os.path.exists(os.path.join(base, artifact)):
            continue
        bad += 1
        stem, ext = os.path.splitext(os.path.basename(artifact))
        guess, new = None, names.get(stem.lower())
        if new and base is glp:
            here = os.path.join(os.path.dirname(artifact), new + ext)
            guess = here if os.path.exists(os.path.join(glp, here)) else find(glp, new + ext)
        what, commit = heads[base]
        if guess:
            print('%s: renamed at %s %s; now %s' % (p, what, commit, guess))
        else:
            print('%s: absent at %s %s; no rename recorded' % (p, what, commit))
    for line in check_links(root, aliases):
        bad += 1
        print(line)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
