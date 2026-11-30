# 2026-11-30d：山清報告書と全便山積みExcelを品番順に（JH → H → その他。JH・Hは数の大きさ順、その他は辞書順）
import os, pathlib, zipfile
HERE=pathlib.Path(__file__).resolve().parent
INDEX=(HERE.parent/'index.html').as_uri()
os.chdir(HERE/'fixtures')
CHROME=os.environ.get('CHROME') or None
from playwright.sync_api import sync_playwright
import openpyxl
# 読む順（わざとばらばら）
READ=["622495-30010","JH341-000040-11","10-17060-1","H2201-60050-10","JH001-001810-1","244410-26A30-1","JH002-001691-10",
      "H2101-60051-2","JH001-000260-2","44410-26A30-2","JH001-000260-10","JH345-00010-10","JH345-000030-10","H2101-60051-10"]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    ctx=b.new_context(accept_downloads=True); pg=ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    R=[]
    def chk(n,c,i=""): R.append(c); print(("PASS " if c else "FAIL ")+n,i)
    pg.goto(INDEX); pg.evaluate("localStorage.clear()"); pg.reload()
    print("== 並べ方の関数")
    srt=lambda L: pg.evaluate("(L)=>[...L].sort(partCmp)",L)
    exp=["JH001-000260-2","JH001-000260-10","JH001-001810-1","JH002-001691-10","JH341-000040-11","JH345-00010-10","JH345-000030-10",
         "H2101-60051-2","H2101-60051-10","H2201-60050-10","10-17060-1","244410-26A30-1","44410-26A30-2","622495-30010"]
    got=srul=srt(READ); chk("JH → H → その他の順",got==exp,got)
    chk("JH：数の大きさ順（-2 が -10 より前）",got.index("JH001-000260-2")<got.index("JH001-000260-10"))
    chk("JH：数の大きさ順（00010 は 000030 より小さいので前）",got.index("JH345-00010-10")<got.index("JH345-000030-10"))
    chk("その他は辞書順（244410 が 44410 より前）",got.index("244410-26A30-1")<got.index("44410-26A30-2"))
    chk("JHがHより前・Hがその他より前",got.index("JH345-00010-10")<got.index("H2101-60051-2")<got.index("10-17060-1"))
    print("== Excel出力")
    pg.click('[data-pick="1"]')
    for x in READ:
        if x not in pg.evaluate("[...PART_CODES.keys()]"): pg.evaluate("(x)=>{PART_CODES.set(x,'')}",x)
        pg.evaluate("(x)=>commitQRRecords(['028031,'+x+',10,8'])",x)
    chk("全部OKで読めた",pg.evaluate("tally().hit")==len(READ),pg.evaluate("tally().hit"))
    with pg.expect_download() as d: pg.click('#bXlsx')
    d.value.save_as('sort_form.xlsx'); wb=openpyxl.load_workbook('sort_form.xlsx'); ws=wb.worksheets[0]
    rows=[r for r in ws.iter_rows(min_row=4,max_row=27,values_only=True)]
    left=[r[1] for r in rows if r[1]]; 
    chk("山清報告書：左の列が品番順（14品番とも左に入る）",left==exp,left)
    ws2=wb.worksheets[1]; rows2=[r[3] for r in ws2.iter_rows(min_row=2,values_only=True) if r[3]]
    print("  出荷数一覧（今回は並べ替えない＝読んだ順）：",rows2==READ)
    chk("出荷数一覧は読んだ順のまま",rows2==READ,rows2)
    with pg.expect_download() as d: pg.click('#bXlsxAll')
    d.value.save_as('sort_all.xlsx'); ws3=openpyxl.load_workbook('sort_all.xlsx').active
    allp=[r[1] for r in ws3.iter_rows(min_row=2,values_only=True) if r[1] and r[0]!="合計"]
    chk("全便 山積み：品番順",allp==exp,allp)
    for f in ['sort_form.xlsx','sort_all.xlsx']: os.remove(f)
    chk("JSエラーなし",not errs,errs); print("RESULT",sum(R),"/",len(R))
