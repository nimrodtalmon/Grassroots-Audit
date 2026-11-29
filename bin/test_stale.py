#!/usr/bin/env python3
"""test_stale.py --- bin/stale.py and bin/status.py on a fixture (PR #27 and its two reviews): the public files and
supplements are no reports; a moved report's alias keeps each old finding anchor, linked to the same finding at the
new path, and counts for no report and no finding; an alias must name a live report directly (a missing report, a
chain or a cycle is listed); a confirmed rename is told apart from a file nothing records.

    python3 -I bin/test_stale.py      prints "ok N" and exits 0, or names the first failure and exits 1
Standard library only.
"""
import contextlib, io, os, shutil, subprocess, sys, tempfile
BIN = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BIN)
import stale

REPORT = ("# Report\n\nGLP commit: abc12345\nDate: 2026-11-28\n\n## Finding 1 - Withdraw, unchecked\n\n### Answer\n\n"
          "## Finding 2 — a count\n\n### Answer\n\nSee: x\n")
OLD1, OLD2 = 'finding-1---withdraw-unchecked', 'finding-2--a-count'   # GitHub's anchors of the two headings


def write(root, rel, text):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(text)


def read(root, rel):
    return open(os.path.join(root, rel), encoding='utf-8').read()


def run(root, *args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = stale.main(['stale.py'] + list(args), root=root)
    return code, out.getvalue()


def status(audit):
    os.makedirs(os.path.join(audit, 'bin'), exist_ok=True)
    os.makedirs(os.path.join(audit, 'sections'), exist_ok=True)
    shutil.copy(os.path.join(BIN, 'status.py'), os.path.join(audit, 'bin', 'status.py'))
    r = subprocess.run([sys.executable, '-I', os.path.join(audit, 'bin', 'status.py')], capture_output=True, text=True)
    return r.stdout.strip() + r.stderr, read(audit, 'sections/status-table.tex')


def main():
    tmp = tempfile.mkdtemp()
    n = 0
    try:
        audit, glp = os.path.join(tmp, 'audit'), os.path.join(tmp, 'glp')
        write(glp, 'programs/gsc/Groups.glp', '')
        write(glp, 'calculus/NAMES.txt', 'GC | Coins | Coins | coins | GC\n')
        write(glp, 'programs/currencies/Coins.glp', '')
        for f in ('README.md', 'REPORT-TEMPLATE.md', 'CONTRIBUTING.md', 'ISSUES.md'):
            write(audit, f, '# not a report\n')
        write(audit, 'papers/Villagers-review-2026-11-28.md', '# a supplement\n')
        write(audit, 'cascade/Groups.md', '# a report on a directory\n')
        os.makedirs(os.path.join(glp, 'cascade', 'Groups'))
        os.makedirs(os.path.join(tmp, 'papers'))
        # a report moved from GSN.glp.md to Groups.glp.md, its alias written by --stub
        write(audit, 'programs/gsc/Groups.glp.md', 'Moved: programs/gsc/GSN.glp.md to programs/gsc/Groups.glp at GLP abc12345\n\n' + REPORT)
        code, out = run(audit, '--stub', 'programs/gsc/GSN.glp.md', 'programs/gsc/Groups.glp.md', 'abc12345')
        assert code == 0, out
        a = read(audit, 'programs/gsc/GSN.glp.md')

        n += 1                             # 1. an old fragment lands on its finding at the new path
        for anchor in (OLD1, OLD2):
            assert '<a id="%s"></a>' % anchor in a and '(Groups.glp.md#%s)' % anchor in a, a
        assert stale.slug('Finding 1 - Withdraw, unchecked') == OLD1 and {x for _, x in stale.findings(REPORT)} == {OLD1, OLD2}

        code, out = run(audit, glp, os.path.join(tmp, 'papers'))   # 2. public files, a supplement and a sound alias are not listed
        n += 1
        assert code == 0 and out == '', ('listed', code, out)

        r, table = status(audit)           # 3. the alias counts for no report and no finding (status.py lists the
        n += 1                             #    supplement as before, with no finding)
        assert r == '3 reports, 2 findings, 1 unanswered', r
        assert 'Groups.glp' in table and 'GSN.glp' not in table and 'Villagers' in table, table

        write(audit, 'programs/gsc/GSN.glp.md', a.replace(OLD2, 'finding-3--gone'))
        code, out = run(audit, glp)        # 4. an anchor that is no finding of the report is listed
        n += 1
        assert code == 1 and 'programs/gsc/GSN.glp.md: alias anchor #finding-3--gone is no finding' in out, out
        write(audit, 'programs/gsc/GSN.glp.md', a)

        write(audit, 'programs/gsc/A.glp.md', 'Moved: programs/gsc/B.glp.md at GLP abc12345.\n')
        write(audit, 'programs/gsc/B.glp.md', 'Moved: programs/gsc/A.glp.md at GLP abc12345.\n')
        code, out = run(audit, glp)        # 5. a cycle A -> B -> A is listed, both ends
        n += 1
        assert code == 1 and 'A.glp.md: alias to an alias programs/gsc/B.glp.md' in out \
            and 'B.glp.md: alias to an alias programs/gsc/A.glp.md' in out, out
        os.remove(os.path.join(audit, 'programs/gsc/A.glp.md'))
        os.remove(os.path.join(audit, 'programs/gsc/B.glp.md'))

        # 6. the report moves again: --stub repoints the older alias, so no chain forms
        write(glp, 'programs/gsc/Groups2.glp', '')
        os.rename(os.path.join(audit, 'programs/gsc/Groups.glp.md'), os.path.join(audit, 'programs/gsc/Groups2.glp.md'))
        code, out = run(audit, '--stub', 'programs/gsc/Groups.glp.md', 'programs/gsc/Groups2.glp.md', 'def67890')
        n += 1
        assert 'programs/gsc/GSN.glp.md: alias now names programs/gsc/Groups2.glp.md' in out, out
        a = read(audit, 'programs/gsc/GSN.glp.md')
        assert a.startswith('Moved: programs/gsc/Groups2.glp.md at GLP abc12345.') and '(Groups2.glp.md#%s)' % OLD1 in a, a
        code, out = run(audit, glp)
        assert code == 0 and out == '', out

        os.remove(os.path.join(audit, 'programs/gsc/Groups2.glp.md'))
        code, out = run(audit, glp)        # 7. an alias to a missing report is listed
        n += 1
        assert code == 1 and 'programs/gsc/Groups.glp.md: alias to a missing report programs/gsc/Groups2.glp.md' in out, out
        for f in ('GSN', 'Groups'):
            os.remove(os.path.join(audit, 'programs/gsc/%s.glp.md' % f))

        write(audit, 'programs/currencies/GC.glp.md', REPORT)
        write(audit, 'programs/gsc/Old.glp.md', REPORT)
        write(audit, 'cascade/Old.md', REPORT)
        code, out = run(audit, glp)        # 8. a confirmed rename is told apart from a file nothing records
        n += 1
        assert code == 1 and 'programs/currencies/GC.glp.md: renamed at GLP' in out \
            and 'now programs/currencies/Coins.glp' in out and 'programs/gsc/Old.glp.md: absent at GLP' in out \
            and 'no rename recorded' in out and 'cascade/Old.md: absent at GLP' in out, out
    except AssertionError as e:
        print('FAIL', e)
        return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('ok', n)
    return 0


if __name__ == '__main__':
    sys.exit(main())
