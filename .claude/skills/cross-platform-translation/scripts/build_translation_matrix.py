#!/usr/bin/env python3
"""Build the Android-vs-iOS translation matrix (one .xlsx per feature) for docs/translations/.

Read-only against the product repos. Usage (from the hub root, with openpyxl installed):
    python3 .claude/skills/cross-platform-translation/scripts/build_translation_matrix.py [--out docs/translations]
"""
import argparse, collections, datetime, glob, json, os, plistlib, re, xml.etree.ElementTree as ET

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

# --- Languages: (label, Android values-* suffix, iOS locale) --------------------------------------
LANGS = [("English", "", "en"), ("Portuguese (pt-BR)", "pt", "pt"), ("Spanish", "es", "es"),
         ("French", "fr", "fr"), ("Dutch", "nl", "nl-NL"), ("German", "de", "de-DE"),
         ("Italian", "it", "it-IT"), ("Norwegian", "nb", "nb-NO")]
LANG_CODES = [l[2] for l in LANGS]
PROTECTED = ["Hazard Assistant", "Toolbox Talk", "QuickCheck", "Empower", "ISNetworld", "ISN", "VisitPass"]
# Product/platform names that may legitimately stay identical to English (never flagged as "not translated").
KEEP_AS_IS = PROTECTED + ["Touch ID", "Face ID", "AI", "PDF", "QR", "OK", "ID"]
PT_PT_MARKERS = ["ecrã", "ficheiro", "telemóvel", "utilizador", "descarregar", "registo", "equipa ", " a carregar"]

# --- Features ------------------------------------------------------------------------------------
FEATURES = {
    "login-onboarding": "Login & Onboarding", "trouble-logging-in": "Trouble Logging In", "home": "Home",
    "connections-companies": "Connections & Companies", "isn-id-wallet": "ISN ID & Wallet",
    "documents": "Documents", "quick-check": "QuickCheck", "training": "Training & LMS",
    "worker-forms": "Worker Forms", "hazard-assistant": "Hazard Assistant", "toolbox-talks": "Toolbox Talks",
    "acknowledgements-written-programs": "Acknowledgements & Written Programs",
    "bulletin-board": "Bulletin Board", "visitor-management": "Visitor Management (VMS)",
    "profile-account": "Profile & Account", "settings-security-permissions": "Settings, Security & Permissions",
    "notifications": "Notifications", "common": "Common, Dialogs & Errors", "developer-options": "Developer Options",
}
ANDROID_REGIONS = {
    "login-onboarding": ["Get Started", "Login", "Enter ISN-ID", "Find ISN-ID", "Check Your Email", "Email Verification",
                         "Account Reactivation", "Terms and Conditions"],
    "trouble-logging-in": ["Trouble Logging In"],
    "home": ["Home Screen", "Home Screen - My Companies Section", "Home Screen - My Forms Section",
             "Home Screen - My Trainings Section", "Home Screen - Recent Documents Section", "Tools", "Empower Toolbar",
             "Screen titles"],
    "connections-companies": ["Add Connections To Wallet", "All Connections", "Connect Companies", "Connection Removed",
                              "Connection Status", "Connections", "Successful Connections", "My Companies",
                              "Select Company Bottom Sheet", "Enable Add Company Connection Prompt", "Connections Details"],
    "isn-id-wallet": ["Scannable Isn Id"],
    "documents": ["Add Document", "Add Document Options", "Add Folder", "Default/Custom Folder", "Delete Document Modal",
                  "Delete Folder Modal", "Document Details", "Document Viewer", "Documents tab", "Download",
                  "Edit/Update Document", "Favorites", "Folder Details", "Offline Availability", "Rename Folder Modal",
                  "Save Document", "Select Folder", "Share Document", "Documents", "Search", "Search Result"],
    "quick-check": ["Add Quick Check", "Quick Check Self Assignment", "QuickCheck details", "QuickCheck Requirement Details",
                    "QuickCheck setup", "Share Quick Check", "Share Quick Checks"],
    "training": ["Training Certificates", "Training Certificates Details", "Training Certificate Details",
                 "Training Dashboard", "Training Details", "Training Dialogs", "Training Group", "Training Qualifications",
                 "Training Rating Popup", "Launch training", "LMS Category Details", "LMS Course Details",
                 "Open course in browser messages", "Course details tombstone", "Content Items"],
    "worker-forms": ["Worker Forms", "Worker Form Details", "Worker Form Survey", "Worker Form Review"],
    "hazard-assistant": ["Hazard Assistant"],
    "toolbox-talks": ["Toolbox Talks", "Toolbox Talks Recents", "Toolbox Talks Chat", "Toolbox Talks Settings",
                      "Add Attendees", "Attendee Company Selector BottomSheet Fragment", "Attendee List", "Recent Attendees"],
    "acknowledgements-written-programs": ["Acknowledgement Details", "Acknowledgements", "Written Programs",
                                          "Home Screen - My Acknowledgements Section"],
    "bulletin-board": ["Bulletin Board", "Bulletin Details"],
    "visitor-management": ["Visitor Management System", "VMS Check-In/Check-Out", "VMS VisitPass Details",
                           "Fast Track Check-In"],
    "profile-account": ["Profile", "Delete Personal Info", "Delete Personal Info Confirmed", "Support", "Referrals",
                        "User Override Profile Photo", "Photo Sync", "CameraX - Take/Adjust Photo", "Confirm Photo",
                        "Upload Photo Bottom Sheet"],
    "settings-security-permissions": ["Settings", "Security and privacy", "Enable Biometrics", "Biometric Error Dialog",
                                      "Enable Biometric Authentication", "Rooted device"],
    "notifications": ["Notifications", "Notification Settings", "Enable Notification Prompt"],
    "developer-options": ["Developer Options"],
}
ANDROID_REGION_TO_FEATURE = {r: f for f, rs in ANDROID_REGIONS.items() for r in rs}
IOS_CATALOG_TO_FEATURE = {"Connection": "connections-companies", "Documents": "documents",
                          "HazardAssistant": "hazard-assistant", "QuickCheck": "quick-check", "Training": "training",
                          "TroubleLoggingIn": "trouble-logging-in", "WorkerForms": "worker-forms",
                          "InfoPlist": "settings-security-permissions"}
IOS_PREFIXES = {
    "home": ["home", "homeFAB", "root_tab_bar", "backToHome", "backToHomeButton"],
    "login-onboarding": ["welcome", "terms_and_conditions", "enter_iSNID", "recover_isn_id", "email_found", "verifyEmail",
                         "troubleVerifyingEmail", "login", "account_reactivation"],
    "connections-companies": ["company_details", "myCompanies", "profile_connections"],
    "isn-id-wallet": ["isnIdCard", "wallet", "profile_iSNIDs"],
    "documents": ["favorites", "downloads", "offline"],
    "quick-check": ["shareQuickCheck"],
    "training": ["course_certificates"],
    "toolbox-talks": ["toolboxTalks", "attendeeList"],
    "acknowledgements-written-programs": ["writtenPrograms", "wAck_details", "wAck_list", "acknowledgement"],
    "bulletin-board": ["bulletinBoard", "bulletinBoardDetails"],
    "visitor-management": ["visitPass"],
    "profile-account": ["profile", "profile_photo", "profile_gamification", "account_details", "delete_account",
                        "deleteAccount_confirmation", "referrals", "support", "User Photo"],
    "settings-security-permissions": ["settings", "security_and_privacy", "biometrics", "biometrics_permission",
                                      "geolocation", "geolocationBannerSubtitle", "geolocationBannerSubtitleGeneral",
                                      "geolocationBannerTitle", "preciseGeolocationDescriptionAuthorized",
                                      "preciseGeolocationDescriptionDisabled", "preciseGeolocationDescriptionWithQuickCheck",
                                      "preciseGeolocationDisclaimer", "sharePreciseGeolocationTitle"],
    "notifications": ["notifications", "enableNotifications", "notificationSettings"],
    "developer-options": ["Device Token:", "Installation ID:"],
}
IOS_PREFIX_TO_FEATURE = {p: f for f, ps in IOS_PREFIXES.items() for p in ps}

Entry = collections.namedtuple("Entry", "platform key source feature values translatable")

# --- Normalization -------------------------------------------------------------------------------
PH_RE = re.compile(r"%(?:\d+\$)?(?:lld|ld|@|s|d|f|\.\d+f)")


def placeholders(text):
    kinds = []
    for m in PH_RE.findall(text or ""):
        kinds.append("str" if m.endswith(("@", "s")) else "num")
    return sorted(kinds)


def norm(text):
    if text is None:
        return None
    t = PH_RE.sub("{}", text)
    t = t.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("…", "...")
    return re.sub(r"\s+", " ", t).strip()


def norm_key(text):
    return (norm(text) or "").lower().rstrip(".:!")


# --- Android -------------------------------------------------------------------------------------
def android_unescape(text):
    t = text.strip()
    if len(t) >= 2 and t[0] == t[-1] == '"':
        t = t[1:-1]
    return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t"}.get(m.group(1), m.group(1)), t)


def parse_android_file(path):
    """Return {name_or_name[qty]: (text, translatable, region)} in file order."""
    out, region = collections.OrderedDict(), None
    raw = open(path, encoding="utf-8").read()
    regions = {}
    for line in raw.splitlines():
        m = re.search(r"<!--\s*region\s*(.*?)\s*-->", line)
        if m:
            region = m.group(1)
        elif "endregion" in line:
            region = None
        n = re.search(r'<(?:string|plurals) name="([^"]+)"', line)
        if n:
            regions[n.group(1)] = region
    root = ET.fromstring(raw)
    for el in root:
        name = el.get("name")
        tr = el.get("translatable") != "false"
        if el.tag == "string":
            out[name] = (android_unescape("".join(el.itertext())), tr, regions.get(name))
        elif el.tag == "plurals":
            for item in el.findall("item"):
                out[f"{name}[{item.get('quantity')}]"] = (android_unescape("".join(item.itertext())), tr, regions.get(name))
    return out


def load_android(root):
    entries = []
    for module in ("compose", "app"):
        base = os.path.join(root, module, "src/main/res")
        default = parse_android_file(os.path.join(base, "values/strings.xml"))
        per_lang = {}
        for _, suffix, code in LANGS[1:]:
            p = os.path.join(base, f"values-{suffix}/strings.xml")
            per_lang[code] = parse_android_file(p) if os.path.exists(p) else {}
        for key, (en, tr, region) in default.items():
            vals = {"en": en}
            for code in LANG_CODES[1:]:
                v = per_lang[code].get(key)
                vals[code] = v[0] if v else None
            feature = ANDROID_REGION_TO_FEATURE.get(region or "", "common")
            if key.startswith("devoptions_"):
                feature = "developer-options"
            entries.append(Entry("Android", key, f"{module} / {region or '-'}", feature, vals, tr))
            # Plural categories English doesn't use (e.g. "many" in fr/es/it/pt) exist only in values-xx.
            if key.endswith("[other]"):
                name = key[:-len("[other]")]
                extra = {k for d in per_lang.values() for k in d if k.startswith(name + "[") and k not in default}
                for xk in sorted(extra):
                    xvals = {"en": None}
                    for code in LANG_CODES[1:]:
                        v = per_lang[code].get(xk)
                        xvals[code] = v[0] if v else None
                    entries.append(Entry("Android", xk, f"{module} / {region or '-'}", feature, xvals, tr))
    return entries


# --- iOS -----------------------------------------------------------------------------------------
def xc_values(loc):
    """Expand one xcstrings localization into {suffix: text} ('' for a flat string)."""
    if not loc:
        return {}
    if "variations" in loc:
        return {f"[{c}]": v.get("stringUnit", {}).get("value") for c, v in loc["variations"].get("plural", {}).items()}
    value = loc.get("stringUnit", {}).get("value")
    subs = loc.get("substitutions")
    if not subs:
        return {"": value}
    cats = sorted({c for s in subs.values() for c in s.get("variations", {}).get("plural", {})},
                  key=["zero", "one", "two", "few", "many", "other"].index)
    out = {}
    for c in cats:
        t = value
        for name, s in subs.items():
            pl = s.get("variations", {}).get("plural", {})
            t = t.replace(f"%#@{name}@", (pl.get(c) or pl.get("other") or {}).get("stringUnit", {}).get("value", ""))
        out[f"[{c}]"] = t
    return out


def ios_feature(catalog, key):
    if catalog in IOS_CATALOG_TO_FEATURE:
        return IOS_CATALOG_TO_FEATURE[catalog]
    if key in IOS_PREFIX_TO_FEATURE:
        return IOS_PREFIX_TO_FEATURE[key]
    return IOS_PREFIX_TO_FEATURE.get(key.split(".")[0], "common")


def load_ios(root):
    entries = []
    for path in sorted(glob.glob(os.path.join(root, "Empower/Localized/*.xcstrings"))):
        catalog = os.path.basename(path)[:-len(".xcstrings")]
        for key, item in json.load(open(path, encoding="utf-8"))["strings"].items():
            if item.get("extractionState") == "stale":
                continue
            locs = item.get("localizations", {})
            en_vals = xc_values(locs.get("en")) or {"": key}
            per_code = {c: xc_values(locs.get(c)) for c in LANG_CODES}
            for suffix, en in en_vals.items():
                vals = {"en": en if en is not None else key}
                for code in LANG_CODES[1:]:
                    vals[code] = per_code[code].get(suffix)
                entries.append(Entry("iOS", key + suffix, catalog, ios_feature(catalog, key), vals,
                                     item.get("shouldTranslate") is not False))
    # InfoPlist.strings (English source lives in Info.plist)
    info = plistlib.load(open(os.path.join(root, "Empower/Info.plist"), "rb"))
    lproj = {}
    for code in LANG_CODES[1:]:
        p = os.path.join(root, f"Empower/{code}.lproj/InfoPlist.strings")
        if os.path.exists(p):
            lproj[code] = dict(re.findall(r'"([^"]+)"\s*=\s*"((?:[^"\\]|\\.)*)";', open(p, encoding="utf-8").read()))
    for key in sorted({k for d in lproj.values() for k in d}):
        vals = {"en": str(info.get(key, ""))}
        for code in LANG_CODES[1:]:
            vals[code] = lproj.get(code, {}).get(key)
        entries.append(Entry("iOS", key, "InfoPlist", "settings-security-permissions", vals, True))
    return entries


# --- Pairing -------------------------------------------------------------------------------------
def pair(android, ios):
    rows, used_a, used_i = [], set(), set()
    idx_i = collections.defaultdict(list)
    for j, e in enumerate(ios):
        idx_i[norm_key(e.values["en"])].append(j)
    for same_feature in (True, False):
        for i, a in enumerate(android):
            if i in used_a or not a.translatable or not norm_key(a.values["en"]):
                continue
            for j in idx_i.get(norm_key(a.values["en"]), []):
                if j in used_i or (same_feature and ios[j].feature != a.feature):
                    continue
                feature = a.feature if a.feature != "common" else ios[j].feature
                rows.append((feature, a, ios[j]))
                used_a.add(i), used_i.add(j)
                break
    all_i = {norm_key(e.values["en"]): e.key for e in ios if norm_key(e.values["en"])}
    all_a = {norm_key(e.values["en"]): e.key for e in android if e.translatable and norm_key(e.values["en"])}
    for i, a in enumerate(android):
        if i not in used_a:
            rows.append((a.feature, a, None, all_i.get(norm_key(a.values["en"]))))
    for j, e in enumerate(ios):
        if j not in used_i:
            rows.append((e.feature, None, e, all_a.get(norm_key(e.values["en"]))))
    return [r if len(r) == 4 else r + (None,) for r in rows]


def strip_names(text):
    t = PH_RE.sub(" ", text)
    for name in sorted(KEEP_AS_IS, key=len, reverse=True):
        t = re.sub(rf"\b{re.escape(name)}(?:e?s)?\b", " ", t)
    return t


def issues_for(entry):
    if entry is None or not entry.translatable or not entry.values["en"]:
        return []  # no English source (e.g. a plural category only other languages use)
    out, en = [], entry.values["en"] or ""
    for code in LANG_CODES[1:]:
        v = entry.values.get(code)
        tag = f"{code}/{entry.platform}"
        if v is None or v == "":
            if en.strip():
                out.append(f"{tag}: missing")
            continue
        if v == en and len(re.findall(r"[A-Za-z]{2,}", strip_names(en))) >= 2:
            out.append(f"{tag}: not translated")
        if placeholders(v) != placeholders(en):
            out.append(f"{tag}: placeholder mismatch")
        for term in PROTECTED:
            if re.search(rf"\b{re.escape(term)}", en) and term not in v:
                out.append(f"{tag}: protected term '{term}' altered")
                break
        if code == "pt" and any(m in v.lower() for m in PT_PT_MARKERS):
            out.append(f"{tag}: pt-PT wording")
    return out


# --- Excel ---------------------------------------------------------------------------------------
FILL = {k: PatternFill("solid", fgColor=c) for k, c in {
    "header": "1F3864", "both": "E2EFDA", "diff": "FFF2CC", "android": "DDEBF7", "ios": "EDE2F6",
    "cell_diff": "F8CBAD", "issue": "FCE4D6"}.items()}
STATUS_FILL = {"Same on both": "both", "Differs": "diff", "Android only": "android", "iOS only": "ios"}


def write_feature(path, feature, rows, generated):
    wb = Workbook()
    ws = wb.active
    ws.title = "Comparison"
    headers = ["Status", "Differs in", "Issues", "Android key", "iOS key", "Android source", "iOS source"]
    for label, _, code in LANGS:
        headers += [f"{label} [{code}] - Android", f"{label} [{code}] - iOS"]
    ws.append(headers)
    stats = collections.Counter()
    lang_diff = collections.Counter()
    issue_count = collections.Counter()
    for a, i, other in rows:
        diffs = []
        if a and i:
            diffs = [c for c in LANG_CODES if norm(a.values.get(c)) != norm(i.values.get(c))]
            status = "Differs" if diffs else "Same on both"
        else:
            status = "Android only" if a else "iOS only"
        stats[status] += 1
        for c in diffs:
            lang_diff[c] += 1
        iss = issues_for(a) + issues_for(i)
        for x in iss:
            issue_count[x.split(": ", 1)[1].split(" '")[0]] += 1
        line = [status, ", ".join(diffs), "\n".join(iss),
                a.key if a else (f"(same text: {other})" if other else ""),
                i.key if i else (f"(same text: {other})" if other else ""),
                a.source if a else "", i.source if i else ""]
        for code in LANG_CODES:
            line += [a.values.get(code) if a else None, i.values.get(code) if i else None]
        ws.append(line)
        r = ws.max_row
        ws.cell(r, 1).fill = FILL[STATUS_FILL[status]]
        if iss:
            ws.cell(r, 3).fill = FILL["issue"]
        for k, code in enumerate(LANG_CODES):
            if code in diffs:
                ws.cell(r, 8 + 2 * k).fill = FILL["cell_diff"]
                ws.cell(r, 9 + 2 * k).fill = FILL["cell_diff"]
    style(ws, [14, 14, 30, 34, 34, 22, 16] + [34] * (2 * len(LANGS)), freeze="H2")
    ws.auto_filter.ref = ws.dimensions

    sm = wb.create_sheet("Summary", 0)
    sm.append(["Feature", FEATURES[feature]])
    sm.append(["Generated", generated])
    sm.append(["Languages", ", ".join(LANG_CODES)])
    sm.append([])
    sm.append(["Status", "Rows"])
    for s in STATUS_FILL:
        sm.append([s, stats[s]])
        sm.cell(sm.max_row, 1).fill = FILL[STATUS_FILL[s]]
    sm.append([])
    sm.append(["Language", "Paired rows whose text differs Android vs iOS"])
    for label, _, code in LANGS:
        sm.append([f"{label} [{code}]", lang_diff[code]])
    sm.append([])
    sm.append(["Issue type", "Occurrences"])
    for k, v in issue_count.most_common():
        sm.append([k, v])
    sm.append([])
    sm.append(["Legend"])
    for txt in ["Same on both: Android and iOS have the same English and the same translations (placeholders/quotes normalized).",
                "Differs: same English on both, but at least one translation differs (red cells).",
                "Android only / iOS only: string exists on one platform; '(same text: key)' means the other platform has the "
                "same English under that key elsewhere.",
                "Issues: missing, not translated (equals English), placeholder mismatch vs English, protected term altered, "
                "pt-PT wording. Rules: .claude/skills/cross-platform-translation/SKILL.md"]:
        sm.append([txt])
    style(sm, [48, 50])
    for row in sm.iter_rows():
        if row[0].value in ("Feature", "Status", "Language", "Issue type", "Legend"):
            for c in row:
                c.font = Font(name="Calibri", size=10, bold=True)
    ws.title = "Android vs iOS"
    for n, platform in enumerate(("Android", "iOS")):
        entries = [r[0] if platform == "Android" else r[1] for r in rows]
        write_platform_sheet(wb.create_sheet(platform, n), [e for e in entries if e])
    wb.active = 0
    wb.save(path)
    return stats, lang_diff, issue_count


# Same layout as the translation team's sheet (Strings_For_Translations_*.xlsx / MyIsn.iOS add-translation).
SHEET_HEADERS = ["Module", "Key", "English", "Portuguese (pt-BR)", "Spanish (es)", "French (fr)", "Dutch (nl-NL)",
                 "German (de-DE)", "Italian (it-IT)", "Norwegian (nb-NO)"]
SHEET_CODES = ["en", "pt", "es", "fr", "nl-NL", "de-DE", "it-IT", "nb-NO"]


def write_platform_sheet(ws, entries):
    """Module | Key | English | one column per language. Module = Android module (compose/app) or iOS catalog."""
    ws.append(SHEET_HEADERS)
    for e in sorted(entries, key=lambda e: (e.source.split(" / ")[0], e.key.lower())):
        ws.append([e.source.split(" / ")[0], e.key] + [e.values.get(c) for c in SHEET_CODES])
    for row in ws.iter_rows():
        for c in row:
            c.font = Font(name="Calibri", size=10)
            c.alignment = Alignment(wrap_text=True, vertical="top")
    for col, w in zip("ABCDEFGHIJ", [13, 40] + [47] * 8):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "D1"
    ws.auto_filter.ref = ws.dimensions


def style(ws, widths, freeze=None):
    for k, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(k)].width = w
    for row in ws.iter_rows():
        for c in row:
            c.font = Font(name="Calibri", size=10)
            c.alignment = Alignment(wrap_text=True, vertical="top")
    if freeze:
        for c in ws[1]:
            c.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
            c.fill = FILL["header"]
        ws.freeze_panes = freeze


def main():
    hub = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(hub, "docs/translations"))
    args = ap.parse_args()
    cfg = json.load(open(os.path.join(hub, "workspace.config.json")))["repos"]
    android = load_android(os.path.join(hub, cfg["MyIsn.Android"]["path"]))
    ios = load_ios(os.path.join(hub, cfg["MyIsn.iOS"]["path"]))
    by_feature = collections.defaultdict(list)
    for feature, a, i, other in pair(android, ios):
        by_feature[feature].append((a, i, other))
    os.makedirs(args.out, exist_ok=True)
    generated = datetime.date.today().isoformat()
    summary = []
    for n, (feature, name) in enumerate(FEATURES.items(), 1):
        rows = sorted(by_feature.get(feature, []), key=lambda r: ((r[0] or r[1]).source, (r[0] or r[1]).key))
        fname = f"{n:02d}-{feature}.xlsx"
        stats, lang_diff, issues = write_feature(os.path.join(args.out, fname), feature, rows, generated)
        summary.append((fname, name, stats, sum(issues.values())))
    print(json.dumps([{"file": f, "feature": n, **s, "issues": i} for f, n, s, i in summary], indent=1))


if __name__ == "__main__":
    main()
