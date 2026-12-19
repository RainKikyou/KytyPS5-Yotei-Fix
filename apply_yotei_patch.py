import sys, io

root = sys.argv[1]

def patch(rel, pairs):
    p = root + '/' + rel
    s = io.open(p, 'r', encoding='utf-8', newline='').read()
    s = s.replace('\r\n', '\n').replace('\r', '\n')
    orig = s
    for old, new in pairs:
        if old not in s:
            print('MISSING in', rel, ':', old[:100].replace('\n', '\\n'))
            sys.exit(1)
        if s.count(old) != 1:
            print('MULTIPLE in', rel, ':', old[:100].replace('\n', '\\n'))
            sys.exit(1)
        s = s.replace(old, new)
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
    print('patched', rel, '(%d -> %d bytes)' % (len(orig), len(s)))

# 1. gameContent.h
patch('src/launcher/include/gameContent.h', [
    ('[[nodiscard]] bool                  IsArchive(const QString& base);\n',
     '[[nodiscard]] bool                  IsArchive(const QString& base);\n'
     '[[nodiscard]] QString               ArchiveHostPath(const QString& base);\n'),
])

# 2. gameContent.cpp
patch('src/launcher/src/gameContent.cpp', [
    ('bool IsArchive(const QString& base) {\n'
     '\tconst QFileInfo info(base);\n'
     '\treturn info.isFile() && Common::IsSupportedArchive(ToPath(base));\n'
     '}\n',
     'bool IsArchive(const QString& base) {\n'
     '\tconst QFileInfo info(base);\n'
     '\treturn info.isFile() && Common::IsSupportedArchive(ToPath(base));\n'
     '}\n'
     '\n'
     'QString ArchiveHostPath(const QString& base) {\n'
     '\tconst auto path = ToPath(base);\n'
     '\tif (Common::IsArchivePath(path)) {\n'
     '\t\tconst auto host = Common::GetArchiveHostPath(path);\n'
     '\t\treturn host.empty() ? QString() : FromPath(host);\n'
     '\t}\n'
     '\tconst QFileInfo info(base);\n'
     '\treturn info.isFile() && Common::IsSupportedArchive(path) ? base : QString();\n'
     '}\n'),
])

# 3. configurationListWidget.cpp
patch('src/launcher/src/configurationListWidget.cpp', [
    ('#include "common/archive.h"\n',
     '#include "common/archive.h"\n'
     '#include "common/stringUtils.h"\n'),

    ('\tinfo.basedir     = archive ? game.absoluteFilePath() : QDir(game_dir).absolutePath();\n',
     '\tinfo.basedir     = archive ? QDir::cleanPath(game_dir) : QDir(game_dir).absolutePath();\n'),

    ('\tconst auto scan_archives = [&add_game](const QDir& directory, const QDir& root) {\n'
     '\t\tconst auto entries = directory.entryInfoList(QDir::Files | QDir::NoSymLinks, QDir::Name);\n'
     '\t\tfor (const auto& archive: entries) {\n'
     '\t\t\tconst auto base = archive.absoluteFilePath();\n'
     '\t\t\tif (!Common::IsSupportedArchive(GameContent::ToPath(base))) {\n'
     '\t\t\t\tcontinue;\n'
     '\t\t\t}\n'
     '\t\t\tadd_game(base, QDir::cleanPath(base), root.relativeFilePath(base),\n'
     '\t\t\t         archive.completeBaseName(), true);\n'
     '\t\t}\n'
     '\t};\n',
     '\tconst auto scan_archives = [&add_game, &eboot_name](const QDir& directory, const QDir& root) {\n'
     '\t\tconst auto entries = directory.entryInfoList(QDir::Files | QDir::NoSymLinks, QDir::Name);\n'
     '\t\tfor (const auto& archive: entries) {\n'
     '\t\t\tconst auto host = archive.absoluteFilePath();\n'
     '\t\t\tif (!Common::IsSupportedArchive(GameContent::ToPath(host))) {\n'
     '\t\t\t\tcontinue;\n'
     '\t\t\t}\n'
     '\t\t\t// An archive packed from the game\'s app folder keeps that folder (for example\n'
     '\t\t\t// PPSA26344-app0) as its only top-level directory; look inside it for the game root.\n'
     '\t\t\tauto base = host;\n'
     '\t\t\tif (!GameContent::FileExists(base, eboot_name)) {\n'
     '\t\t\t\tconst auto archive_path = GameContent::ToPath(host);\n'
     '\t\t\t\tQString    inner;\n'
     '\t\t\t\tfor (const auto& entry:\n'
     '\t\t\t\t     Common::GetArchiveDirEntries(Common::MakeArchivePath(archive_path))) {\n'
     '\t\t\t\t\tif (entry.is_file) {\n'
     '\t\t\t\t\t\tcontinue;\n'
     '\t\t\t\t\t}\n'
     '\t\t\t\t\tconst auto candidate = GameContent::FromPath(\n'
     '\t\t\t\t\t    Common::MakeArchivePath(archive_path, Common::PathFromUtf8(entry.name)));\n'
     '\t\t\t\t\tif (GameContent::FileExists(candidate, eboot_name)) {\n'
     '\t\t\t\t\t\tinner = candidate;\n'
     '\t\t\t\t\t\tbreak;\n'
     '\t\t\t\t\t}\n'
     '\t\t\t\t}\n'
     '\t\t\t\tif (inner.isEmpty()) {\n'
     '\t\t\t\t\tcontinue;\n'
     '\t\t\t\t}\n'
     '\t\t\t\tbase = inner;\n'
     '\t\t\t}\n'
     '\t\t\tadd_game(base, QDir::cleanPath(base), root.relativeFilePath(host),\n'
     '\t\t\t         archive.completeBaseName(), true);\n'
     '\t\t}\n'
     '\t};\n'),

    ('\tconst auto base       = item->GetInfo().basedir;\n'
     '\tconst bool is_archive = GameContent::IsArchive(base);\n'
     '\tconst QDir game_dir(is_archive ? QFileInfo(base).absolutePath() : base);\n',
     '\tconst auto base       = item->GetInfo().basedir;\n'
     '\tconst auto host       = GameContent::ArchiveHostPath(base);\n'
     '\tconst bool is_archive = !host.isEmpty();\n'
     '\tconst QDir game_dir(is_archive ? QFileInfo(host).absolutePath() : base);\n'),

    ('\tif (is_archive) {\n'
     '\t\tconst auto path = QFileInfo(base).absoluteFilePath();\n',
     '\tif (is_archive) {\n'
     '\t\tconst auto path = QFileInfo(host).absoluteFilePath();\n'),

    ('\t\taction_open_folder->setDisabled(!QDir(base).exists() && !GameContent::IsArchive(base));\n',
     '\t\taction_open_folder->setDisabled(!QDir(base).exists() && GameContent::ArchiveHostPath(base).isEmpty());\n'),
])

# 4. mainDialog.cpp
patch('src/launcher/src/mainDialog.cpp', [
    # banner / checks wording (first-start hints are now imported by PLAY / Precompile themselves)
    ('\t\treturn {S::Warn, tr("Shader cache: hints not imported"), tr("Shaders page \u2192 Import hints\u2026 first; PLAY waits for it.")};\n',
     '\t\treturn {S::Warn, tr("Shader cache: hints not imported"),\n'
     '\t\t        tr("PLAY imports them on the first start (a few minutes); Shaders page \u2192 Import hints\u2026 works too.")};\n'),

    ('\t} else if (!item->IsRunning() && folder_ok && setup == 0) {\n'
     '\t\tm_ui->play_title->setText(tr("Import shader hints first"));\n',
     '\t} else if (!item->IsRunning() && folder_ok && setup == 0) {\n'
     '\t\tm_ui->play_title->setText(tr("Shaders are prepared on first PLAY"));\n'),

    # Update(): let PLAY and Precompile start the shipped-hints import themselves
    ('\t// v0.1.6: with shipped hints, Precompile waits for their import and Play for a finished precompile.\n'
     '\tconst int setup = ShaderSetupStep(item);\n',
     '\t// v0.1.6: with shipped hints, Precompile waits for their import and Play for a finished precompile.\n'
     '\tconst int  setup         = ShaderSetupStep(item);\n'
     '\t// Until the shipped hints are imported, PLAY and Precompile import them by themselves instead of\n'
     '\t// staying disabled until Shaders -> Import hints was used.\n'
     '\tconst bool hints_pending = setup == 0 && !ShippedHintsKey(item).isEmpty();\n'),

    ('\tm_ui->precompile_button->setEnabled(!precompiling && run_enabled && setup >= 1);\n'
     '\tm_ui->hints_import_button->setEnabled(!precompiling && run_enabled);\n'
     '\tm_ui->hints_export_button->setEnabled(!precompiling && run_enabled);\n'
     '\tm_ui->precompile_pause_button->setVisible(precompiling);\n'
     '\tm_ui->play_precompile_button->setEnabled(precompiling || (run_enabled && setup >= 1));\n'
     '\tm_ui->precompile_threads->setEnabled(!precompiling);\n'
     '\trun_enabled = run_enabled && !precompiling && setup >= 2;\n',
     '\tm_ui->precompile_button->setEnabled(!precompiling && run_enabled && (setup >= 1 || hints_pending));\n'
     '\tm_ui->hints_import_button->setEnabled(!precompiling && run_enabled);\n'
     '\tm_ui->hints_export_button->setEnabled(!precompiling && run_enabled);\n'
     '\tm_ui->precompile_pause_button->setVisible(precompiling);\n'
     '\tm_ui->play_precompile_button->setEnabled(precompiling || (run_enabled && (setup >= 1 || hints_pending)));\n'
     '\tm_ui->precompile_threads->setEnabled(!precompiling);\n'
     '\trun_enabled = run_enabled && !precompiling && (setup >= 2 || hints_pending);\n'),

    # UpdateChecks
    ('\t\tif (GameContent::IsArchive(info.basedir) && QFileInfo::exists(info.basedir)) {\n'
     '\t\t\tfolder = {S::Ok, tr("Game archive found"), path};\n'
     '\t\t} else if (QDir(info.basedir).exists()) {\n',
     '\t\tif (const auto host = GameContent::ArchiveHostPath(info.basedir);\n'
     '\t\t    !host.isEmpty() && QFileInfo::exists(host)) {\n'
     '\t\t\tfolder = {S::Ok, tr("Game archive found"), path};\n'
     '\t\t} else if (QDir(info.basedir).exists()) {\n'),

    ('\tconst bool  folder_ok =\n'
     '\t    !game_info.basedir.isEmpty() && (QDir(game_info.basedir).exists() || GameContent::IsArchive(game_info.basedir));\n',
     '\tconst bool  folder_ok =\n'
     '\t    !game_info.basedir.isEmpty() &&\n'
     '\t    (QDir(game_info.basedir).exists() || !GameContent::ArchiveHostPath(game_info.basedir).isEmpty());\n'),

    ('\tconst auto  start = item != nullptr ? QFileInfo(item->GetInfo().basedir).absolutePath() : QDir::homePath();\n',
     '\tconst auto  host  = item != nullptr ? GameContent::ArchiveHostPath(item->GetInfo().basedir) : QString();\n'
     '\tconst auto  start = item != nullptr\n'
     '\t                        ? QFileInfo(host.isEmpty() ? item->GetInfo().basedir : host).absolutePath()\n'
     '\t                        : QDir::homePath();\n'),

    ('\t\trun_enabled      = !dir.isEmpty() && (QDir(dir).exists() || GameContent::IsArchive(dir));\n',
     '\t\trun_enabled      = !dir.isEmpty() &&\n'
     '\t\t              (QDir(dir).exists() || !GameContent::ArchiveHostPath(dir).isEmpty());\n'),
])

# 5. configurationItem.cpp
patch('src/launcher/src/configurationItem.cpp', [
    ('\t\tconst QFileInfo info(path);\n'
     '\t\tif (GameContent::IsArchive(path)) {\n'
     '\t\t\treturn info.size();\n'
     '\t\t}\n',
     '\t\tif (const auto host = GameContent::ArchiveHostPath(path); !host.isEmpty()) {\n'
     '\t\t\treturn QFileInfo(host).size();\n'
     '\t\t}\n'),
])

print('ALL PATCHES APPLIED')
