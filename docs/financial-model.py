# CleanConnect 3-year projection. All inputs are assumptions from docs/01-business-model.md. Run: python3 docs/financial-model.py
yrs={'Y1':dict(b=6000,avg=160,take=0.16,host=(0,80),plus=(0,150),feat=(0,30),mkt=90e3,team=120e3,tech=6e3,ins=25e3,ga=15e3),
     'Y2':dict(b=30000,avg=165,take=0.16,host=(80,350),plus=(150,900),feat=(30,120),mkt=300e3,team=420e3,tech=24e3,ins=50e3,ga=40e3),
     'Y3':dict(b=85000,avg=170,take=0.16,host=(350,900),plus=(900,2500),feat=(120,300),mkt=650e3,team=900e3,tech=60e3,ins=90e3,ga=80e3)}
cum=0
for y,d in yrs.items():
    gmv=d['b']*d['avg']; tx=gmv*d['take']
    avg=lambda t:(t[0]+t[1])/2
    subs=avg(d['host'])*29*12+avg(d['plus'])*9.99*12+avg(d['feat'])*19*12
    rev=tx+subs
    # variable: processing 2.9%*(gmv*1.05)+0.30; payout .25%*pro +0.25 +0.25 acct; claims 1%; support $1.25
    var=d['b']*(0.30+0.25+0.25+1.25)+gmv*1.05*0.029+gmv*0.85*0.0025+gmv*0.01+subs*0.035
    gp=rev-var; opex=d['mkt']+d['team']+d['tech']+d['ins']+d['ga']; ebitda=gp-opex; cum+=ebitda
    print(f"{y}: bookings {d['b']:,} GMV ${gmv:,.0f} tx ${tx:,.0f} subs ${subs:,.0f} rev ${rev:,.0f} var ${var:,.0f} GP ${gp:,.0f} ({gp/rev:.0%}) opex ${opex:,.0f} EBITDA ${ebitda:,.0f} cum ${cum:,.0f}")
