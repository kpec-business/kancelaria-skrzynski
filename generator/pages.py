import os
import re
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "site")
OUT = os.path.join(ROOT, "docs")
BASE = "/kancelaria-skrzynski"
NOTE = "Formularz jest na razie nieaktywny. Napisz na sekretariat@kancelariaskrzynski.pl."


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def html(text):
    text = re.sub(r'\b(href|src|action|data-src)="/(?!/)', lambda m: f'{m.group(1)}="{BASE}/', text)
    text = re.sub(r'<meta name="robots"[^>]*>', "", text)
    text = text.replace("<head>", '<head><meta name="robots" content="noindex, nofollow">', 1)
    text = re.sub(r'<form class="form"[^>]*>', '<form class="form" data-demo novalidate>', text)
    return re.sub(r'(<form class="form" data-demo.*?<button class="btn btn-primary" )type="submit"', r'\1type="button"', text, flags=re.S)


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(SRC, OUT, ignore=shutil.ignore_patterns("form.php", ".well-known", "sitemap.xml", "llms.txt", "robots.txt"))
    for folder, _, files in os.walk(OUT):
        for name in files:
            path = os.path.join(folder, name)
            if name.endswith(".html"):
                write(path, html(read(path)))
            elif name.endswith(".css"):
                write(path, read(path).replace('url("/', f'url("{BASE}/'))
            elif name.endswith(".webmanifest"):
                write(path, re.sub(r'"/(?!/)', f'"{BASE}/', read(path)))
    js = os.path.join(OUT, "assets", "js", "app.js")
    text = read(js).replace('href=\\"/', f'href=\\"{BASE}/').replace('"/dziekujemy/"', f'"{BASE}/dziekujemy/"')
    text += f'''
(function () {{
  var form = document.querySelector("form[data-demo]");
  if (!form) return;
  var button = form.querySelector(".btn-primary");
  var status = form.querySelector(".form-status");
  button.addEventListener("click", function () {{
    if (status) status.textContent = "{NOTE}";
  }});
}})();
'''
    write(js, text)
    write(os.path.join(OUT, ".nojekyll"), "")
    print("docs ok")


if __name__ == "__main__":
    main()
