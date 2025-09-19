# Godot MCP Server

MCP server for analysis, linting, and automation of Godot projects (GDScript, .tscn, etc).



## Prerequisites

- Python 3.8 or higher ([Download Python](https://www.python.org/downloads/))
- Pip (usually included with Python)
- fastmcp (installed via requirements.txt)


## Installation and Usage

1. Clone this repository or copy the `mcp-server` folder into your Godot project:
	```bash
	git clone <repository-url>  # or copy the folder manually
	cd mcp-server
	```
2. Install Python dependencies:
	```bash
	pip install -r requirements.txt
	```
3. Start the MCP server:
	```bash
	python server.py
	```
4. Use the tools exposed via REST API or integrate with a VS Code extension.


## References

- [Python](https://www.python.org/)
- [fastmcp](https://github.com/garaujo-edumobi/fastmcp) (Model Context Protocol framework)
- [Godot Engine](https://godotengine.org/)


## License
This project is licensed under the GNU AGPLv3. Improvements and modifications must be shared publicly.


## Contributing
- Fork this repository and submit Pull Requests.
- Use Issues for suggestions and bug reports.
- Collaborate via Discussions or contact us to be added as a contributor.


## Purpose
Facilitate automation, linting, and analysis of Godot projects, promoting open collaboration and continuous improvement.
