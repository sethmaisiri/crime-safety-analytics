import pandas as pd
from src.clean import clean


def _raw():
    return pd.DataFrame({
        "incnum": [1, 2, 2, 3, 4, 5],
        "day_and_month": ["1/18", "2/6", "2/6", None, "13/40", "3/1"],
        "year": [2024, 2024, 2024, 2024, 2024, 2024],
        "police_shift": ["Day Shift (8AM - 4PM)", "Last Half (Midnight - 8AM)", "Last Half (Midnight - 8AM)", None,
                         "Day Shift (8AM - 4PM)", "First Half (4PM - Midnight)"],
        "offensecode": ["23H", "13A", "13A", "13A", "240", None],
        "offense": ["All Other Larceny", "Aggravated Assault", "Aggravated Assault", "Aggravated Assault", "Motor Vehicle Theft", None],
        "incdesc": ["x"] * 6,
        "offensetype": ["Larceny/Theft Offenses", "Assault Offenses", "Assault Offenses", "Assault Offenses", "Motor Vehicle Theft", None],
        "category": ["Crimes against Property", "Crimes against Person", "Crimes against Person", "Crimes against Person", "Crimes against Property", None],
        "blockcode": [2.501735e14, 2.501735e14, 2.501735e14, None, 2.501735e14, 2.501735e14],
        "ward": ["1              ", "2              ", "2              ", None, "3", "4"],
    })


def test_clean_rules():
    df, log = clean(_raw())
    assert log["rows_dropped_missing_offense"] == 1
    assert log["duplicate_rows_dropped"] == 1
    assert len(df) == 4
    # sensitive row (no day/month) is kept, with year only
    sens = df[df["incident_id"] == 3].iloc[0]
    assert not sens["date_known"] and sens["year"] == 2024
    # impossible date is kept but flagged as unknown rather than crashing
    assert not df[df["incident_id"] == 4].iloc[0]["date_known"]
    # ward whitespace trimmed, shift shortened, weekday derived
    assert df.loc[df["incident_id"] == 1, "ward"].iloc[0] == "1"
    assert df.loc[df["incident_id"] == 2, "shift"].iloc[0] == "Night (Midnight-8AM)"
    assert df.loc[df["incident_id"] == 1, "day_of_week"].iloc[0] == "Thursday"
