import json


def test_report_without_terminal(testdir):
    testdir.makepyfile("""
        import pytest

        def test_pass():
            pass

        def test_fail():
            pytest.fail("expected failure")

        @pytest.mark.xfail
        def test_xfail():
            assert False
    """)
    result = testdir.runpytest('-p', 'no:terminal', '--json-report')
    assert result.ret == 1
    with open(str(testdir.tmpdir / '.report.json')) as f:
        report = json.load(f)
    assert report['summary'] == {
        'passed': 1, 'failed': 1, 'xfailed': 1, 'total': 3, 'collected': 3,
    }


def test_custom_status_without_terminal(testdir):
    testdir.makeconftest("""
        import pytest

        @pytest.hookimpl(tryfirst=True)
        def pytest_report_teststatus(report):
            if report.when == 'call':
                return 'custom', 'C', 'CUSTOM'
    """)
    testdir.makepyfile("def test_pass(): pass")
    result = testdir.runpytest('-p', 'no:terminal', '--json-report')
    assert result.ret == 0
    with open(str(testdir.tmpdir / '.report.json')) as f:
        report = json.load(f)
    assert report['tests'][0]['outcome'] == 'custom'
