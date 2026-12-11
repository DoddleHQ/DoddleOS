#!/usr/bin/env bash
# install-skills.sh - copy DoddleOS skills into a project's discovery folder.
#
#   scripts/install-skills.sh <project-dir> <skill> [<skill> ...]
#   scripts/install-skills.sh <project-dir> --list
#
# Options:
#   --dir <relative path>   where under the project to install (default: .claude/skills)
#   --toolkit               also copy the source pack's toolkit into <project>/scripts
#   --dry-run               show what would be copied
#   --list                  list every skill that can be installed
#
# Never overwrites: an existing file always wins (rsync --ignore-existing).
# Shared references: if a skill uses ../common/, the pack's common/ folder is
# installed too, once.

set -u

ROOT=$(cd "$(dirname "$0")/.." && pwd)
PROJECT=""
TARGET=".claude/skills"
SKILLS=""
LIST=0
DRY=0
TOOLKIT=0

usage() {
  sed -n '2,18p' "$0" | sed 's/^# \{0,1\}//'
}

while [ $# -gt 0 ]; do
  case "$1" in
    --dir) [ $# -ge 2 ] || { echo "--dir needs a value" >&2; exit 2; }; TARGET=$2; shift 2 ;;
    --toolkit) TOOLKIT=1; shift ;;
    --dry-run) DRY=1; shift ;;
    --list) LIST=1; shift ;;
    -h|--help) usage; exit 0 ;;
    -*) echo "unknown option: $1" >&2; exit 2 ;;
    *) if [ -z "$PROJECT" ]; then PROJECT=$1; else SKILLS="$SKILLS $1"; fi; shift ;;
  esac
done

all_skills() {
  d=$1
  for s in "$d"/*/; do
    [ -f "$s/SKILL.md" ] || continue
    [ "$(basename "$s")" = common ] && continue
    printf '%s\n' "$(basename "$s")"
  done
}

if [ "$LIST" = 1 ]; then
  for d in "$ROOT"/*/.claude/skills; do [ -d "$d" ] && all_skills "$d"; done | sort -u
  exit 0
fi

[ -n "$PROJECT" ] || { usage >&2; exit 2; }
[ -d "$PROJECT" ] || { echo "project directory not found: $PROJECT" >&2; exit 2; }
[ -n "$SKILLS" ] || { echo "name at least one skill (or --list)" >&2; exit 2; }

DEST="$PROJECT/$TARGET"
MISSING=""
TOOLKITS=""
COMMON=""

for name in $SKILLS; do
  SRC=""
  PACK=""
  for d in "$ROOT"/*/.claude/skills; do
    if [ -d "$d/$name" ] && [ -f "$d/$name/SKILL.md" ]; then
      SRC="$d/$name"
      PACK=$(dirname "$(dirname "$d")")
      break
    fi
  done
  if [ -z "$SRC" ]; then
    MISSING="$MISSING $name"
    continue
  fi
  [ "$DRY" = 1 ] && FLAG=--dry-run || FLAG=""
  mkdir -p "$DEST"
  rsync -a --ignore-existing $FLAG "$SRC/" "$DEST/$name/"
  printf '%-28s <- %-28s %s\n' "$name" "$(basename "$PACK")" "$([ "$DRY" = 1 ] && echo '(dry run)' || echo 'installed')"

  if grep -rq '\.\./common/' "$SRC" 2>/dev/null && [ -d "$PACK/.claude/skills/common" ]; then
    COMMON="$PACK/.claude/skills/common"
  fi
  [ -d "$PACK/scripts" ] && TOOLKITS="$TOOLKITS $PACK/scripts"
done

if [ -n "$COMMON" ]; then
  mkdir -p "$DEST"
  rsync -a --ignore-existing $([ "$DRY" = 1 ] && echo --dry-run) "$COMMON/" "$DEST/common/"
  echo "shared references        <- ${COMMON#$ROOT/}"
fi

if [ -n "$TOOLKITS" ]; then
  if [ "$TOOLKIT" = 1 ]; then
    mkdir -p "$PROJECT/scripts"
    for t in $TOOLKITS; do
      rsync -a --ignore-existing $([ "$DRY" = 1 ] && echo --dry-run) "$t/" "$PROJECT/scripts/"
    done
    echo "toolkit                   -> $PROJECT/scripts/"
  else
    echo "this pack ships a toolkit; add --toolkit to copy it into $PROJECT/scripts/" >&2
  fi
fi

if [ -n "$MISSING" ]; then
  echo "not found in any pack:$MISSING" >&2
  echo "run: $0 <project> --list" >&2
  exit 1
fi
