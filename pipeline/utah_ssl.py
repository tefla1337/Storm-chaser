"""TLS for weather.utah.edu, shared by fetch_plumes.py and fetch_utah_text.py.

The site chains leaf -> InCommon Intermediate CA - DVG2C -> emSign Root TLS CA - G1 (cross-signed by
emSign Root CA - G1). From Dec 17 2026 ~17:11Z GitHub's runners stopped trusting that root, as the cloud
workspace had earlier (pipeline/utah_get.sh). context() is the normal default context plus that one root
(pipeline/certs/emsign-root-ca-g1.pem); verification and hostname checks stay on. Use it for
weather.utah.edu requests only.

note_failure() makes a failure visible: when the env var UTAH_FAILURES names a file (plumes.yml sets it,
outside the archive), each SSL or connection failure is appended there, and the workflow's last step fails
the job after the publish. An HTTP answer (404 for a run not posted yet, or any other status) is not
recorded: the site was reached.
"""
import functools
import os
import pathlib
import ssl
import urllib.error

CA_FILE = pathlib.Path(__file__).resolve().parent / "certs" / "emsign-root-ca-g1.pem"


@functools.lru_cache(maxsize=1)
def context():
    ctx = ssl.create_default_context()
    ctx.load_verify_locations(cafile=str(CA_FILE))
    return ctx


def is_connection_failure(exc):
    """True for SSL, DNS, refused, reset and timeout errors; False for an HTTP status or anything else."""
    if isinstance(exc, urllib.error.HTTPError):
        return False
    return isinstance(exc, OSError)  # URLError, ssl.SSLError, TimeoutError, ConnectionError are all OSError


def note_failure(exc, url):
    """Record a connection-level failure for the workflow's final check. Returns True if recorded."""
    if not is_connection_failure(exc):
        return False
    path = os.environ.get("UTAH_FAILURES")
    if path:
        with open(path, "a") as f:
            f.write(f"{url}: {type(exc).__name__}: {str(exc)[:160]}\n")
    return True
