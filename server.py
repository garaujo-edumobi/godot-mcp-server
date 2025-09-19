from fastmcp import FastMCP
import os
import json
import re
from pathlib import Path
from typing import List, Dict, Any
from mcp_server.gdscript_analyzer import GDScriptAnalyzer
from mcp_server.godot_patterns import GodotPatterns

# Criar instância do servidor MCP
mcp = FastMCP(
    name="Godot GDScript MCP Server",
    instructions="Servidor MCP para análise e assistência de código GDScript no Godot Engine"
)

# Instanciar componentes
analyzer = GDScriptAnalyzer()
patterns = GodotPatterns()




# Helper function for GDScript indentation fix
def _fix_all_gdscript_indent(project_path: str) -> dict:
    """
    Fixes the indentation of all .gd files in the project to use only tabs, removing leading spaces and ensuring correct indentation hierarchy.
    """
    results = []
    files = analyzer.list_gdscript_files(project_path)
    for file_path in files:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        tabsize = analyzer.detect_tabsize_in_file(lines) if hasattr(analyzer, "detect_tabsize_in_file") else 4
        new_lines = analyzer.normalize_indentation_to_tabs(lines, tabsize)
        if new_lines != lines:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.writelines(new_lines)
            results.append(str(file_path))
    return {"fixed_files": results, "checked_count": len(files), "fixed_count": len(results)}
@mcp.tool()
def fix_all_gdscript_indent(project_path: str) -> dict:
    """
    Corrige a indentação de todos os arquivos .gd do projeto para usar apenas tabs, removendo espaços iniciais e garantindo hierarquia correta de indentação.
    """
    return _fix_all_gdscript_indent(project_path)


# Helper for .tscn lint/fix (dummy implementation, expand as needed)
def _check_and_fix_tscn(tscn_path: str) -> dict:
    """
    Valida o cabeçalho do arquivo .tscn: aceita qualquer linha que comece com [gd_scene, verifica se há uid e format.
    """
    with open(tscn_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    if not lines:
        return {
            "file": str(tscn_path),
            "has_gd_scene_header": False,
            "had_uid": False,
            "has_format": False,
            "header": None,
            "uid_added": False,
            "error": "File is empty"
        }

    first_line = lines[0].strip()
    has_gd_scene_header = first_line.startswith('[gd_scene')
    has_uid = 'uid=' in first_line
    has_format = 'format=' in first_line
    new_first_line = first_line
    changed = False

    if has_gd_scene_header and not has_uid:
        uid_str = f'uid="{GDScriptAnalyzer.generate_godot_uid()}"'
        # Insert uid before closing bracket or at end
        if first_line.endswith(']'):
            new_first_line = first_line[:-1] + f' {uid_str}]'
        else:
            new_first_line = first_line + f' {uid_str}'
        lines[0] = new_first_line + '\n'
        with open(tscn_path, 'w', encoding='utf-8') as f:
            f.writelines(lines)
        changed = True

    return {
        "file": str(tscn_path),
        "has_gd_scene_header": has_gd_scene_header,
        "had_uid": has_uid,
        "has_format": has_format,
        "header": new_first_line,
        "uid_added": changed
    }

@mcp.tool()
def lint_godot_project(project_path: str) -> dict:
    """
    Runs lint and automatic correction on all .gd and .tscn files in the Godot project. Fixes indentation, checks scene headers, and returns a summary of adjustments.
    """
    gd_results = _fix_all_gdscript_indent(project_path)
    scene_files = list(Path(project_path).rglob("*.tscn"))
    tscn_results = []
    for scene_path in scene_files:
        tscn_results.append(_check_and_fix_tscn(scene_path))
    return {
        "gdscript_fix": gd_results,
        "tscn_fix": tscn_results,
        "summary": f"Checked {gd_results['checked_count']} GDScript and {len(tscn_results)} scene files"
    }


@mcp.tool()
def analyze_gdscript_file(file_path: str) -> Dict[str, Any]:
    """Analyzes a GDScript file and returns structural information."""
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
        
        analysis = analyzer.analyze_file(content, file_path)
        return {
            "success": True,
            "file_path": file_path,
            "analysis": analysis
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@mcp.tool()
def find_similar_patterns(code_snippet: str, project_path: str) -> List[Dict[str, Any]]:
    """Finds similar patterns in the existing codebase."""
    similar_patterns = analyzer.find_patterns(code_snippet, project_path)
    return similar_patterns

@mcp.tool()
def get_gdscript_conventions() -> Dict[str, Any]:
    """Returns the recommended GDScript coding conventions."""
    return patterns.get_conventions()

@mcp.tool()
def validate_gdscript_style(code: str) -> Dict[str, Any]:
    """Validates if the code follows GDScript conventions."""
    violations = patterns.validate_style(code)
    return {
        "is_valid": len(violations) == 0,
        "violations": violations,
        "suggestions": patterns.get_suggestions(violations)
    }

@mcp.tool()
def get_project_structure(project_path: str) -> Dict[str, Any]:
    """Analyzes the structure of the Godot project."""
    return analyzer.analyze_project_structure(project_path)

@mcp.resource("gdscript://patterns/{pattern_type}")
def get_code_patterns(pattern_type: str) -> str:
    """Returns examples of specific code patterns."""
    return patterns.get_pattern_examples(pattern_type)

if __name__ == "__main__":
    mcp.run()
