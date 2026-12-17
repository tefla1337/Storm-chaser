#!/usr/bin/env python3
"""Tests for utah_ssl.py and its use in fetch_plumes.py / fetch_utah_text.py (run: python3 pipeline/test_utah_ssl.py)."""
import email.message
import os, ssl, sys, tempfile, urllib.error
sys.path.insert(0, os.path.dirname(__file__))
import utah_ssl
import fetch_plumes
import fetch_utah_text

# the context is the normal default one plus the emSign root, with verification and hostname checks on
ctx = utah_ssl.context()
assert ctx.verify_mode == ssl.CERT_REQUIRED and ctx.check_hostname
subjects = [dict(x[0] for x in c["subject"]) for c in ctx.get_ca_certs()]
assert any(s.get("commonName") == "emSign Root CA - G1" for s in subjects), subjects
assert utah_ssl.context() is ctx  # built once

ssl_err = ssl.SSLCertVerificationError(1, "[SSL: CERTIFICATE_VERIFY_FAILED] unable to get local issuer certificate")
url_ssl = urllib.error.URLError(ssl_err)  # what urlopen raises for a failed handshake
http404 = urllib.error.HTTPError("https://weather.utah.edu/x.png", 404, "Not Found", email.message.Message(), None)
http500 = urllib.error.HTTPError("https://weather.utah.edu/x.png", 500, "Error", email.message.Message(), None)

# SSL and connection errors count; an HTTP answer (404 not posted yet, or any status) and parse errors don't
assert utah_ssl.is_connection_failure(url_ssl) and utah_ssl.is_connection_failure(ssl_err)
assert utah_ssl.is_connection_failure(TimeoutError()) and utah_ssl.is_connection_failure(ConnectionResetError())
assert not utah_ssl.is_connection_failure(http404) and not utah_ssl.is_connection_failure(http500)
assert not utah_ssl.is_connection_failure(ValueError("no initialization time on the Alta page"))

with tempfile.TemporaryDirectory() as tmp:
    marker = os.path.join(tmp, "utah-failures.txt")
    os.environ["UTAH_FAILURES"] = marker

    def raising(exc):
        def urlopen(req, timeout=None, context=None):
            assert context is utah_ssl.context(), "weather.utah.edu fetch without the emSign context"
            raise exc
        return urlopen

    real = fetch_plumes.urllib.request.urlopen
    try:
        # fetch_plumes.fetch: a 404 leaves no marker, an SSL failure writes one
        fetch_plumes.urllib.request.urlopen = raising(http404)
        assert fetch_plumes.fetch("https://weather.utah.edu/a.png") == (None, None)
        assert not os.path.exists(marker)
        fetch_plumes.urllib.request.urlopen = raising(url_ssl)
        assert fetch_plumes.fetch("https://weather.utah.edu/a.png") == (None, None)
        assert "CERTIFICATE_VERIFY_FAILED" in open(marker).read()
        os.remove(marker)

        # fetch_utah_text: a 404 on both pages leaves no marker; SSL failures mark both URLs
        archive = os.path.join(tmp, "archive")
        sys.argv = ["fetch_utah_text.py", archive]
        fetch_utah_text.urllib.request.urlopen = raising(http404)
        fetch_utah_text.main()
        assert not os.path.exists(marker)
        fetch_utah_text.urllib.request.urlopen = raising(url_ssl)
        fetch_utah_text.main()
        lines = open(marker).read().splitlines()
        assert len(lines) == 2 and lines[0].startswith(fetch_utah_text.ALTA_URL) and lines[1].startswith(fetch_utah_text.LAKE_URL), lines
        assert not os.path.exists(os.path.join(archive, "utah-failures.txt"))  # never inside the archive
    finally:
        fetch_plumes.urllib.request.urlopen = real
        del os.environ["UTAH_FAILURES"]

print("ok")
