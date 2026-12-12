from datetime import datetime
import streamlit as st
from magazyn import generuj_towary, przyjecie, wydanie

st.set_page_config(page_title="System WMS – Etap 1", page_icon="📦")
st.title("📦 Ewidencja magazynowa – Części rowerowe")

# Inicjalizacja stanu magazynu oraz rejestru operacji raz na sesję
if "towary" not in st.session_state:
    st.session_state.towary = generuj_towary(seed=42)

if "historia_operacji" not in st.session_state:
    st.session_state.historia_operacji = []

# Formularz realizacji dostawy i wydania
with st.form("formularz_magazynowy", clear_on_submit=True):
    st.subheader("Rejestracja ruchu magazynowego")
    col1, col2 = st.columns([2, 1])

    with col1:
        towar = st.text_input(
            "Towar",
            placeholder="Wpisz nazwę (np. Łańcuch 11-rzędowy lub nowy asortyment)",
        )
    with col2:
        ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)

    operacja = st.radio(
        "Rodzaj dokumentu / operacji",
        options=["Przyjęcie (Dostawa)", "Wydanie"],
        horizontal=True,
    )

    zatwierdz = st.form_submit_button("Zatwierdź operację")

# Obsługa kliknięcia przycisku w formularzu
if zatwierdz:
    try:
        if operacja == "Przyjęcie (Dostawa)":
            st.session_state.towary = przyjecie(
                st.session_state.towary, towar, int(ilosc)
            )
            typ_krotki = "PZ (Dostawa)"
        else:
            st.session_state.towary = wydanie(
                st.session_state.towary, towar, int(ilosc)
            )
            typ_krotki = "WZ (Wydanie)"

        # Zapis operacji w pamięci sesji (dodatkowa funkcja wspierająca dostawy i wydania)
        czas = datetime.now().strftime("%H:%M:%S")
        st.session_state.historia_operacji.insert(
            0, f"[{czas}] {typ_krotki}: {towar.strip()} — {int(ilosc)} szt."
        )
        st.success(f"Zarejestrowano: {typ_krotki} dla '{towar.strip()}' ({int(ilosc)} szt.).")

    except ValueError as blad:
        st.error(str(blad))

# Wyświetlenie aktualnego stanu magazynowego
st.subheader("Aktualny stan magazynu")
st.dataframe(
    st.session_state.towary,
    use_container_width=True,
    hide_index=True,
)

# Dodatkowa funkcja: podgląd historii przyjęć i wydań w bieżącej sesji
if st.session_state.historia_operacji:
    with st.expander("Historia dostaw i wydań w tej sesji", expanded=True):
        for wpis in st.session_state.historia_operacji:
            st.write(wpis)
