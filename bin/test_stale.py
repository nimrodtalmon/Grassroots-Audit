#!/usr/bin/env python3
"""test_stale.py --- bin/stale.py and bin/status.py on a fixture (PR #27 and its two reviews): the public files and
supplements are no reports; a moved report's alias keeps each old finding anchor, linked to the same finding at the
new path, and counts for no report and no finding; an alias must name a live report directly (a missing report, a
chain or a cycle is listed); a confirmed rename is told apart from a file nothing records; an explicit finding
anchor (<a id="cssn-9"></a>, as papers/CSSN.pdf.md has and ISSUES.md links to) is kept on the alias, a link to an
alias fragment it lacks is listed, and the fragment survives a second move.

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
        assert stale.slug('Finding 1 - Withdraw, unchecked') == OLD1 and [a for _, x in stale.findings(REPORT) for a in x] == [OLD1, OLD2]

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

        for f in ('programs/currencies/GC.glp.md', 'programs/gsc/Old.glp.md', 'cascade/Old.md'):
            os.remove(os.path.join(audit, f))
        # 9. explicit finding anchors (the third review, on d3b5fd2: ISSUES.md links papers/CSSN.pdf.md#cssn-9)
        write(glp, 'programs/cssn/Kids.glp', '')
        write(audit, 'programs/cssn/Kids.glp.md', REPORT.replace('## Finding 2', '<a id="cssn-2"></a>\n\n## Finding 2'))
        write(audit, 'ISSUES.md', '| [CSSN #2](programs/cssn/Children.glp.md#cssn-2) |\n')
        code, out = run(audit, '--stub', 'programs/cssn/Children.glp.md', 'programs/cssn/Kids.glp.md', 'abc12345')
        n += 1
        a = read(audit, 'programs/cssn/Children.glp.md')
        assert '<a id="cssn-2"></a><a id="%s"></a>Finding 2: ' % OLD2 in a and '(Kids.glp.md#cssn-2)' in a, a
        code, out = run(audit, glp)
        assert code == 0 and out == '', out
        write(audit, 'programs/cssn/Children.glp.md', a.replace('<a id="cssn-2"></a>', ''))
        code, out = run(audit, glp)        #    an alias without it: the issue index's link is listed
        assert code == 1 and 'ISSUES.md: link programs/cssn/Children.glp.md#cssn-2 finds no anchor of the alias' in out, out
        write(audit, 'programs/cssn/Children.glp.md', a)
        # the report moves again with its heading reworded: both old fragments of the first alias are kept
        write(glp, 'programs/cssn/Kin.glp', '')
        write(audit, 'programs/cssn/Kin.glp.md', read(audit, 'programs/cssn/Kids.glp.md').replace('a count', 'a count, reworded'))
        os.remove(os.path.join(audit, 'programs/cssn/Kids.glp.md'))
        code, out = run(audit, '--stub', 'programs/cssn/Kids.glp.md', 'programs/cssn/Kin.glp.md', 'def67890')
        a = read(audit, 'programs/cssn/Children.glp.md')
        assert '<a id="cssn-2"></a>' in a and '<a id="%s"></a>' % OLD2 in a and '(Kin.glp.md#cssn-2)' in a, a
        code, out = run(audit, glp)
        assert code == 0 and out == '', out
        write(audit, 'ISSUES.md', '# not a report\n')
    except AssertionError as e:
        print('FAIL', e)
        return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('ok', n)
    return 0


if __name__ == '__main__':
    sys.exit(main())
