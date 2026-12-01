import io, json, sys, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from products.app_builder import recon
from products.app_builder.app import app
from products.app_builder.generator import generate_wrapper_zip

def test_health_endpoint():
    response=app.test_client().get("/api/health"); assert response.status_code==200; assert response.get_json()["service"]=="c6-universal-app-builder"
def test_rejects_localhost_before_network():
    try: recon._validate_public_url("http://localhost/admin")
    except ValueError as exc: assert "Private" in str(exc) or "local" in str(exc)
    else: raise AssertionError("localhost must be rejected")
def test_rejects_non_http_scheme():
    try: recon._validate_public_url("file:///etc/passwd")
    except ValueError: pass
    else: raise AssertionError("file scheme must be rejected")
def test_github_repo_parser():
    assert recon.re.fullmatch(r"(?:https://github\.com/)?([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?/?","owner/project")
def test_zip_contains_capacitor_wrapper_and_receipt():
    archive=zipfile.ZipFile(io.BytesIO(generate_wrapper_zip("https://example.com","Example App","za.co.example.app"))); names=set(archive.namelist())
    assert any(n.endswith("capacitor.config.json") for n in names); receipt=next(n for n in names if n.endswith("APP-BUILD-RECEIPT.json"))
    assert json.loads(archive.read(receipt))["status"]=="SCAFFOLD_ONLY_NOT_BUILT"
def test_package_id_validation():
    try: generate_wrapper_zip("https://example.com","Example","not-valid")
    except ValueError as exc: assert "Package ID" in str(exc)
    else: raise AssertionError("invalid package id must fail")
def test_inspect_endpoint_rejects_invalid_target():
    response=app.test_client().post("/api/inspect",json={"source":"http://127.0.0.1/","kind":"website"}); assert response.status_code==400


def test_capability_catalog_exposes_reuse_sources():
    response=app.test_client().get('/api/capabilities')
    assert response.status_code==200
    ids={item['id'] for item in response.get_json()['sources']}
    assert {'website_reconstruction','android_wrapper','reverse_engineering','visual_web_editor'} <= ids
