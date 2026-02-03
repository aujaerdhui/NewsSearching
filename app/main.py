from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
from typing import List, Dict, Any
from .models import SearchRequest
from .services import parse_feed, fetch_article_text, matched_keywords, normalize

app = FastAPI(title="Keyword News Links")

@app.get("/", response_class=HTMLResponse)
def home():
    return """
<!doctype html>
<html>
<head>
<meta charset="utf-8"/>
<title>Keyword News</title>
</head>
<body>
<h1>Keyword News (links only)</h1>

<textarea id="feeds" rows="5" placeholder="RSS urls"></textarea><br>
<input id="keywords" placeholder="keywords comma separated"/><br>
<button onclick="run()">Search</button>

<div id="results"></div>

<script>
async function run(){
  const feeds=document.getElementById("feeds").value.split("\\n").filter(x=>x);
  const keywords=document.getElementById("keywords").value.split(",").map(x=>x.trim());

  const res=await fetch("/api/search",{
    method:"POST",
    headers:{"Content-Type":"application/json"},
    body:JSON.stringify({feeds,keywords})
  });

  const data=await res.json();
  const r=document.getElementById("results");
  r.innerHTML="";

  data.results.forEach(i=>{
    r.innerHTML+=`<p><a href="${i.link}" target="_blank">${i.title}</a></p>`;
  });
}
</script>
</body>
</html>
"""


@app.post("/api/search")
def search(req: SearchRequest):

    print("deep_check:", req.deep_check)

    keywords = [k for k in req.keywords if normalize(k)]
    results: List[Dict[str, Any]] = []
    seen = set()

    for feed in req.feeds:
        items = parse_feed(str(feed))

        print("FEED:", feed)
        print("ITEMS:", len(items))

        for it in items:
            title = it["title"]
            link = it["link"]

            if not link or link in seen:
                continue

            matched = matched_keywords(title, keywords)

            if req.deep_check:
                text = fetch_article_text(link)
                for k in matched_keywords(text, keywords):
                    if k not in matched:
                        matched.append(k)

            if matched:
                seen.add(link)
                results.append({
                    "title": title,
                    "link": link,
                    "published": it["published"],
                    "source_feed": it["source_feed"],
                    "matched_keywords": matched
                })

            if len(results) >= req.limit:
                break

    return JSONResponse({"results": results})
