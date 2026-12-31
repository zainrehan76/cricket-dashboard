import matplotlib.pyplot as plt
import streamlit as st
import charts as ch
import filters as fl

st.set_page_config(page_title="ODI Cricket Dashboard", layout="wide")

@st.cache_data
def get_data():
    return fl.clean(fl.load_raw())

df = get_data()
num, cat, date = fl.column_types(df)

def pick(label, options, preferred, where=st):
    index = options.index(preferred) if preferred in options else 0
    return where.selectbox(label, options, index=index, format_func=ch.label,
                           key=f"{label}{st.session_state.get('run', 0)}")

# Sidebar filters. Changing "run" gives every widget a new key, which resets it.
run = st.session_state.setdefault("run", 0)
sb = st.sidebar
sb.header("Filters")

def reset():
    st.session_state.run += 1

sb.button("Reset filters", on_click=reset, width="stretch")

date_col = dates = None
if date:
    date_col = "match_date" if "match_date" in date else date[0]
    lo, hi = df[date_col].min().date(), df[date_col].max().date()
    dates = sb.date_input("Date range", (lo, hi), lo, hi, key=f"dates{run}")

c1 = pick("Category column", cat, "winner", sb)
v1 = sb.multiselect(f"{ch.label(c1)} (dropdown)", sorted(df[c1].unique()), key=f"v1{c1}{run}")
c2 = pick("Multi-select column", cat, "ground_country", sb)
v2 = sb.multiselect(f"{ch.label(c2)} values", sorted(df[c2].unique()), key=f"v2{c2}{run}")

num_col = pick("Range column", num, "total_runs", sb)
lo, hi = float(df[num_col].min()), float(df[num_col].max())
num_range = sb.slider("Value range", lo, hi, (lo, hi), key=f"range{num_col}{run}") if lo < hi else None
search = sb.text_input("Search text columns", key=f"search{run}", placeholder="e.g. Pakistan")

data = fl.apply_filters(df, date_col, dates, [(c1, v1), (c2, v2)], num_col, None if num_range == (lo, hi) else num_range, search)

st.title("ODI cricket matches")
st.write("Who wins, how much teams score and whether the toss matters in one day internationals.")
if data.empty:
    st.warning("No records match these filters. Widen a range or press Reset filters.")
    st.stop()

# KPI cards
k = st.columns(3)
k[0].metric("Total matches", f"{len(data):,}")
if "toss_winner_won" in data:
    k[1].metric("Toss winner also won", f"{(data.toss_winner_won == 'Yes').mean():.1%}")
main_num = "total_runs" if "total_runs" in num else num[0]
k[2].metric(f"Average {ch.label(main_num)}", f"{data[main_num].mean():,.1f}")
k = st.columns(3)
k[0].metric(f"Highest {ch.label(main_num)}", f"{data[main_num].max():,.0f}")
k[1].metric(f"Lowest {ch.label(main_num)}", f"{data[main_num].min():,.0f}")
if "score_team1" in data:
    k[2].metric("Average Team 1 score", f"{data.score_team1.mean():.0f}")

def show(fig, where=st):
    fig.tight_layout()
    where.pyplot(fig)
    plt.close(fig)

overview, trends, compare, relations = st.tabs(["Categories", "Trends", "Comparisons", "Relationships"])

with overview:
    col = pick("Category to summarise", cat, "winner")
    a, b = st.columns(2)
    show(ch.pie(data, col), a)
    show(ch.count(data, col), b)

with trends:
    if date_col:
        col = pick("Value over time", num, "total_runs")
        a, b = st.columns(2)
        show(ch.line(data, date_col, col), a)
        show(ch.area(data, date_col), b)
    else:
        st.info("This dataset has no date column.")

with compare:
    a, b = st.columns(2)
    group = pick("Group by", cat, "winner", a)
    value = pick("Numerical column", num, "total_runs", b)
    a, b = st.columns(2)
    show(ch.histogram(data, value), a)
    show(ch.bar(data, group, value), b)
    show(ch.box(data, group, value), a)
    show(ch.violin(data, group, value), b)

with relations:
    a, b, c = st.columns(3)
    x = pick("Scatter X", num, "score_team1", a)
    y = pick("Scatter Y", num, "score_team2", b)
    hue = pick("Colour by", cat, "time_of_day", c)
    show(ch.scatter(data, x, y, hue))
    show(ch.heatmap(data, num))

with st.expander("View filtered data"):
    st.dataframe(data.head(500))
