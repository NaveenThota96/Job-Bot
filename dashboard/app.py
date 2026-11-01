"""Flask dashboard."""
from flask import Flask, render_template_string
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bot.storage.db import list_apps

app = Flask(__name__)

TPL = """<!doctype html><html><head><title>JobBot</title></head><body>
<h1>JobBot Dashboard</h1>
<table border=1><tr><th>Portal</th><th>Title</th><th>Company</th><th>Status</th><th>Applied</th></tr>
{% for a in apps %}<tr><td>{{a.portal}}</td><td>{{a.title}}</td><td>{{a.company}}</td><td>{{a.status}}</td><td>{{a.applied_at}}</td></tr>{% endfor %}
</table></body></html>"""

@app.route("/")
def index():
    return render_template_string(TPL, apps=list_apps())

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
