"""Shell 补全脚本生成。"""

# 所有顶级子命令
_SUBCOMMANDS = [
    "update",
    "uninstall",
]


def generate_bash_completion() -> str:
    """生成 Bash 补全脚本。"""
    cmds = " ".join(_SUBCOMMANDS)
    return f"""\
# fundev bash completion
# 使用方法: eval "$(fundev completion bash)"

_fundev_completions() {{
    local cur="${{COMP_WORDS[COMP_CWORD]}}"
    local commands="{cmds}"

    if [[ ${{COMP_CWORD}} -eq 1 ]]; then
        COMPREPLY=( $(compgen -W "${{commands}}" -- "${{cur}}") )
    fi
}}

complete -F _fundev_completions fundev
"""


def generate_zsh_completion() -> str:
    """生成 Zsh 补全脚本。"""
    cmds = " ".join(f"'{c}'" for c in _SUBCOMMANDS)
    return f"""\
#compdef fundev
# fundev zsh completion
# 使用方法: eval "$(fundev completion zsh)"

_fundev() {{
    local -a commands
    commands=({cmds})

    _arguments '1:command:compadd -a commands'
}}

compdef _fundev fundev
"""


def generate_fish_completion() -> str:
    """生成 Fish 补全脚本。"""
    lines = [
        "# fundev fish completion",
        "# 使用方法: fundev completion fish | source",
        "",
    ]
    for cmd in _SUBCOMMANDS:
        lines.append(f"complete -c fundev -n '__fish_use_subcommand' " f"-a '{cmd}' -d '{cmd}'")
    return "\n".join(lines) + "\n"
