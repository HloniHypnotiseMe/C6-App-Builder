"""Create a portable Capacitor wrapper starter as an in-memory ZIP."""
import io, json, re, zipfile
from urllib.parse import urlparse

def _slug(value: str) -> str:
    return (re.sub(r"[^a-z0-9]+","-",value.lower()).strip("-")[:48] or "c6-mobile-app")

def generate_wrapper_zip(source_url: str, app_name: str="C6 App", package_id: str="co.za.c6group.app") -> bytes:
    parsed=urlparse(source_url)
    if parsed.scheme not in {"http","https"} or not parsed.hostname: raise ValueError("A valid public website URL is required.")
    if not re.fullmatch(r"[a-zA-Z0-9]+(?:\.[a-zA-Z0-9_-]+){2,}",package_id): raise ValueError("Package ID must be a reverse-domain identifier, e.g. co.za.example.app.")
    name=app_name.strip()[:60] or "C6 App"; slug=_slug(name)
    config={"appId":package_id,"appName":name,"webDir":"www","server":{"url":source_url,"cleartext":parsed.scheme=="http"},"android":{"allowMixedContent":False}}
    package={"name":slug,"version":"0.1.0","private":True,"scripts":{"android:add":"cap add android","sync":"cap sync android","open:android":"cap open android","doctor":"cap doctor"},"dependencies":{"@capacitor/android":"^7.0.0","@capacitor/core":"^7.0.0"},"devDependencies":{"@capacitor/cli":"^7.0.0"}}
    files={
      "README.md":f"# {name} — C6 App Builder export\n\nRemote website: {source_url}\n\n## Build\n\n1. Install Node.js LTS and Android Studio with Android SDK.\n2. Run npm install.\n3. Run npm run android:add once.\n4. Run npm run sync.\n5. Run npm run open:android, then build and test the APK/AAB in Android Studio.\n\n## Release gate\n\nTest sign-in, navigation, deep links, file uploads/downloads, camera/location permissions, payments, offline behaviour, back navigation, accessibility and small-screen layouts. Configure icons, privacy disclosures, signing keys and store metadata. Never commit signing keys or credentials.\n\nThe website is loaded remotely. This starter does not copy source, bypass access controls, guarantee offline operation or guarantee app-store acceptance. Use only websites you own or are authorised to package. HTTPS is strongly recommended.\n",
      "package.json":json.dumps(package,indent=2)+"\n",
      "capacitor.config.json":json.dumps(config,indent=2)+"\n",
      "www/index.html":f"<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{name}</title></head><body><main><h1>{name}</h1><p>App shell fallback for the configured authorised website.</p><a href='{source_url}'>Open website</a></main></body></html>",
      "APP-BUILD-RECEIPT.json":json.dumps({"builder":"C6 Universal App Builder","version":"0.1.0","source_url":source_url,"target":"android-capacitor-wrapper","status":"SCAFFOLD_ONLY_NOT_BUILT","requires_device_qa":True},indent=2)+"\n"}
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
        for path,content in files.items(): z.writestr(f"{slug}/{path}",content)
    return out.getvalue()
