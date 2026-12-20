"""Apply reviewed editorial additions without changing advertising code."""
from pathlib import Path
import json,re
from html import escape

# User confirmed the product and requested the site Tracking ID moon12-22.
KENKO_URL = 'https://www.amazon.co.jp/dp/B0HGLYNXFL/ref=cm_sw_r_as_gl_api_gl_i_4830MMZ81CJ0A54WRMM4?linkCode=ml1&tag=moon12-22&linkId=274ae2af9296babbc8b755b1f9d4ffeb'
KENKO_PAGES = ('tools/kenko-8x21.html', 'notes/binoculars.html', 'notes/live-kit.html', 'notes/live-items-picks.html', 'notes/nogizaka-live-first.html', 'notes/sakurazaka-live-first.html', 'notes/hinatazaka-live-first.html', 'notes/sakura-6th-prep.html')
KENKO_LINK = '<a class="outlink" href="' + escape(KENKO_URL, quote=True) + '" target="_blank" rel="sponsored nofollow noopener noreferrer">Amazonで価格と在庫を見る ↗</a>'

FAVLUV_URL = 'https://www.amazon.co.jp/dp/B0C6TDW8MG/ref=cm_sw_r_as_gl_api_gl_i_DGBV37TE9DJA1W1WMCQM?linkCode=ml1&tag=moon12-22&linkId=b5b541f62d892920eee801ee74cfa36d'
FAVLUV_PAGES = ('tools/favluv-regular.html', 'notes/photo-storage.html', 'notes/photo-sleeves.html', 'notes/storage-picks.html', 'notes/keyaki-goods-care.html')
FAVLUV_LINK = '<a class="outlink" href="' + escape(FAVLUV_URL, quote=True) + '" target="_blank" rel="sponsored nofollow noopener noreferrer">Amazonで価格と在庫を見る ↗</a>'

MINI_URL = 'https://www.amazon.co.jp/dp/B0C6TCY9LW/ref=cm_sw_r_as_gl_api_gl_i_HBAV60C5X5QCBZYQFF43?linkCode=ml1&tag=moon12-22&linkId=08df90a6641e7994b6e93e2fbe666f20'
MINI_PAGES = ('tools/favluv-mini.html', 'notes/storage-picks.html')
MINI_LINK = '<a class="outlink" href="' + escape(MINI_URL, quote=True) + '" target="_blank" rel="sponsored nofollow noopener noreferrer">Amazonで価格と在庫を見る ↗</a>'

def insert_purchase(text, purchase):
    marker = '<section class="edit-sources">'
    if marker in text:
        return text.replace(marker, purchase+marker, 1)
    return text.replace('</article>', purchase+'</article>', 1)


 
# Offer related items without suggesting that a historic group good is the item for sale.
DISCOVERY_PRODUCTS = {
    'index.html': ('ライブ・収納の推し活グッズ', (('ケンコーの8倍双眼鏡', KENKO_LINK), ('生写真の収納に使えるバインダー', FAVLUV_LINK), ('トレカ用のミニバインダー', MINI_LINK))),
    'checklist.html': ('席が遠いときに使える双眼鏡', (('ケンコーの8倍双眼鏡', KENKO_LINK),)),
    'size-check.html': ('写真・カードの収納用品', (('写真用のレギュラーバインダー', FAVLUV_LINK), ('トレカ用のミニバインダー', MINI_LINK))),
    'notes/real-meet-prep.html': ('持ち歩き用のカード収納', (('ファブラブ ミニバインダー', MINI_LINK),)),
    'notes/goods-20261116.html': ('生写真・トレカの収納用品', (('写真用のレギュラーバインダー', FAVLUV_LINK), ('トレカ用のミニバインダー', MINI_LINK))),
}

def related_products(rel):
    if rel in DISCOVERY_PRODUCTS:
        return DISCOVERY_PRODUCTS[rel]
    if rel.startswith('groups/') and rel != 'groups/aobazaka.html':
        return 'ライブ・収納の推し活グッズ', (('ケンコーの8倍双眼鏡', KENKO_LINK), ('生写真の収納に使えるバインダー', FAVLUV_LINK))
    if rel.startswith('goods/'):
        if any(word in rel for word in ('photo', 'holder')):
            return '生写真の収納用品', (('ファブラブ レギュラーバインダー', FAVLUV_LINK),)
        if any(word in rel for word in ('tour', 'towel', 'pen', 'summer', 'nobori')):
            return 'ライブの持ち物', (('ケンコーの8倍双眼鏡', KENKO_LINK),)
    return None


def add_live_item_picks(text):
    products = (
        ('遠い席でステージを追いたい',
         'ケンコー ウルトラビューH 8×21DH（ブラック）。メガネのまま使う予定なら、レビューで「メガネ」「視野」を手がかりに、見やすさの感想を探してみてください。', KENKO_LINK),
        ('現地で買った生写真を整理したい',
         'キングジム ファブラブ レギュラー FL5210-Y。生写真をスリーブのまま収納したいなら、スリーブ込みの外寸を測ってから、対応リフィルのポケット内寸を確認しましょう。', FAVLUV_LINK),
        ('トレカを持ち歩きたい',
         'キングジム ファブラブ ミニ FL5200-OR。小型カード向けです。スリーブ込みの寸法で入るか確認してください。', MINI_LINK),
    )
    cards = ''.join(
        f'<section class="callout"><h3>{heading}</h3><p>{description}</p>{link}</section>'
        for heading, description, link in products
    )
    picks = '<section aria-labelledby="live-picks-heading"><h2 id="live-picks-heading">用途別に選べる推し活グッズ</h2>' + cards + '</section>'
    marker = '<section class="edit-sources">'
    if marker not in text:
        raise ValueError('Missing sources section on live item picks')
    return text.replace(marker, picks + marker, 1)


def apply(out):
    source=Path(__file__).parent
    additions=json.loads((source/'monetization-content.json').read_text())
    (out/'decision-guide.css').write_text((source/'decision-guide.css').read_text())
    for path in out.rglob('*.html'):
        if path.name.startswith('google'): continue
        text=path.read_text()
        rel=path.relative_to(out).as_posix()
        if rel in KENKO_PAGES:
            purchase = '<section class="callout"><h2>ケンコー8倍・ブラックをAmazonで確認</h2><p>ウルトラビューH 8×21DH FMC-MATBK。価格・在庫はAmazonでご確認ください。</p>' + KENKO_LINK + '</section>'
            if rel == 'notes/hinatazaka-live-first.html':
                nav = '<nav class="edit-toc"'
                if text.count(nav) != 1:
                    raise ValueError('Missing or duplicate contents navigation: ' + rel)
                quick = ('<p><strong>当日準備を先に確認：</strong> '
                         '<a href="#part-4">電子チケットと本人確認</a> ／ '
                         '<a href="#part-5">冬の持ち物</a> ／ '
                         '<a href="#aichi-goods-pickup">愛知のグッズ会場受取</a> ／ '
                         '<a href="#live-binoculars">双眼鏡が必要か確認</a></p>')
                text = text.replace(nav, quick + nav, 1)
                purchase = ('<section class="callout" id="live-binoculars">'
                            '<h2>双眼鏡は必要？ 遠い席で表情を見たい人向け</h2>'
                            '<p>ステージ全体を楽しむなら、無理に買い足す必要はありません。'
                            '表情も見たい人が荷物を軽くしたいなら、ケンコーの8倍・190gのモデルが比較候補です。'
                            '会場指定の持ち物ではありません。</p>'
                            '<p>ウルトラビューH 8×21DH FMC-MATBK。'
                            '購入前に型番・到着予定日を確認してください。</p>'
                            + '<p><small>広告：Amazon</small><br>' + KENKO_LINK + '</p>'
                            + '</section>')
                text = insert_purchase(text, purchase)
            elif rel == 'notes/live-items-picks.html':
                text = add_live_item_picks(text)
            elif rel == 'notes/live-kit.html':
                pattern = r'<div class="callout">(?:(?!</div>).)*href="/tools/kenko-8x21\.html"(?:(?!</div>).)*</div>'
                anchor = re.search(pattern, text, re.S)
                if not anchor:
                    raise ValueError('Missing Kenko model discussion: ' + rel)
                text = text[:anchor.end()] + purchase + text[anchor.end():]
            else:
                text=insert_purchase(text, purchase) if rel in ('notes/nogizaka-live-first.html', 'notes/sakurazaka-live-first.html', 'notes/hinatazaka-live-first.html', 'notes/sakura-6th-prep.html', 'notes/keyaki-goods-care.html') else text.replace('</article>', purchase+'</article>', 1)
        if rel in FAVLUV_PAGES:
            purchase = '<section class="callout"><h2>ファブラブ レギュラー・黄色をAmazonで確認</h2><p>キングジム FL5210-Y（レギュラー・6穴・イエロー）。小型のミニ FL5200とは別仕様です。収納する写真・スリーブとポケット内寸を照合してください。価格・在庫・販売元はリンク先で確認できます。</p>' + FAVLUV_LINK + '</section>'
            text=insert_purchase(text, purchase) if rel in ('notes/nogizaka-live-first.html', 'notes/sakurazaka-live-first.html', 'notes/hinatazaka-live-first.html', 'notes/sakura-6th-prep.html', 'notes/keyaki-goods-care.html') else text.replace('</article>', purchase+'</article>', 1)
        if rel in MINI_PAGES:
            purchase = '<section class="callout"><h2>ファブラブ ミニ・オレンジをAmazonで確認</h2><p>キングジム FL5200-OR（ミニ・3穴・オレンジ）。小型カード向けで、L判写真用ではありません。スリーブ込みのカード寸法とポケット内寸を照合してください。レギュラー FL5210とはサイズ・穴数が異なります。価格・在庫・販売元はリンク先でご確認ください。</p>' + MINI_LINK + '</section>'
            text=insert_purchase(text, purchase) if rel in ('notes/nogizaka-live-first.html', 'notes/sakurazaka-live-first.html', 'notes/hinatazaka-live-first.html', 'notes/sakura-6th-prep.html', 'notes/keyaki-goods-care.html') else text.replace('</article>', purchase+'</article>', 1)
        if rel == 'tools.html':
            purchase = '<section class="prose"><h2>商品を選んでAmazonで確認</h2><p>型番・色を確認した3商品です。用途と寸法を比べ、必要なものを選んでください。</p>'
            purchase += '<section class="callout"><h3>ライブ用の双眼鏡：ケンコー8倍・ブラック</h3><p>ウルトラビューH 8×21DH FMC-MATBK。倍率だけでなく、視野・重さ・眼鏡での使いやすさも確認。席からの見え方を保証するものではありません。</p>'+KENKO_LINK+'</section>'
            purchase += '<section class="callout"><h3>写真・カードの整理：ファブラブ レギュラー・黄色</h3><p>FL5210-Y、6穴。収納する写真・スリーブとポケット内寸を照合してください。</p>'+FAVLUV_LINK+'</section>'
            purchase += '<section class="callout"><h3>小型カードの整理：ファブラブ ミニ・オレンジ</h3><p>FL5200-OR、3穴。L判写真用ではありません。カードをスリーブに入れた外寸と照合してください。</p>'+MINI_LINK+'</section>'
            purchase += '<p>価格・在庫・販売元・配送条件はAmazonで確認してください。実使用レビューや購入者レビューの要約は掲載していません。</p></section>'
            text=text.replace('</main>',purchase+'</main>',1)
        recommendation = related_products(rel)
        if recommendation:
            heading, products = recommendation
            entries = ''.join('<p><strong>'+name+'</strong><br>'+link+'</p>' for name, link in products)
            purchase = '<section class="prose wrap"><h2>'+heading+'</h2><p>広告</p>'+entries+'</section>'
            text = text.replace('</main>', purchase+'</main>', 1)
        addition=additions.get(rel)
        if addition:
            # Keep additions inside the existing article column.
            marker='</article>' if '</article>' in text else '</main>'
            text=text.replace(marker,addition+marker,1)
        text=text.replace('</head>','<link rel="stylesheet" href="/decision-guide.css"></head>')
        if rel in ('goods/nogi-photo-holder24.html','goods/nogi-photo-holder25.html'):
            year='2024' if '24.html' in rel else '2025'
            text=text.replace('乃木坂46 個別生写真ホルダー｜','乃木坂46 個別生写真ホルダー '+year+'年販売分｜')
            text=text.replace('<h1>個別生写真ホルダー</h1>','<h1>個別生写真ホルダー '+year+'年販売分</h1>')
        path.write_text(shopping_guide(text, rel))

def shopping_guide(text, rel):
    if rel == 'index.html':
        nav = """<nav class="wrap" aria-label="用途別の買い物ガイド" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,235px),1fr));gap:12px;margin:22px auto">
<a style="background:#f3edfc;color:#482973;padding:18px;border-radius:14px" href="/notes/binoculars.html"><strong>ライブで推しを追いたい</strong><br>8倍で見える範囲を距離別に見る →</a>
<a style="background:#fff0f4;color:#71274d;padding:18px;border-radius:14px" href="/notes/photo-storage.html"><strong>生写真をきれいに残したい</strong><br>スリーブとファイルの選び方 →</a>
<a style="background:#e7f5fc;color:#164767;padding:18px;border-radius:14px" href="/checklist.html"><strong>初めてのライブに備えたい</strong><br>持ち物をチェックする →</a></nav>"""
        pos = text.find('</section>',text.find('<main'))
        if pos >= 0:
            text = text[:pos+10]+nav+text[pos+10:]
    if rel in ('notes/photo-storage.html','notes/photo-sleeves.html'):
        guide = """<section class="callout"><h2>生写真をスリーブごと入れるなら</h2>
<p>たとえばスリーブ込みで幅91×高さ130mm、ポケット内寸が90×132mmなら、幅が1mm足りません。高さに余裕があっても、写真を曲げて入れるのは避けましょう。</p>
<p><a href="/size-check.html">手元の写真とポケットの寸法を比べる →</a></p>
<p>会報やチケットも一冊にまとめるなら、キングジムのファブラブ FL5210（黄色・6穴）が候補です。付属の通常タイプは3枚、カードタイプは2枚。生写真は通常タイプの内寸を確認してください。大量の写真を同じ大きさで並べるなら、写真専用の多面アルバムのほうが一覧しやすくなります。</p>
<p><a href="https://www.kingjim.co.jp/sp/favluv/">キングジム公式で付属リフィルを見る</a></p><small>広告・ファブラブ レギュラー</small><br>""" + FAVLUV_LINK + '</section>'
        text = re.sub(r'<section class="callout"><h2>ファブラブ レギュラー・黄色をAmazonで確認</h2>.*?</section>', '',text,flags=re.S)
        text = after_intro(text,guide)
    if rel == 'notes/binoculars.html':
        guide = """<section class="callout"><h2>8倍の双眼鏡で、ステージのどこまで見える？</h2>
<p>ケンコーのウルトラビューH 8×21DH FMC-MATBK（190g）を例にすると、50m先で一度に見える横幅は約5.6mです。中央のメンバーを追うときと、横に広がるフォーメーションを楽しむときで使い分けましょう。</p>
<table style="width:100%;text-align:left"><thead><tr><th>対象までの距離</th><th>見える横幅の目安</th></tr></thead><tbody><tr><td>30m</td><td>約3.4m</td></tr><tr><td>50m</td><td>約5.6m</td></tr><tr><td>100m</td><td>約11.2m</td></tr></tbody></table>
<p><small><a href="https://www.kenko-tokina.co.jp/optics/binoculars/compactd/uvh/8x21dh_fmc_matbk.html">メーカー公表値</a>の「1000m先で111.8m」から距離に比例させた概算です。同じ8倍でも機種で視野は変わります。顔の細部が見えるかは照明や手ブレにも左右されます。</small></p>
<p>花道を移動する推しを追うなら、まず肉眼で見つけてから、そのまま目の前に双眼鏡を上げると探しやすくなります。演出全体を見たい時間が長ければ、購入を急ぐ必要はありません。</p><small>広告・ケンコー8倍 ブラック</small><br>""" + KENKO_LINK + '</section>'
        text = re.sub(r'<section class="callout"><h2>ケンコー8倍・ブラックをAmazonで確認</h2>.*?</section>', '',text,flags=re.S)
        text = after_intro(text,guide)
    return text

def after_intro(text, guide):
    start = text.find('</h1>')
    pos = text.find('</p>',start)
    if start >= 0 and pos >= 0 and pos < text.find('<h2',start):
        return text[:pos+4]+guide+text[pos+4:]
    return text.replace('</h1>', '</h1>'+guide, 1)
