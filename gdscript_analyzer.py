import re
import uuid
import os
from pathlib import Path
from typing import Dict, List, Any, Optional

class GDScriptAnalyzer:

    def __init__(self):
        self.gdscript_keywords = [
            'extends', 'class_name', 'signal', 'enum', 'const', 'var',
            'func', 'static', '@export', '@onready', 'if', 'elif', 'else',
            'for', 'while', 'match', 'return', 'pass', 'break', 'continue'
        ]
        # Pastas e arquivos a serem ignorados globalmente
        self.skip_dirs = {"mcp", ".venv", "venv", "env", "tests", ".git"}
        self.skip_files = {"gdscript_analyzer.py", "server.py", "godot_patterns.py"}

    def normalize_indentation_to_tabs(self, lines: list, tabsize=4):
        """
        Normaliza a indentação para tabs, garantindo que não haja saltos de mais de 1 tab entre linhas consecutivas.
        """
        # Detecta o menor nível de indentação > 0
        min_indent = None
        for line in lines:
            if line.strip():
                m = re.match(r'^([ \t]+)', line)
                if m:
                    ws = m.group(1)
                    spaces = ws.count(' ')
                    tabs = ws.count('\t')
                    total_spaces = spaces + tabs * tabsize
                    if total_spaces > 0 and (min_indent is None or total_spaces < min_indent):
                        min_indent = total_spaces
        if not min_indent:
            min_indent = tabsize  # fallback

        new_lines = []
        prev_indent = 0
        for line in lines:
            m = re.match(r'^([ \t]+)', line)
            if m:
                ws = m.group(1)
                spaces = ws.count(' ')
                tabs = ws.count('\t')
                total_spaces = spaces + tabs * tabsize
                indent_level = total_spaces // min_indent if min_indent else 0
                # Corrige salto de indentação
                if indent_level > prev_indent + 1:
                    indent_level = prev_indent + 1
                rest = line[len(ws):]
                fixed_line = ('\t' * indent_level) + rest
                new_lines.append(fixed_line)
                if rest.strip():  # só atualiza prev_indent se a linha não for vazia
                    prev_indent = indent_level
            else:
                new_lines.append(line)
                if line.strip():
                    prev_indent = 0
        return new_lines

    @staticmethod
    def generate_godot_uid():
        # Generates a string in the Godot 4.x style, e.g., uid://cecaux1sm7mo0
        new_hex = uuid.uuid4().hex[:13]
        return f'uid://{new_hex}'

    def check_and_fix_tscn(self, tscn_path: str) -> dict:
        """Checks the .tscn file for required structure and UID; tries to repair what is fixable."""
        with open(tscn_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        result = {
            "fixed": False,
            "was_missing_gd_scene": False,
            "was_missing_uid": False,
            "was_reordered": False,
            "output_path": tscn_path,
        }
        
        # Step 1: Ensure [gd_scene ...] is present and at the top
        gd_scene_pattern = re.compile(r'^\[gd_scene .*\]$')
        if lines and not gd_scene_pattern.match(lines[0].strip()):
            first_gd_index = next((i for i, v in enumerate(lines) if gd_scene_pattern.match(v.strip())), None)
            if first_gd_index is not None:
                # Move first found [gd_scene ...] to the top
                gd_line = lines.pop(first_gd_index)
                lines.insert(0, gd_line)
                result["fixed"] = True
                result["was_missing_gd_scene"] = True
            else:
                # Insert new gd_scene
                new_uid = GDScriptAnalyzer.generate_godot_uid()
                lines.insert(0, f'[gd_scene format=3 uid="{new_uid}"]\n')
                result["fixed"] = True
                result["was_missing_gd_scene"] = True

        # Step 2: Ensure UID is present and correct in the [gd_scene ...] line
        if "uid=" not in lines[0]:
            new_uid = GDScriptAnalyzer.generate_godot_uid()
            # Try to add UID to descriptor
            lines[0] = lines[0].rstrip().replace(']', f' uid="{new_uid}"]\n')
            result["fixed"] = True
            result["was_missing_uid"] = True
        else:
            # Validate existing UID format
            if not re.search(r'uid="uid://[a-z0-9]{13,}"', lines[0]):
                # Fix incorrect UID
                new_uid = GDScriptAnalyzer.generate_godot_uid()
                lines[0] = re.sub(r'uid="[^"]*"', f'uid="{new_uid}"', lines[0])
                result["fixed"] = True
                result["was_missing_uid"] = True

        # Step 3: Order the high-level sections
        # Find the indices of main sections (external, internal, node, connection)
        section_order = ['[ext_resource', '[sub_resource', '[node', '[connection']
        sections = {k: [] for k in section_order}
        other_lines = []
        for line in lines[1:]:  # skip gd_scene header
            matched = False
            for sec in section_order:
                if line.strip().startswith(sec):
                    sections[sec].append(line)
                    matched = True
                    break
            if not matched:
                other_lines.append(line)
        # Reconstruct in standard order
        idx = 1
        new_lines = [lines[0]]
        for sec in section_order:
            new_lines.extend(sections[sec])
        # Add lines that don't belong to any of the main sections (comments, etc)
        new_lines.extend(other_lines)

        # Step 4: Write back if changed
        if new_lines != lines:
            with open(tscn_path, 'w', encoding='utf-8') as f:
                f.writelines(new_lines)
            result["fixed"] = True
            result["was_reordered"] = True

        return result

    def is_allowed_gdscript_file(self, file_path: Path) -> bool:
        """Verifica se o arquivo .gd deve ser analisado (não ignorado pelo filtro global)."""
        if any(part in self.skip_dirs for part in file_path.parts):
            return False
        if file_path.name in self.skip_files:
            return False
        if not file_path.suffix == ".gd":
            return False
        return True
    
    def listar_arquivos_gd_validos(self, project_path: str) -> List[str]:
        """Lista todos os arquivos .gd válidos do projeto."""
        gd_files = list(Path(project_path).rglob("*.gd"))
        return [str(f) for f in gd_files]

    def list_gdscript_files(self, project_path: str) -> List[Path]:
        """Lista todos os arquivos .gd válidos, já aplicando o filtro global."""
        return [
            f for f in Path(project_path).rglob("*.gd")
            if self.is_allowed_gdscript_file(f)
        ]

    def analyze_file(self, content: str, file_path: str) -> Dict[str, Any]:
        """Analisa um arquivo GDScript completo."""
        lines = content.split('\n')
        analysis = {
            'file_info': {
                'path': file_path,
                'lines_count': len(lines),
                'non_empty_lines': len([line for line in lines if line.strip()])
            },
            'structure': self._analyze_structure(content),
            'functions': self._extract_functions(content),
            'variables': self._extract_variables(content),
            'signals': self._extract_signals(content),
            'classes': self._extract_classes(content),
            'dependencies': self._extract_dependencies(content),
            'style_issues': self._check_style_issues(content)
        }
        return analysis

    def _analyze_structure(self, content: str) -> Dict[str, Any]:
        """Analisa a estrutura básica do arquivo."""
        structure = {
            'extends': None,
            'class_name': None,
            'has_docstring': False,
            'order_violations': []
        }
        extends_match = re.search(r'extends\s+(\w+)', content)
        if extends_match:
            structure['extends'] = extends_match.group(1)
        class_name_match = re.search(r'class_name\s+(\w+)', content)
        if class_name_match:
            structure['class_name'] = class_name_match.group(1)
        if re.search(r'##.*', content):
            structure['has_docstring'] = True
        return structure

    def _extract_functions(self, content: str) -> List[Dict[str, Any]]:
        """Extrai informações sobre funções."""
        functions = []
        func_pattern = r'func\s+(\w+)\s*\([^)]*\)(?:\s*->\s*\w+)?:'
        matches = re.finditer(func_pattern, content)
        for match in matches:
            func_name = match.group(1)
            start_pos = match.start()
            line_num = content[:start_pos].count('\n') + 1
            functions.append({
                'name': func_name,
                'line': line_num,
                'is_private': func_name.startswith('_'),
                'is_virtual': func_name.startswith('_') and func_name in ['_ready', '_process', '_physics_process', '_input', '_unhandled_input']
            })
        return functions

    def _extract_variables(self, content: str) -> List[Dict[str, Any]]:
        """Extrai informações sobre variáveis."""
        variables = []
        var_patterns = [
            (r'@export\s+var\s+(\w+)', 'export'),
            (r'@onready\s+var\s+(\w+)', 'onready'),
            (r'var\s+(\w+)', 'regular'),
            (r'const\s+(\w+)', 'constant')
        ]
        for pattern, var_type in var_patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                var_name = match.group(1)
                line_num = content[:match.start()].count('\n') + 1
                variables.append({
                    'name': var_name,
                    'type': var_type,
                    'line': line_num,
                    'is_private': var_name.startswith('_')
                })
        return variables

    def _extract_signals(self, content: str) -> List[Dict[str, Any]]:
        """Extrai informações sobre signals."""
        signals = []
        signal_pattern = r'signal\s+(\w+)(?:\([^)]*\))?'
        matches = re.finditer(signal_pattern, content)
        for match in matches:
            signal_name = match.group(1)
            line_num = content[:match.start()].count('\n') + 1
            signals.append({
                'name': signal_name,
                'line': line_num
            })
        return signals

    def _extract_classes(self, content: str) -> List[str]:
        """Extrai classes internas."""
        class_pattern = r'class\s+(\w+):'
        matches = re.findall(class_pattern, content)
        return matches

    def _extract_dependencies(self, content: str) -> List[str]:
        """Extrai dependências (preloads, autoloads, etc.)."""
        dependencies = []
        preload_pattern = r'preload\s*\(\s*["\']([^"\']+)["\']\s*\)'
        preloads = re.findall(preload_pattern, content)
        dependencies.extend(preloads)
        return dependencies

    def check_indentation(self, content: str) -> List[Dict[str, str]]:
        """Verifica se todas as linhas usam apenas tabs para indentação."""
        issues = []
        lines = content.split('\n')
        for i, line in enumerate(lines, 1):
            if not line.strip():
                continue
            if line.startswith(' '):
                issues.append({
                    'type': 'indentation',
                    'line': i,
                    'message': 'A indentação deve ser feita apenas com TAB, não espaços.'
                })
        return issues

    def _check_style_issues(self, content: str) -> List[Dict[str, str]]:
        """Verifica problemas de estilo no código."""
        issues = []
        lines = content.split('\n')
        for i, line in enumerate(lines, 1):
            if len(line) > 100:
                issues.append({
                    'type': 'line_too_long',
                    'line': i,
                    'message': f'Linha muito longa ({len(line)} caracteres)'
                })
            if line.endswith(' '):
                issues.append({
                    'type': 'trailing_spaces',
                    'line': i,
                    'message': 'Espaços em branco no final da linha'
                })
        issues.extend(self.check_indentation(content))
        return issues

    def find_patterns(self, code_snippet: str, project_path: str) -> List[Dict[str, Any]]:
        """Encontra padrões similares no projeto, aplicando o filtro global."""
        similar_patterns = []
        gdscript_files = self.list_gdscript_files(project_path)
        for file_path in gdscript_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    content = file.read()
                similarity_score = self._calculate_similarity(code_snippet, content)
                if similarity_score > 0.3:
                    similar_patterns.append({
                        'file': str(file_path),
                        'similarity_score': similarity_score,
                        'relevant_functions': self._extract_relevant_functions(content, code_snippet)
                    })
            except Exception:
                continue
        return sorted(similar_patterns, key=lambda x: x['similarity_score'], reverse=True)

    def _calculate_similarity(self, snippet: str, content: str) -> float:
        """Calcula similaridade básica entre código snippet e conteúdo."""
        snippet_words = set(re.findall(r'\w+', snippet.lower()))
        content_words = set(re.findall(r'\w+', content.lower()))
        if not snippet_words:
            return 0.0
        intersection = snippet_words.intersection(content_words)
        return len(intersection) / len(snippet_words)

    def _extract_relevant_functions(self, content: str, snippet: str) -> List[str]:
        """Extrai funções relevantes baseadas no snippet."""
        snippet_keywords = set(re.findall(r'\w+', snippet.lower()))
        functions = self._extract_functions(content)
        relevant = []
        for func in functions:
            if any(keyword in func['name'].lower() for keyword in snippet_keywords):
                relevant.append(func['name'])
        return relevant[:5]

    def analyze_project_structure(self, project_path: str) -> Dict[str, Any]:
        """Analisa a estrutura completa do projeto."""
        structure = {
            'scenes': [],
            'scripts': [],
            'resources': [],
            'autoloads': [],
            'project_stats': {}
        }
        project_root = Path(project_path)
        scene_files = list(project_root.rglob("*.tscn"))
        structure['scenes'] = [str(f.relative_to(project_root)) for f in scene_files]
        script_files = self.list_gdscript_files(project_path)
        structure['scripts'] = [str(f.relative_to(project_root)) for f in script_files]
        resource_files = list(project_root.rglob("*.tres")) + list(project_root.rglob("*.res"))
        structure['resources'] = [str(f.relative_to(project_root)) for f in resource_files]
        structure['project_stats'] = {
            'total_scenes': len(structure['scenes']),
            'total_scripts': len(structure['scripts']),
            'total_resources': len(structure['resources']),
            'total_files': len(structure['scenes']) + len(structure['scripts']) + len(structure['resources'])
        }
        return structure
