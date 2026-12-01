from __future__ import annotations
import io
from flask import Flask, jsonify, render_template, request, send_file
from .generator import generate_wrapper_zip
from .capabilities import CAPABILITY_SOURCES
from .recon import inspect_github_repo, inspect_website
app=Flask(__name__)
app.config["MAX_CONTENT_LENGTH"]=16*1024
@app.get("/")
def home(): return render_template("index.html")
@app.get("/api/capabilities")
def capabilities(): return jsonify({"sources":CAPABILITY_SOURCES})
@app.get("/api/health")
def health(): return jsonify({"status":"ok","service":"c6-universal-app-builder","version":"0.1.0"})
@app.post("/api/inspect")
def inspect():
    payload=request.get_json(silent=True) or {}; source=str(payload.get("source","")).strip(); kind=str(payload.get("kind","website")).strip()
    try:
        result=inspect_github_repo(source) if kind=="github_repo" else inspect_website(source)
        return jsonify({"ok":True,"recon":result.to_dict()})
    except ValueError as exc: return jsonify({"ok":False,"error":str(exc)}),400
@app.post("/api/build")
def build():
    payload=request.get_json(silent=True) or {}; source=str(payload.get("source_url","")).strip(); name=str(payload.get("app_name","C6 App")).strip(); package_id=str(payload.get("package_id","co.za.c6group.app")).strip()
    try:
        inspect_website(source)  # Revalidate the target at build time; never trust an earlier recon result.
        archive=generate_wrapper_zip(source,name,package_id)
    except ValueError as exc: return jsonify({"ok":False,"error":str(exc)}),400
    return send_file(io.BytesIO(archive),mimetype="application/zip",as_attachment=True,download_name="c6-app-builder-export.zip")
if __name__=="__main__": app.run(host="127.0.0.1",port=5055,debug=False)
