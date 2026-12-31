"""Monta o feed.xml do podcast a partir do episodios.json (só episódios cujo horário já chegou)."""
import json, datetime, html
from email.utils import format_datetime
s = json.load(open("show.json", encoding="utf-8")); eps = json.load(open("episodios.json", encoding="utf-8"))
agora = datetime.datetime.now(datetime.timezone.utc)
def dt(x): return datetime.datetime.strptime(x, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
vis = sorted([e for e in eps if dt(e["publicar_em_utc"]) <= agora], key=lambda e: e["publicar_em_utc"], reverse=True)
E = html.escape
itens = "".join(f"""
  <item>
   <title>{E(e['titulo'])}</title>
   <description><![CDATA[{e['descricao'].replace(']]>', '')}]]></description>
   <itunes:summary><![CDATA[{e['descricao'].replace(']]>', '')}]]></itunes:summary>
   <enclosure url="{E(e['url'])}" length="{e['bytes']}" type="audio/mpeg"/>
   <guid isPermaLink="false">{E(e['guid'])}</guid>
   <pubDate>{format_datetime(dt(e['publicar_em_utc']))}</pubDate>
   <itunes:duration>{e['duracao']}</itunes:duration>
   <itunes:episodeType>full</itunes:episodeType>
   <itunes:explicit>false</itunes:explicit>
  </item>""" for e in vis)
xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:content="http://purl.org/rss/1.0/modules/content/">
 <channel>
  <title>{E(s['titulo'])}</title>
  <link>{E(s['site'])}</link>
  <atom:link href="{s['base']}/feed.xml" rel="self" type="application/rss+xml"/>
  <atom:link href="https://pubsubhubbub.appspot.com/" rel="hub"/>
  <language>{s['idioma']}</language>
  <description>{E(s['descricao'])}</description>
  <itunes:subtitle>{E(s['subtitulo'])}</itunes:subtitle>
  <itunes:summary>{E(s['descricao'])}</itunes:summary>
  <itunes:author>{E(s['autor'])}</itunes:author>
  <itunes:owner><itunes:name>{E(s['autor'])}</itunes:name><itunes:email>{E(s['email'])}</itunes:email></itunes:owner>
  <itunes:image href="{s['base']}/capa.jpg"/>
  <image><url>{s['base']}/capa.jpg</url><title>{E(s['titulo'])}</title><link>{E(s['site'])}</link></image>
  <itunes:category text="{E(s['categoria'])}"><itunes:category text="{E(s['subcategoria'])}"/></itunes:category>
  <itunes:explicit>{'true' if s['explicito'] else 'false'}</itunes:explicit>
  <itunes:type>episodic</itunes:type>{itens}
 </channel>
</rss>
"""
antigo = open("feed.xml", encoding="utf-8").read() if __import__("os").path.exists("feed.xml") else ""
if antigo != xml:
    open("feed.xml", "w", encoding="utf-8").write(xml); print("feed.xml atualizado:", len(vis), "episódios")
else:
    print("feed.xml sem mudança")
