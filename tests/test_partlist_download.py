# 2026-12-03a：品番一覧をExcelでダウンロード（いま使っている一覧。No・コード・品番。読込にもそのまま使える）
import os, pathlib
HERE=pathlib.Path(__file__).resolve().parent
INDEX=(HERE.parent/'index.html').as_uri()
os.chdir(HERE/'fixtures')
CHROME=os.environ.get('CHROME') or None
from playwright.sync_api import sync_playwright
import openpyxl
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    ctx=b.new_context(accept_downloads=True); pg=ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
    R=[]
    def chk(n,c,i=""): R.append(c); print(("PASS " if c else "FAIL ")+n,i)
    pg.goto(INDEX); pg.evaluate("localStorage.clear()"); pg.reload()
    pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
    ver=pg.evaluate("PART_LIST_VER"); cur=pg.evaluate("[...PART_CODES.entries()]")
    chk("ボタンがある（56px以上）",pg.is_visible('#bPartDl') and pg.evaluate("$('bPartDl').getBoundingClientRect().height")>=56)
    with pg.expect_download() as d: pg.click('#bPartDl')
    name=d.value.suggested_filename; chk("ファイル名に品番数とver",name.startswith(f"品番一覧_{len(cur)}品番_ver{ver}_") and name.endswith(".xlsx"),name)
    d.value.save_as('dl_parts.xlsx'); ws=openpyxl.load_workbook('dl_parts.xlsx',data_only=True).active
    rows=list(ws.iter_rows(values_only=True))
    chk("見出し No・コード・品番",rows[0]==('No','コード','品番'),rows[0])
    chk("品番の数が同じ",len(rows)-1==len(cur),(len(rows)-1,len(cur)))
    chk("品番とコードが全部同じ（順番も）",all(r[2]==k and (str(r[1]) if r[1] is not None else '')==v for r,(k,v) in zip(rows[1:],cur)))
    chk("Noは1からの連番",[r[0] for r in rows[1:]]==list(range(1,len(cur)+1)))
    chk("コードは数値で入る",isinstance(rows[1][1],int),rows[1])
    chk("コード空欄の品番は空欄",any(r[1] is None for r in rows[1:]) and all(r[1] is None for r in rows[1:] if cur[r[0]-1][1]==''))
    print("== 読み込み直せる")
    pg.evaluate("localStorage.clear();PART_CODES.clear()")
    pg.set_input_files('#partFile','dl_parts.xlsx'); pg.wait_for_timeout(900)
    got=pg.evaluate("[...PART_CODES.entries()]"); chk("ダウンロードしたExcelを読み込むと同じ一覧",dict(got)==dict(cur),(len(got),len(cur)))
    print("== 端末でドロップした一覧のときは、その一覧が出る")
    pg.set_input_files('#partFile','parts1.xlsx'); pg.wait_for_timeout(700)
    n=pg.evaluate("PART_CODES.size")
    with pg.expect_download() as d: pg.click('#bPartDl')
    chk("端末の一覧の名前",f"品番一覧_{n}品番_端末の一覧_" in d.value.suggested_filename,d.value.suggested_filename)
    os.remove('dl_parts.xlsx'); chk("JSエラーなし",not errs,errs); print("RESULT",sum(R),"/",len(R))
