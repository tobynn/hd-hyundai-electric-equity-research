"""Discount-rate and reverse-DCF checks on the historical 2026-11-26 model."""
import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
d=json.loads((root/'model/coherent_rebuild_20261127.json').read_text())
rows=d['forecast'];shares=d['shares'];cash=d['q4_bridge']['cash_2026e'];nci=d['dcf']['nci'];roic=d['terminal_roic'];tax=d['tax'];price=556000
def calc(w,g):
    pv=sum(r['fcff']/(1+w)**i for i,r in enumerate(rows,1))
    pt=rows[-1]['nopat']*(1+g)*(1-g/roic)/(w-g)/(1+w)**5
    return (pv+pt+cash-nci)*1e9/shares
grid=[{'wacc':w,'growth':g,'price':calc(w,g)} for w in [.085,.09495,.105] for g in [.015,.022,.03]]
w=d['wacc'];g=d['growth'];market_equity=price*shares/1e9
required_pv_terminal=market_equity-cash+nci-d['dcf']['pv_fcff']
required_2031_nopat=required_pv_terminal*(w-g)*(1+w)**5/((1+g)*(1-g/roic))
out={'reference_close_date':'2026-12-07','reference_close':price,'reference_price_source':'https://markets.hankyung.com/stock/267260/chart','target_historical':333000,'price_difference_only':333000/price-1,'sensitivity':grid,'reverse_dcf':{'equity_bn':market_equity,'required_pv_terminal_bn':required_pv_terminal,'required_2031_nopat_bn':required_2031_nopat,'implied_2031_ebit_margin':required_2031_nopat/(1-tax)/rows[-1]['revenue'],'base_2031_nopat_bn':rows[-1]['nopat'],'base_2031_margin':rows[-1]['margin']},'one_pctpoint_2027_margin_one_year_only_per_share':rows[0]['revenue']*.01*(1-tax)/(1+w)*1e9/shares,'one_hundred_billion_won_equity_per_share':100e9/shares,'warnings':['reverse is a mechanical ceteris-paribus condition, not an actual market forecast','2026-12-07 price is for context; enterprise cash and NCI remain older estimates','current investment opinion is not updated','one-year margin sensitivity excludes future and terminal spillovers']}
(root/'model/report_checks_20261208.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(out,ensure_ascii=False,indent=2))
