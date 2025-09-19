from typing import Dict, List, Any

class GodotPatterns:
    def __init__(self):
        self.conventions = self._load_conventions()
        self.pattern_examples = self._load_pattern_examples()
    
    def _load_conventions(self) -> Dict[str, Any]:
        """Carrega as convenções de codificação GDScript."""
        return {
            'naming': {
                'variables': 'snake_case',
                'functions': 'snake_case',
                'constants': 'SCREAMING_SNAKE_CASE',
                'classes': 'PascalCase',
                'signals': 'snake_case (past tense)',
                'private_members': 'prefix with underscore _'
            },
            'code_order': [
                '@tool, @icon, @static_unload',
                'class_name',
                'extends',
                '## doc comment',
                'signals',
                'enums',
                'constants',
                'static variables',
                '@export variables',
                'regular variables',
                '@onready variables',
                '_static_init()',
                'static methods',
                'virtual methods (_init, _ready, etc.)',
                'public methods',
                'private methods',
                'subclasses'
            ],
            'formatting': {
                'indentation': 'tabs or 4 spaces',
                'line_length': 100,
                'quotes': 'double quotes preferred',
                'trailing_comma': 'use in multiline structures'
            }
        }
    
    def _load_pattern_examples(self) -> Dict[str, str]:
        """Carrega exemplos de padrões de código."""
        return {
            'player_controller': '''
class_name PlayerController
extends CharacterBody2D

## Controlador básico para personagem jogador.

signal health_changed(new_health: int)
signal died

const SPEED = 300.0
const JUMP_VELOCITY = -400.0

@export var max_health: int = 100

var health: int = 100:
    set = set_health

@onready var sprite: Sprite2D = $Sprite2D
@onready var animation_player: AnimationPlayer = $AnimationPlayer

func _ready() -> void:
    health = max_health

func _physics_process(delta: float) -> void:
    # Add gravity
    if not is_on_floor():
        velocity += get_gravity() * delta
    
    # Handle jump
    if Input.is_action_just_pressed("ui_accept") and is_on_floor():
        velocity.y = JUMP_VELOCITY
    
    # Handle movement
    var direction = Input.get_axis("ui_left", "ui_right")
    if direction:
        velocity.x = direction * SPEED
    else:
        velocity.x = move_toward(velocity.x, 0, SPEED)
    
    move_and_slide()

func set_health(value: int) -> void:
    var old_health = health
    health = clamp(value, 0, max_health)
    
    if health != old_health:
        health_changed.emit(health)
        
        if health <= 0:
            died.emit()

func take_damage(damage: int) -> void:
    health -= damage
''',
            'singleton_manager': '''
extends Node

## Singleton para gerenciar estado global do jogo.

signal scene_changed(scene_name: String)

const SAVE_FILE_PATH = "user://save_game.dat"

var current_scene_name: String = ""
var game_data: Dictionary = {}

func _ready() -> void:
    _load_game_data()

func change_scene_to_file(path: String) -> void:
    get_tree().call_deferred("change_scene_to_file", path)
    var scene_name = path.get_file().get_basename()
    current_scene_name = scene_name
    scene_changed.emit(scene_name)

func save_game() -> void:
    var file = FileAccess.open(SAVE_FILE_PATH, FileAccess.WRITE)
    if file:
        file.store_string(JSON.stringify(game_data))
        file.close()

func _load_game_data() -> void:
    if FileAccess.file_exists(SAVE_FILE_PATH):
        var file = FileAccess.open(SAVE_FILE_PATH, FileAccess.READ)
        if file:
            var json_string = file.get_as_text()
            file.close()
            
            var json = JSON.new()
            var result = json.parse(json_string)
            if result == OK:
                game_data = json.data
''',
            'ui_component': '''
class_name UIButton
extends Button

## Componente de botão UI customizado com efeitos visuais.

signal pressed_with_data(data: Variant)

@export var button_data: Variant
@export var hover_scale: float = 1.1
@export var press_scale: float = 0.95

var original_scale: Vector2

func _ready() -> void:
    original_scale = scale
    
    mouse_entered.connect(_on_mouse_entered)
    mouse_exited.connect(_on_mouse_exited)
    button_down.connect(_on_button_down)
    button_up.connect(_on_button_up)
    pressed.connect(_on_pressed)

func _on_mouse_entered() -> void:
    var tween = create_tween()
    tween.tween_property(self, "scale", original_scale * hover_scale, 0.1)

func _on_mouse_exited() -> void:
    var tween = create_tween()
    tween.tween_property(self, "scale", original_scale, 0.1)

func _on_button_down() -> void:
    var tween = create_tween()
    tween.tween_property(self, "scale", original_scale * press_scale, 0.05)

func _on_button_up() -> void:
    var tween = create_tween()
    tween.tween_property(self, "scale", original_scale * hover_scale, 0.05)

func _on_pressed() -> void:
    pressed_with_data.emit(button_data)
'''
        }
    
    def get_conventions(self) -> Dict[str, Any]:
        """Retorna as convenções de codificação."""
        return self.conventions
    
    def validate_style(self, code: str) -> List[Dict[str, str]]:
        """Valida o estilo do código."""
        violations = []
        lines = code.split('\n')
        
        for i, line in enumerate(lines, 1):
            # Verificar comprimento da linha
            if len(line) > self.conventions['formatting']['line_length']:
                violations.append({
                    'type': 'line_length',
                    'line': i,
                    'message': f'Linha excede {self.conventions["formatting"]["line_length"]} caracteres'
                })
            
            # Verificar uso de aspas simples vs duplas
            if "'" in line and '"' not in line:
                violations.append({
                    'type': 'quotes',
                    'line': i,
                    'message': 'Prefira aspas duplas'
                })
        
        return violations
    
    def get_suggestions(self, violations: List[Dict[str, str]]) -> List[str]:
        """Gera sugestões baseadas nas violações."""
        suggestions = []
        
        for violation in violations:
            if violation['type'] == 'line_length':
                suggestions.append('Considere quebrar linhas longas em múltiplas linhas')
            elif violation['type'] == 'quotes':
                suggestions.append('Use aspas duplas por padrão, aspas simples apenas para evitar escapes')
        
        return list(set(suggestions))  # Remove duplicatas
    
    def get_pattern_examples(self, pattern_type: str) -> str:
        """Retorna exemplos de padrões específicos."""
        return self.pattern_examples.get(pattern_type, "Padrão não encontrado")
