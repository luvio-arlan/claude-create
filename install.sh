#!/usr/bin/env sh
set -eu

REPO_SLUG="luvio-arlan/claude-create"
REPO_URL="https://github.com/${REPO_SLUG}.git"
SKILL_NAME="claude-create"
VERSION="1.1.0"

MODE="global"
PROJECT_DIR="."
AGENTS="auto"
USE_LINK=0
DRY_RUN=0
UNINSTALL=0
SOURCE_DIR=""
TMP_DIR=""

ALL_AGENTS="antigravity agents claude codex cursor gemini opencode windsurf cline roo kiro"

usage() {
  cat <<'EOF'
claude-create · Universal One-Click Agent Skill & MCP Installer

Usage:
  ./install.sh [options]
  curl -fsSL https://raw.githubusercontent.com/luvio-arlan/claude-create/main/install.sh | sh

Options:
  --agent <list>   Comma-separated targets: auto (default), all,
                   antigravity, agents, claude, codex, cursor, gemini, opencode,
                   windsurf, cline, roo, kiro
  --all            Install to every supported agent directory
  --project [dir]  Install into project-local skill directories (default: .)
  --link           Symlink from local checkout instead of copying (dev mode)
  --uninstall      Remove installed claude-create skill from selected targets
  --dry-run        Print planned actions without changing files
  -h, --help       Show this help
EOF
}

cleanup() {
  if [ -n "${TMP_DIR}" ] && [ -d "${TMP_DIR}" ]; then
    rm -rf "${TMP_DIR}"
  fi
}
trap cleanup EXIT INT TERM

while [ "$#" -gt 0 ]; do
  case "$1" in
    --agent)
      [ "$#" -ge 2 ] || { echo "Error: --agent requires a value" >&2; exit 2; }
      AGENTS="$2"
      shift 2
      ;;
    --all)
      AGENTS="all"
      shift
      ;;
    --project)
      MODE="project"
      if [ "$#" -ge 2 ] && [ "${2#-}" = "$2" ]; then
        PROJECT_DIR="$2"
        shift 2
      else
        shift
      fi
      ;;
    --link)
      USE_LINK=1
      shift
      ;;
    --uninstall)
      UNINSTALL=1
      shift
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Error: unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

resolve_source() {
  script_path="${0:-}"
  if [ -n "${script_path}" ] && [ -f "${script_path}" ]; then
    script_dir="$(CDPATH= cd -- "$(dirname -- "${script_path}")" && pwd)"
    if [ -f "${script_dir}/SKILL.md" ] && [ -f "${script_dir}/scripts/claude_doctor.py" ]; then
      SOURCE_DIR="${script_dir}"
      return
    fi
  fi
  if [ -f "./SKILL.md" ] && [ -f "./scripts/claude_doctor.py" ]; then
    SOURCE_DIR="$(pwd)"
    return
  fi
  if [ "${USE_LINK}" -eq 1 ]; then
    echo "Error: --link requires running inside a local claude-create checkout" >&2
    exit 2
  fi
  if [ "${DRY_RUN}" -eq 1 ]; then
    SOURCE_DIR="<remote:${REPO_SLUG}>"
    return
  fi
  TMP_DIR="$(mktemp -d "${TMPDIR:-/tmp}/claude-create.XXXXXX")"
  if command -v git >/dev/null 2>&1; then
    git clone --depth 1 --quiet "${REPO_URL}" "${TMP_DIR}/repo"
    SOURCE_DIR="${TMP_DIR}/repo"
  elif command -v curl >/dev/null 2>&1 && command -v tar >/dev/null 2>&1; then
    curl -fsSL "https://github.com/${REPO_SLUG}/archive/refs/heads/main.tar.gz" | tar -xz -C "${TMP_DIR}"
    SOURCE_DIR="${TMP_DIR}/${SKILL_NAME}-main"
  else
    echo "Error: git or curl+tar is required to fetch ${REPO_SLUG}" >&2
    exit 2
  fi
}

global_dir_for() {
  case "$1" in
    antigravity) printf '%s\n' "${HOME}/.gemini/config/skills" ;;
    agents)      printf '%s\n' "${HOME}/.agents/skills" ;;
    claude)      printf '%s\n' "${HOME}/.claude/skills" ;;
    codex)       printf '%s\n' "${HOME}/.codex/skills" ;;
    cursor)      printf '%s\n' "${HOME}/.cursor/skills" ;;
    gemini)      printf '%s\n' "${HOME}/.gemini/skills" ;;
    opencode)    printf '%s\n' "${HOME}/.config/opencode/skills" ;;
    windsurf)    printf '%s\n' "${HOME}/.codeium/windsurf/skills" ;;
    cline)       printf '%s\n' "${HOME}/.cline/skills" ;;
    roo)         printf '%s\n' "${HOME}/.roo/skills" ;;
    kiro)        printf '%s\n' "${HOME}/.kiro/skills" ;;
    *)           return 1 ;;
  esac
}

project_dir_for() {
  base="$2"
  case "$1" in
    antigravity) printf '%s\n' "${base}/.gemini/skills" ;;
    agents)      printf '%s\n' "${base}/.agents/skills" ;;
    claude)      printf '%s\n' "${base}/.claude/skills" ;;
    codex)       printf '%s\n' "${base}/.codex/skills" ;;
    cursor)      printf '%s\n' "${base}/.cursor/skills" ;;
    gemini)      printf '%s\n' "${base}/.gemini/skills" ;;
    opencode)    printf '%s\n' "${base}/.opencode/skills" ;;
    windsurf)    printf '%s\n' "${base}/.windsurf/skills" ;;
    cline)       printf '%s\n' "${base}/.cline/skills" ;;
    roo)         printf '%s\n' "${base}/.roo/skills" ;;
    kiro)        printf '%s\n' "${base}/.kiro/skills" ;;
    *)           return 1 ;;
  esac
}

agent_detected() {
  a="$1"
  if [ "${MODE}" = "project" ]; then
    d="$(project_dir_for "${a}" "${PROJECT_DIR}")"
    p="$(dirname "${d}")"
    [ "${a}" = "agents" ] || [ -d "${d}" ] || [ -d "${p}" ]
    return
  fi
  d="$(global_dir_for "${a}")"
  p="$(dirname "${d}")"
  if [ -d "${d}" ] || [ -d "${p}" ]; then
    return 0
  fi
  case "${a}" in
    antigravity) [ -d "${HOME}/.gemini/antigravity" ] ;;
    gemini)      command -v gemini >/dev/null 2>&1 ;;
    opencode)    [ -d "/Applications/OpenCode.app" ] || command -v opencode >/dev/null 2>&1 ;;
    claude)      command -v claude >/dev/null 2>&1 ;;
    codex)       command -v codex >/dev/null 2>&1 ;;
    cursor)      [ -d "/Applications/Cursor.app" ] || command -v cursor >/dev/null 2>&1 ;;
    *)           return 1 ;;
  esac
}

select_targets() {
  if [ "${AGENTS}" = "all" ]; then
    printf '%s\n' "${ALL_AGENTS}"
    return
  fi
  if [ "${AGENTS}" = "auto" ]; then
    found=""
    for a in ${ALL_AGENTS}; do
      if agent_detected "${a}"; then
        found="${found} ${a}"
      fi
    done
    if [ -z "${found}" ]; then
      found="agents"
    fi
    printf '%s\n' "${found# }"
    return
  fi
  printf '%s\n' "$(printf '%s' "${AGENTS}" | tr ',' ' ')"
}

install_one() {
  dest="$1"
  if [ "${DRY_RUN}" -eq 1 ]; then
    if [ "${UNINSTALL}" -eq 1 ]; then
      echo "[dry-run] remove ${dest}"
    elif [ "${USE_LINK}" -eq 1 ]; then
      echo "[dry-run] symlink ${SOURCE_DIR} -> ${dest}"
    else
      echo "[dry-run] copy ${SOURCE_DIR} -> ${dest}"
    fi
    return
  fi

  if [ "${UNINSTALL}" -eq 1 ]; then
    rm -rf "${dest}"
    echo "Removed ${dest}"
    return
  fi

  mkdir -p "$(dirname "${dest}")"
  rm -rf "${dest}"
  if [ "${USE_LINK}" -eq 1 ]; then
    ln -s "${SOURCE_DIR}" "${dest}"
  else
    mkdir -p "${dest}"
    cp "${SOURCE_DIR}/SKILL.md" "${SOURCE_DIR}/README.md" "${SOURCE_DIR}/LICENSE" "${dest}/"
    cp -R "${SOURCE_DIR}/references" "${SOURCE_DIR}/scripts" "${SOURCE_DIR}/mcp" "${dest}/"
    chmod +x "${dest}/scripts/claude_doctor.py" "${dest}/mcp/server.py"
  fi
  echo "Installed ${SKILL_NAME} v${VERSION} -> ${dest}"
}

main() {
  if [ "${UNINSTALL}" -eq 0 ]; then
    resolve_source
  fi
  targets="$(select_targets)"
  first_dest=""
  for a in ${targets}; do
    if [ "${MODE}" = "project" ]; then
      parent="$(project_dir_for "${a}" "${PROJECT_DIR}")"
    else
      parent="$(global_dir_for "${a}")"
    fi
    dest="${parent}/${SKILL_NAME}"
    [ -n "${first_dest}" ] || first_dest="${dest}"
    install_one "${dest}"
  done

  if [ "${UNINSTALL}" -eq 0 ] && [ "${DRY_RUN}" -eq 0 ] && [ -n "${first_dest}" ]; then
    cat <<EOF

Done! Optional MCP server config (zero external dependencies, Python 3.8+):

  {
    "mcpServers": {
      "claude-create": {
        "command": "python3",
        "args": ["${first_dest}/mcp/server.py"]
      }
    }
  }
EOF
  fi
}

main
