# Dota 2 Draft CLI

Консольний трекер героїв, ролей та білдів для драфту Dota 2 на базі `argparse`.

## Запуск

```bash
python cli.py add --hero "Axe" --role 3 --build "Blink, Blade Mail" --note "Проти фіз керрі"
python cli.py show
python cli.py show --role 3
python cli.py edit 1 --build "Blink, Blade Mail, BKB"
python cli.py toggle 1
python cli.py count
python cli.py backup
python cli.py delete 1
python cli.py repl