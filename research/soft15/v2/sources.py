from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib,json,requests
from datetime import datetime,timezone

SOURCES = {
 'BTI':'https://depositaryreceipts.citi.com/adr/guides/divxml.aspx?Type=D&cusip=110448107',
 'ABEV':'https://depositaryreceipts.citi.com/adr/guides/divxml.aspx?Type=D&cusip=02319V103',
 'BUD':'https://depositaryreceipts.citi.com/adr/guides/divxml.aspx?Type=D&cusip=03524A108',
 'IMBBY':'https://depositaryreceipts.citi.com/adr/guides/divxml.aspx?Type=D&cusip=45262P102',
 'IMBBY_JPM_2024':'https://api.markitdigital.com/jpmadr-public/v1/cms/document?cmsId=a4f04a39394f4d2287754b601b48c565',
 'PM':'https://www.pmi.com/investor-relations/pm-stock-and-bond-information',
 'KO':'https://investors.coca-colacompany.com/stock-info/dividends',
 'ABEV_local':'https://ri.ambev.com.br/en/informacoes-aos-acionistas/dividendos-e-jcp/',
 'IMBBY_local':'https://www.imperialbrandsplc.com/investor-hub/shareholder-centre/dividends',
 'jpm_div_0':'https://api.markitdigital.com/jpmadr-public/v1/dr/dividends/45262P102?currentPosition=0&pageSize=100&announcementFilter=final',
 'KO_annual':'https://investors.coca-colacompany.com/stock-info/year-end',
 'BTI_2021_final':'https://depositaryreceipts.citi.com/adr/guides/viewDocument.aspx?annid=2&divid=035&secid=BATO&type=P',
 'SCHD_primary':'https://www.schwabassetmanagement.com/sites/g/files/eyrktu361/files/product_files/SCHD/SCHD_Fund_Distributions.CSV',
 'BUD_BNY_history':'https://www.adrbny.com/directory/dr-details/_jcr_content/root/drDetailsComponent.dividends.dividends.03524A108.html',
 'ABEV_2023_FINAL':'https://www.adrbny.com/bin/adr/export/exportDSF?cactnId=170000064465&exportFormat=pdf&statusCode=F',
 'PM_div':'https://philipmorrisinternational.gcs-web.com/dividends',

}
def fetch(item):
 key,url=item
 p=Path(__file__).parent/'raw'/f'{key}.raw'
 if p.exists():return
 for i in range(2):
  try:
   r=requests.get(url,timeout=13,headers={'User-Agent':'Mozilla/5.0'})
   r.raise_for_status()
   p.write_bytes(r.content)
   p.with_suffix('.json').write_text(json.dumps(dict(url=r.url,utc=datetime.now(timezone.utc).isoformat(),sha256=hashlib.sha256(r.content).hexdigest())))
   print(key,len(r.content),r.text[:70],flush=True)
   return
  except requests.RequestException as e:
   print(key,str(e),flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(max_workers=5) as e:list(e.map(fetch,SOURCES.items()))
