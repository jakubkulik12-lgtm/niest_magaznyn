from datetime import datetime
import streamlit as st
from magazyn import generuj_towary, przyjecie, wydanie

st.set_page_config(page_title="Magazyn WMS – Etap 1", page_icon="📦", layout="wide")
st.title("📦 Magazyn – Części i akcesoria rowerowe")

# Inicjalizacja danych tylko raz na sesję
if "towary" not in st.session_state:
    st.session_state.towary = generuj_towary(seed=42)

if "historia" not in st.session_state:
    st.session_state.historia = []

df_stan = st.session_state.towary

# Kafelki podsumowania (KPI)
suma_sztuk = int(df_stan["liczba"].sum())
wartosc_laczna = float(df_stan["wartosc_pln"].sum())
niskie_stany = int((df_stan["liczba"] <= 5).sum())

k1, k2, k3, k4 = st.columns(4)
k1.metric("Łączna liczba sztuk", f"{suma_sztuk} szt.")
k2.metric("Wartość zapasu", f"{wartosc_laczna:,.2f} PLN".replace(",", " "))
k3.metric("Liczba pozycji", f"{len(df_stan)}")
k4.metric("Niski stan (≤ 5 szt.)", f"{niskie_stany} poz.")

# Alert niskiego stanu zapasu
if niskie_stany > 0:
    towary_niskie = df_stan.loc[df_stan["liczba"] <= 5, "nazwa"].tolist()
    st.warning(f"Uwaga – niski stan zapasu (≤ 5 szt.): {', '.join(towary_niskie)}")

st.divider()

# Formularz operacji magazynowych
with st.form("formularz_magazyn", clear_on_submit=True):
    st.subheader("Nowa operacja magazynowa")

    dostepne_nazwy = df_stan["nazwa"].tolist()
    wybor_listy = st.selectbox(
        "Wybierz istniejący towar z listy (opcjonalnie)",
        options=[""] + dostepne_nazwy,
    )
    towar_wpisany = st.text_input(
        "Lub wpisz nazwę towaru (również nowy asortyment)",
        placeholder="np. Przerzutka tylna 10s",
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    with col2:
        cena_wej = st.number_input(
            "Cena jednostkowa [PLN] (dla dostawy / nowego towaru)",
            min_value=0.0,
            step=1.0,
            value=0.0,
            help="Zostaw 0.0, aby przy przyjęciu istniejącego towaru zachować jego dotychczasową cenę.",
        )
    with col3:
        operacja = st.radio(
            "Typ operacji",
            options=["Przyjęcie", "Wydanie"],
            horizontal=True,
        )

    zatwierdz = st.form_submit_button("Zatwierdź")

if zatwierdz:
    nazwa_docelowa = towar_wpisany.strip() if towar_wpisany.strip() else wybor_listy.strip()
    try:
        if operacja == "Przyjęcie":
            cena_do_przekazania = float(cena_wej) if cena_wej > 0 else None
            st.session_state.towary = przyjecie(
                st.session_state.towary,
                nazwa_docelowa,
                int(ilosc),
                cena_pln=cena_do_przekazania,
            )
            opis = f"PZ +{int(ilosc)} szt. | {nazwa_docelowa}"
        else:
            st.session_state.towary = wydanie(
                st.session_state.towary,
                nazwa_docelowa,
                int(ilosc),
            )
            opis = f"WZ -{int(ilosc)} szt. | {nazwa_docelowa}"

        czas = datetime.now().strftime("%H:%M:%S")
        st.session_state.historia.insert(0, f"[{czas}] {opis}")
        st.success(f"Zapisano operację: {opis}")
        st.rerun()
    except ValueError as err:
        st.error(str(err))

# Sekcja tabeli i wykresu obok siebie
df_aktualny = st.session_state.towary

col_lewa, col_prawa = st.columns([1.15, 1])

with col_lewa:
    st.subheader("Stan magazynowy")
    sort_opcja = st.selectbox(
        "Sortuj tabelę według",
        options=[
            "Domyślna kolejność",
            "Wartość PLN (malejąco)",
            "Liczba sztuk (malejąco)",
            "Liczba sztuk (rosnąco)",
            "Nazwa (A–Z)",
        ],
    )

    df_widok = df_aktualny.copy()
    if sort_opcja == "Wartość PLN (malejąco)":
        df_widok = df_widok.sort_values(by="wartosc_pln", ascending=False)
    elif sort_opcja == "Liczba sztuk (malejąco)":
        df_widok = df_widok.sort_values(by="liczba", ascending=False)
    elif sort_opcja == "Liczba sztuk (rosnąco)":
        df_widok = df_widok.sort_values(by="liczba", ascending=True)
    elif sort_opcja == "Nazwa (A–Z)":
        df_widok = df_widok.sort_values(by="nazwa", ascending=True)

    st.dataframe(
        df_widok,
        use_container_width=True,
        hide_index=True,
        column_config={
            "nazwa": "Towar",
            "liczba": st.column_config.NumberColumn("Liczba [szt.]", format="%d"),
            "cena_pln": st.column_config.NumberColumn("Cena [PLN]", format="%.2f zł"),
            "wartosc_pln": st.column_config.NumberColumn("Wartość [PLN]", format="%.2f zł"),
        },
    )

with col_prawa:
    st.subheader("Wykres stanu magazynu")
    tryb_wykresu = st.radio(
        "Co pokazać na wykresie?",
        options=["Wartość zapasu [PLN]", "Liczba sztuk [szt.]"],
        horizontal=True,
    )

    df_wykres = df_aktualny.sort_values(
        by="wartosc_pln" if tryb_wykresu == "Wartość zapasu [PLN]" else "liczba",
        ascending=False,
    )

    if tryb_wykresu == "Wartość zapasu [PLN]":
        st.bar_chart(
            df_wykres,
            x="nazwa",
            y="wartosc_pln",
            x_label="Towar",
            y_label="Wartość [PLN]",
            horizontal=True,
            sort=False,
        )
    else:
        st.bar_chart(
            df_wykres,
            x="nazwa",
            y="liczba",
            x_label="Towar",
            y_label="Liczba sztuk",
            horizontal=True,
            sort=False,
        )

# Dziennik operacji w pamięci sesji
if st.session_state.historia:
    with st.expander("Dziennik operacji w bieżącej sesji", expanded=False):
        for wpis in st.session_state.historia:
            st.write(wpis)
