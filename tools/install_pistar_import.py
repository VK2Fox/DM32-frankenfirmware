import pathlib,sys,shutil
root=pathlib.Path(sys.argv[1])
p=root/"static/js/editor/app.js"
s=p.read_text(encoding="utf-8")
marker='import { openRrImport } from "./rrpart.js";'
assert s.count(marker)==1
s=s.replace(marker,marker+'\nimport { openPiStar, openLibrary, openExpanded } from "./pistar-vk2fox.js";')
marker='button(t("editor.w2c.import_tg"), () => openRrImport(api()), { quiet: true })) : null;'
assert s.count(marker)==1
s=s.replace(marker,'button(t("editor.w2c.import_tg"), () => openRrImport(api()), { quiet: true }), button("Auto import Pi-Star TGs", () => openLibrary(api()), { primary: true }), button("Add TGs to radio codeplug", () => openPiStar(api()))) : null;')
marker='button(t("editor.undo"), undo, { disabled: !S.history.canUndo, quiet: true }),'
assert s.count(marker)==1
s=s.replace(marker,'button("Pi-Star Library", () => openLibrary(api()), { primary: true }), button("Expanded Codeplug", () => openExpanded(api())),\n\t\t\t'+marker)
p.write_text(s,encoding="utf-8")
shutil.copy2(pathlib.Path(__file__).resolve().parents[1]/"web-cps/pistar-vk2fox.js",p.parent/"pistar-vk2fox.js")
shutil.copy2(pathlib.Path(__file__).resolve().parents[1]/"web-cps/pistar-library.js",p.parent/"pistar-library.js")
