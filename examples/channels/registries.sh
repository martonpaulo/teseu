#!/usr/bin/env bash
# Alpha, beta and stable of one small package on two registry servers that run here: Verdaccio for npm, and
# pypiserver for pip. Nothing goes to a public registry: npm has no address but the local one.
#   bash examples/channels/registries.sh
# It needs podman, and the network only to fetch the servers. Every file lives in containers that the script removes.
set -u
npm_image=docker.io/verdaccio/verdaccio:7.2.1
node_image=docker.io/library/node:26-alpine
python_image=docker.io/library/python:3.14-slim
name=teseu-registries-$$
trap 'podman rm -f --depend "$name-npm" "$name-pip" >/dev/null 2>&1' EXIT

npm_config='storage: /tmp/storage
packages: {"**": {access: $all, publish: $authenticated, unpublish: $authenticated}}
auth: {htpasswd: {file: /tmp/htpasswd}}
log: {type: stdout, level: error}
listen: 0.0.0.0:4873'
podman run -d --rm --name "$name-npm" -e CONFIG="$npm_config" --entrypoint sh "$npm_image" \
  -c 'echo "$CONFIG" > /tmp/config.yaml; exec verdaccio --config /tmp/config.yaml' >/dev/null || exit 2
echo "== npm on Verdaccio 7.2.1"
podman run --rm --network "container:$name-npm" -e NO_UPDATE_NOTIFIER=1 "$node_image" sh -c '
export npm_config_registry=http://127.0.0.1:4873/ npm_config_loglevel=error
i=0; until wget -qO- http://127.0.0.1:4873/-/ping >/dev/null 2>&1; do i=$((i+1)); [ $i -gt 60 ] && exit 2; sleep 0.5; done
# A made-up person of this server alone, whose token dies with the container.
node -e "fetch(process.env.npm_config_registry + \"-/user/org.couchdb.user:me\", {method: \"PUT\", headers: {\"content-type\": \"application/json\"}, body: JSON.stringify({name: \"me\", password: String(Math.random())})}).then(r => r.json()).then(r => console.log(\"//127.0.0.1:4873/:_authToken=\" + r.token))" > ~/.npmrc
mkdir /p /app; cd /p
pub() { echo "{\"name\":\"tally\",\"version\":\"$1\"}" > package.json; shift; npm publish "$@" >/tmp/out 2>&1 && echo "  published" || grep -m1 -E "npm error [A-Z]?[a-z]" /tmp/out | sed "s/^/  refused: /"; }
get() { cd /app; rm -rf node_modules package*.json; npm install "$1" >/dev/null 2>/tmp/out && node -p "\"  npm install $1 gives \" + require(\"tally/package.json\").version" || grep -m1 "npm error" /tmp/out | sed "s/^/  $1: /"; cd /p; }
echo "npm $(npm --version)"
echo "-- 1. alpha with no tag named";   pub 1.0.0-alpha.1
echo "-- 2. alpha under its tag";       pub 1.0.0-alpha.1 --tag alpha; get tally; get tally@alpha
echo "-- 3. beta under its tag";        pub 1.0.0-beta.1 --tag beta; get tally; get tally@beta
echo "-- 4. the tested beta gets the tag latest"; npm dist-tag add tally@1.0.0-beta.1 latest | sed "s/^/  /"; get tally
echo "-- 5. stable";                    pub 1.0.0; get tally; get tally@beta
echo "-- 6. the same number again";     pub 1.0.0
echo "-- 7. close the beta";            npm dist-tag rm tally beta | sed "s/^/  /"; get tally@beta; get tally@1.0.0-beta.1
echo "-- the tags at the end";          npm dist-tag ls tally | sed "s/^/  /"
'
podman run -d --rm --name "$name-pip" "$python_image" sh -c \
  'pip install -q --root-user-action=ignore pypiserver==2.4.3 && mkdir /packages && exec pypi-server run -p 8080 -a . -P . --disable-fallback /packages' >/dev/null || exit 2
echo "== pip on pypiserver 2.4.3"
podman run --rm --network "container:$name-pip" "$python_image" sh -c '
export PIP_ROOT_USER_ACTION=ignore PIP_DISABLE_PIP_VERSION_CHECK=1
pip install -q build==1.3.0 hatchling==1.27.0 twine==6.2.0
i=0; until python -c "import urllib.request as u; u.urlopen(\"http://localhost:8080/\")" 2>/dev/null; do i=$((i+1)); [ $i -gt 120 ] && exit 2; sleep 0.5; done
export PIP_INDEX_URL=http://localhost:8080/simple/
mkdir /p; cd /p; echo "x = 1" > tally.py
pub() { rm -rf dist; printf "[build-system]\nrequires=[\"hatchling\"]\nbuild-backend=\"hatchling.build\"\n[project]\nname=\"tally\"\nversion=\"$1\"\n[tool.hatch.build.targets.wheel]\ninclude=[\"tally.py\"]\n" > pyproject.toml
  python -m build -n -w >/dev/null 2>&1; NO_COLOR=1 TERM=dumb twine upload --disable-progress-bar --repository-url http://localhost:8080/ -u . -p . dist/* >/tmp/out 2>&1 && echo "  published $1" || echo "  refused: $(grep -m1 -oE "40[0-9] [A-Za-z ]+" /tmp/out)"; }
get() { pip uninstall -qy tally 2>/dev/null; pip install -q --no-cache-dir "$@" 2>/tmp/out && echo "  pip install $* gives $(pip show tally | sed -n "s/^Version: //p")" || echo "  pip install $*: $(grep -m1 ERROR /tmp/out)"; }
pip --version | cut -d" " -f1,2
echo "-- 1. alpha only";            pub 1.0.0a1; get tally; get --pre tally
echo "-- 2. beta";                  pub 1.0.0b1; get tally; get --pre tally
echo "-- 3. stable";                pub 1.0.0;   get tally; get --pre tally
echo "-- 4. the next beta";         pub 1.1.0b1; get tally; get --pre tally
echo "-- 5. leave the beta";        get tally==1.0.0
echo "-- 6. the same number again"; pub 1.0.0
'
