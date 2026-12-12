import random
import pandas as pd


def _przelicz_wartosc(df: pd.DataFrame) -> pd.DataFrame:
    """Przelicza kolumnę wartości zapasu w PLN dla całego DataFrame."""
    df_out = df.copy()
    df_out["liczba"] = df_out["liczba"].astype(int)
    df_out["cena_pln"] = df_out["cena_pln"].astype(float)
    df_out["wartosc_pln"] = (df_out["liczba"] * df_out["cena_pln"]).round(2)
    return df_out


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje początkowy stan magazynu z ilością i ceną jednostkową w PLN."""
    rng = random.Random(seed)
    katalog = [
        ("Opona MTB 29x2.25", 119.0),
        ("Dętka 28 cali Presta", 24.0),
        ("Łańcuch 11-rzędowy", 89.0),
        ("Klocki hamulcowe żywiczne", 39.0),
        ("Pedały platformowe aluminiowe", 75.0),
        ("Kask rowerowy uniwersalny", 149.0),
        ("Uchwyt na bidon", 22.0),
    ]
    dane = [
        {
            "nazwa": nazwa,
            "liczba": rng.randint(3, 30),
            "cena_pln": cena,
        }
        for nazwa, cena in katalog
    ]
    return _przelicz_wartosc(pd.DataFrame(dane))


def przyjecie(
    df: pd.DataFrame,
    nazwa: str,
    n: int,
    cena_pln: float | None = None,
) -> pd.DataFrame:
    """Realizuje przyjęcie (dostawę) n sztuk towaru do magazynu."""
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n <= 0:
        raise ValueError("Ilość przy przyjęciu musi być większa od zera.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"].str.lower() == nazwa_czysta.lower()

    if maska.any():
        nowy_df.loc[maska, "liczba"] = nowy_df.loc[maska, "liczba"].astype(int) + int(n)
        if cena_pln is not None:
            if cena_pln <= 0:
                raise ValueError("Cena jednostkowa musi być większa od zera.")
            nowy_df.loc[maska, "cena_pln"] = float(cena_pln)
    else:
        cena_nowego = float(cena_pln) if cena_pln is not None else 50.0
        if cena_nowego <= 0:
            raise ValueError("Cena jednostkowa musi być większa od zera.")
        nowy_wiersz = pd.DataFrame(
            [
                {
                    "nazwa": nazwa_czysta,
                    "liczba": int(n),
                    "cena_pln": cena_nowego,
                }
            ]
        )
        nowy_df = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)

    return _przelicz_wartosc(nowy_df)


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Realizuje wydanie n sztuk towaru z magazynu."""
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n <= 0:
        raise ValueError("Ilość przy wydaniu musi być większa od zera.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"].str.lower() == nazwa_czysta.lower()

    if not maska.any():
        raise ValueError(f"Brak towaru '{nazwa_czysta}' na stanie magazynowym.")

    aktualny_stan = int(nowy_df.loc[maska, "liczba"].iloc[0])
    if aktualny_stan < n:
        raise ValueError(
            f"Za mało towaru '{nazwa_czysta}'. Dostępne: {aktualny_stan} szt., żądano: {n} szt."
        )

    # Towar o stanie 0 zostaje w tabeli
    nowy_df.loc[maska, "liczba"] = aktualny_stan - int(n)
    return _przelicz_wartosc(nowy_df)
