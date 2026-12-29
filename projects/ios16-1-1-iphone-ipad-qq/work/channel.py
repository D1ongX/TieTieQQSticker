import urllib.request,re,html
for p in range(6):
 try:
  url='https://t.me/s/QToolCI?before='+str(649-20*p)
  data=urllib.request.urlopen(url,timeout=6).read().decode()
  for num,content in re.findall(r'data-post="QToolCI/(d+)"(.*?)(?=class="tgme_widget_message_footer)',data,re.S|re.I):
   body=' '.join(html.unescape(re.sub('<.*?>',' ',content)).split())
   if '表情' in body or '面板' in body: print(num,body[:450])
 except Exception as err: print(err);break
