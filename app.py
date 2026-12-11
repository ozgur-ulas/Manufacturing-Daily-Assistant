from pathlib import Path
import pandas as pd
import streamlit as st
from src.analytics import briefing

st.set_page_config(page_title='Manufacturing Daily Copilot',layout='wide')
st.title('Manufacturing Daily Copilot')
st.caption('v0.1 | Local-first, rule-based engineering briefing | Synthetic demo data')
base=Path(__file__).parent/'data'/'sample'
with st.sidebar:
    st.header('Input data')
    st.write('Upload optional CSV files or use synthetic samples.')
    uploaded={key:st.file_uploader(f'{key.title()} CSV',type='csv',key=key) for key in ('production','downtime','maintenance')}
try:
    dfs={key:pd.read_csv(uploaded[key] if uploaded[key] is not None else base/f'{key}.csv') for key in uploaded}
    dates=pd.to_datetime(dfs['production']['date'],errors='raise')
    if dates.empty: st.warning('No production dates available.');st.stop()
    selected=st.date_input('Briefing date',value=dates.max().date(),min_value=dates.min().date(),max_value=dates.max().date())
    report=briefing(dfs['production'],dfs['downtime'],dfs['maintenance'],selected)
except (ValueError,KeyError,TypeError, pd.errors.ParserError) as exc:
    st.error(f'Input validation error: {exc}');st.stop()

def fmt_pct(value): return f'{value:.1%}' if value is not None else 'N/A'
a,b,c,d=st.columns(4)
a.metric('Attainment',fmt_pct(report['attainment']))
b.metric('Scrap rate',fmt_pct(report['scrap_rate']))
c.metric('Downtime today',f"{report['stop_minutes']:.0f} min")
d.metric('Stop events today',len(report['stops']))
st.subheader(f"Daily briefing | {report['date']}")
st.write(f"Recorded {report['actual']:,} station operations against {report['target']:,} planned; {report['scrap']:,} scrap units. These are summed station counts, not finished-line output.")
st.subheader('Suggested priorities (rule-based)')
if report['priorities']:
    for i,item in enumerate(report['priorities'],1):st.write(f'{i}. {item}')
else:st.info('No priority triggers for this date.')
left,right=st.columns(2)
with left:
    st.subheader('Downtime by station')
    st.dataframe(report['by_station'],use_container_width=True,hide_index=True)
    st.subheader('Downtime events (source records)')
    st.dataframe(report['stops'],use_container_width=True,hide_index=True)
with right:
    st.subheader('Recurring issues (trailing 7 days)')
    st.dataframe(report['recurring'],use_container_width=True,hide_index=True)
    st.subheader('Overdue actions')
    st.dataframe(report['overdue'],use_container_width=True,hide_index=True)
st.info('Interpretation is not diagnosis. Verify events and actions with responsible engineers. No AI chat or external API is used in v0.1.')
