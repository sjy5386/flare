#!/bin/bash

pip freeze | xargs pip uninstall -y
pip install ".[prod]"

if [ -d ./out/static ]
then
  rm -rf ./out/static/*
fi
python manage.py collectstatic

# Without compiled translations the site still runs, in English only.
if ! command -v msgfmt > /dev/null
then
  apt-get update && apt-get install -y gettext
fi
python manage.py compilemessages -i venv -i build || echo "Translations were not compiled."
