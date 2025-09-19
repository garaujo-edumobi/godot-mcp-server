# Godot MCP Server

Servidor MCP para análise, lint e automação de projetos Godot (GDScript, .tscn, etc).


## Pré-requisitos

- Python 3.8 ou superior ([Download Python](https://www.python.org/downloads/))
- Pip (geralmente já incluso no Python)
- fastmcp (instalado via requirements.txt)

## Instalação e uso

1. Clone este repositório ou copie a pasta `mcp-server` para seu projeto Godot:
	```bash
	git clone <url-do-repositorio>  # ou copie a pasta manualmente
	cd mcp-server
	```
2. Instale as dependências Python:
	```bash
	pip install -r requirements.txt
	```
3. Inicie o servidor MCP:
	```bash
	python server.py
	```
4. Use as ferramentas expostas via API REST ou integre com uma extensão VS Code.

## Referências

- [Python](https://www.python.org/)
- [fastmcp](https://github.com/garaujo-edumobi/fastmcp) (framework para Model Context Protocol)
- [Godot Engine](https://godotengine.org/)

## Licença
Este projeto está sob a GNU AGPLv3. Melhorias e modificações devem ser compartilhadas publicamente.

## Contribuindo
- Fork este repositório e envie Pull Requests.
- Use Issues para sugestões e bugs.
- Colabore via Discussions ou entre em contato para ser adicionado como colaborador.

## Objetivo
Facilitar automação, lint e análise de projetos Godot, promovendo colaboração aberta e evolução contínua.
