# 2026-11-30a：使い方手順書をHTMLファイルでダウンロード
import os, pathlib
HERE=pathlib.Path(__file__).resolve().parent
INDEX=(HERE.parent/'index.html').as_uri()
os.chdir(HERE/'fixtures')
CHROME=os.environ.get('CHROME') or None
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    ctx=b.new_context(accept_downloads=True); pg=ctx.new_page()
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    R=[]
    def chk(n,c,i=""): R.append(c); print(("PASS " if c else "FAIL ")+n,i)
    pg.goto(INDEX); pg.evaluate("localStorage.clear()"); pg.reload()
    ver=pg.evaluate("VER")
    pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
    chk("ダウンロードボタンがある（大きさ56px以上）",pg.is_visible('#bManualDl') and pg.evaluate("$('bManualDl').getBoundingClientRect().height")>=56,pg.evaluate("$('bManualDl').getBoundingClientRect().height"))
    with pg.expect_download() as d: pg.click('#bManualDl')
    name=d.value.suggested_filename
    chk("ファイル名に手順書とver",name=="使い方手順書_ver"+ver+".html",name)
    d.value.save_as('manual.html'); html=open('manual.html',encoding='utf-8').read()
    chk("タイトルにver","<title>山清工業㈱生産数集計 使い方手順書 ver "+ver+"</title>" in html)
    chk("本文（0. 最初に・半角の注意・オフライン）が入る","0. 最初に" in html and "半角" in html and "オフラインで使う" in html)
    chk("ダウンロードボタンは入れない","bManualDl" not in html)
    chk("見た目のCSV（halfBanner・manual）が入る",".halfBanner" in html and ".manual h3" in html)
    chk("外部ファイルを読まない（オフラインで開ける）","<script" not in html and "<link" not in html and "src=\"http" not in html)
    pg2=ctx.new_page(); pg2.goto(pathlib.Path('manual.html').resolve().as_uri())
    chk("保存したファイルを開ける",pg2.is_visible('h1') and "使い方手順書" in pg2.inner_text('h1'))
    chk("半角の注意が赤枠で出る",pg2.evaluate("getComputedStyle(document.querySelector('.halfBanner')).borderTopColor")=="rgb(204, 0, 0)")
    os.remove('manual.html')
    chk("JSエラーなし",not errs,errs)
    print("RESULT",sum(R),"/",len(R))
