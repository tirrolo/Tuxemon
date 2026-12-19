"""Exercise translations must reach the gettext catalog used by the game."""

import os
import tempfile
from pathlib import Path
from xml.etree import ElementTree

from tuxemon.locale.compiler import GettextCompiler
from tuxemon.locale.finder import LocaleInfo
from tuxemon.locale.locale import TranslatorManager
from tuxemon.locale.translator import TranslatorPo


ROOT = Path(__file__).resolve().parents[2] / "mods" / "tuxemon"


def test_recent_po_update_rebuilds_stale_mo():
    with tempfile.TemporaryDirectory() as temporary:
        cache = Path(temporary)
        po = cache / "base.po"
        compiler = GettextCompiler(cache)
        manager = object.__new__(TranslatorManager)
        mo = compiler.get_mo_path("de_DE", "LC_MESSAGES", "base")
        info = LocaleInfo("de_DE", "LC_MESSAGES", "base", po)
        po.write_text('msgid "old_key"\nmsgstr "Alter Text"\n', encoding="utf-8")
        compiler.compile_gettext(po, mo)

        # A newly copied source may be only seconds newer than its cache.
        po.write_text(
            'msgid "old_key"\nmsgstr "Alter Text"\n\n'
            'msgid "gram_hub_intro"\nmsgstr "Neue Übung"\n',
            encoding="utf-8",
        )
        old_time = mo.stat().st_mtime
        os.utime(po, (old_time + 2, old_time + 2))
        assert manager._should_compile_translation(info, mo, False)
        compiler.compile_gettext(po, mo)
        compiler.compile_gettext(
            po, compiler.get_mo_path("en_US", "LC_MESSAGES", "base")
        )
        translator = TranslatorPo("de_DE", "base", compiler.cache_dir / "l18n")
        assert translator.translate("gram_hub_intro") == "Neue Übung"
        os.utime(mo, (po.stat().st_mtime + 1, po.stat().st_mtime + 1))
        assert not manager._should_compile_translation(info, mo, False)


def test_compiled_german_catalog_resolves_every_practice_dialogue():
    map_path = ROOT / "maps" / "spyder_paper_town.tmx"
    root = ElementTree.parse(map_path).getroot()
    keys = set()
    for prop in root.findall(".//object[@type='event']/properties/property"):
        value = prop.get("value", "")
        if value.startswith(("translated_dialog gram_hub_", "translated_dialog gram_formats_")):
            keys.add(value.split(" ", 1)[1])
        elif value.startswith("input_variable gram_formats_"):
            keys.add(value.split(" ", 1)[1].split(",", 1)[0])
    assert len(keys) == 240

    with tempfile.TemporaryDirectory() as temporary:
        compiler = GettextCompiler(Path(temporary))
        mo = compiler.get_mo_path("de_DE", "LC_MESSAGES", "base")
        compiler.compile_gettext(
            ROOT / "l18n" / "de_DE" / "LC_MESSAGES" / "base.po", mo
        )
        compiler.compile_gettext(
            ROOT / "l18n" / "en_US" / "LC_MESSAGES" / "base.po",
            compiler.get_mo_path("en_US", "LC_MESSAGES", "base"),
        )
        translator = TranslatorPo("de_DE", "base", compiler.cache_dir / "l18n")
        assert all(translator.translate(key) != key for key in keys)
