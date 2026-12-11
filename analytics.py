import pandas as pd

REQUIRED = {
    'production': {'date','station','actual_units','target_units','scrap_units'},
    'downtime': {'event_id','timestamp','station','reason','duration_min'},
    'maintenance': {'action_id','station','issue','action','status','due_date'},
}

def validate(df, kind):
    missing = REQUIRED[kind] - set(df.columns)
    if missing:
        raise ValueError(f"{kind}: missing columns: {', '.join(sorted(missing))}")
    return df.copy()

def briefing(production, downtime, maintenance, selected_date):
    p=validate(production,'production'); d=validate(downtime,'downtime'); m=validate(maintenance,'maintenance')
    date=pd.Timestamp(selected_date).normalize()
    p['date']=pd.to_datetime(p['date'],errors='raise').dt.normalize()
    d['timestamp']=pd.to_datetime(d['timestamp'],errors='raise')
    m['due_date']=pd.to_datetime(m['due_date'],errors='raise').dt.normalize()
    for col in ['actual_units','target_units','scrap_units']:
        p[col]=pd.to_numeric(p[col],errors='raise')
    d['duration_min']=pd.to_numeric(d['duration_min'],errors='raise')
    if (p[['actual_units','target_units','scrap_units']]<0).any().any() or (d['duration_min']<0).any() or (p['scrap_units']>p['actual_units']).any():
        raise ValueError('Invalid negative values or scrap greater than actual production')
    today=p[p['date']==date]; stops=d[d['timestamp'].dt.normalize()==date]
    actual=int(today['actual_units'].sum()); target=int(today['target_units'].sum()); scrap=int(today['scrap_units'].sum())
    total_minutes=float(stops['duration_min'].sum())
    trailing=d[(d['timestamp']>=date-pd.Timedelta(days=6)) & (d['timestamp']<date+pd.Timedelta(days=1))]
    repeated=(trailing.groupby(['station','reason']).agg(events=('event_id','count'),minutes=('duration_min','sum')).reset_index())
    repeated=repeated[repeated['events']>=2].sort_values(['events','minutes'],ascending=False)
    open_actions=m[(m['status'].str.lower()!='closed') & (m['due_date']<date)].copy()
    by_station=stops.groupby('station',as_index=False)['duration_min'].sum().sort_values('duration_min',ascending=False)
    priorities=[]
    if not by_station.empty:
        row=by_station.iloc[0]; priorities.append(f"Investigate {row['station']}: {row['duration_min']:.0f} min downtime today (see downtime events).")
    if not repeated.empty:
        row=repeated.iloc[0]; priorities.append(f"Review recurrence: {row['station']} / {row['reason']} ({int(row['events'])} events in 7 days).")
    if not open_actions.empty:
        priorities.append(f"Follow up {len(open_actions)} overdue open action(s): {', '.join(open_actions['action_id'].astype(str).tolist())}.")
    return dict(date=date.date(),actual=actual,target=target,scrap=scrap,attainment=actual/target if target else None,scrap_rate=scrap/actual if actual else None,stops=stops,stop_minutes=total_minutes,by_station=by_station,recurring=repeated,overdue=open_actions,priorities=priorities)
