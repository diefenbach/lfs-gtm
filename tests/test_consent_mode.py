"""Google Consent Mode v2: the default and every update carry all four signals Google requires."""

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest
from django.template import Context, Template
from django.test import override_settings

CONSENT_JS = Path(__file__).resolve().parent.parent / "src/lfs_gtm/static/lfs_gtm/lfs_gtm_consent.js"

# Runs lfs_gtm_consent.js with a minimal browser stand-in, sends one lfs:consent-changed event (argv[2] as its
# detail), and prints the gtag() calls as JSON.
HARNESS = r"""
const fs = require('fs');
const vm = require('vm');
const calls = [];
const listeners = {};
const sandbox = {
    document: {cookie: '', addEventListener: (name, fn) => { listeners[name] = fn; }},
    location: {hostname: 'www.example.com', pathname: '/'},
    gtag: (...args) => calls.push(args),
};
sandbox.window = sandbox;
vm.runInNewContext(fs.readFileSync(process.argv[1], 'utf8'), sandbox);
listeners['lfs:consent-changed']({detail: JSON.parse(process.argv[2])});
console.log(JSON.stringify(calls));
"""


def consent_updates(analytics: bool, advertising: bool) -> list[dict[str, str]]:
    """Return what lfs_gtm_consent.js passes to gtag('consent', 'update', …) for a banner choice."""
    if not shutil.which("node"):
        pytest.skip("node is not installed")
    detail = json.dumps({"analytics": analytics, "advertising": advertising})
    out = subprocess.run(["node", "-e", HARNESS, str(CONSENT_JS), detail], capture_output=True, text=True, check=True)
    return [args[2] for args in json.loads(out.stdout) if args[:2] == ["consent", "update"]]


@pytest.mark.django_db
def test_default_denies_user_data_and_personalisation_for_ads():
    with override_settings(GTM_ID="GTM-UNITTEST"):
        html = Template("{% load lfs_gtm_tags %}{% gtm_script %}").render(Context())
    default = dict(re.findall(r"'(\w+)': '(granted|denied)'", html))

    assert default["ad_storage"] == "denied"
    assert default["ad_user_data"] == "denied"
    assert default["ad_personalization"] == "denied"


def test_accepting_advertising_grants_all_ad_signals():
    [update] = consent_updates(analytics=False, advertising=True)

    assert update == {
        "analytics_storage": "denied",
        "ad_storage": "granted",
        "ad_user_data": "granted",
        "ad_personalization": "granted",
    }


def test_rejecting_advertising_denies_all_ad_signals():
    [update] = consent_updates(analytics=True, advertising=False)

    assert update == {
        "analytics_storage": "granted",
        "ad_storage": "denied",
        "ad_user_data": "denied",
        "ad_personalization": "denied",
    }
