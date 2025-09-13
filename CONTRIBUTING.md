# Contributing to PewPewPew Cybersecurity Toolkit

Thank you for your interest in contributing to the PewPewPew Cybersecurity Toolkit! This document provides guidelines and instructions for contributing to the project.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Environment](#development-environment)
- [Project Structure](#project-structure)
- [Coding Standards](#coding-standards)
- [Pull Request Process](#pull-request-process)
- [Adding New Tools](#adding-new-tools)
- [Testing](#testing)
- [Documentation](#documentation)
- [Security Considerations](#security-considerations)
- [License](#license)

## Code of Conduct

By participating in this project, you agree to abide by our Code of Conduct. Please read [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) for details.

## Getting Started

1. **Fork the repository** on GitHub.
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/YOUR-USERNAME/pewpewpew.git
   cd pewpewpew
   ```
3. **Set up the upstream remote**:
   ```bash
   git remote add upstream https://github.com/th3Moo/pewpewpew.git
   ```
4. **Create a new branch** for your feature or bugfix:
   ```bash
   git checkout -b feature/your-feature-name
   ```
5. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Development Environment

### Prerequisites

- Python 3.8 or higher
- Git
- Docker (optional, for containerized development)
- Java Runtime Environment (for Java-based tools)
- Node.js (for JavaScript-based tools)

### Setting Up with Docker

We provide a Docker environment for development:

```bash
# Build the Docker image
docker build -t pewpewpew-dev .

# Run the container with a shell
docker run -it --rm -v $(pwd):/app pewpewpew-dev shell
```

### Virtual Environment (Alternative to Docker)

```bash
# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows
venv\Scripts\activate
# On Unix or MacOS
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Project Structure

The project follows this structure:

```
pewpewpew/
├── src/                    # Source code
│   ├── network/            # Network analysis tools
│   ├── web/                # Web security tools
│   ├── crypto/             # Cryptography tools
│   ├── forensics/          # Digital forensics tools
│   ├── exploitation/       # Exploitation frameworks
│   ├── social/             # Social engineering tools
│   ├── utils/              # Utility functions
│   ├── ai/                 # AI-powered analysis tools
│   ├── gui/                # Graphical user interface
│   └── api/                # API server
├── tests/                  # Test suite
├── docs/                   # Documentation
├── examples/               # Example usage
├── config/                 # Configuration files
├── requirements.txt        # Python dependencies
└── Dockerfile              # Docker configuration
```

## Coding Standards

We follow these coding standards:

### Python Code Style

- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) style guide
- Use 4 spaces for indentation (no tabs)
- Maximum line length of 100 characters
- Use docstrings for all modules, classes, and functions
- Use type hints where appropriate

### Documentation Style

- Use Markdown for documentation
- Follow [Google's style guide](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings) for docstrings

### Commit Messages

- Use clear, descriptive commit messages
- Start with a capitalized, imperative verb (e.g., "Add", "Fix", "Update")
- Keep the first line under 50 characters
- Provide more details in the commit body if necessary

## Pull Request Process

1. **Update your fork** with the latest changes from upstream:
   ```bash
   git fetch upstream
   git merge upstream/main
   ```

2. **Make your changes** in your feature branch.

3. **Run tests** to ensure your changes don't break existing functionality:
   ```bash
   python -m pytest tests/
   ```

4. **Update documentation** if necessary.

5. **Commit your changes** with clear commit messages.

6. **Push your branch** to your fork:
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Create a pull request** from your branch to the upstream `main` branch.

8. **Describe your changes** in the pull request description:
   - What does this PR do?
   - Why is it needed?
   - How has it been tested?
   - Any screenshots or examples?

9. **Address review comments** if requested by maintainers.

10. **Once approved**, your PR will be merged by a maintainer.

## Adding New Tools

When adding a new tool to the toolkit, follow these guidelines:

1. **Choose the appropriate category** for your tool (network, web, crypto, etc.).

2. **Create a new Python file** in the corresponding directory:
   ```bash
   touch src/category/your_tool_name.py
   ```

3. **Follow the tool template**:
   ```python
   #!/usr/bin/env python3
   """
   Your Tool Name - Brief description of what the tool does.
   
   Detailed description of the tool's functionality, features, and usage.
   """
   
   import argparse
   import logging
   # Import other required modules
   
   # Configure logging
   logging.basicConfig(
       level=logging.INFO,
       format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
   )
   
   logger = logging.getLogger(__name__)
   
   def get_parameters():
       """Return the parameters for the tool."""
       return {
           "param1": {
               "label": "Parameter 1",
               "type": "str",
               "default": "default_value",
               "help": "Description of parameter 1"
           },
           "param2": {
               "label": "Parameter 2",
               "type": "int",
               "default": 10,
               "help": "Description of parameter 2"
           }
           # Add more parameters as needed
       }
   
   def main(params=None):
       """Main function for the tool."""
       if params is None:
           params = {}
           
       # Your tool's logic here
       
       # Return results
       return {
           "status": "success",
           "results": {
               # Your results here
           }
       }
   
   def gui_main(params=None):
       """GUI-specific main function (optional)."""
       # This function is called when the tool is run from the GUI
       return main(params)
   
   if __name__ == "__main__":
       # Parse command-line arguments
       parser = argparse.ArgumentParser(description=__doc__)
       parser.add_argument("--param1", help="Parameter 1")
       parser.add_argument("--param2", type=int, help="Parameter 2")
       # Add more arguments as needed
       
       args = parser.parse_args()
       
       # Convert args to params dict
       params = {k: v for k, v in vars(args).items() if v is not None}
       
       # Run the tool
       result = main(params)
       
       # Print the result
       print(result)
   ```

4. **Create tests** for your tool in the `tests/` directory.

5. **Add documentation** for your tool in the `docs/` directory.

6. **Update the CLI and GUI** to include your tool.

## Testing

We use pytest for testing. All new code should include tests.

### Running Tests

```bash
# Run all tests
python -m pytest tests/

# Run tests for a specific category
python -m pytest tests/test_network.py

# Run tests with coverage report
python -m pytest --cov=src tests/
```

### Writing Tests

- Create test files in the `tests/` directory
- Name test files with the prefix `test_`
- Use descriptive test function names
- Include both unit tests and integration tests where appropriate
- Mock external dependencies when necessary

## Documentation

Good documentation is essential. When contributing:

1. **Update the README.md** if necessary.
2. **Add or update documentation** in the `docs/` directory.
3. **Include docstrings** in your code.
4. **Provide examples** in the `examples/` directory.

## Security Considerations

As a cybersecurity toolkit, security is paramount:

1. **Never include hardcoded credentials** or sensitive information.
2. **Use secure coding practices** to prevent vulnerabilities.
3. **Validate all user inputs** to prevent injection attacks.
4. **Handle errors securely** without leaking sensitive information.
5. **Include appropriate disclaimers** for tools that could be misused.
6. **Report security vulnerabilities** privately to the maintainers.

## License

By contributing to this project, you agree that your contributions will be licensed under the project's [MIT License](LICENSE).

---

Thank you for contributing to the PewPewPew Cybersecurity Toolkit! Your efforts help make this project better for everyone.