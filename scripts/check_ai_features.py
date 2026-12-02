#!/usr/bin/env python3
"""Check (and optionally build an OPT_OUT spec for) Meta Advantage+ creative AI features.

Modes:
  --ads <id> [<id> ...]   read each ad's creative and list every feature that is not OPT_OUT
  --adset <id>            same, for every ad in an ad set
  --spec-from <ad id>     print a degrees_of_freedom_spec with every feature key found on that
                          ad's creative set to OPT_OUT, ready to pass when creating new creatives

Exit code 1 if any checked ad has a feature switched on, or returned no feature spec. Token: env META_ACCESS_TOKEN.
Standard library only. Read-only: this script never writes to the account.
"""
import argparse, json, os, sys, urllib.error, urllib.parse, urllib.request

GRAPH = "https://graph.facebook.com/%s/" % os.environ.get("META_API_VERSION", "v21.0")
# Old umbrella keys that the API refuses on new creatives. Drop them from copied specs.
REFUSED = ("standard_enhancements",)


def get(token, path, **params):
    params["access_token"] = token
    url = GRAPH + path + "?" + urllib.parse.urlencode(params)
    try:
        return json.load(urllib.request.urlopen(url, timeout=60))
    except urllib.error.HTTPError as e:
        sys.exit(f"ERROR {path}: {e.read().decode(errors='replace')[:300]}")


def features(ad):
    spec = ((ad.get("creative") or {}).get("degrees_of_freedom_spec") or {}).get("creative_features_spec") or {}
    return spec


def check(token, ad_ids):
    bad = 0
    for i in ad_ids:
        ad = get(token, i, fields="name,effective_status,creative{id,degrees_of_freedom_spec}")
        spec = features(ad)
        on = sorted(k for k, v in spec.items() if v.get("enroll_status") != "OPT_OUT")
        status = "OK, all off" if not on else "ON: " + ", ".join(on)
        if not spec:
            status = "no feature spec returned (check in Ads Manager)"
        print(f"{i} {ad.get('name','')!r} [{ad.get('effective_status')}] {len(spec)} features: {status}")
        bad += bool(on) or not spec  # an unreadable spec is not a pass
    return bad


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--ads", nargs="+", help="ad ids to check")
    g.add_argument("--adset", help="ad set id: check every ad in it")
    g.add_argument("--spec-from", help="ad id to copy the feature list from")
    a = p.parse_args()
    token = os.environ.get("META_ACCESS_TOKEN") or sys.exit("ERROR: set META_ACCESS_TOKEN")

    if a.spec_from:
        spec = features(get(token, a.spec_from, fields="creative{degrees_of_freedom_spec}"))
        if not spec:
            sys.exit("ERROR: ad %s returned no feature spec. Pick another live ad that was made with "
                     "Advantage+ creative options, or use the core key list in SKILL.md." % a.spec_from)
        off = {k: {"enroll_status": "OPT_OUT"} for k in spec if not k.startswith(REFUSED)}
        dropped = [k for k in spec if k.startswith(REFUSED)]
        print(json.dumps({"creative_features_spec": off}, indent=1))
        print(f"# {len(off)} features set to OPT_OUT; dropped {dropped or 'none'}", file=sys.stderr)
        return
    ids = a.ads or [x["id"] for x in get(token, a.adset + "/ads", fields="id", limit=200).get("data", [])]
    sys.exit(1 if check(token, ids) else 0)


if __name__ == "__main__":
    main()
