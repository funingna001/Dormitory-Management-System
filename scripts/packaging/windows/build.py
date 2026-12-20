"""Build the self-contained Windows x64 demo from a local source tree."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from xml.etree import ElementTree
from zipfile import ZIP_DEFLATED, ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MODULES = (
    'java.se,jdk.unsupported,jdk.crypto.ec,jdk.crypto.mscapi,jdk.charsets,'
    'jdk.localedata,jdk.management,jdk.zipfs,jdk.naming.dns,jdk.security.auth'
)
INPUTS = (
    'pom.xml', 'LICENSE', 'scripts/create-demo.py', 'src/main/java/**/*.java',
    'src/main/resources/application*.properties', 'src/main/resources/db/*.sql',
    'frontend/index.html', 'frontend/vite.config.js', 'frontend/package.json',
    'frontend/package-lock.json', 'frontend/src/**/*.vue', 'frontend/src/**/*.js',
    'frontend/src/**/*.css', 'frontend/tests/*.test.js',
)
FORBIDDEN = re.compile(
    r'面试|interview|(^|/)(\.env(?:\..*)?|\.git|uploads|backups|node_modules)(/|$)'
    r'|\.(?:db|db-shm|db-wal|sqlite3?|log|bak|pfx|pem|key)$', re.I
)


def read(path):
    return path.read_text(encoding='utf-8-sig')


def render(template, target, version, newline='\n'):
    text = read(HERE / template).replace('@VERSION@', version)
    target.write_text(text, encoding='utf-8', newline=newline)


def copy_inputs(source):
    # In a checkout, ignore untracked local files even inside source directories.
    tracked = None
    if (ROOT / '.git').exists():
        files = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT)
        tracked = set(files.decode('utf-8').split('\0'))
    for pattern in INPUTS:
        for path in ROOT.glob(pattern):
            relative = path.relative_to(ROOT)
            if tracked is not None and relative.as_posix() not in tracked:
                continue
            if path.resolve() != path or FORBIDDEN.search(relative.as_posix()):
                raise ValueError(f'Unexpected input: {relative}')
            (source / relative).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, source / relative)


def run(args, cwd):
    subprocess.run(args, cwd=cwd, check=True)


def build_ui(source, offline):
    frontend = source / 'frontend'
    npm = shutil.which('npm.cmd')
    flags = ['--offline'] if offline else []
    if offline and (ROOT / '.npm-cache').is_dir():
        flags += ['--cache', ROOT / '.npm-cache']
    run([npm, 'ci', '--ignore-scripts', '--no-audit', '--no-fund', *flags], frontend)
    run([npm, 'test'], frontend)
    run([npm, 'run', 'build'], frontend)
    dist = frontend / 'dist'
    static = source / 'src/main/resources/static'
    for path in dist.rglob('*'):
        if path.is_file():
            rel = path.relative_to(dist)
            if rel.as_posix() != 'index.html' and not (
                rel.parent.as_posix() == 'assets' and path.suffix in ('.js', '.css')
            ):
                raise ValueError(f'Unexpected web asset: {rel}')
            (static / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, static / rel)


def demo_rows(source):
    # create-demo.py always runs in a fresh directory without a pre-existing database.
    run([sys.executable, '-B', 'scripts/create-demo.py'], source)
    db = sqlite3.connect(source / 'demo.db')
    try:
        tables = {'building': 2, 'dormitory': 3, 'student': 3, 'repair_request': 1}
        rows = []
        for statement in db.iterdump():
            for table in tables:
                if statement.startswith(f'INSERT INTO "{table}" VALUES('):
                    rows.append(statement)
                    tables[table] -= 1
        if any(tables.values()):
            raise ValueError('Demo contents changed. Review the dataset and guide before packaging.')
        return '\n'.join(rows) + '\n'
    finally:
        db.close()


def replace_once(path, before, after):
    text = read(path)
    if text.count(before) != 1:
        raise ValueError(f'Review the Windows demo integration in {path.name}')
    path.write_text(text.replace(before, after), encoding='utf-8', newline='\n')


def build_app(source, version, offline):
    # Change only the temporary copy. Normal server builds have no demo entry point.
    java = source / 'src/main/java/com/example/dormitory'
    resources = source / 'src/main/resources'
    render('WindowsDemo.java', java / 'WindowsDemo.java', version)
    replace_once(java / 'DormitoryApplication.java', 'main(String[] args) {',
                 'main(String[] args) throws Exception {')
    replace_once(java / 'DormitoryApplication.java',
                 'SpringApplication.run(DormitoryApplication.class, args);', 'WindowsDemo.run();')
    marker = '.requestMatchers(HttpMethod.GET, "/api/auth/csrf"'
    replace_once(java / 'config/SecurityConfig.java', marker,
                 '.requestMatchers(HttpMethod.GET, "/", "/index.html", "/assets/**").permitAll()\n'
                 '                ' + marker)
    replace_once(resources / 'application.properties',
                 'spring.config.import=optional:file:./.env[.properties]\n', '')
    (resources / 'demo-rows.sql').write_text(demo_rows(source), encoding='utf-8')
    flags = ['--offline'] if offline else []
    if offline and (ROOT / '.maven-repository').is_dir():
        flags.append(f'-Dmaven.repo.local={ROOT / ".maven-repository"}')
    run([shutil.which('mvn.cmd'), '-B', '-ntp', *flags, '-DskipTests', 'package'], source)
    return source / f'target/dormitory-{version}.jar'


def build_runtime(jdk, stage):
    run([jdk / 'bin/jlink.exe', '--module-path', jdk / 'jmods', '--add-modules', MODULES,
         '--include-locales=en,zh', '--strip-debug', '--no-header-files', '--no-man-pages',
         '--compress=2', '--output', stage / 'runtime'], stage)
    run([stage / 'runtime/bin/java.exe', '-version'], stage)


def assemble(source, stage, jar, version, jdk_info):
    app = stage / 'app'
    app.mkdir()
    shutil.copyfile(jar, app / jar.name)
    shutil.copyfile(source / 'LICENSE', stage / 'LICENSE.txt')
    vue = source / 'frontend/node_modules/vue'
    shutil.copyfile(vue / 'LICENSE', app / 'Vue-LICENSE.txt')
    # cmd.exe needs CRLF and a BOM-free first line, regardless of Git line-ending settings.
    render('launcher-template.txt', stage / '启动系统.bat', version, newline='\r\n')
    render('guide.html', stage / '使用说明.html', version, newline='\r\n')
    with ZipFile(jar) as archive:
        libs = sorted(Path(n).name for n in archive.namelist()
                      if n.startswith('BOOT-INF/lib/') and n.endswith('.jar'))
    notes = f"""高校宿舍资源与住宿服务管理系统 · Windows x64 本地体验版 v{version}
项目源码 https://github.com/funingna001/Dormitory-Management-System
项目许可证见根目录 LICENSE.txt。
Vue {json.loads(read(vue / 'package.json'))['version']} 的许可证见 Vue-LICENSE.txt。
Java 运行时由 {jdk_info['IMPLEMENTOR']} OpenJDK {jdk_info['JAVA_RUNTIME_VERSION']} 使用 jlink 构建。
Java 各模块许可及声明位于 runtime/legal。后端组件及随附声明位于 app/{jar.name} 的 BOOT-INF/lib 中。

后端组件
"""
    (app / '组件说明.txt').write_text(notes + '\n'.join(libs) + '\n', encoding='utf-8', newline='\r\n')


def audit(archive, depth=0):
    count = 0
    for entry in archive.infolist():
        name = entry.filename
        if FORBIDDEN.search(name) or '..' in Path(name).parts or Path(name).anchor:
            raise ValueError(f'Unexpected archive entry: {name}')
        data = archive.read(entry)  # Also validates CRC.
        count += 1
        if name.endswith('.jar') and depth < 2:
            with ZipFile(io.BytesIO(data)) as nested:
                count += audit(nested, depth + 1)
        elif data.startswith(b'SQLite format 3\0'):
            raise ValueError(f'Embedded database: {name}')
        elif depth == 0 or name.startswith('BOOT-INF/classes/'):
            if re.search(rb'sk-[a-zA-Z0-9_-]{24,}|-----BEGIN [A-Z ]*PRIVATE KEY-----', data):
                raise ValueError(f'Check for credentials in {name}')
    return count


def bundle(stage, jar, output, stem):
    allowed = {'使用说明.html', '启动系统.bat', 'LICENSE.txt', 'app/组件说明.txt',
               'app/Vue-LICENSE.txt', 'app/' + jar.name}
    zip_path = stage.parent / (stem + '.zip')
    with ZipFile(zip_path, 'w', compression=ZIP_DEFLATED, compresslevel=6) as archive:
        for path in sorted(stage.rglob('*')):
            if not path.is_file():
                continue
            rel = path.relative_to(stage).as_posix()
            if path.is_symlink() or not (rel.startswith('runtime/') or rel in allowed):
                raise ValueError(f'Unexpected distribution file: {rel}')
            archive.write(path, stem + '/' + rel)
    with ZipFile(zip_path) as archive:
        print(f'Inspected {len(archive.infolist())} files and {audit(archive)} total entries')
    output.mkdir(parents=True, exist_ok=True)
    final = output / zip_path.name
    with zip_path.open('rb') as src, final.open('xb') as dst:
        shutil.copyfileobj(src, dst)
    with final.open('rb') as src:
        digest = hashlib.file_digest(src, 'sha256').hexdigest()
    with (output / 'SHA256SUMS.txt').open('x', encoding='ascii', newline='\n') as sums:
        sums.write(f'{digest}  {final.name}\n')
    print(f'{final} ({final.stat().st_size:,} bytes)\nSHA-256 {digest}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--offline', action='store_true', help='Use cached npm and Maven dependencies')
    parser.add_argument('--output', type=Path, help='Destination directory for the ZIP and SHA256SUMS.txt')
    args = parser.parse_args()
    if os.name != 'nt' or sys.version_info < (3, 11):
        parser.error('Use Windows x64 and Python 3.11 or newer.')
    for command in ('javac.exe', 'mvn.cmd', 'npm.cmd'):
        if not shutil.which(command):
            parser.error(f'{command} is missing from PATH')
    jdk = Path(shutil.which('javac.exe')).resolve().parent.parent
    info = dict(re.findall(r'^(\w+)="([^"]*)"', read(jdk / 'release'), re.M))
    if not info['JAVA_VERSION'].startswith('17.') or info['OS_ARCH'] not in ('amd64', 'x86_64'):
        parser.error('Use a Windows x64 JDK 17.')
    os.environ['JAVA_HOME'] = str(jdk)
    for key in list(os.environ):
        if key.upper().startswith(('VITE_', 'SPRING_', 'DEEPSEEK_', 'DB_', 'ADMIN_INITIAL_')):
            del os.environ[key]
    version = ElementTree.parse(ROOT / 'pom.xml').findtext('{*}version')
    if not re.fullmatch(r'\d+\.\d+\.\d+', version or '') or (
        version != json.loads(read(ROOT / 'frontend/package.json'))['version']
    ):
        parser.error('Use the same X.Y.Z version in pom.xml and frontend/package.json.')
    stem = f'Dormitory-System-v{version}-Windows'
    artifacts = ROOT / 'artifacts'
    output = args.output or artifacts / 'releases' / f'v{version}'
    if (output / (stem + '.zip')).exists() or (output / 'SHA256SUMS.txt').exists():
        parser.error('Release files already exist. Choose a fresh directory with --output.')
    artifacts.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=artifacts, prefix='win-') as work:
        source, stage = Path(work) / 'src', Path(work) / 'stage'
        stage.mkdir()
        copy_inputs(source)
        build_ui(source, args.offline)
        jar = build_app(source, version, args.offline)
        build_runtime(jdk, stage)
        assemble(source, stage, jar, version, info)
        bundle(stage, jar, output, stem)


if __name__ == '__main__':
    main()
