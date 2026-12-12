import random
import pandas as pd


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje początkowy stan magazynu części rowerowych z użyciem powtarzalnego ziarna."""
    rng = random.Random(seed)
    produkty = [
        "Opona MTB 29x2.25",
        "Dętka 28 cali Presta",
        "Łańcuch 11-rzędowy",
        "Klocki hamulcowe żywiczne",
        "Pedały platformowe aluminiowe",
        "Kask rowerowy uniwersalny",
        "Uchwyt na bidon",
    ]
    dane = [
        {"nazwa": nazwa, "liczba": rng.randint(5, 35)}
        for nazwa in produkty
    ]
    return pd.DataFrame(dane)


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Realizuje dostawę (przyjęcie) n sztuk towaru do magazynu."""
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n <= 0:
        raise ValueError("Liczba sztuk przy dostawie musi być większa od zera.")

    nowy_df = df.copy()
    # Szukamy towaru bez względu na wielkość liter
    maska = nowy_df["nazwa"].str.lower() == nazwa_czysta.lower()

    if maska.any():
        # Bezpieczna aktualizacja w pandas 3.x bez przypisań łańcuchowych
        nowy_df.loc[maska, "liczba"] = nowy_df.loc[maska, "liczba"] + int(n)
    else:
        nowy_wiersz = pd.DataFrame([{"nazwa": nazwa_czysta, "liczba": int(n)}])
        nowy_df = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)

    return nowy_df


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Realizuje wydanie n sztuk towaru z magazynu."""
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n <= 0:
        raise ValueError("Liczba sztuk do wydania musi być większa od zera.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"].str.lower() == nazwa_czysta.lower()

    if not maska.any():
        raise ValueError(f"Brak towaru '{nazwa_czysta}' w kartotece magazynowej.")

    aktualny_stan = int(nowy_df.loc[maska, "liczba"].iloc[0])
    if aktualny_stan < n:
        raise ValueError(
            f"Niewystarczający stan dla '{nazwa_czysta}'. Dostępne: {aktualny_stan} szt., żądano: {n} szt."
        )

    # Przy stanie 0 wiersz pozostaje w tabeli zgodnie z wymaganiami
    nowy_df.loc[maska, "liczba"] = aktualny_stan - int(n)
    return nowy_df
