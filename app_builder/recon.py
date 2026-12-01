"""Read-only reconnaissance for public websites and public GitHub repositories."""
from __future__ import annotations
import ipaddress, json, re, socket
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, build_opener, HTTPRedirectHandler
from .contracts import ReconResult
MAX_HTML_BYTES = 1_000_000
TIMEOUT_SECONDS = 12

class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl): return None

class _MetadataParser(HTMLParser):
    def __init__(self):
        super().__init__(); self.title_parts=[]; self.in_title=False; self.description=""; self.signals=set()
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag.lower()=="title": self.in_title=True
        if tag.lower()=="meta":
            key=(a.get("name") or a.get("property") or "").lower()
            if key in {"description","og:description"} and not self.description: self.description=a.get("content","")[:500]
            if key=="generator" and a.get("content"): self.signals.add("Generator: "+a["content"][:100])
        if tag.lower()=="script":
            src=(a.get("src") or "").lower()
            for marker,label in (("next","Next.js"),("react","React"),("vue","Vue"),("angular","Angular")):
                if marker in src: self.signals.add(label)
        if tag.lower()=="link" and "manifest" in (a.get("rel") or "").lower(): self.signals.add("PWA manifest detected")
    def handle_endtag(self, tag):
        if tag.lower()=="title": self.in_title=False
    def handle_data(self, data):
        if self.in_title and data.strip(): self.title_parts.append(data.strip())

def _validate_public_url(value: str):
    parsed=urlparse(value.strip())
    if parsed.scheme not in {"http","https"} or not parsed.hostname: raise ValueError("Provide a complete public http:// or https:// URL.")
    if parsed.username or parsed.password: raise ValueError("URLs containing credentials are not accepted.")
    expected_port=443 if parsed.scheme=="https" else 80
    if parsed.port is not None and parsed.port != expected_port: raise ValueError("Only the standard port for the selected HTTP scheme is accepted.")
    host=parsed.hostname.lower().rstrip(".")
    if host=="localhost" or host.endswith((".localhost",".local",".internal")): raise ValueError("Private and local network targets are not accepted.")
    try: addresses=[ipaddress.ip_address(host)]
    except ValueError:
        try: addresses=[ipaddress.ip_address(x[4][0]) for x in socket.getaddrinfo(host,expected_port,type=socket.SOCK_STREAM)]
        except OSError as exc: raise ValueError("The public hostname could not be resolved.") from exc
    if not addresses or any(not ip.is_global for ip in addresses): raise ValueError("Private, reserved, and non-public network addresses are not accepted.")
    return parsed

def inspect_website(url: str) -> ReconResult:
    parsed=_validate_public_url(url)
    req=Request(url,headers={"User-Agent":"C6-AppBuilder-Recon/0.1 (+read-only)","Accept":"text/html,application/xhtml+xml"})
    try:
        with build_opener(_NoRedirect()).open(req,timeout=TIMEOUT_SECONDS) as response:
            if "html" not in response.headers.get("Content-Type","").lower(): raise ValueError("The URL did not return an HTML document.")
            raw=response.read(MAX_HTML_BYTES+1)[:MAX_HTML_BYTES]
            html=raw.decode(response.headers.get_content_charset() or "utf-8",errors="replace")
    except HTTPError as exc:
        if 300<=exc.code<400: raise ValueError("The site redirected. Re-submit the final public URL directly.") from exc
        raise ValueError(f"Website returned HTTP {exc.code}.") from exc
    except URLError as exc: raise ValueError("Could not retrieve the public website.") from exc
    parser=_MetadataParser(); parser.feed(html); signals=sorted(parser.signals); lower=html.lower()
    for marker,label in (("wp-content","WordPress"),("__next","Next.js"),("__nuxt","Nuxt"),("data-reactroot","React"),("ng-version","Angular"),("shopify","Shopify")):
        if marker in lower and label not in signals: signals.append(label)
    return ReconResult("website",url," ".join(parser.title_parts)[:200],parser.description,signals[0] if signals else "unknown",signals,
      "Generate a Capacitor Android wrapper and PWA companion. Validate login, navigation, uploads, payments and external links on a real device before release.",
      ["Read-only HTML inspection only; no authenticated pages or JavaScript runtime inspection.","A generated wrapper is not an app-store approval or production-readiness guarantee."])

def inspect_github_repo(value: str) -> ReconResult:
    match=re.fullmatch(r"(?:https://github\.com/)?([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?/?",value.strip())
    if not match: raise ValueError("Provide a public GitHub URL or owner/repository name.")
    owner,repo=match.groups()
    if owner.lower() in {"features","topics","orgs","settings"}: raise ValueError("That is not a repository path.")
    headers={"User-Agent":"C6-AppBuilder-Recon/0.1","Accept":"application/vnd.github+json"}
    try:
        with build_opener(_NoRedirect()).open(Request(f"https://api.github.com/repos/{owner}/{repo}",headers=headers),timeout=TIMEOUT_SECONDS) as response: meta=json.loads(response.read(500_000).decode())
    except (HTTPError,URLError,json.JSONDecodeError) as exc: raise ValueError("Could not read that public GitHub repository. Check owner/name and visibility.") from exc
    if meta.get("private"): raise ValueError("Private repositories are not supported by this public-only recon adapter.")
    branch=meta.get("default_branch","main"); paths=[]
    try:
        with build_opener(_NoRedirect()).open(Request(f"https://api.github.com/repos/{owner}/{repo}/git/trees/{branch}?recursive=1",headers=headers),timeout=TIMEOUT_SECONDS) as response:
            data=json.loads(response.read(2_000_000).decode()); paths=[x.get("path","") for x in data.get("tree",[])[:5000]]
    except (HTTPError,URLError,json.JSONDecodeError): pass
    signals=[]
    for filename,label in (("package.json","Node.js project"),("pubspec.yaml","Flutter project"),("capacitor.config.ts","Capacitor"),("app.json","React Native / Expo candidate"),("vite.config.ts","Vite"),("next.config.js","Next.js"),("next.config.ts","Next.js"),("manage.py","Django"),("pyproject.toml","Python project"),("composer.json","PHP / Composer")):
        if filename in paths: signals.append(label)
    if any(p.startswith("android/") for p in paths): signals.append("Android source present")
    if any(p.startswith("ios/") for p in paths): signals.append("iOS source present")
    return ReconResult("github_repo",f"https://github.com/{owner}/{repo}",meta.get("name",repo),(meta.get("description") or "")[:500],signals[0] if signals else "unknown",signals,
      "Inspect the repository's actual build output and license, then package its web artifact with Capacitor or ship its existing native target. Reconnaissance does not execute repository scripts.",
      ["Public GitHub metadata and file-path inspection only; no source code is executed.","Repository language and file markers are clues, not proof of a working build.","Large or truncated Git trees may hide files."])
