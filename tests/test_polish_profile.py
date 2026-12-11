import configparser
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

NEW_EXAMPLES = [
    "Napisy zostały specjalnie dopasowane do Twojej wersji filmu.",
    "poprawki: robert22 & drooido\nsynchro: Henry McRobert",
    "/Tlumaczyl KNOPIK! pozdro dla calej ekipy z VITOSA.NET a w szczegolnosci "
    "dla Kornika, Vito JR., Mexyka, Dzidzi i Einsteina ;---)",
    "Synchronizacja: toooomelo.",
    "Synchro do wersji DVDRip.XviD.AC3.READNFO-Bobwhite-THC - GHunter ;-)",
    "Synchro do wersji: [Unrated.Edition]DvDrip-aXXo by DaRiO",
    "Napisy dostarczył:\n wredny_samiec",
    "Tłumaczenie i synchronizacja: Krystian\n"
    "Dotłumaczenie i synchro z angielskich subów: Siqss_21",
    "Grupa Hatak Movies",
    "For HDbt.pl\nPolish Source of High Definition",
    "Poprawki i kosmetyka: em\nKorekta: Grupa Hatak",
    "Resynchro, poprawki i kosmetyka: em\nKorekta: Grupa Hatak",
    'Tłumaczenie i Opracowanie Napisów <font color="#ff0000">\nTIGERHAM</font>\n'
    ' <font color="#00ffff">aa2ap@yahoo.com</font>',
    "Tekst: djdzon\nPoprawa tłumaczenia: Szoku",
    "Facebook.pl/GrupaHatak",
    "Dopasowanie do wer.- MELiTE:\n~~kikaipik~~",
    "[POLISH]",
    "Synchro: Peterlin",
    "Synchro: lolyt_xd",
    "Synchro by falcon1984",
    "synchro i poprawki by leszek_b22",
    "Oglądaj legalnie, polecaj i zarabiaj – Vodeon.pl",
    "Skrzynię z kośćmi zakopał: józek\nPsu polał: neo1989",
    "Tłumaczenie ze słuchu i napisy:\nJediAdam",
    "Napisy skonstruował STORM\n(kw12@interia.pl)",
    "Synchro do releasu\nGroundhog.Day.1993.720p.HDTV.x264-hV - gandi77",
    "Dodatkowo wykorzystane tłumaczenia:\nPsyborg i Tibi, QbaSOFT",
    "--- dziadek15@poczta. onet. pl ---",
    ".::DarkProject SubGroup::.\nDark-Project.org",
]


class PolishProfileTests(unittest.TestCase):
    def test_new_examples_match_polish_purge_rules(self):
        config = configparser.ConfigParser()
        config.read(ROOT / "regex_profiles" / "polish.conf", encoding="utf-8")
        patterns = [re.compile(pattern, re.IGNORECASE) for pattern in config["PURGE_REGEX"].values()]
        for content in NEW_EXAMPLES:
            with self.subTest(content=content):
                normalized = " ".join(content.replace("-\n", "-").split())
                self.assertTrue(any(pattern.search(normalized) for pattern in patterns))

    def test_removes_ad_blocks_without_removing_dialogue(self):
        examples = [
            ["www.NapiProjekt.pl - nowa jakość napisów.\n"
             "Napisy zostały specjalnie dopasowane do Twojej wersji filmu."],
            ["--== napisy by whatevaMan ==--",
             "Dopasowanie --==wTykAcz==-- do wersji...",
             "Gone.In.Sixty.Seconds.DVD5.720p.BluRay.x264-REVEiLLE"],
            [".:: GrupaHatak.pl ::.", "<u></u><u>Tłumaczenie:\nSeki</u>"],
            ["<>\nblood_curdling@tlen.pl", "<>"],
            ["movie info: MKV  1920x1080 23.976fps 8.54 GB"],
            ["Odwiedź www.NAPISY.info",
             "www.YourLiveCinema.TV - to Twoje internetowe\n"
             "kino na żywo. Odwiedź je koniecznie !!!"],
            ["Pobrano z example.pl", "Downloaded from example.com"],
        ]
        examples.extend(
            [content] for content in [
                ".:: Napisy24.pl - Wprost od tłumaczy ::.",
                "www.napiprojekt.pl - nowa jakość napisów.\n"
                "Napisy zostały specjalnie dopasowane do Twojej wersji filmu.",
                "movie info: XVID  720x400 23.976fps -1.5 GB",
                "www.CINEMATIX.TV",
                "Odwiedź www.NAPISY.info",
                "www.Cinematix.TV - to Twoje internetowe\nkino na żywo. Odwiedź je koniecznie !!!",
                "::PROJECT HAVEN::\nprezentuje",
                "Tłumaczył: elbondo",
                "Pozamiatał: peciaq",
                "Nasi Avengersi:\nfacebook.com/ProHaven",
                "Tekst - Marcin Bartkiewicz",
                ".:: Napisy24.pl - Wprost od tłumaczy::.",
                "23.976",
                "synchro<i>**stemil99**<i>",
                "Tłumaczenie i synchro:\nSabat1970 & zacharLecter",
                "Korekta: omickal",
                "KinoMania SubGroup\nhttp://kinomania. org",
                ".:: Napisy24 - Nowy Wymiar Napisów::.\nNapisy24. pl",
                '<font color="aquamarine">Subtitles downloaded from</font> '
                '<font color="blue">podnapisi</font>.<font color="red">NET</font>',
                "Dopasowanie: rocco525",
                "Tłumaczenie napisów:\nBarbara Eyman-Stranc",
                "Napisy: Dorota Nowakówna",
                "Tłumaczenie: grzegorz@box43.pl",
                "movie info: XVID 608x448 25.0fps 699.6 MB",
                "Tłumaczenie: Tuptuś; poprawki i synchro: bbszj",
                ">> Napisy pobrane z http://napisy.org <<\n"
                ">>>>>>>> nowa wizja napisów <<<<<<<<",
                "Napisy: Jakub Kowalczyk",
                "{y:i}Lubię to!\nfacebook.com/ProHaven",
                "Tłumaczenie: Vieslav\nKorekta: Igloo666",
                "Napisy: Aleksandra Szoć",
                "Best watched using Open Subtitles MKV Player",
                "::Tłumaczenie ze skryptu i synchro:\nSABAT1970",
                "Korekta i kwestie niemieckie:\nPYRA10 i Strychu",
                ".:: Napisy24 - Nowy Wymiar Napisów ::.\nNapisy24.pl",
            ]
        )
        examples.extend([content] for content in NEW_EXAMPLES)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("libs", "regex_profiles", "default_config"):
                shutil.copytree(ROOT / name, root / name)
            shutil.copy2(ROOT / "subcleaner.py", root / "subcleaner.py")

            for ads in examples:
                with self.subTest(ads=ads):
                    dialogue = [
                        "Czy wszystko w porządku?",
                        "Pobrano z szuflady klucz.",
                        "Oto moje tłumaczenie: wracamy do domu.",
                        "Napisy pojawią się później.",
                        "Korekta kursu była konieczna.",
                        "Korekta i kwestie niemieckie są ważne.",
                    ]
                    blocks = [dialogue[0], *ads, *dialogue[1:]]
                    subtitle = root / "sample.pl.srt"
                    subtitle.write_text(
                        "\n\n".join(
                            f"{i + 1}\n00:{i:02d}:00,000 --> 00:{i:02d}:05,000\n{content}"
                            for i, content in enumerate(blocks)
                        ) + "\n",
                        encoding="utf-8",
                    )
                    original = subtitle.read_text(encoding="utf-8")
                    command = [
                        sys.executable, str(root / "subcleaner.py"), str(subtitle),
                        "--no-log",
                    ]
                    environment = dict(os.environ, PYTHONIOENCODING="utf-8")

                    preview = subprocess.run(
                        command + ["-n"], capture_output=True, text=True, encoding="utf-8",
                        env=environment,
                    )
                    self.assertEqual(preview.returncode, 0, preview.stderr)
                    self.assertNotIn("no regex profile associated", preview.stdout + preview.stderr)
                    self.assertEqual(subtitle.read_text(encoding="utf-8"), original)

                    result = subprocess.run(
                        command, capture_output=True, text=True, encoding="utf-8", env=environment
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    cleaned = subtitle.read_text(encoding="utf-8")
                    for content in ads:
                        self.assertNotIn(content, cleaned, result.stderr)
                    for content in dialogue:
                        self.assertIn(content, cleaned, result.stderr)


if __name__ == "__main__":
    unittest.main()
