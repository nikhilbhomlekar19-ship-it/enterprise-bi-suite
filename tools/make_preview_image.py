"""Draws docs/assets/report-preview-executive-overview.png (a labelled mock-up from the warehouse numbers). Needs matplotlib; AW_CSV_DIR must point at the AdventureWorks CSVs."""
import sys, os, logging, decimal; sys.path.insert(0,'tools'); logging.getLogger('sqlglot').setLevel(logging.ERROR)
import harness, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np
con, st = harness.build(os.environ['AW_CSV_DIR'])
f=lambda v: float(v) if isinstance(v, decimal.Decimal) else v
q=lambda s: [tuple(f(v) for v in r) for r in con.execute(s).fetchall()]
FY=2025
J="from dw.fact_sales_line f join dw.dim_date d on d.date_key=f.order_date_key"
net=q(f"select sum(net_sales_amount), sum(gross_margin_amount) {J} where d.fiscal_year={FY}")[0]
py=q(f"select sum(net_sales_amount) {J} where d.fiscal_year={FY-1}")[0][0]
quota=q(f"select sum(q.quota_amount) from dw.fact_sales_quota q join dw.dim_date d on d.date_key=q.quota_month_key where d.fiscal_year={FY}")[0][0]
qs=q(f"select sum(f.net_sales_amount) {J} join dw.dim_salesperson s on s.salesperson_key=f.salesperson_key where d.fiscal_year={FY} and s.quota_status='Quota-carrying'")[0][0]
pur=q(f"select sum(line_total_amount), sum(on_time_flag)*1.0/sum(shipped_flag) from dw.fact_purchase_line f join dw.dim_date d on d.date_key=f.order_date_key where d.fiscal_year={FY}")[0]
hc=q("select sum(headcount_flag) from dw.fact_headcount_monthly where month_end_date_key=20250630")[0][0]
kpis=[("Net Sales",f"${net[0]/1e6:.1f}M"),("YoY Growth %",f"{(net[0]/py-1)*100:+.1f}%"),("Gross Margin %",f"{net[1]/net[0]*100:.1f}%"),("Quota Attainment %",f"{qs/quota*100:.1f}%"),("Purchase Spend",f"${pur[0]/1e6:.1f}M"),("On-Time Delivery %",f"{pur[1]*100:.1f}%"),("Headcount",f"{int(hc):,}")]
months=q(f"select d.year_month_number, d.year_month_label, sum(f.net_sales_amount) {J} group by 1,2 order by 1")
mv={m[0]:m[2] for m in months}; fy=[m for m in months if 202407<=m[0]<=202506]
def r3(k):
    ks=sorted(mv); i=ks.index(k); w=ks[max(0,i-2):i+1]; return sum(mv[x] for x in w)/len(w)
pym={m[0]:mv.get(((m[0]//100)-1)*100+m[0]%100) for m in fy}
terr=q(f"select t.territory_name, sum(f.net_sales_amount) {J} join dw.dim_territory t on t.territory_key=f.territory_key where d.fiscal_year={FY} group by 1 order by 2 desc")
cat=q(f"select p.product_category, sum(f.net_sales_amount), sum(f.gross_margin_amount) {J} join dw.dim_product p on p.product_key=f.product_key where d.fiscal_year={FY} group by 1 order by 2 desc")
sc=q(f"select t.territory_name, sum(f.net_sales_amount), sum(f.gross_margin_amount)/sum(f.net_sales_amount) {J} join dw.dim_territory t on t.territory_key=f.territory_key where d.fiscal_year={FY} group by 1 order by 2 desc limit 6")
BL="#1F4E79"; fig=plt.figure(figsize=(12.8,7.2),dpi=100,facecolor="#F3F5F8")
def card(r,t,v):
    ax=fig.add_axes(r); ax.set_facecolor("white"); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_color("#E1E5EA")
    ax.text(.5,.64,v,ha="center",va="center",fontsize=19,color=BL,fontweight="bold"); ax.text(.5,.2,t,ha="center",va="center",fontsize=8.5,color="#555")
def panel(r,t):
    ax=fig.add_axes(r); ax.set_facecolor("white")
    for s in ax.spines.values(): s.set_color("#E1E5EA")
    ax.set_title(t,fontsize=9,color=BL,fontweight="bold",loc="left"); ax.tick_params(labelsize=7.5); return ax
fig.text(.012,.955,"Executive Overview",fontsize=15,color=BL,fontweight="bold")
for lab,x in [("Fiscal Year: FY2025",.20),("Territory: All",.35)]: fig.text(x,.955,lab,fontsize=9,color="#444",bbox=dict(boxstyle="round,pad=.4",fc="white",ec="#C9D1DA"))
fig.text(.988,.955,"Sales data through 29 Jun 2025",ha="right",fontsize=9,color="#444")
w=(1-.024)/7
for i,(t,v) in enumerate(kpis): card([.012+i*(w+.0006),.775,w-.004,.125],t,v)
ax=panel([.045,.45,.56,.28],"Net Sales - monthly, rolling 3M average and prior year"); xs=list(range(len(fy)))
ax.plot(xs,[m[2]/1e6 for m in fy],color=BL,lw=2,label="Net Sales"); ax.plot(xs,[r3(m[0])/1e6 for m in fy],color="#F18F01",lw=2,label="Rolling 3M Avg")
ax.plot(xs,[(pym[m[0]] if pym[m[0]] else float('nan'))/1e6 for m in fy],color="#8D99AE",lw=1.6,ls="--",label="Prior year")
ax.set_xticks(xs[::2]); ax.set_xticklabels([m[1] for m in fy][::2],fontsize=7); ax.set_ylabel("$M",fontsize=8); ax.legend(fontsize=7,frameon=False,loc="upper left"); ax.grid(axis="y",color="#EEE")
ax=panel([.665,.45,.32,.28],"Net Sales by Territory"); ax.barh([t[0] for t in terr][::-1],[t[1]/1e6 for t in terr][::-1],color=BL); ax.set_xlabel("$M",fontsize=8)
ax=panel([.045,.07,.4,.3],"Net Sales and Gross Margin by Category"); x=np.arange(len(cat))
ax.bar(x-.18,[c[1]/1e6 for c in cat],.36,color=BL,label="Net Sales"); ax.bar(x+.18,[c[2]/1e6 for c in cat],.36,color="#2E86AB",label="Gross Margin"); ax.set_xticks(x); ax.set_xticklabels([c[0] for c in cat],fontsize=8); ax.legend(fontsize=7,frameon=False); ax.set_ylabel("$M",fontsize=8)
ax=panel([.5,.07,.485,.3],"Territory scorecard"); ax.axis("off")
rows=[[s[0],f"${s[1]/1e6:.2f}M",f"{s[2]*100:.1f}%"] for s in sc]
tb=ax.table(cellText=rows,colLabels=["Territory","Net Sales","Gross Margin %"],loc="center",cellLoc="left"); tb.auto_set_font_size(False); tb.set_fontsize(8.5); tb.scale(1,1.55)
for (r,c),cell in tb.get_celld().items():
    cell.set_edgecolor("#E1E5EA")
    if r==0: cell.set_facecolor("#DCEBF7"); cell.set_text_props(fontweight="bold")
fig.text(.5,.012,"PREVIEW MOCK-UP: values are real (computed from the AdventureWorks warehouse, FY2025) but this image is drawn with matplotlib - it is NOT a Power BI screenshot.",ha="center",fontsize=8,color="#B04A00")
fig.savefig("docs/assets/report-preview-executive-overview.png"); print("saved", kpis)
