"""
One place that knows how to reach Fabrioza's four analytics sources.

WHY THIS FILE EXISTS
--------------------
Search Console, GA4, Bing Webmaster and Clarity each authenticate in a
DIFFERENT way, and three of the four cannot be reached by "logging in to
Google in a browser" at all. That misunderstanding cost this project weeks:
the owner was repeatedly asked to sign in to a browser, which does nothing,
because the tooling uses service accounts and API keys instead.

  Search Console  Google service account. Needs a one-time GRANT on the
                  property by its owner (fabriozadotcom@gmail.com). The key
                  already exists and already authenticates - sites.list
                  returns HTTP 200 with {} , which means "valid credential,
                  nothing granted", NOT "broken credential".

  GA4             SAME service account, but TWO steps: the Analytics Admin
                  API must be ENABLED in Cloud project storehouse360
                  (988305563372), and the account granted Viewer on the
                  property. Measured 1 Jan 2027: the API was disabled.

  Bing Webmaster  NOT Google at all. An API key generated inside Bing
                  Webmaster Tools. No service account, no OAuth.

  Clarity         NOT Google either. A Data Export API token generated in
                  the Clarity project settings.

So there is no single login that unlocks all four, and anybody who assumes
there is will keep sending the owner back to a browser for nothing.

WHERE THE SECRETS LIVE
----------------------
Never in this repo. The repo already carries one committed credential (the
VPS root password, in git history) and must not gain another.

  C:/Users/PCL/.claude/secrets/fabrioza-gsc-service-account.json   (Google)
  C:/Users/PCL/.claude/secrets/fabrioza-apis.env                   (the rest)

EVERY SOURCE FAILS SOFT. A missing key or an ungranted property returns a
status row, never an exception - so a daily report still renders for the
three that work when the fourth is not set up yet. A report that refuses to
run because one source is missing is a report nobody reads.
"""

import json
import os
import pathlib
import datetime as _dt

SECRETS = pathlib.Path("C:/Users/PCL/.claude/secrets")
GSC_KEY = SECRETS / "fabrioza-gsc-service-account.json"
API_ENV = SECRETS / "fabrioza-apis.env"

SITE = "sc-domain:fabrioza.com"
SITE_PLAIN = "https://fabrioza.com"
CLARITY_PROJECT = "ze5wn6at0r"
GA4_MEASUREMENT = "G-714NBVRE2V"


class Result:
    """What one source returned, or why it could not be reached.

    `ok` False with `action` set means a human must do something once;
    `ok` False with `action` None means a transient failure worth retrying.
    Keeping those apart stops a one-time setup step being reported every
    day as if it were a new outage.
    """

    def __init__(self, source, ok, rows=None, note="", action=None):
        self.source = source
        self.ok = ok
        self.rows = rows or []
        self.note = note
        self.action = action

    def __repr__(self):
        return f"<{self.source} ok={self.ok} rows={len(self.rows)}>"


def load_env():
    """Read KEY=VALUE from the secrets env file. Missing file is not an error."""
    env = {}
    if not API_ENV.exists():
        return env
    for line in API_ENV.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env


def _google_token(scopes):
    from google.oauth2 import service_account
    import google.auth.transport.requests as gatr

    info = json.loads(GSC_KEY.read_text(encoding="utf-8"))
    creds = service_account.Credentials.from_service_account_info(info, scopes=scopes)
    creds.refresh(gatr.Request())
    return creds.token, info["client_email"]


def _dates(days):
    end = _dt.date.today() - _dt.timedelta(days=3)      # GSC finalises ~3 days back
    start = end - _dt.timedelta(days=days - 1)
    return start.isoformat(), end.isoformat()


# --------------------------------------------------------------------------
# 1. Google Search Console
# --------------------------------------------------------------------------
def search_console(days=28, limit=25):
    import requests

    if not GSC_KEY.exists():
        return Result("Search Console", False, note="service-account key file missing",
                      action=f"restore {GSC_KEY}")
    try:
        token, sa_email = _google_token(
            ["https://www.googleapis.com/auth/webmasters.readonly"])
    except Exception as e:
        return Result("Search Console", False, note=f"credential rejected: {e}")

    hdr = {"Authorization": f"Bearer {token}"}
    start, end = _dates(days)

    r = requests.post(
        f"https://searchconsole.googleapis.com/webmasters/v3/sites/"
        f"{requests.utils.quote(SITE, safe='')}/searchAnalytics/query",
        headers=hdr,
        json={"startDate": start, "endDate": end,
              "dimensions": ["query"], "rowLimit": limit},
        timeout=60)

    if r.status_code == 403:
        # The discriminating case. A 403 HERE, with sites.list returning 200,
        # means the credential is fine and only the grant is missing.
        return Result("Search Console", False,
                      note="authenticated, but no access to the property",
                      action=f"In Search Console -> fabrioza.com -> Settings -> "
                             f"Users and permissions -> Add user -> {sa_email} "
                             f"-> permission Full")
    if r.status_code != 200:
        return Result("Search Console", False, note=f"HTTP {r.status_code}: {r.text[:200]}")

    rows = []
    for row in r.json().get("rows", []):
        rows.append({
            "query": row["keys"][0],
            "clicks": row.get("clicks", 0),
            "impressions": row.get("impressions", 0),
            "ctr": round(row.get("ctr", 0) * 100, 2),
            "position": round(row.get("position", 0), 1),
        })
    return Result("Search Console", True, rows, note=f"{start} to {end}")


# --------------------------------------------------------------------------
# 2. Google Analytics 4
# --------------------------------------------------------------------------
def ga4(days=28, limit=25):
    import requests

    env = load_env()
    prop = env.get("GA4_PROPERTY_ID", "").strip()

    if not GSC_KEY.exists():
        return Result("GA4", False, note="service-account key file missing")
    try:
        token, sa_email = _google_token(
            ["https://www.googleapis.com/auth/analytics.readonly"])
    except Exception as e:
        return Result("GA4", False, note=f"credential rejected: {e}")
    hdr = {"Authorization": f"Bearer {token}"}

    # No property id yet: ask GA4 which ones this account can see. That call
    # also surfaces the "API not enabled" case, which is a different fix from
    # "not granted" and must not be reported as the same thing.
    if not prop:
        r = requests.get(
            "https://analyticsadmin.googleapis.com/v1beta/accountSummaries",
            headers=hdr, timeout=60)
        if r.status_code == 403 and "has not been used in project" in r.text:
            return Result("GA4", False, note="Analytics Admin API is disabled",
                          action="Enable it once: https://console.developers.google.com"
                                 "/apis/api/analyticsadmin.googleapis.com/overview"
                                 "?project=988305563372")
        if r.status_code != 200:
            return Result("GA4", False, note=f"HTTP {r.status_code}: {r.text[:200]}")
        props = []
        for acc in r.json().get("accountSummaries", []):
            for p in acc.get("propertySummaries", []):
                props.append(f"{p.get('property')} = {p.get('displayName')}")
        if not props:
            return Result("GA4", False, note="authenticated, but no properties granted",
                          action=f"In GA4 Admin -> Property Access Management -> add "
                                 f"{sa_email} as Viewer on the {GA4_MEASUREMENT} property")
        return Result("GA4", False, note="property id not chosen yet",
                      action="Put one of these in fabrioza-apis.env as "
                             "GA4_PROPERTY_ID (digits only): " + "; ".join(props))

    start, end = _dates(days)
    r = requests.post(
        f"https://analyticsdata.googleapis.com/v1beta/properties/{prop}:runReport",
        headers=hdr,
        json={"dateRanges": [{"startDate": start, "endDate": end}],
              "dimensions": [{"name": "sessionDefaultChannelGroup"}],
              "metrics": [{"name": "sessions"}, {"name": "activeUsers"},
                          {"name": "keyEvents"}],
              "limit": limit},
        timeout=60)
    if r.status_code != 200:
        return Result("GA4", False, note=f"HTTP {r.status_code}: {r.text[:200]}")

    rows = []
    for row in r.json().get("rows", []):
        rows.append({
            "channel": row["dimensionValues"][0]["value"],
            "sessions": int(row["metricValues"][0]["value"]),
            "users": int(row["metricValues"][1]["value"]),
            "key_events": int(float(row["metricValues"][2]["value"])),
        })
    return Result("GA4", True, rows, note=f"{start} to {end}")


# --------------------------------------------------------------------------
# 3. Bing Webmaster Tools
# --------------------------------------------------------------------------
def bing():
    import requests

    key = load_env().get("BING_API_KEY", "").strip()
    if not key:
        return Result("Bing Webmaster", False, note="no API key set",
                      action="Bing Webmaster Tools -> Settings -> API access -> "
                             "API Key -> generate, then save it into "
                             f"{API_ENV} as BING_API_KEY=...")

    r = requests.get("https://ssl.bing.com/webmaster/api.svc/json/GetRankAndTrafficStats",
                     params={"apikey": key, "siteUrl": SITE_PLAIN}, timeout=60)
    if r.status_code != 200:
        return Result("Bing Webmaster", False, note=f"HTTP {r.status_code}: {r.text[:200]}")
    try:
        data = r.json().get("d") or []
    except Exception:
        return Result("Bing Webmaster", False, note=f"unparsable: {r.text[:200]}")

    rows = []
    for d in data[-14:]:
        rows.append({"date": d.get("Date"), "clicks": d.get("Clicks"),
                     "impressions": d.get("Impressions")})
    return Result("Bing Webmaster", True, rows, note="last 14 reported days")


# --------------------------------------------------------------------------
# 4. Microsoft Clarity
# --------------------------------------------------------------------------
def clarity(days=3):
    import requests

    token = load_env().get("CLARITY_TOKEN", "").strip()
    if not token:
        return Result("Clarity", False, note="no API token set",
                      action="Clarity -> Settings -> Data Export -> generate "
                             f"an API token, then save it into {API_ENV} "
                             "as CLARITY_TOKEN=...")

    # Clarity's export API caps the window at 3 days. Asking for more is a
    # 400, not a truncated answer.
    r = requests.get("https://www.clarity.ms/export-data/api/v1/project-live-insights",
                     headers={"Authorization": f"Bearer {token}"},
                     params={"numOfDays": min(days, 3)}, timeout=60)
    if r.status_code != 200:
        return Result("Clarity", False, note=f"HTTP {r.status_code}: {r.text[:200]}")
    try:
        data = r.json()
    except Exception:
        return Result("Clarity", False, note=f"unparsable: {r.text[:200]}")

    rows = []
    for metric in data if isinstance(data, list) else []:
        name = metric.get("metricName")
        for info in metric.get("information", []) or []:
            rows.append({"metric": name, **{k: v for k, v in info.items()}})
    return Result("Clarity", True, rows, note=f"last {min(days,3)} days")


ALL = [("Search Console", search_console), ("GA4", ga4),
       ("Bing Webmaster", bing), ("Clarity", clarity)]
